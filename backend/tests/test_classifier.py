import unittest
from backend.classifier import TFIDFVectorizer, NaiveBayesClassifier

class TestClassifier(unittest.TestCase):
    def setUp(self):
        self.vectorizer = TFIDFVectorizer()
        self.classifier = NaiveBayesClassifier()
        self.corpus = [
            "scientific study research exercise",
            "government announced tax cut",
            "5G towers secret signal control",
            "miracle bleach juice cure disease"
        ]
        self.labels = ["REAL", "REAL", "FAKE", "FAKE"]

    def test_vectorizer_tokenize(self):
        tokens = self.vectorizer._tokenize("Hello, World! 123 Test.")
        self.assertEqual(tokens, ["hello", "world", "test"])

    def test_vectorizer_fit_transform(self):
        # Fit vectorizer
        self.vectorizer.fit(self.corpus)
        self.assertTrue(len(self.vectorizer.vocabulary) > 0)
        
        # Transform a document
        vector = self.vectorizer.transform("scientific government secret")
        self.assertIn("scientific", vector)
        self.assertIn("government", vector)
        self.assertIn("secret", vector)
        self.assertNotIn("bleach", vector)
        
        # Check IDF values are positive
        for word in self.vectorizer.vocabulary:
            self.assertGreater(self.vectorizer.idf[word], 0)

    def test_classifier_fit_predict(self):
        # Fit vectorizer
        self.vectorizer.fit(self.corpus)
        train_vectors = [self.vectorizer.transform(doc) for doc in self.corpus]
        
        # Train classifier
        self.classifier.fit(train_vectors, self.labels)
        
        # Predict on training samples
        pred_real = self.classifier.predict(self.vectorizer.transform("scientific study"))
        self.assertEqual(pred_real, "REAL")
        
        pred_fake = self.classifier.predict(self.vectorizer.transform("secret 5G bleach"))
        self.assertEqual(pred_fake, "FAKE")

    def test_classifier_confidence(self):
        self.vectorizer.fit(self.corpus)
        train_vectors = [self.vectorizer.transform(doc) for doc in self.corpus]
        self.classifier.fit(train_vectors, self.labels)
        
        score_real, conf_real = self.classifier.predict_probability(self.vectorizer.transform("scientific study"))
        self.assertEqual(score_real, "REAL")
        self.assertGreaterEqual(conf_real, 0.5)
        self.assertLessEqual(conf_real, 1.0)

if __name__ == "__main__":
    unittest.main()
