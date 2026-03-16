from flask import Blueprint, request, jsonify, send_file
from main import db
from utils.data_analyzer import DataAnalyzer
import io
import base64

bp = Blueprint('analysis', __name__, url_prefix='/api/analysis')
analyzer = DataAnalyzer()

@bp.route('/overview', methods=['GET'])
def get_overview():
    stats = analyzer.get_overview_stats()
    return jsonify(stats), 200

@bp.route('/genre-distribution', methods=['GET'])
def get_genre_distribution():
    data = analyzer.get_genre_distribution()
    return jsonify(data), 200

@bp.route('/user-activity', methods=['GET'])
def get_user_activity():
    days = int(request.args.get('days', 30))
    data = analyzer.get_user_activity(days)
    return jsonify(data), 200

@bp.route('/top-artists', methods=['GET'])
def get_top_artists():
    count = int(request.args.get('count', 10))
    data = analyzer.get_top_artists(count)
    return jsonify(data), 200

@bp.route('/listening-patterns', methods=['GET'])
def get_listening_patterns():
    data = analyzer.get_listening_patterns()
    return jsonify(data), 200

@bp.route('/chart/<chart_type>', methods=['GET'])
def get_chart(chart_type):
    try:
        chart_buffer = analyzer.generate_chart(chart_type)
        if chart_buffer:
            chart_base64 = base64.b64encode(chart_buffer.getvalue()).decode()
            return jsonify({
                'chart': chart_base64,
                'type': chart_type
            }), 200
        else:
            return jsonify({'error': 'Chart type not supported'}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500
