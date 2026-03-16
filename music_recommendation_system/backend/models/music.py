from datetime import datetime
from bson import ObjectId

class Music:
    def __init__(self, title, artist, album=None, genre=None, duration=None, 
                 release_year=None, cover_url=None, audio_url=None, _id=None):
        self._id = _id if _id else ObjectId()
        self.title = title
        self.artist = artist
        self.album = album
        self.genre = genre
        self.duration = duration
        self.release_year = release_year
        self.cover_url = cover_url
        self.audio_url = audio_url
        self.created_at = datetime.now()
        self.play_count = 0
        self.rating = 0.0
        self.rating_count = 0
    
    def to_dict(self):
        return {
            '_id': self._id,
            'title': self.title,
            'artist': self.artist,
            'album': self.album,
            'genre': self.genre,
            'duration': self.duration,
            'release_year': self.release_year,
            'cover_url': self.cover_url,
            'audio_url': self.audio_url,
            'created_at': self.created_at,
            'play_count': self.play_count,
            'rating': self.rating,
            'rating_count': self.rating_count
        }
    
    @staticmethod
    def from_dict(data):
        music = Music(
            title=data['title'],
            artist=data['artist'],
            album=data.get('album'),
            genre=data.get('genre'),
            duration=data.get('duration'),
            release_year=data.get('release_year'),
            cover_url=data.get('cover_url'),
            audio_url=data.get('audio_url'),
            _id=data.get('_id')
        )
        music.created_at = data.get('created_at', datetime.now())
        music.play_count = data.get('play_count', 0)
        music.rating = data.get('rating', 0.0)
        music.rating_count = data.get('rating_count', 0)
        return music
