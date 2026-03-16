class Music:
    def __init__(self, db):
        self.db = db
        self.collection = db.music if db else None

    def add_music(self, music_data):
        if not self.collection:
            return None
        result = self.collection.insert_one(music_data)
        return str(result.inserted_id)

    def get_music(self, music_id):
        if not self.collection:
            return None
        return self.collection.find_one({'_id': music_id})

    def get_all_music(self, limit=100):
        if not self.collection:
            return []
        return list(self.collection.find({}).limit(limit))

    def search_music(self, keyword):
        if not self.collection:
            return []
        query = {
            '$or': [
                {'title': {'$regex': keyword, '$options': 'i'}},
                {'artist': {'$regex': keyword, '$options': 'i'}},
                {'album': {'$regex': keyword, '$options': 'i'}},
                {'genre': {'$regex': keyword, '$options': 'i'}}
            ]
        }
        return list(self.collection.find(query))

    def get_music_by_genre(self, genre):
        if not self.collection:
            return []
        return list(self.collection.find({'genre': genre}))

    def update_music(self, music_id, update_data):
        if not self.collection:
            return None
        result = self.collection.update_one({'_id': music_id}, {'$set': update_data})
        return result.modified_count > 0

    def delete_music(self, music_id):
        if not self.collection:
            return False
        result = self.collection.delete_one({'_id': music_id})
        return result.deleted_count > 0

    def get_popular_music(self, limit=20):
        if not self.collection:
            return []
        return list(self.collection.find({}).sort('play_count', -1).limit(limit))
