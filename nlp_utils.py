import spacy
from spacy.matcher import PhraseMatcher
from datetime import datetime

nlp = spacy.load("en_core_web_sm")

class NLPProcessor:
    def __init__(self):
        self.matcher = PhraseMatcher(nlp.vocab)
        
    def extract_entities(self, text):
        doc = nlp(text)
        entities = {
            "locations": [],
            "dates": [],
            "times": [],
            "numbers": [],
            "people": []
        }
        
        for ent in doc.ents:
            if ent.label_ in ["GPE", "LOC"]:
                entities["locations"].append(ent.text)
            elif ent.label_ == "DATE":
                entities["dates"].append(ent.text)
            elif ent.label_ == "TIME":
                entities["times"].append(ent.text)
            elif ent.label_ == "CARDINAL":
                entities["numbers"].append(ent.text)
            elif ent.label_ == "PERSON":
                entities["people"].append(ent.text)
        
        return entities
    
    def detect_booking_intent(self, text):
        booking_keywords = ["book", "reserve", "schedule", "plan"]
        doc = nlp(text.lower())
        return any(token.text in booking_keywords for token in doc)