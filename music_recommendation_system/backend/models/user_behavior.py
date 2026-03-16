from datetime import datetime
from bson import ObjectId

class UserBehavior:
    ACTION_PLAY = 'play'
    ACTION_LIKE = 'like'
    ACTION_SKIP = 'skip'
    ACTION_RATING = 'rating'
    ACTION_ADD_TO_PLAYLIST = 'add_to_playlist'
    
    def __init__(self, user_id, music_id, action, value=None, _id=None):
        self._id = _id if _id else ObjectId()
        self.user_id = user_id
        self.music_id = music_id
        self.action = action
        self.value = value
        self.timestamp = datetime.now()
    
    def to_dict(self):
        return {
            '_id': self._id,
            'user_id': self.user_id,
            'music_id': self.music_id,
            'action': self.action,
            'value': self.value,
            'timestamp': self.timestamp
        }
    
    @staticmethod
    def from_dict(data):
        behavior = UserBehavior(
            user_id=data['user_id'],
            music_id=data['music_id'],
            action=data['action'],
            value=data.get('value'),
            _id=data.get('_id')
        )
        behavior.timestamp = data.get('timestamp', datetime.now())
        return behavior
