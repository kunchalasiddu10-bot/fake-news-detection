import re

def count_syllables(word):
    word = word.lower()
    # Simple syllable counter logic for English
    if len(word) <= 3:
        return 1
    
    vowels = "aeiouy"
    count = 0
    if word[0] in vowels:
        count += 1
    for i in range(1, len(word)):
        if word[i] in vowels and word[i-1] not in vowels:
            count += 1
    if word.endswith("e"):
        count -= 1
    if count <= 0:
        count = 1
    return count

def analyze_heuristics(text):
    if not text:
        return {
            "clickbait_score": 0,
            "loaded_language_score": 0,
            "readability_score": 100,
            "highlighted_segments": []
        }

    # Clickbait indicators
    clickbait_patterns = [
        r"\byou won't believe\b",
        r"\bshocking secret\b",
        r"\bwill make you\b",
        r"\bthis is how\b",
        r"\bscientists discover\b",
        r"\bshocking truth\b",
        r"\bunbelievable secret\b",
        r"\bshocking\b",
        r"\bunbelievable\b",
        r"\bsecret\b",
        r"\bmiracle\b",
        r"\binstantly\b",
        r"\bshocked by this\b",
        r"\btrick that\b",
        r"\bwon't believe\b",
        r"\bmake you rich\b",
        r"\brich\b"
    ]
    
    # Loaded language indicators
    loaded_patterns = [
        r"\bslammed\b",
        r"\bexposed\b",
        r"\bdevastated\b",
        r"\bdestroy\b",
        r"\bmiraculous\b",
        r"\bradical\b",
        r"\bextremist\b",
        r"\bcorrupt\b",
        r"\blie\b",
        r"\brefused to\b",
        r"\bhiding\b",
        r"\bfurious\b",
        r"\boutrage\b",
        r"\bterrible\b",
        r"\bdisaster\b"
    ]
    
    used_spans = []
    highlighted_segments = []
    
    clickbait_points = 0
    loaded_points = 0
    
    # Punctuation check
    excl_count = text.count("!")
    q_count = text.count("?")
    clickbait_points += excl_count * 20
    clickbait_points += q_count * 15
    
    # Match clickbait terms
    for pattern in clickbait_patterns:
        for match in re.finditer(pattern, text, re.IGNORECASE):
            start, end = match.span()
            # General overlap test: start < e and end > s
            if not any(start < e and end > s for s, e in used_spans):
                used_spans.append((start, end))
                highlighted_segments.append({
                    "text": text[start:end],
                    "type": "clickbait",
                    "start": start,
                    "end": end
                })
                clickbait_points += 30
                
    # Match loaded language terms
    for pattern in loaded_patterns:
        for match in re.finditer(pattern, text, re.IGNORECASE):
            start, end = match.span()
            if not any(start < e and end > s for s, e in used_spans):
                used_spans.append((start, end))
                highlighted_segments.append({
                    "text": text[start:end],
                    "type": "loaded_language",
                    "start": start,
                    "end": end
                })
                loaded_points += 25

    # Check uppercase ratio
    words = re.findall(r"\b[a-zA-Z]+\b", text)
    if words:
        upper_words = sum(1 for w in words if w.isupper() and len(w) > 1)
        upper_ratio = upper_words / len(words)
        if upper_ratio > 0.2:
            clickbait_points += int(upper_ratio * 40)
            
    # Bound scores at [0, 100]
    clickbait_score = min(clickbait_points, 100)
    loaded_language_score = min(loaded_points, 100)
    
    # Sort highlighted segments
    highlighted_segments.sort(key=lambda x: x["start"])
    
    # Readability (Flesch-style approximation)
    sentences = [s.strip() for s in re.split(r"[.!?]+", text) if s.strip()]
    num_sentences = len(sentences) if sentences else 1
    num_words = len(words) if words else 1
    num_syllables = sum(count_syllables(w) for w in words) if words else 1
    
    readability = 206.835 - 1.015 * (num_words / num_sentences) - 84.6 * (num_syllables / num_words)
    readability_score = max(0, min(100, int(readability)))
    
    return {
        "clickbait_score": clickbait_score,
        "loaded_language_score": loaded_language_score,
        "readability_score": readability_score,
        "highlighted_segments": highlighted_segments
    }
