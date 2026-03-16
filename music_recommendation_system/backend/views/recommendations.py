from flask import Blueprint, request, jsonify
from bson import ObjectId
from main import db
from utils.recommendation_engine import RecommendationEngine

bp = Blueprint('recommendations', __name__, url_prefix='/api/recommendations')
recommendation_engine = RecommendationEngine()

@bp.route('/<user_id>', methods=['GET'])
def get_recommendations(user_id):
    count = int(request.args.get('count', 10))
    
    recommendations = recommendation_engine.get_recommendations(user_id, count)
    return jsonify({
        'recommendations': recommendations,
        'count': len(recommendations)
    }), 200

@bp.route('/similar/<music_id>', methods=['GET'])
def get_similar_music(music_id):
    count = int(request.args.get('count', 10))
    
    similar_music = recommendation_engine.get_similar_music(music_id, count)
    return jsonify({
        'similar_music': similar_music,
        'count': len(similar_music)
    }), 200

@bp.route('/popular', methods=['GET'])
def get_popular_music():
    count = int(request.args.get('count', 10))
    
    popular_music = list(db.music.find().sort('play_count', -1).limit(count))
    for music in popular_music:
        music['_id'] = str(music['_id'])
    
    return jsonify({
        'popular_music': popular_music,
        'count': len(popular_music)
    }), 200

@bp.route('/trending', methods=['GET'])
def get_trending_music():
    count = int(request.args.get('count', 10))
    
    from datetime import datetime, timedelta
    time_threshold = datetime.now() - timedelta(days=7)
    
    pipeline = [
        {'$match': {'timestamp': {'$gte': time_threshold}}},
        {'$group': {'_id': '$music_id', 'play_count': {'$sum': 1}}},
        {'$sort': {'play_count': -1}},
        {'$limit': count}
    ]
    
    trending = list(db.user_behaviors.aggregate(pipeline))
    
    music_ids = [ObjectId(t['_id']) for t in trending]
    music_list = list(db.music.find({'_id': {'$in': music_ids}}))
    
    music_map = {str(m['_id']): m for m in music_list}
    result = []
    for t in trending:
        music_id = str(t['_id'])
        if music_id in music_map:
            music = music_map[music_id]
            music['_id'] = music_id
            music['recent_plays'] = t['play_count']
            result.append(music)
    
    return jsonify({
        'trending_music': result,
        'count': len(result)
    }), 200
