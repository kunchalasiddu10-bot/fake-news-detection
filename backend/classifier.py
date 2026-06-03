import re
import math
import json

class TFIDFVectorizer:
    def __init__(self):
        self.vocabulary = {}
        self.idf = {}
        self.feature_names = []

    def _tokenize(self, text):
        # Convert to lowercase and match alphabetic words of length >= 2
        text = text.lower()
        tokens = re.findall(r'[a-z]{2,}', text)
        stop_words = {"the", "a", "an", "is", "are", "was", "were", "of", "in", "to", "and", "or", "that", "this", "it", "for", "with", "as", "by", "on", "at", "be"}
        return [t for t in tokens if t not in stop_words]

    def fit(self, corpus):
        # Count document frequencies
        doc_counts = {}
        total_docs = len(corpus)
        
        for doc in corpus:
            tokens = set(self._tokenize(doc))
            for token in tokens:
                doc_counts[token] = doc_counts.get(token, 0) + 1
        
        # Build vocabulary and compute IDF
        self.vocabulary = {token: idx for idx, token in enumerate(sorted(doc_counts.keys()))}
        self.feature_names = sorted(doc_counts.keys())
        
        # Standard TF-IDF IDF formula with smoothing (like scikit-learn)
        for token, count in doc_counts.items():
            self.idf[token] = math.log((1 + total_docs) / (1 + count)) + 1.0

    def transform(self, text):
        tokens = self._tokenize(text)
        if not tokens:
            return {}
        
        # Compute term frequency (TF)
        tf = {}
        for token in tokens:
            if token in self.vocabulary:
                tf[token] = tf.get(token, 0) + 1
        
        # Compute TF-IDF
        vector = {}
        for token, count in tf.items():
            vector[token] = count * self.idf[token]
            
        # Normalize vector to unit L2 norm
        norm = math.sqrt(sum(val ** 2 for val in vector.values()))
        if norm > 0:
            for token in vector:
                vector[token] /= norm
                
        return vector


class NaiveBayesClassifier:
    def __init__(self, alpha=1.0):
        self.alpha = alpha
        self.classes = []
        self.log_prior = {}
        self.log_likelihood = {}
        self.vocab_size = 0
        self.vocabulary = set()

    def fit(self, X_vectors, y):
        # Unique classes
        self.classes = list(set(y))
        total_docs = len(y)
        
        # Compute vocabulary from all vector keys
        self.vocabulary = set()
        for vector in X_vectors:
            self.vocabulary.update(vector.keys())
        self.vocab_size = len(self.vocabulary)
        
        # Initialize counts
        class_counts = {c: 0 for c in self.classes}
        term_sums = {c: {term: 0.0 for term in self.vocabulary} for c in self.classes}
        total_term_sums = {c: 0.0 for c in self.classes}
        
        # Aggregate counts
        for vector, label in zip(X_vectors, y):
            class_counts[label] += 1
            for term, val in vector.items():
                if term in term_sums[label]:
                    term_sums[label][term] += val
                    total_term_sums[label] += val
        
        # Calculate log priors and log likelihoods with Laplace smoothing
        for c in self.classes:
            self.log_prior[c] = math.log(class_counts[c] / total_docs)
            self.log_likelihood[c] = {}
            for term in self.vocabulary:
                # Laplace smoothing: (count + alpha) / (total_count + alpha * vocab_size)
                numerator = term_sums[c][term] + self.alpha
                denominator = total_term_sums[c] + self.alpha * self.vocab_size
                self.log_likelihood[c][term] = math.log(numerator / denominator)

    def _compute_class_scores(self, vector):
        scores = {}
        for c in self.classes:
            score = self.log_prior[c]
            for term, val in vector.items():
                if term in self.vocabulary:
                    # Score is weighted by TF-IDF value
                    score += val * self.log_likelihood[c][term]
            scores[c] = score
        return scores

    def predict(self, vector):
        scores = self._compute_class_scores(vector)
        return max(scores, key=scores.get)

    def predict_probability(self, vector):
        scores = self._compute_class_scores(vector)
        
        # Log-sum-exp trick to compute probabilities safely
        max_score = max(scores.values())
        exp_scores = {c: math.exp(score - max_score) for c, score in scores.items()}
        total = sum(exp_scores.values())
        
        probs = {c: val / total for c, val in exp_scores.items()}
        prediction = max(probs, key=probs.get)
        return prediction, probs[prediction]
