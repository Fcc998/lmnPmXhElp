from datetime import datetime
from bson import ObjectId

class User:
    def __init__(self, username, email, password, role='user', _id=None):
        self._id = _id if _id else ObjectId()
        self.username = username
        self.email = email
        self.password = password
        self.role = role
        self.created_at = datetime.now()
        self.last_login = None
        self.preferences = {}
    
    def to_dict(self):
        return {
            '_id': self._id,
            'username': self.username,
            'email': self.email,
            'password': self.password,
            'role': self.role,
            'created_at': self.created_at,
            'last_login': self.last_login,
            'preferences': self.preferences
        }
    
    @staticmethod
    def from_dict(data):
        user = User(
            username=data['username'],
            email=data['email'],
            password=data['password'],
            role=data.get('role', 'user'),
            _id=data.get('_id')
        )
        user.created_at = data.get('created_at', datetime.now())
        user.last_login = data.get('last_login')
        user.preferences = data.get('preferences', {})
        return user
