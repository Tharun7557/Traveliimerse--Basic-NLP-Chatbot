import json
import random
import re
import requests
from datetime import datetime

# Load dataset for chatbot intents and responses
dataset = {
    "intents": [
        {"tag": "greeting", "patterns": ["hi", "hello", "hey"], "responses": ["Hello! How can I assist you with your travel plans?", "Hi there! Need help with a trip?"]},
        {"tag": "goodbye", "patterns": ["bye", "goodbye", "see you"], "responses": ["Goodbye! Safe travels!", "See you soon!"]},
        {"tag": "flights", "patterns": ["find me a flight", "book a flight", "cheapest flights"], "responses": ["I can help you find the best flights. Where are you traveling to?"]},
        {"tag": "hotels", "patterns": ["book a hotel", "find hotels", "cheapest hotels"], "responses": ["Sure! Where would you like to stay?"]},
        {"tag": "weather", "patterns": ["weather in", "how's the weather in"], "responses": ["Let me check the weather for you."]},
        {"tag": "restaurants", "patterns": ["find restaurants", "best restaurants in"], "responses": ["I can help you find top-rated restaurants in your area!"]},
        {"tag": "currency", "patterns": ["convert currency", "exchange rate of"], "responses": ["Let me fetch the latest exchange rates for you."]},
        {"tag": "attractions", "patterns": ["things to do in", "places to visit in"], "responses": ["I can suggest must-visit places and attractions!"]},
        {"tag": "itinerary", "patterns": ["plan my trip", "create itinerary"], "responses": ["I can create a full travel itinerary for you. Where and when are you traveling?"]}
    ]
}

def get_intent(user_input):
    user_input = user_input.lower()
    for intent in dataset["intents"]:
        for pattern in intent["patterns"]:
            if re.search(rf'\b{pattern}\b', user_input):
                return intent["tag"]
    return "unknown"

def get_response(intent):
    for i in dataset["intents"]:
        if i["tag"] == intent:
            return random.choice(i["responses"])
    return "I'm sorry, I didn't understand that."

def get_weather(city):
    api_key = "your_openweather_api_key"
    url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric"
    response = requests.get(url).json()
    if response.get("main"):
        temp = response["main"]["temp"]
        return f"The temperature in {city} is {temp}°C."
    return "I couldn't fetch the weather details."

def get_flight_info(origin, destination):
    return f"I found some flights from {origin} to {destination}. Check your favorite airline for booking details."

def get_hotel_info(city):
    return f"Here are some top-rated hotels in {city}. You can find more details on hotel booking websites."

def get_restaurants(city):
    return f"Here are the best restaurants in {city} based on user ratings."

def get_currency_exchange(base_currency, target_currency):
    url = f"https://api.exchangerate-api.com/v4/latest/{base_currency.upper()}"
    response = requests.get(url).json()
    rate = response["rates"].get(target_currency.upper())
    if rate:
        return f"1 {base_currency.upper()} is equal to {rate} {target_currency.upper()}."
    return "Sorry, I couldn't fetch the exchange rate."

def get_attractions(city):
    return f"Here are the top attractions in {city}. You can explore them on travel guide websites."

def create_itinerary(city, days):
    itinerary = []
    attractions = ["Historical sites", "Local markets", "Museums", "Adventure parks", "Beaches"]
    for day in range(1, days + 1):
        itinerary.append(f"Day {day}: Visit {random.choice(attractions)} in {city}.")
    return "\n".join(itinerary)

# Chatbot interaction loop
def chatbot():
    print("TravelBot: Hello! How can I assist you today?")
    while True:
        user_input = input("You: ")
        if user_input.lower() in ["exit", "quit", "bye"]:
            print("TravelBot: Goodbye! Have a great day!")
            break
        
        intent = get_intent(user_input)
        if intent == "weather":
            city = user_input.split("in")[-1].strip()
            print("TravelBot:", get_weather(city))
        elif intent == "flights":
            origin, destination = input("Enter origin: "), input("Enter destination: ")
            print("TravelBot:", get_flight_info(origin, destination))
        elif intent == "hotels":
            city = input("Enter city: ")
            print("TravelBot:", get_hotel_info(city))
        elif intent == "restaurants":
            city = input("Enter city: ")
            print("TravelBot:", get_restaurants(city))
        elif intent == "currency":
            base, target = input("Enter base currency: "), input("Enter target currency: ")
            print("TravelBot:", get_currency_exchange(base, target))
        elif intent == "attractions":
            city = input("Enter city: ")
            print("TravelBot:", get_attractions(city))
        elif intent == "itinerary":
            city = input("Enter city: ")
            days = int(input("Enter number of days: "))
            print("TravelBot: Here is your trip plan:\n", create_itinerary(city, days))
        else:
            print("TravelBot:", get_response(intent))

if __name__ == "__main__":
    chatbot()
