import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
from io import BytesIO
from main import db
from datetime import datetime, timedelta

class DataAnalyzer:
    def __init__(self):
        sns.set_style("whitegrid")
        plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
        plt.rcParams['axes.unicode_minus'] = False
    
    def get_overview_stats(self):
        total_users = db.users.count_documents({})
        total_music = db.music.count_documents({})
        total_behaviors = db.user_behaviors.count_documents({})
        
        today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        today_behaviors = db.user_behaviors.count_documents({
            'timestamp': {'$gte': today}
        })
        
        avg_rating = list(db.music.aggregate([
            {'$group': {'_id': None, 'avg': {'$avg': '$rating'}}}
        ]))
        avg_rating = avg_rating[0]['avg'] if avg_rating else 0
        
        return {
            'total_users': total_users,
            'total_music': total_music,
            'total_behaviors': total_behaviors,
            'today_behaviors': today_behaviors,
            'average_rating': round(avg_rating, 2)
        }
    
    def get_genre_distribution(self):
        pipeline = [
            {'$match': {'genre': {'$exists': True, '$ne': None}}},
            {'$group': {'_id': '$genre', 'count': {'$sum': 1}}},
            {'$sort': {'count': -1}}
        ]
        
        result = list(db.music.aggregate(pipeline))
        return {
            'labels': [r['_id'] for r in result],
            'values': [r['count'] for r in result]
        }
    
    def get_user_activity(self, days=30):
        start_date = datetime.now() - timedelta(days=days)
        
        pipeline = [
            {
                '$match': {
                    'timestamp': {'$gte': start_date}
                }
            },
            {
                '$group': {
                    '_id': {
                        '$dateToString': {
                            'format': '%Y-%m-%d',
                            'date': '$timestamp'
                        }
                    },
                    'count': {'$sum': 1}
                }
            },
            {'$sort': {'_id': 1}}
        ]
        
        result = list(db.user_behaviors.aggregate(pipeline))
        return {
            'dates': [r['_id'] for r in result],
            'counts': [r['count'] for r in result]
        }
    
    def get_top_artists(self, count=10):
        pipeline = [
            {'$group': {
                '_id': '$artist',
                'play_count': {'$sum': '$play_count'},
                'music_count': {'$sum': 1}
            }},
            {'$sort': {'play_count': -1}},
            {'$limit': count}
        ]
        
        result = list(db.music.aggregate(pipeline))
        return {
            'artists': [r['_id'] for r in result],
            'play_counts': [r['play_count'] for r in result],
            'music_counts': [r['music_count'] for r in result]
        }
    
    def get_listening_patterns(self):
        pipeline = [
            {
                '$group': {
                    '_id': {'$hour': '$timestamp'},
                    'count': {'$sum': 1}
                }
            },
            {'$sort': {'_id': 1}}
        ]
        
        result = list(db.user_behaviors.aggregate(pipeline))
        hours = list(range(24))
        counts = [0] * 24
        
        for r in result:
            if 0 <= r['_id'] < 24:
                counts[r['_id']] = r['count']
        
        return {
            'hours': hours,
            'counts': counts
        }
    
    def generate_chart(self, chart_type):
        buffer = BytesIO()
        
        if chart_type == 'genre_distribution':
            data = self.get_genre_distribution()
            plt.figure(figsize=(10, 6))
            plt.pie(data['values'], labels=data['labels'], autopct='%1.1f%%')
            plt.title('Music Genre Distribution')
            
        elif chart_type == 'user_activity':
            data = self.get_user_activity()
            plt.figure(figsize=(12, 6))
            plt.plot(data['dates'], data['counts'], marker='o')
            plt.title('User Activity Trend')
            plt.xlabel('Date')
            plt.ylabel('Activity Count')
            plt.xticks(rotation=45)
            
        elif chart_type == 'top_artists':
            data = self.get_top_artists(10)
            plt.figure(figsize=(12, 6))
            plt.barh(data['artists'][::-1], data['play_counts'][::-1])
            plt.title('Top 10 Artists by Play Count')
            plt.xlabel('Play Count')
            
        elif chart_type == 'listening_patterns':
            data = self.get_listening_patterns()
            plt.figure(figsize=(12, 6))
            plt.bar(data['hours'], data['counts'])
            plt.title('Listening Patterns by Hour')
            plt.xlabel('Hour of Day')
            plt.ylabel('Play Count')
            
        else:
            return None
        
        plt.tight_layout()
        plt.savefig(buffer, format='png', dpi=100)
        plt.close()
        buffer.seek(0)
        
        return buffer
