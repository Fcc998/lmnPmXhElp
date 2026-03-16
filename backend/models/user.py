class User:
    def __init__(self, db):
        self.db = db
        self.collection = db.users if db else None

    def create_user(self, user_data):
        if not self.collection:
            return None
        user_data['role'] = user_data.get('role', 'user')
        result = self.collection.insert_one(user_data)
        return str(result.inserted_id)

    def get_user(self, user_id):
        if not self.collection:
            return None
        return self.collection.find_one({'_id': user_id})

    def get_all_users(self):
        if not self.collection:
            return []
        return list(self.collection.find({}))

    def update_user(self, user_id, update_data):
        if not self.collection:
            return None
        result = self.collection.update_one({'_id': user_id}, {'$set': update_data})
        return result.modified_count > 0

    def delete_user(self, user_id):
        if not self.collection:
            return False
        result = self.collection.delete_one({'_id': user_id})
        return result.deleted_count > 0

    def authenticate(self, username, password):
        if not self.collection:
            return None
        return self.collection.find_one({'username': username, 'password': password})
