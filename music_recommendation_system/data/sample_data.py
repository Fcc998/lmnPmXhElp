"""
示例数据生成脚本
用于生成测试数据填充数据库
"""

from pymongo import MongoClient
from bson import ObjectId
from datetime import datetime, timedelta
import random

client = MongoClient('localhost', 27017)
db = client['music_recommendation']

def clear_data():
    """清空现有数据"""
    db.users.delete_many({})
    db.music.delete_many({})
    db.user_behaviors.delete_many({})
    print("数据已清空")

def generate_users():
    """生成测试用户"""
    users = [
        {
            '_id': ObjectId(),
            'username': 'admin',
            'email': 'admin@example.com',
            'password': '8c6976e5b5410415bde908bd4dee15dfb167a9c873fc4bb8a81f6f2ab448a918',  # admin
            'role': 'admin',
            'created_at': datetime.now(),
            'preferences': {}
        },
        {
            '_id': ObjectId(),
            'username': 'user1',
            'email': 'user1@example.com',
            'password': '0b14d501a594442a01c6859541bcb3e8164d183d32937b851835442f69d5c94e',  # password1
            'role': 'user',
            'created_at': datetime.now(),
            'preferences': {'favorite_genres': ['流行', '摇滚']}
        },
        {
            '_id': ObjectId(),
            'username': 'user2',
            'email': 'user2@example.com',
            'password': '6cf615d5bcaac778352a8f1f3360d23f02f34ec182e259897fd6ce321d081690',  # password2
            'role': 'user',
            'created_at': datetime.now(),
            'preferences': {'favorite_genres': ['古典', '爵士']}
        }
    ]
    
    db.users.insert_many(users)
    print(f"已生成 {len(users)} 个用户")
    return [str(u['_id']) for u in users]

def generate_music():
    """生成测试音乐数据"""
    genres = ['流行', '摇滚', '古典', '爵士', '电子', '民谣', '说唱', 'R&B']
    artists = ['周杰伦', '林俊杰', '邓紫棋', '薛之谦', '陈奕迅', '张学友', 
               '刘德华', '王菲', '李宇春', '张靓颖', '周深', '毛不易']
    
    music_list = []
    
    # 生成一些具体的歌曲
    songs = [
        ('稻香', '周杰伦', '流行'),
        ('江南', '林俊杰', '流行'),
        ('光年之外', '邓紫棋', '流行'),
        ('演员', '薛之谦', '流行'),
        ('十年', '陈奕迅', '流行'),
        ('吻别', '张学友', '流行'),
        ('传奇', '王菲', '民谣'),
        ('成都', '赵雷', '民谣'),
        ('夜空中最亮的星', '逃跑计划', '摇滚'),
        ('海阔天空', 'Beyond', '摇滚'),
        ('月光奏鸣曲', '贝多芬', '古典'),
        ('蓝色多瑙河', '施特劳斯', '古典'),
        ('Fly Me to the Moon', 'Frank Sinatra', '爵士'),
        ('Take Five', 'Dave Brubeck', '爵士'),
        ('Faded', 'Alan Walker', '电子'),
        ('Clarity', 'Zedd', '电子'),
    ]
    
    for title, artist, genre in songs:
        music = {
            '_id': ObjectId(),
            'title': title,
            'artist': artist,
            'album': f'{artist}的专辑',
            'genre': genre,
            'duration': random.randint(180, 300),
            'release_year': random.randint(1990, 2023),
            'cover_url': f'https://via.placeholder.com/300x300/667eea/ffffff?text={title[:4]}',
            'audio_url': '',
            'created_at': datetime.now(),
            'play_count': random.randint(50, 5000),
            'rating': round(random.uniform(3.5, 5.0), 1),
            'rating_count': random.randint(10, 500)
        }
        music_list.append(music)
    
    # 生成更多随机歌曲
    for i in range(50):
        music = {
            '_id': ObjectId(),
            'title': f'歌曲{i+1}',
            'artist': random.choice(artists),
            'album': f'专辑{random.randint(1, 10)}',
            'genre': random.choice(genres),
            'duration': random.randint(180, 300),
            'release_year': random.randint(1990, 2023),
            'cover_url': f'https://via.placeholder.com/300x300/764ba2/ffffff?text=Music{i+1}',
            'audio_url': '',
            'created_at': datetime.now(),
            'play_count': random.randint(0, 1000),
            'rating': round(random.uniform(3.0, 5.0), 1) if random.random() > 0.3 else 0,
            'rating_count': random.randint(0, 100)
        }
        music_list.append(music)
    
    db.music.insert_many(music_list)
    print(f"已生成 {len(music_list)} 首音乐")
    return [str(m['_id']) for m in music_list]

def generate_behaviors(user_ids, music_ids):
    """生成用户行为数据"""
    actions = ['play', 'like', 'rating', 'add_to_playlist']
    behaviors = []
    
    for user_id in user_ids:
        # 每个用户生成20-50条行为记录
        for _ in range(random.randint(20, 50)):
            action = random.choice(actions)
            behavior = {
                '_id': ObjectId(),
                'user_id': user_id,
                'music_id': random.choice(music_ids),
                'action': action,
                'value': random.randint(1, 5) if action == 'rating' else None,
                'timestamp': datetime.now() - timedelta(days=random.randint(0, 30), 
                                                        hours=random.randint(0, 23))
            }
            behaviors.append(behavior)
    
    db.user_behaviors.insert_many(behaviors)
    print(f"已生成 {len(behaviors)} 条用户行为记录")

def main():
    print("开始生成测试数据...")
    clear_data()
    user_ids = generate_users()
    music_ids = generate_music()
    generate_behaviors(user_ids, music_ids)
    print("测试数据生成完成！")
    print("\n测试账号:")
    print("管理员: admin / admin")
    print("用户1: user1 / password1")
    print("用户2: user2 / password2")

if __name__ == '__main__':
    main()
