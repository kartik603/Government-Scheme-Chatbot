from flask import Flask, render_template, request, jsonify
from chatbot import build_chatbot
import json
import os
from datetime import datetime

app = Flask(__name__)
bot = build_chatbot()

# Store user data (in production, use a database)
USER_DATA_FILE = 'user_data.json'

def load_user_data():
    if os.path.exists(USER_DATA_FILE):
        with open(USER_DATA_FILE, 'r') as f:
            return json.load(f)
    return {'favorites': [], 'history': []}

def save_user_data(data):
    with open(USER_DATA_FILE, 'w') as f:
        json.dump(data, f)

POPULAR_QUERIES = [
    "Schemes for farmers",
    "Health insurance",
    "Women eligibility",
    "Business loans",
    "Education scholarships",
    "Student loans",
    "Senior citizen schemes"
]

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    user_input = request.json.get('message', '')
    if user_input.lower() == 'exit':
        return jsonify({'response': 'Goodbye!'})
    response = bot.generate_response(user_input)
    
    # Save to history
    user_data = load_user_data()
    user_data['history'].append({
        'query': user_input,
        'timestamp': datetime.now().isoformat()
    })
    if len(user_data['history']) > 50:
        user_data['history'] = user_data['history'][-50:]
    save_user_data(user_data)
    
    return jsonify({'response': response})

@app.route('/popular-queries')
def get_popular_queries():
    return jsonify({'queries': POPULAR_QUERIES})

@app.route('/history')
def get_history():
    user_data = load_user_data()
    return jsonify({'history': user_data['history'][-10:]})


@app.route('/delete-history', methods=['POST'])
def delete_history():
    # Remove a specific history entry by timestamp (or query if timestamp missing)
    payload = request.json or {}
    ts = payload.get('timestamp')
    query = payload.get('query')
    user_data = load_user_data()
    orig_len = len(user_data['history'])
    if ts:
        user_data['history'] = [h for h in user_data['history'] if h.get('timestamp') != ts]
    elif query:
        user_data['history'] = [h for h in user_data['history'] if h.get('query') != query]
    save_user_data(user_data)
    return jsonify({'history': user_data['history'], 'removed': orig_len - len(user_data['history'])})


@app.route('/clear-history', methods=['POST'])
def clear_history():
    user_data = load_user_data()
    user_data['history'] = []
    save_user_data(user_data)
    return jsonify({'history': []})

@app.route('/favorites', methods=['GET', 'POST'])
def favorites():
    user_data = load_user_data()
    if request.method == 'POST':
        scheme = request.json.get('scheme', '')
        if scheme not in user_data['favorites']:
            user_data['favorites'].append(scheme)
            save_user_data(user_data)
        return jsonify({'favorites': user_data['favorites']})
    return jsonify({'favorites': user_data['favorites']})

@app.route('/remove-favorite', methods=['POST'])
def remove_favorite():
    scheme = request.json.get('scheme', '')
    user_data = load_user_data()
    if scheme in user_data['favorites']:
        user_data['favorites'].remove(scheme)
        save_user_data(user_data)
    return jsonify({'favorites': user_data['favorites']})

if __name__ == '__main__':
    print("🚀 Government Schemes Chatbot - Advanced Web Server")
    port = int(os.environ.get('PORT', 5000))
    host = os.environ.get('HOST', '0.0.0.0')
    debug = os.environ.get('FLASK_DEBUG', '0') == '1'
    print(f"📍 Running on: http://{host}:{port}")
    print("🌐 Open this URL in your browser")
    print("✨ Features: Dark Mode, Favorites, History, Advanced Search")
    app.run(debug=debug, host=host, port=port)
