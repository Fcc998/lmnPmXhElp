from collections import Counter
from datetime import datetime
import json

class DataAnalyzer:
    def __init__(self, db):
        self.db = db

    def get_music_statistics(self):
        if not self.db:
            return {}
        music = list(self.db.music.find({}))
        if not music:
            return {}
        
        genres = Counter()
        artists = Counter()
        albums = set()
        
        for m in music:
            if 'genre' in m:
                genres[m['genre']] += 1
            if 'artist' in m:
                artists[m['artist']] += 1
            if 'album' in m:
                albums.add(m['album'])
        
        top_genres = dict(sorted(genres.items(), key=lambda x: x[1], reverse=True)[:10])
        top_artists = dict(sorted(artists.items(), key=lambda x: x[1], reverse=True)[:10])
        
        stats = {
            'total_music': len(music),
            'genres': {str(k): int(v) for k, v in top_genres.items()},
            'artists': {str(k): int(v) for k, v in top_artists.items()},
            'albums': len(albums)
        }
        
        return stats

    def get_user_behavior_stats(self):
        if not self.db:
            return {}
        behaviors = list(self.db.user_behavior.find({}))
        if not behaviors:
            return {}
        
        behavior_types = Counter()
        dates = Counter()
        
        for b in behaviors:
            if 'behavior_type' in b:
                behavior_types[b['behavior_type']] += 1
            if 'timestamp' in b:
                try:
                    ts = b['timestamp']
                    if isinstance(ts, str):
                        d = ts[:10]
                    else:
                        d = datetime.fromtimestamp(ts).strftime('%Y-%m-%d')
                    dates[d] += 1
                except:
                    pass
        
        daily = sorted(dates.items(), key=lambda x: x[0])[-30:]
        
        stats = {
            'total_behaviors': len(behaviors),
            'behavior_types': {str(k): int(v) for k, v in behavior_types.items()},
            'daily_activity': [{'date': str(d), 'count': int(c)} for d, c in daily]
        }
        
        return stats

    def get_rating_distribution(self):
        if not self.db:
            return []
        ratings = list(self.db.user_behavior.find({'behavior_type': 'rate', 'rating': {'$exists': True}}))
        if not ratings:
            return []
        
        rating_counts = Counter()
        for r in ratings:
            rating_counts[r.get('rating', 0)] += 1
        
        dist = sorted(rating_counts.items(), key=lambda x: x[0])
        return [{'rating': float(r), 'count': int(c)} for r, c in dist]

    def get_popular_genres(self, limit=10):
        if not self.db:
            return []
        pipeline = [
            {'$group': {'_id': '$genre', 'count': {'$sum': 1}}},
            {'$sort': {'count': -1}},
            {'$limit': limit}
        ]
        result = list(self.db.music.aggregate(pipeline))
        return [{'genre': r['_id'] or '未知', 'count': r['count']} for r in result]

    def get_active_users(self, limit=10):
        if not self.db:
            return []
        pipeline = [
            {'$group': {'_id': '$user_id', 'count': {'$sum': 1}}},
            {'$sort': {'count': -1}},
            {'$limit': limit}
        ]
        result = list(self.db.user_behavior.aggregate(pipeline))
        return [{'user_id': r['_id'], 'activity_count': r['count']} for r in result]

    def generate_analysis_report(self):
        return {
            'music_stats': self.get_music_statistics(),
            'behavior_stats': self.get_user_behavior_stats(),
            'rating_dist': self.get_rating_distribution(),
            'popular_genres': self.get_popular_genres(),
            'active_users': self.get_active_users()
        }
