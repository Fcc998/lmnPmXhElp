import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import math
try:
    from sklearn.metrics.pairwise import cosine_similarity
except ImportError:
    def cosine_similarity(matrix):
        def dot(a, b):
            return sum(x*y for x,y in zip(a,b))
        def norm(a):
            return math.sqrt(dot(a,a))
        n = len(matrix)
        result = [[0.0]*n for _ in range(n)]
        for i in range(n):
            for j in range(n):
                ni, nj = norm(matrix[i]), norm(matrix[j])
                if ni > 0 and nj > 0:
                    result[i][j] = dot(matrix[i], matrix[j]) / (ni * nj)
                else:
                    result[i][j] = 0.0
        return result
from collections import defaultdict
from models.behavior import UserBehavior
from models.music import Music

class RecommendationSystem:
    def __init__(self, db):
        self.db = db
        self.user_similarity = {}
        self.item_similarity = {}

    def calculate_user_similarity(self):
        if not self.db:
            return {}
        ub = UserBehavior(self.db)
        user_item_matrix = ub.get_user_item_matrix()
        
        if not user_item_matrix:
            return {}
        
        users = list(user_item_matrix.keys())
        all_items = set()
        for user in users:
            all_items.update(user_item_matrix[user].keys())
        all_items = list(all_items)
        
        matrix = []
        for user in users:
            row = [user_item_matrix[user].get(item, 0) for item in all_items]
            matrix.append(row)
        
        if not matrix:
            return {}
        
        similarity = cosine_similarity(matrix)
        
        self.user_similarity = {}
        for i, user1 in enumerate(users):
            self.user_similarity[user1] = {}
            for j, user2 in enumerate(users):
                if i != j:
                    self.user_similarity[user1][user2] = similarity[i][j]
        
        return self.user_similarity

    def user_based_recommendation(self, user_id, n_recommendations=10):
        if not self.db:
            return []
        
        if not self.user_similarity:
            self.calculate_user_similarity()
        
        ub = UserBehavior(self.db)
        user_item_matrix = ub.get_user_item_matrix()
        
        if user_id not in user_item_matrix:
            return self.get_popular_recommendations(n_recommendations)
        
        similar_users = sorted(
            self.user_similarity.get(user_id, {}).items(),
            key=lambda x: x[1],
            reverse=True
        )[:20]
        
        scores = defaultdict(float)
        total_similarity = defaultdict(float)
        
        for similar_user, sim in similar_users:
            if sim <= 0:
                continue
            for item, rating in user_item_matrix.get(similar_user, {}).items():
                if item not in user_item_matrix.get(user_id, {}):
                    scores[item] += sim * rating
                    total_similarity[item] += sim
        
        for item in scores:
            if total_similarity[item] > 0:
                scores[item] /= total_similarity[item]
        
        recommendations = sorted(scores.items(), key=lambda x: x[1], reverse=True)[:n_recommendations]
        
        return self._enrich_recommendations(recommendations)

    def item_based_recommendation(self, user_id, n_recommendations=10):
        if not self.db:
            return []
        
        ub = UserBehavior(self.db)
        user_item_matrix = ub.get_user_item_matrix()
        
        if user_id not in user_item_matrix:
            return self.get_popular_recommendations(n_recommendations)
        
        all_items = set()
        for user in user_item_matrix:
            all_items.update(user_item_matrix[user].keys())
        all_items = list(all_items)
        
        users = list(user_item_matrix.keys())
        item_matrix = []
        for item in all_items:
            row = [user_item_matrix[user].get(item, 0) for user in users]
            item_matrix.append(row)
        
        if not item_matrix:
            return self.get_popular_recommendations(n_recommendations)
        
        item_sim = cosine_similarity(item_matrix)
        
        user_items = user_item_matrix[user_id]
        scores = defaultdict(float)
        
        for user_item, user_rating in user_items.items():
            if user_item not in all_items:
                continue
            item_idx = all_items.index(user_item)
            for i, other_item in enumerate(all_items):
                if other_item not in user_items:
                    scores[other_item] += item_sim[item_idx][i] * user_rating
        
        recommendations = sorted(scores.items(), key=lambda x: x[1], reverse=True)[:n_recommendations]
        
        return self._enrich_recommendations(recommendations)

    def get_popular_recommendations(self, n_recommendations=10):
        if not self.db:
            return []
        music = Music(self.db)
        popular = music.get_popular_music(n_recommendations)
        for m in popular:
            m['_id'] = str(m['_id'])
        return popular

    def hybrid_recommendation(self, user_id, n_recommendations=10):
        user_based = self.user_based_recommendation(user_id, n_recommendations * 2)
        item_based = self.item_based_recommendation(user_id, n_recommendations * 2)
        
        combined = {}
        for rec in user_based:
            combined[rec['_id']] = {'score': rec.get('score', 0) * 0.6, 'data': rec}
        for rec in item_based:
            if rec['_id'] in combined:
                combined[rec['_id']]['score'] += rec.get('score', 0) * 0.4
            else:
                combined[rec['_id']] = {'score': rec.get('score', 0) * 0.4, 'data': rec}
        
        sorted_recs = sorted(combined.values(), key=lambda x: x['score'], reverse=True)[:n_recommendations]
        return [rec['data'] for rec in sorted_recs]

    def _enrich_recommendations(self, recommendations):
        if not self.db:
            return []
        music = Music(self.db)
        result = []
        for music_id, score in recommendations:
            m = music.get_music(music_id)
            if m:
                m['_id'] = str(m['_id'])
                m['score'] = float(score)
                result.append(m)
        return result

    def get_user_preferences(self, user_id):
        if not self.db:
            return {}
        ub = UserBehavior(self.db)
        behaviors = ub.get_user_behavior(user_id)
        
        preferences = defaultdict(lambda: {'count': 0, 'ratings': []})
        
        for behavior in behaviors:
            music_id = behavior.get('music_id')
            music = self.db.music.find_one({'_id': music_id}) if self.db else None
            if music:
                genre = music.get('genre', '未知')
                preferences[genre]['count'] += 1
                if behavior.get('rating'):
                    preferences[genre]['ratings'].append(behavior['rating'])
        
        result = {}
        for genre, data in preferences.items():
            avg_rating = sum(data['ratings'])/len(data['ratings']) if data['ratings'] else 0
            result[genre] = {
                'count': data['count'],
                'avg_rating': float(avg_rating)
            }
        
        return dict(sorted(result.items(), key=lambda x: x[1]['count'], reverse=True))
