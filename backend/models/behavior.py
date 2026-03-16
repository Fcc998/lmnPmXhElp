from datetime import datetime

class UserBehavior:
    def __init__(self, db):
        self.db = db
        self.collection = db.user_behavior if db else None

    def add_behavior(self, user_id, music_id, behavior_type, rating=None):
        if not self.collection:
            return None
        behavior = {
            'user_id': user_id,
            'music_id': music_id,
            'behavior_type': behavior_type,
            'timestamp': datetime.now(),
            'rating': rating
        }
        result = self.collection.insert_one(behavior)
        return str(result.inserted_id)

    def get_user_behavior(self, user_id):
        if not self.collection:
            return []
        return list(self.collection.find({'user_id': user_id}).sort('timestamp', -1))

    def get_music_ratings(self):
        if not self.collection:
            return []
        return list(self.collection.find({'behavior_type': 'rate', 'rating': {'$exists': True}}))

    def get_user_item_matrix(self):
        if not self.collection:
            return {}
        matrix = {}
        behaviors = self.collection.find({'behavior_type': {'$in': ['play', 'rate', 'like']}})
        for behavior in behaviors:
            user_id = behavior['user_id']
            music_id = behavior['music_id']
            rating = behavior.get('rating', 0)
            if behavior['behavior_type'] == 'play':
                rating = max(rating, 3)
            elif behavior['behavior_type'] == 'like':
                rating = max(rating, 4)
            if user_id not in matrix:
                matrix[user_id] = {}
            matrix[user_id][music_id] = max(matrix[user_id].get(music_id, 0), rating)
        return matrix

    def count_plays(self, music_id):
        if not self.collection:
            return 0
        return self.collection.count_documents({'music_id': music_id, 'behavior_type': 'play'})

    def get_recent_behavior(self, limit=50):
        if not self.collection:
            return []
        return list(self.collection.find({}).sort('timestamp', -1).limit(limit))
