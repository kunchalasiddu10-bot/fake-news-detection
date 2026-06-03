import unittest
from backend.heuristics import analyze_heuristics

class TestHeuristics(unittest.TestCase):
    def test_clickbait_detection(self):
        # Clickbait test text containing exclamation marks, question marks, and clickbait phrases
        clickbait_text = "You won't believe this shocking secret! Will this make you rich?"
        results = analyze_heuristics(clickbait_text)
        
        self.assertGreater(results["clickbait_score"], 50)
        self.assertTrue(any(seg["type"] == "clickbait" for seg in results["highlighted_segments"]))

    def test_loaded_language(self):
        # Loaded language contains words like slammed, exposed, devastated, radical
        loaded_text = "The senator was slammed and exposed by his political opponents."
        results = analyze_heuristics(loaded_text)
        
        self.assertGreater(results["loaded_language_score"], 30)
        self.assertTrue(any(seg["type"] == "loaded_language" for seg in results["highlighted_segments"]))

    def test_readability_score(self):
        simple_text = "This is a simple book. It is easy to read."
        complex_text = "The comprehensive optimization of neural architectures requires extensive computational orchestration."
        
        simple_results = analyze_heuristics(simple_text)
        complex_results = analyze_heuristics(complex_text)
        
        # Readability score should be higher for simple text
        self.assertGreater(simple_results["readability_score"], complex_results["readability_score"])

    def test_highlight_ranges(self):
        text = "This is a shocking trick."
        results = analyze_heuristics(text)
        
        for segment in results["highlighted_segments"]:
            start = segment["start"]
            end = segment["end"]
            self.assertEqual(text[start:end], segment["text"])

if __name__ == "__main__":
    unittest.main()
