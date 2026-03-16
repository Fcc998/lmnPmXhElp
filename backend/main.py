import os
import sys

project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(project_root, '.packages'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from pymongo import MongoClient

from views.api_routes import api_bp
from utils.recommendation import RecommendationSystem

app = Flask(__name__, static_folder='../frontend')
CORS(app)

app.config['SECRET_KEY'] = 'music_recommendation_system_2024'
app.config['MONGO_URI'] = 'mongodb://localhost:27017/music_db'

try:
    client = MongoClient(app.config['MONGO_URI'])
    db = client.music_db
    app.config['DB'] = db
    print("MongoDB connected successfully!")
except Exception as e:
    print(f"MongoDB connection error: {e}")
    db = None

rec_sys = RecommendationSystem(db)
app.config['REC_SYS'] = rec_sys

app.register_blueprint(api_bp, url_prefix='/api')

@app.route('/')
def index():
    return send_from_directory('../frontend', 'index.html')

@app.route('/<path:path>')
def static_file(path):
    return send_from_directory('../frontend', path)

if __name__ == '__main__':
    print("Starting Music Recommendation System...")
    print("Server running on http://localhost:5000")
    app.run(debug=False, host='127.0.0.1', port=5000)
