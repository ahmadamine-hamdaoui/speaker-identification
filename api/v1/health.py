"""
Endpoint de santé de l'API
"""
from flask import Blueprint, jsonify
from services import SpeakerService

health_bp = Blueprint('health', __name__)
speaker_service = SpeakerService()


@health_bp.route('', methods=['GET'])
def health_check():
    """
    GET /api/v1/health
    Vérifie l'état de santé de l'API
    
    Returns:
        200: API opérationnelle
        500: API en erreur
    """
    try:
        enrolled_count = speaker_service.get_speaker_count()
        
        return jsonify({
            'success': True,
            'status': 'healthy',
            'api_version': 'v1',
            'enrolled_speakers': enrolled_count
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'status': 'unhealthy',
            'error': str(e)
        }), 500
