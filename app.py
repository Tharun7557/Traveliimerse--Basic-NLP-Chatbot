from flask import Flask, render_template, request, jsonify
from chatbot import TravelChatbot
import json

app = Flask(__name__)
chatbot = TravelChatbot()

@app.route('/')
def home():
    return render_template('chat.html')

@app.route('/get_response', methods=['POST'])
def get_response():
    user_message = request.json['message']
    bot_response = chatbot.process_message(user_message)
    return jsonify({'response': bot_response})

if __name__ == "__main__":
    app.run(debug=True)