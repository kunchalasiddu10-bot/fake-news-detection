import re
from urllib.parse import urlparse

class CredibilityEngine:
    def __init__(self, vectorizer, claims_database):
        self.vectorizer = vectorizer
        self.claims = claims_database
        
        # Predefined domain reputation database
        self.domain_db = {
            "reuters.com": {"rating": "HIGH_CREDIBILITY", "bias_direction": "NEUTRAL"},
            "apnews.com": {"rating": "HIGH_CREDIBILITY", "bias_direction": "NEUTRAL"},
            "nytimes.com": {"rating": "HIGH_CREDIBILITY", "bias_direction": "LEFT_CENTER"},
            "washingtonpost.com": {"rating": "HIGH_CREDIBILITY", "bias_direction": "LEFT_CENTER"},
            "bbc.com": {"rating": "HIGH_CREDIBILITY", "bias_direction": "NEUTRAL"},
            "infowars.com": {"rating": "LOW_CREDIBILITY", "bias_direction": "FAR_RIGHT"},
            "breitbart.com": {"rating": "LOW_CREDIBILITY", "bias_direction": "RIGHT"},
            "theonion.com": {"rating": "SATIRE", "bias_direction": "NEUTRAL"},
            "nationalenquirer.com": {"rating": "LOW_CREDIBILITY", "bias_direction": "RIGHT"},
            "dailymail.co.uk": {"rating": "MIXED_CREDIBILITY", "bias_direction": "RIGHT_CENTER"}
        }
        
        # Precompute TF-IDF vectors for all claims in database
        self.claim_vectors = []
        for claim_obj in self.claims:
            vector = self.vectorizer.transform(claim_obj["claim"])
            self.claim_vectors.append({
                "claim": claim_obj["claim"],
                "verdict": claim_obj.get("verdict", "UNKNOWN"),
                "source": claim_obj.get("source", "UNKNOWN"),
                "vector": vector
            })

    def check_domain_reputation(self, url_or_domain):
        if not url_or_domain:
            return {"domain": "", "rating": "UNKNOWN", "bias_direction": "NEUTRAL"}
            
        # Standardize URL/domain parsing
        clean_input = url_or_domain.strip().lower()
        if not clean_input.startswith(("http://", "https://")):
            # Prepend protocol to help urlparse resolve netloc
            clean_input = "http://" + clean_input
            
        try:
            parsed = urlparse(clean_input)
            host = parsed.netloc or parsed.path
        except Exception:
            host = url_or_domain.strip().lower()
            
        # Strip port numbers and www.
        host = host.split(":")[0]
        if host.startswith("www."):
            host = host[4:]
            
        # Match host or its parent domains (subdomain check)
        parts = host.split(".")
        matched_domain = host
        rating_info = None
        
        # Try host, then subdomains by stripping leftmost parts (e.g. sub.infowars.com -> infowars.com)
        for i in range(len(parts) - 1):
            candidate = ".".join(parts[i:])
            if candidate in self.domain_db:
                matched_domain = candidate
                rating_info = self.domain_db[candidate]
                break
                
        if rating_info:
            return {
                "domain": matched_domain,
                "rating": rating_info["rating"],
                "bias_direction": rating_info["bias_direction"]
            }
        else:
            return {
                "domain": host,
                "rating": "UNKNOWN",
                "bias_direction": "NEUTRAL"
            }

    def find_fact_check_matches(self, text, threshold=0.3):
        # Convert search text to TF-IDF vector
        query_vector = self.vectorizer.transform(text)
        if not query_vector:
            return []
            
        matches = []
        for claim_obj in self.claim_vectors:
            claim_vec = claim_obj["vector"]
            # Cosine similarity for normalized vectors is just the dot product
            similarity = sum(query_vector[term] * claim_vec[term] for term in query_vector if term in claim_vec)
            
            if similarity >= threshold:
                matches.append({
                    "claim": claim_obj["claim"],
                    "verdict": claim_obj["verdict"],
                    "source": claim_obj["source"],
                    "similarity": round(similarity, 4)
                })
                
        # Sort by similarity descending
        matches.sort(key=lambda x: x["similarity"], reverse=True)
        return matches
