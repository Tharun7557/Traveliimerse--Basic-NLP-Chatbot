import pandas as pd
import numpy as np
import re
import spacy
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
import nltk

# Download NLTK data
nltk.download('punkt')
nltk.download('wordnet')
nltk.download('stopwords')

# Load spaCy model
nlp = spacy.load('en_core_web_sm')

class DataProcessor:
    def __init__(self):
        self.lemmatizer = WordNetLemmatizer()
        self.stop_words = set(stopwords.words('english'))
        
    def load_data(self):
        """Load all datasets"""
        self.hotels = pd.read_csv('data/hotels.csv')
        self.restaurants = pd.read_csv('data/restaurants.csv')
        self.tourist_spots = pd.read_csv('data/tourist_spots.csv')
        self.historical_sites = pd.read_csv('data/historical_sites.csv')
        
    def preprocess_text(self, text):
        """Preprocess text for NLP tasks"""
        # Convert to lowercase
        text = text.lower()
        # Remove special characters
        text = re.sub(r'[^a-zA-Z0-9\s]', '', text)
        # Tokenize
        tokens = nltk.word_tokenize(text)
        # Remove stopwords and lemmatize
        tokens = [self.lemmatizer.lemmatize(word) for word in tokens if word not in self.stop_words]
        return ' '.join(tokens)
    
    def extract_entities(self, text):
        """Extract named entities from text"""
        doc = nlp(text)
        entities = {
            'locations': [],
            'dates': [],
            'numbers': [],
            'other': []
        }
        
        for ent in doc.ents:
            if ent.label_ in ['GPE', 'LOC']:
                entities['locations'].append(ent.text)
            elif ent.label_ == 'DATE':
                entities['dates'].append(ent.text)
            elif ent.label_ == 'CARDINAL':
                entities['numbers'].append(ent.text)
            else:
                entities['other'].append(ent.text)
                
        return entities
    
    def get_city_data(self, city):
        """Get all data for a specific city"""
        city = city.lower()
        hotels = self.hotels[self.hotels['city'].str.lower() == city]
        restaurants = self.restaurants[self.restaurants['city'].str.lower() == city]
        spots = self.tourist_spots[self.tourist_spots['city'].str.lower() == city]
        historical = self.historical_sites[self.historical_sites['city'].str.lower() == city]
        
        return {
            'hotels': hotels.to_dict('records'),
            'restaurants': restaurants.to_dict('records'),
            'tourist_spots': spots.to_dict('records'),
            'historical_sites': historical.to_dict('records')
        }

# Example usage
if __name__ == "__main__":
    processor = DataProcessor()
    processor.load_data()
    print(processor.extract_entities("I want to visit Delhi and Agra next week"))