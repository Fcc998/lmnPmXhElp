from flask import Blueprint, request, jsonify
from bson import ObjectId
from main import db
from models import Music, UserBehavior

bp = Blueprint('music', __name__, url_prefix='/api/music')

@bp.route('/', methods=['GET'])
def get_music_list():
    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', 20))
    genre = request.args.get('genre')
    search = request.args.get('search')
    
    query = {}
    if genre:
        query['genre'] = genre
    if search:
        query['$or'] = [
            {'title': {'$regex': search, '$options': 'i'}},
            {'artist': {'$regex': search, '$options': 'i'}}
        ]
    
    skip = (page - 1) * per_page
    music_list = list(db.music.find(query).skip(skip).limit(per_page))
    total = db.music.count_documents(query)
    
    for music in music_list:
        music['_id'] = str(music['_id'])
    
    return jsonify({
        'music': music_list,
        'total': total,
        'page': page,
        'per_page': per_page
    }), 200

@bp.route('/<music_id>', methods=['GET'])
def get_music(music_id):
    music_data = db.music.find_one({'_id': ObjectId(music_id)})
    if not music_data:
        return jsonify({'error': 'Music not found'}), 404
    
    music_data['_id'] = str(music_data['_id'])
    return jsonify(music_data), 200

@bp.route('/', methods=['POST'])
def add_music():
    data = request.json
    music = Music(
        title=data['title'],
        artist=data['artist'],
        album=data.get('album'),
        genre=data.get('genre'),
        duration=data.get('duration'),
        release_year=data.get('release_year'),
        cover_url=data.get('cover_url'),
        audio_url=data.get('audio_url')
    )
    
    db.music.insert_one(music.to_dict())
    return jsonify({'message': 'Music added successfully', 'music_id': str(music._id)}), 201

@bp.route('/<music_id>', methods=['PUT'])
def update_music(music_id):
    data = request.json
    db.music.update_one(
        {'_id': ObjectId(music_id)},
        {'$set': data}
    )
    return jsonify({'message': 'Music updated successfully'}), 200

@bp.route('/<music_id>', methods=['DELETE'])
def delete_music(music_id):
    db.music.delete_one({'_id': ObjectId(music_id)})
    return jsonify({'message': 'Music deleted successfully'}), 200

@bp.route('/genres', methods=['GET'])
def get_genres():
    genres = db.music.distinct('genre')
    return jsonify({'genres': genres}), 200

@bp.route('/<music_id>/play', methods=['POST'])
def record_play(music_id):
    data = request.json
    user_id = data.get('user_id')
    
    db.music.update_one(
        {'_id': ObjectId(music_id)},
        {'$inc': {'play_count': 1}}
    )
    
    if user_id:
        behavior = UserBehavior(
            user_id=user_id,
            music_id=music_id,
            action=UserBehavior.ACTION_PLAY
        )
        db.user_behaviors.insert_one(behavior.to_dict())
    
    return jsonify({'message': 'Play recorded successfully'}), 200

@bp.route('/<music_id>/rate', methods=['POST'])
def rate_music(music_id):
    data = request.json
    user_id = data.get('user_id')
    rating = data.get('rating')
    
    if not rating or rating < 1 or rating > 5:
        return jsonify({'error': 'Rating must be between 1 and 5'}), 400
    
    music = db.music.find_one({'_id': ObjectId(music_id)})
    if not music:
        return jsonify({'error': 'Music not found'}), 404
    
    current_rating = music.get('rating', 0)
    current_count = music.get('rating_count', 0)
    new_count = current_count + 1
    new_rating = ((current_rating * current_count) + rating) / new_count
    
    db.music.update_one(
        {'_id': ObjectId(music_id)},
        {'$set': {'rating': new_rating, 'rating_count': new_count}}
    )
    
    if user_id:
        behavior = UserBehavior(
            user_id=user_id,
            music_id=music_id,
            action=UserBehavior.ACTION_RATING,
            value=rating
        )
        db.user_behaviors.insert_one(behavior.to_dict())
    
    return jsonify({'message': 'Rating recorded successfully', 'new_rating': new_rating}), 200
