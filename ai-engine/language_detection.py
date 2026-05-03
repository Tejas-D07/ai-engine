import re

class LanguageDetector:
    def __init__(self):
        self.hindi_keywords = set(['kya', 'hai', 'kaise', 'mujhe', 'nahi', 'haan', 'acha', 'theek', 'matlab', 'kaam', 'baare', 'mein', 'janna'])
        # New Regional Expansion: Marathi Support
        self.marathi_keywords = set(['kasa', 'ahes', 'changla', 'mala', 'mahit', 'nako', 'ho', 'nahi', 'pan', 'ahe', 'kay', 'karnar', 'baddal', 'sang'])
        
    def detect_language(self, text: str) -> dict:
        """
        Detects if the language preference is English, Hindi, Hinglish, or Marathi.
        Crucial for regional scalability across India.
        """
        text_lower = text.lower()
        words = set(re.findall(r'\b\w+\b', text_lower))
        
        hindi_match_count = len(words.intersection(self.hindi_keywords))
        marathi_match_count = len(words.intersection(self.marathi_keywords))
        
        if marathi_match_count >= 1 and marathi_match_count > hindi_match_count:
            lang = "Marathi"
        elif hindi_match_count >= 1:
            lang = "Hinglish"
        elif any('\u0900' <= char <= '\u097F' for char in text):
            lang = "Hindi"
        else:
            lang = "English"
            
        return {"language": lang}
