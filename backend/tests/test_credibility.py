import unittest
from backend.credibility import CredibilityEngine
from backend.classifier import TFIDFVectorizer

class TestCredibility(unittest.TestCase):
    def setUp(self):
        # We need a vectorizer to compute cosine similarity on TF-IDF vectors
        self.vectorizer = TFIDFVectorizer()
        # Seed vectorizer with some mock claims
        self.claims = [
            {"claim": "5G towers cause COVID-19", "verdict": "FALSE", "source": "WHO"},
            {"claim": "The moon is made of green cheese", "verdict": "FALSE", "source": "NASA"},
            {"claim": "Vaccines save millions of lives each year", "verdict": "TRUE", "source": "CDC"}
        ]
        self.vectorizer.fit([c["claim"] for c in self.claims])
        
        self.engine = CredibilityEngine(self.vectorizer, self.claims)

    def test_domain_reputation_resolution(self):
        # Test full URL parsing
        rating = self.engine.check_domain_reputation("https://www.reuters.com/world/article")
        self.assertEqual(rating["domain"], "reuters.com")
        self.assertEqual(rating["rating"], "HIGH_CREDIBILITY")
        self.assertEqual(rating["bias_direction"], "NEUTRAL")

        # Test subdomains
        rating2 = self.engine.check_domain_reputation("sub.infowars.com/path")
        self.assertEqual(rating2["domain"], "infowars.com")
        self.assertEqual(rating2["rating"], "LOW_CREDIBILITY")
        self.assertEqual(rating2["bias_direction"], "FAR_RIGHT")

        # Test unknown domain
        rating3 = self.engine.check_domain_reputation("unknown-site.org")
        self.assertEqual(rating3["domain"], "unknown-site.org")
        self.assertEqual(rating3["rating"], "UNKNOWN")

    def test_claim_similarity_matching(self):
        # A claim close to 5G towers covid
        matches = self.engine.find_fact_check_matches("Do 5G towers spread COVID-19 virus?", threshold=0.3)
        self.assertGreater(len(matches), 0)
        self.assertEqual(matches[0]["verdict"], "FALSE")
        self.assertEqual(matches[0]["source"], "WHO")
        self.assertGreater(matches[0]["similarity"], 0.3)

        # A completely unrelated claim
        no_matches = self.engine.find_fact_check_matches("The weather is nice today in Paris.", threshold=0.3)
        self.assertEqual(len(no_matches), 0)

if __name__ == "__main__":
    unittest.main()
