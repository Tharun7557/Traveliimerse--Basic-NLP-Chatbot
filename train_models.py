import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense, Dropout
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.utils import to_categorical
import pickle
import json
from data_processing import DataProcessor

# Sample intents data (in a real project, this would be more extensive)
intents = {
    "intents": [
        {"tag": "greeting", "patterns": ["Hi", "Hello", "Hey"], "responses": ["Hello! How can I help you with your travel plans?"]},
        {"tag": "goodbye", "patterns": ["Bye", "Goodbye", "See you"], "responses": ["Happy travels! Let me know if you need anything else."]},
        {"tag": "hotel_booking", "patterns": ["book a hotel", "need accommodation", "looking for hotels"], "responses": ["I can help with hotel bookings. Which city are you visiting?"]},
        {"tag": "restaurant_booking", "patterns": ["find restaurants", "book a table", "where to eat"], "responses": ["I can recommend restaurants. Which city are you in?"]},
        {"tag": "itinerary", "patterns": ["plan my trip", "create itinerary", "travel plan"], "responses": ["Let's plan your trip! Which cities are you visiting?"]},
        {"tag": "historical_info", "patterns": ["tell me about history", "historical places", "learn about culture"], "responses": ["India has rich history! Which place are you interested in?"]},
        {"tag": "thanks", "patterns": ["Thank you", "Thanks", "Appreciate it"], "responses": ["You're welcome! Happy to help with your travel plans."]}
    ]
}

class ModelTrainer:
    def __init__(self):
        self.processor = DataProcessor()
        self.vectorizer = TfidfVectorizer(max_features=1000)
        self.label_encoder = LabelEncoder()
        
    def prepare_intent_data(self):
        """Prepare data for intent classification"""
        patterns = []
        tags = []
        
        for intent in intents['intents']:
            for pattern in intent['patterns']:
                patterns.append(self.processor.preprocess_text(pattern))
                tags.append(intent['tag'])
                
        return patterns, tags
    
    def train_intent_classifier(self):
        """Train the intent classification model"""
        X, y = self.prepare_intent_data()
        
        # Vectorize text
        X_vec = self.vectorizer.fit_transform(X).toarray()
        
        # Encode labels
        y_encoded = self.label_encoder.fit_transform(y)
        y_categorical = to_categorical(y_encoded)
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(X_vec, y_categorical, test_size=0.2)
        
        # Build model
        model = Sequential([
            Dense(128, input_shape=(X_train.shape[1],), activation='relu'),
            Dropout(0.5),
            Dense(64, activation='relu'),
            Dropout(0.5),
            Dense(y_categorical.shape[1], activation='softmax')
        ])
        
        model.compile(optimizer=Adam(0.001), 
                     loss='categorical_crossentropy', 
                     metrics=['accuracy'])
        
        # Train model
        model.fit(X_train, y_train, epochs=50, batch_size=8, validation_data=(X_test, y_test))
        
        # Save model and artifacts
        model.save('models/intent_classifier.h5')
        with open('models/vectorizer.pkl', 'wb') as f:
            pickle.dump(self.vectorizer, f)
        with open('models/label_encoder.pkl', 'wb') as f:
            pickle.dump(self.label_encoder, f)
        with open('data/intents.json', 'w') as f:
            json.dump(intents, f)
            
        return model
    
if __name__ == "__main__":
    trainer = ModelTrainer()
    model = trainer.train_intent_classifier()
    print("Intent classification model trained and saved!")