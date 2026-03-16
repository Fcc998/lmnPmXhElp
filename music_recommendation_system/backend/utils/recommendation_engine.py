import numpy as np
import pandas as pd
from bson import ObjectId
from main import db
from collections import defaultdict

class RecommendationEngine:
    def __init__(self):
        self.user_item_matrix = None
        self.item_similarity = None
        self.user_ids = []
        self.music_ids = []
    
    def _build_user_item_matrix(self):
        behaviors = list(db.user_behaviors.find())
        
        if not behaviors:
            return None
        
        user_music_scores = defaultdict(lambda: defaultdict(float))
        
        for behavior in behaviors:
            user_id = str(behavior['user_id'])
            music_id = str(behavior['music_id'])
            action = behavior['action']
            value = behavior.get('value', 0)
            
            if action == 'play':
                user_music_scores[user_id][music_id] += 1
            elif action == 'like':
                user_music_scores[user_id][music_id] += 3
            elif action == 'rating':
                user_music_scores[user_id][music_id] += value
            elif action == 'add_to_playlist':
                user_music_scores[user_id][music_id] += 2
        
        self.user_ids = list(user_music_scores.keys())
        all_music = set()
        for user_scores in user_music_scores.values():
            all_music.update(user_scores.keys())
        self.music_ids = list(all_music)
        
        matrix = np.zeros((len(self.user_ids), len(self.music_ids)))
        
        for i, user_id in enumerate(self.user_ids):
            for j, music_id in enumerate(self.music_ids):
                matrix[i, j] = user_music_scores[user_id].get(music_id, 0)
        
        self.user_item_matrix = matrix
        return matrix
    
    def _calculate_item_similarity(self):
        if self.user_item_matrix is None or self.user_item_matrix.size == 0:
            return None
        
        item_matrix = self.user_item_matrix.T
        
        norms = np.linalg.norm(item_matrix, axis=1)
        norms[norms == 0] = 1
        
        normalized = item_matrix / norms[:, np.newaxis]
        similarity = np.dot(normalized, normalized.T)
        
        self.item_similarity = similarity
        return similarity
    
    def get_recommendations(self, user_id, count=10):
        self._build_user_item_matrix()
        self._calculate_item_similarity()
        
        if self.user_item_matrix is None or user_id not in self.user_ids:
            return self._get_popular_recommendations(count)
        
        user_idx = self.user_ids.index(user_id)
        user_ratings = self.user_item_matrix[user_idx]
        
        if self.item_similarity is None:
            return self._get_popular_recommendations(count)
        
        scores = np.dot(self.item_similarity, user_ratings)
        
        rated_items = np.where(user_ratings > 0)[0]
        scores[rated_items] = -1
        
        top_indices = np.argsort(scores)[::-1][:count]
        
        recommendations = []
        for idx in top_indices:
            if scores[idx] > 0:
                music_id = self.music_ids[idx]
                music = db.music.find_one({'_id': ObjectId(music_id)})
                if music:
                    music['_id'] = str(music['_id'])
                    music['recommend_score'] = float(scores[idx])
                    recommendations.append(music)
        
        if len(recommendations) < count:
            popular = self._get_popular_recommendations(count - len(recommendations))
            existing_ids = {m['_id'] for m in recommendations}
            for music in popular:
                if music['_id'] not in existing_ids:
                    recommendations.append(music)
        
        return recommendations[:count]
    
    def get_similar_music(self, music_id, count=10):
        self._build_user_item_matrix()
        self._calculate_item_similarity()
        
        if self.item_similarity is None or music_id not in self.music_ids:
            return self._get_same_genre_music(music_id, count)
        
        music_idx = self.music_ids.index(music_id)
        similarities = self.item_similarity[music_idx]
        
        similar_indices = np.argsort(similarities)[::-1][1:count+1]
        
        similar_music = []
        for idx in similar_indices:
            if similarities[idx] > 0:
                similar_id = self.music_ids[idx]
                music = db.music.find_one({'_id': ObjectId(similar_id)})
                if music:
                    music['_id'] = str(music['_id'])
                    music['similarity'] = float(similarities[idx])
                    similar_music.append(music)
        
        return similar_music
    
    def _get_popular_recommendations(self, count):
        popular = list(db.music.find().sort('play_count', -1).limit(count))
        for music in popular:
            music['_id'] = str(music['_id'])
        return popular
    
    def _get_same_genre_music(self, music_id, count):
        music = db.music.find_one({'_id': ObjectId(music_id)})
        if not music or not music.get('genre'):
            return self._get_popular_recommendations(count)
        
        same_genre = list(db.music.find({
            'genre': music['genre'],
            '_id': {'$ne': ObjectId(music_id)}
        }).limit(count))
        
        for m in same_genre:
            m['_id'] = str(m['_id'])
        
        return same_genre
