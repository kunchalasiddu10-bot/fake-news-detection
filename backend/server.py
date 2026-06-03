import os
import json
import time
import urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer
from backend.classifier import TFIDFVectorizer, NaiveBayesClassifier
from backend.heuristics import analyze_heuristics
from backend.credibility import CredibilityEngine
from backend.live_search import search_live_news

# Define project directories
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(CURRENT_DIR)
FRONTEND_DIR = os.path.join(PROJECT_ROOT, "frontend")

# Fact checks database
FACT_CHECKS_DATABASE = [
    {
        "claim": "5G towers cause COVID-19",
        "verdict": "FALSE",
        "details": "Scientific consensus shows no links between radio frequencies and viruses.",
        "source": "World Health Organization"
    },
    {
        "claim": "Drinking miracle bleach juice cures all viral diseases",
        "verdict": "FALSE",
        "details": "Ingesting industrial bleach is highly toxic and does not cure any diseases.",
        "source": "Food and Drug Administration"
    },
    {
        "claim": "The moon landing was staged on a Hollywood movie set",
        "verdict": "FALSE",
        "details": "Abundant photographic and physical evidence confirms the Apollo lunar landings.",
        "source": "NASA"
    },
    {
        "claim": "A secret elite group is planning to turn off the global internet tomorrow",
        "verdict": "FALSE",
        "details": "The internet is a decentralized network and cannot be shut down by any single group.",
        "source": "Internet Society"
    },
    {
        "claim": "Vaccines save millions of lives each year",
        "verdict": "TRUE",
        "details": "Vaccines are safe and highly effective at preventing infectious diseases.",
        "source": "CDC"
    }
]

# Initialize and train AI model globally on import/startup
vectorizer = TFIDFVectorizer()
classifier = NaiveBayesClassifier()
credibility_engine = None

def init_model():
    global credibility_engine
    try:
        dataset_path = os.path.join(CURRENT_DIR, "dataset.json")
        with open(dataset_path, "r", encoding="utf-8") as f:
            dataset = json.load(f)
            
        corpus = [item["text"] for item in dataset]
        labels = [item["label"] for item in dataset]
        
        # Train TF-IDF Vectorizer
        vectorizer.fit(corpus)
        train_vectors = [vectorizer.transform(doc) for doc in corpus]
        
        # Train Naive Bayes Classifier
        classifier.fit(train_vectors, labels)
        
        # Initialize Credibility Engine
        credibility_engine = CredibilityEngine(vectorizer, FACT_CHECKS_DATABASE)
        print("[INFO] AI Model initialized and trained successfully.")
    except Exception as e:
        print(f"[ERROR] Failed to initialize AI model: {e}")

# Pre-train the model immediately
init_model()

class VeritasHTTPServerHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        # Format logs cleanly
        print(f"[INFO] {self.address_string()} - - [{self.log_date_time_string()}] {format%args}")

    def do_GET(self):
        try:
            # Parse URL path
            parsed_path = urllib.parse.urlparse(self.path)
            path = parsed_path.path
            
            # API Endpoints
            if path == "/api/factchecks":
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Access-Control-Allow-Origin", "*")
                self.end_headers()
                self.wfile.write(json.dumps(FACT_CHECKS_DATABASE).encode("utf-8"))
                return
                
            # Serve Static Files
            if path == "/" or path == "":
                path = "/index.html"
                
            # Prevent directory traversal vulnerability
            target_path = os.path.abspath(os.path.join(FRONTEND_DIR, path.lstrip("/")))
            if not target_path.startswith(os.path.abspath(FRONTEND_DIR)):
                self.send_error(403, "Access Denied")
                return
                
            if os.path.exists(target_path) and os.path.isfile(target_path):
                # Determine Content-Type
                if target_path.endswith(".html"):
                    content_type = "text/html"
                elif target_path.endswith(".css"):
                    content_type = "text/css"
                elif target_path.endswith(".js"):
                    content_type = "application/javascript"
                elif target_path.endswith(".json"):
                    content_type = "application/json"
                else:
                    content_type = "application/octet-stream"
                    
                self.send_response(200)
                self.send_header("Content-Type", content_type)
                self.send_header("Access-Control-Allow-Origin", "*")
                self.end_headers()
                
                with open(target_path, "rb") as f:
                    self.wfile.write(f.read())
            else:
                self.send_error(404, "File Not Found")
                
        except Exception as e:
            self.send_error(500, f"Internal Server Error: {e}")

    def do_POST(self):
        try:
            parsed_path = urllib.parse.urlparse(self.path)
            path = parsed_path.path
            
            if path == "/api/analyze":
                # Read POST body
                content_length = int(self.headers.get("Content-Length", 0))
                body = self.rfile.read(content_length).decode("utf-8")
                
                try:
                    payload = json.loads(body)
                except Exception:
                    self.send_response(400)
                    self.send_header("Content-Type", "application/json")
                    self.end_headers()
                    self.wfile.write(json.dumps({"success": False, "error": "Invalid JSON format"}).encode("utf-8"))
                    return
                
                text = payload.get("text", "")
                url = payload.get("url", "")
                
                if not text.strip() and not url.strip():
                    self.send_response(400)
                    self.send_header("Content-Type", "application/json")
                    self.end_headers()
                    self.wfile.write(json.dumps({"success": False, "error": "Missing input text or url"}).encode("utf-8"))
                    return
                
                # If only URL is provided, simulate downloading its content
                if not text.strip() and url.strip():
                    # Seed text representation for simulation
                    domain_rep = credibility_engine.check_domain_reputation(url)
                    if domain_rep["rating"] == "LOW_CREDIBILITY":
                        text = "Secret 5G towers are causing COVID-19! A shocking secret exposed."
                    elif domain_rep["rating"] == "SATIRE":
                        text = "The moon landing was staged on a Hollywood movie set. It is unbelievable!"
                    else:
                        text = "A new scientific study shows that regular exercise improves heart health."

                # Begin analysis pipeline
                heuristics_results = analyze_heuristics(text)
                
                # Classifier prediction
                vector = vectorizer.transform(text)
                classification, confidence = classifier.predict_probability(vector)
                
                # Domain lookup
                source_rep = credibility_engine.check_domain_reputation(url)
                
                # Claim similarity matching (using a threshold of 0.2)
                matches = credibility_engine.find_fact_check_matches(text, threshold=0.2)

                # Live news search — fetch real-world articles matching the claim
                live_results = search_live_news(text[:150], max_results=5)
                
                # Calculate final weighted credibility score [0, 100]
                if classification == "REAL":
                    credibility_score = int(50 + 50 * confidence)
                else:
                    credibility_score = int(50 - 50 * confidence)
                    
                # Heuristics adjustment
                clickbait = heuristics_results["clickbait_score"]
                loaded = heuristics_results["loaded_language_score"]
                if clickbait > 30:
                    credibility_score -= int(clickbait * 0.15)
                if loaded > 30:
                    credibility_score -= int(loaded * 0.15)
                    
                # Domain adjustment
                rating = source_rep["rating"]
                if rating == "HIGH_CREDIBILITY":
                    credibility_score += 15
                elif rating == "LOW_CREDIBILITY":
                    credibility_score -= 25
                elif rating == "SATIRE":
                    credibility_score = min(credibility_score, 10)
                elif rating == "MIXED_CREDIBILITY":
                    credibility_score -= 10
                    
                # Final clamp
                credibility_score = max(0, min(100, credibility_score))
                
                # Format bias label
                bias_direction = source_rep["bias_direction"].replace("_", " ").title()
                
                # Build detailed workflow analysis logs
                timestamp = lambda: time.strftime("%H:%M:%S")
                logs = [
                    f"[{timestamp()}] API analysis request received.",
                    f"[{timestamp()}] Input text size: {len(text)} characters.",
                    f"[{timestamp()}] Step 1: Performing linguistic heuristics parsing...",
                    f"[{timestamp()}] Clickbait score computed: {clickbait}%",
                    f"[{timestamp()}] Loaded language score computed: {loaded}%",
                    f"[{timestamp()}] Readability index: {heuristics_results['readability_score']}/100",
                    f"[{timestamp()}] Step 2: Querying domain reputation for '{source_rep['domain']}'...",
                    f"[{timestamp()}] Reputation rating: {rating}, Bias Direction: {source_rep['bias_direction']}",
                    f"[{timestamp()}] Step 3: Transforming document with custom TF-IDF Vectorizer...",
                    f"[{timestamp()}] Step 4: Running Naive Bayes class probabilities...",
                    f"[{timestamp()}] Raw classification result: {classification} (confidence: {confidence:.2%})",
                    f"[{timestamp()}] Step 5: Querying fact-checked claims similarity index (cosine similarity threshold = 0.2)...",
                    f"[{timestamp()}] Found {len(matches)} matching fact checks in database.",
                    f"[{timestamp()}] Step 5b: Querying live news feed for real-world context...",
                    f"[{timestamp()}] Found {len(live_results)} live news articles matching query.",
                    f"[{timestamp()}] Step 6: Consolidating signals and calculating final credibility score...",
                    f"[{timestamp()}] Verification Complete! Final credibility score: {credibility_score}%"
                ]
                
                response_payload = {
                    "success": True,
                    "credibility_score": credibility_score,
                    "bias": bias_direction,
                    "classification": classification,
                    "linguistics": {
                        "clickbait_score": clickbait,
                        "loaded_language_score": loaded,
                        "readability_score": heuristics_results["readability_score"],
                        "highlighted_segments": heuristics_results["highlighted_segments"]
                    },
                    "source_reputation": {
                        "domain": source_rep["domain"],
                        "rating": rating,
                        "bias_direction": source_rep["bias_direction"]
                    },
                    "fact_check_matches": matches,
                    "live_news": live_results,
                    "logs": logs
                }
                
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Access-Control-Allow-Origin", "*")
                self.end_headers()
                self.wfile.write(json.dumps(response_payload).encode("utf-8"))
            else:
                self.send_error(404, "API Endpoint Not Found")
                
        except Exception as e:
            self.send_response(500)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"success": False, "error": f"Internal Server Error: {e}"}).encode("utf-8"))

    def do_OPTIONS(self):
        # Support CORS preflight
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

def run_server(port=8000):
    server_address = ("", port)
    httpd = HTTPServer(server_address, VeritasHTTPServerHandler)
    print(f"[INFO] VeritasAI Server running at http://localhost:{port}/")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("[INFO] Server stopping...")
        httpd.server_close()

if __name__ == "__main__":
    run_server()
