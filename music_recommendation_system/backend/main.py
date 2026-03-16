from flask import Flask
from flask_cors import CORS
from pymongo import MongoClient
import config

app = Flask(__name__)
CORS(app)

client = MongoClient(config.MONGO_HOST, config.MONGO_PORT)
db = client[config.DATABASE_NAME]

from views import users, music, recommendations, analysis

app.register_blueprint(users.bp)
app.register_blueprint(music.bp)
app.register_blueprint(recommendations.bp)
app.register_blueprint(analysis.bp)

@app.route('/')
def index():
    return {'message': 'Music Recommendation System API'}

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
