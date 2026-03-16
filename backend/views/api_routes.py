from flask import Blueprint, request, jsonify, current_app
from bson import ObjectId
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from models.music import Music
from models.behavior import UserBehavior
from models.user import User
from utils.data_analysis import DataAnalyzer
import json

api_bp = Blueprint('api', __name__)

class JSONEncoder(json.JSONEncoder):
    def default(self, o):
        if isinstance(o, ObjectId):
            return str(o)
        return json.JSONEncoder.default(self, o)

def jsonify_bson(data):
    return current_app.response_class(
        json.dumps(data, cls=JSONEncoder),
        mimetype='application/json'
    )

@api_bp.route('/test', methods=['GET'])
def test():
    return jsonify({'status': 'ok', 'message': 'API is working'})

@api_bp.route('/init_data', methods=['GET'])
def init_data():
    db = current_app.config['DB']
    if not db:
        return jsonify({'error': 'Database not connected'}), 500
    
    if db.users.count_documents({}) == 0:
        db.users.insert_many([
            {'username': 'admin', 'password': 'admin123', 'role': 'admin', 'name': '管理员'},
            {'username': 'user1', 'password': 'user123', 'role': 'user', 'name': '用户1'},
            {'username': 'user2', 'password': 'user123', 'role': 'user', 'name': '用户2'}
        ])
    
    if db.music.count_documents({}) == 0:
        sample_music = [
            {'title': '稻香', 'artist': '周杰伦', 'album': '魔杰座', 'genre': '流行', 'duration': 215, 'play_count': 1560},
            {'title': '晴天', 'artist': '周杰伦', 'album': '叶惠美', 'genre': '流行', 'duration': 269, 'play_count': 2340},
            {'title': '夜曲', 'artist': '周杰伦', 'album': '十一月的萧邦', 'genre': '流行', 'duration': 233, 'play_count': 1890},
            {'title': '青花瓷', 'artist': '周杰伦', 'album': '我很忙', 'genre': '中国风', 'duration': 237, 'play_count': 2100},
            {'title': '平凡之路', 'artist': '朴树', 'album': '猎户星座', 'genre': '民谣', 'duration': 302, 'play_count': 1750},
            {'title': '那些花儿', 'artist': '朴树', 'album': '我去2000年', 'genre': '民谣', 'duration': 289, 'play_count': 1420},
            {'title': '成都', 'artist': '赵雷', 'album': '无法长大', 'genre': '民谣', 'duration': 328, 'play_count': 1980},
            {'title': '江南', 'artist': '林俊杰', 'album': '第二天堂', 'genre': '流行', 'duration': 268, 'play_count': 1670},
            {'title': '小幸运', 'artist': '田馥甄', 'album': '我的少女时代', 'genre': '流行', 'duration': 262, 'play_count': 2150},
            {'title': '演员', 'artist': '薛之谦', 'album': '初学者', 'genre': '流行', 'duration': 257, 'play_count': 1830},
            {'title': '告白气球', 'artist': '周杰伦', 'album': '周杰伦的床边故事', 'genre': '流行', 'duration': 215, 'play_count': 2450},
            {'title': '光年之外', 'artist': 'G.E.M.邓紫棋', 'album': '光年之外', 'genre': '流行', 'duration': 228, 'play_count': 2210},
            {'title': '追光者', 'artist': '岑宁儿', 'album': '夏至未至', 'genre': '流行', 'duration': 233, 'play_count': 1950},
            {'title': '凉凉', 'artist': '杨宗纬,张碧晨', 'album': '三生三世十里桃花', 'genre': '影视原声', 'duration': 323, 'play_count': 2050},
            {'title': '沙漠骆驼', 'artist': '展展与罗罗', 'album': '沙漠骆驼', 'genre': '摇滚', 'duration': 331, 'play_count': 1780}
        ]
        db.music.insert_many(sample_music)
    
    return jsonify({'message': 'Data initialized successfully'})

@api_bp.route('/music', methods=['GET'])
def get_music():
    db = current_app.config['DB']
    if not db:
        return jsonify({'error': 'Database not connected'}), 500
    music = list(db.music.find({}).limit(50))
    return jsonify_bson(music)

@api_bp.route('/music/search', methods=['GET'])
def search_music():
    db = current_app.config['DB']
    if not db:
        return jsonify({'error': 'Database not connected'}), 500
    keyword = request.args.get('keyword', '')
    music = Music(db)
    result = music.search_music(keyword)
    return jsonify_bson(result)

@api_bp.route('/music/popular', methods=['GET'])
def popular_music():
    db = current_app.config['DB']
    if not db:
        return jsonify({'error': 'Database not connected'}), 500
    music = Music(db)
    result = music.get_popular_music(20)
    return jsonify_bson(result)

@api_bp.route('/recommend/<user_id>', methods=['GET'])
def recommend(user_id):
    rec_sys = current_app.config['REC_SYS']
    rec_type = request.args.get('type', 'hybrid')
    n = int(request.args.get('n', 10))
    
    if rec_type == 'user_based':
        result = rec_sys.user_based_recommendation(user_id, n)
    elif rec_type == 'item_based':
        result = rec_sys.item_based_recommendation(user_id, n)
    elif rec_type == 'popular':
        result = rec_sys.get_popular_recommendations(n)
    else:
        result = rec_sys.hybrid_recommendation(user_id, n)
    
    return jsonify_bson(result)

@api_bp.route('/behavior', methods=['POST'])
def add_behavior():
    db = current_app.config['DB']
    if not db:
        return jsonify({'error': 'Database not connected'}), 500
    data = request.get_json()
    ub = UserBehavior(db)
    result = ub.add_behavior(
        data.get('user_id'),
        data.get('music_id'),
        data.get('behavior_type'),
        data.get('rating')
    )
    return jsonify({'status': 'success', 'id': result})

@api_bp.route('/user/<user_id>/behavior', methods=['GET'])
def get_user_behavior(user_id):
    db = current_app.config['DB']
    if not db:
        return jsonify({'error': 'Database not connected'}), 500
    ub = UserBehavior(db)
    result = ub.get_user_behavior(user_id)
    return jsonify_bson(result)

@api_bp.route('/analysis/stats', methods=['GET'])
def analysis_stats():
    db = current_app.config['DB']
    if not db:
        return jsonify({'error': 'Database not connected'}), 500
    analyzer = DataAnalyzer(db)
    result = analyzer.generate_analysis_report()
    return jsonify_bson(result)

@api_bp.route('/user/preferences/<user_id>', methods=['GET'])
def user_preferences(user_id):
    rec_sys = current_app.config['REC_SYS']
    result = rec_sys.get_user_preferences(user_id)
    return jsonify(result)

@api_bp.route('/login', methods=['POST'])
def login():
    db = current_app.config['DB']
    if not db:
        return jsonify({'error': 'Database not connected'}), 500
    data = request.get_json()
    user = User(db)
    result = user.authenticate(data.get('username'), data.get('password'))
    if result:
        result['_id'] = str(result['_id'])
        return jsonify_bson({'status': 'success', 'user': result})
    return jsonify({'status': 'error', 'message': 'Invalid credentials'}), 401
