import random
import json
import pickle
import numpy as np
from tensorflow.keras.models import load_model
from data_processing import DataProcessor
from datetime import datetime, timedelta

class TravelChatbot:
    def __init__(self):
        # Load models and data
        self.processor = DataProcessor()
        self.processor.load_data()
        
        self.intent_classifier = load_model('models/intent_classifier.h5')
        with open('models/vectorizer.pkl', 'rb') as f:
            self.vectorizer = pickle.load(f)
        with open('models/label_encoder.pkl', 'rb') as f:
            self.label_encoder = pickle.load(f)
        with open('data/intents.json') as f:
            self.intents = json.load(f)
            
        self.context = {}
        
    def classify_intent(self, text):
        """Classify user intent"""
        processed_text = self.processor.preprocess_text(text)
        text_vec = self.vectorizer.transform([processed_text]).toarray()
        prediction = self.intent_classifier.predict(text_vec)
        intent_tag = self.label_encoder.inverse_transform([np.argmax(prediction)])[0]
        
        # Get confidence score
        confidence = np.max(prediction)
        
        # If confidence is low, return None
        if confidence < 0.6:
            return None
            
        return intent_tag
        
    def get_response(self, intent_tag):
        """Get random response for the intent"""
        for intent in self.intents['intents']:
            if intent['tag'] == intent_tag:
                return random.choice(intent['responses'])
        return "I'm not sure how to respond to that."
        
    def handle_hotel_booking(self, entities):
        """Handle hotel booking request"""
        if 'locations' in entities and len(entities['locations']) > 0:
            city = entities['locations'][0]
            city_data = self.processor.get_city_data(city)
            
            if len(city_data['hotels']) > 0:
                response = f"Here are some hotels in {city}:\n"
                for hotel in city_data['hotels'][:3]:  # Show top 3
                    response += f"- {hotel['name']} ({hotel['price_range']}, Rating: {hotel['rating']})\n"
                response += "Would you like to book any of these?"
                self.context['last_hotels'] = city_data['hotels']
                return response
            else:
                return f"Sorry, I couldn't find hotels in {city}. Would you like to try another city?"
        else:
            return "Which city would you like to book a hotel in?"
            
    def handle_restaurant_booking(self, entities):
        """Handle restaurant booking request"""
        if 'locations' in entities and len(entities['locations']) > 0:
            city = entities['locations'][0]
            city_data = self.processor.get_city_data(city)
            
            if len(city_data['restaurants']) > 0:
                response = f"Here are some restaurants in {city}:\n"
                for restaurant in city_data['restaurants'][:3]:  # Show top 3
                    response += f"- {restaurant['name']} ({restaurant['cuisine']}, Rating: {restaurant['rating']})\n"
                response += "Would you like to book a table at any of these?"
                self.context['last_restaurants'] = city_data['restaurants']
                return response
            else:
                return f"Sorry, I couldn't find restaurants in {city}. Would you like to try another city?"
        else:
            return "Which city would you like to find restaurants in?"
            
    def handle_itinerary(self, entities):
        """Handle itinerary planning request"""
        if 'locations' in entities and len(entities['locations']) > 0:
            cities = entities['locations']
            days = 3  # Default
            
            if 'numbers' in entities and len(entities['numbers']) > 0:
                try:
                    days = int(entities['numbers'][0])
                except:
                    pass
                    
            response = f"Here's a suggested {days}-day itinerary for {', '.join(cities)}:\n\n"
            
            for i, city in enumerate(cities):
                city_data = self.processor.get_city_data(city)
                
                response += f"Day {i+1}: {city}\n"
                response += "Morning:\n"
                if len(city_data['historical_sites']) > 0:
                    site = random.choice(city_data['historical_sites'])
                    response += f"- Visit {site['name']} ({site['visiting_hours']})\n"
                
                response += "Lunch:\n"
                if len(city_data['restaurants']) > 0:
                    restaurant = random.choice(city_data['restaurants'])
                    response += f"- Dine at {restaurant['name']} (try their {restaurant['special_dish']})\n"
                
                response += "Afternoon:\n"
                if len(city_data['tourist_spots']) > 0:
                    spot = random.choice(city_data['tourist_spots'])
                    response += f"- Explore {spot['name']}\n"
                
                response += "Evening:\n"
                if len(city_data['restaurants']) > 0:
                    restaurant = random.choice(city_data['restaurants'])
                    response += f"- Dinner at {restaurant['name']}\n"
                
                response += "Accommodation:\n"
                if len(city_data['hotels']) > 0:
                    hotel = random.choice(city_data['hotels'])
                    response += f"- Stay at {hotel['name']}\n\n"
            
            return response
        else:
            return "Which cities would you like to visit on your trip?"
            
    def handle_historical_info(self, entities):
        """Provide historical information"""
        if 'locations' in entities and len(entities['locations']) > 0:
            place = entities['locations'][0]
            historical_sites = self.processor.historical_sites
            
            for site in historical_sites.to_dict('records'):
                if place.lower() in site['name'].lower() or place.lower() in site['city'].lower():
                    return (f"{site['name']} in {site['city']}:\n"
                            f"Era: {site['era']}\n"
                            f"Significance: {site['significance']}\n"
                            f"Visiting Hours: {site['visiting_hours']}\n"
                            f"Entry Fee: ₹{site['entry_fee']}")
            
            return f"Sorry, I couldn't find historical information about {place}. Would you like to try another place?"
        else:
            return "Which historical place would you like to know about?"
            
    def process_message(self, message):
        """Process user message and generate response"""
        # Extract entities
        entities = self.processor.extract_entities(message)
        
        # Classify intent
        intent = self.classify_intent(message)
        
        if intent is None:
            return "I'm not sure I understand. Could you rephrase that?"
        
        # Handle specific intents
        if intent == 'hotel_booking':
            return self.handle_hotel_booking(entities)
        elif intent == 'restaurant_booking':
            return self.handle_restaurant_booking(entities)
        elif intent == 'itinerary':
            return self.handle_itinerary(entities)
        elif intent == 'historical_info':
            return self.handle_historical_info(entities)
        else:
            return self.get_response(intent)

# Example usage
if __name__ == "__main__":
    chatbot = TravelChatbot()
    print("Travel Chatbot initialized. Type 'quit' to exit.")
    
    while True:
        user_input = input("You: ")
        if user_input.lower() == 'quit':
            break
            
        response = chatbot.process_message(user_input)
        print("Bot:", response)