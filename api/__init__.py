"""
Configuration et initialisation de l'API REST
"""
import os
from flask import Flask, jsonify, render_template
from flask_cors import CORS
from config import config, Config
from utils.exceptions import APIException


def create_app(config_name='development'):
    """Factory pour créer l'application Flask"""
    
    # Define template and static folders relative to project root
    template_folder = os.path.join(Config.BASE_DIR, 'templates')
    static_folder = os.path.join(Config.BASE_DIR, 'static')
    
    app = Flask(
        __name__,
        template_folder=template_folder,
        static_folder=static_folder
    )
    app.config.from_object(config[config_name])
    app.config['MAX_CONTENT_LENGTH'] = Config.MAX_CONTENT_LENGTH
    
    # Enable CORS
    CORS(app, origins=Config.CORS_ORIGINS)
    
    # Initialize directories
    Config.init_app()
    
    # Register blueprints
    from api.v1 import speakers_bp, identifications_bp, health_bp
    
    app.register_blueprint(speakers_bp, url_prefix=f'{Config.API_PREFIX}/speakers')
    app.register_blueprint(identifications_bp, url_prefix=f'{Config.API_PREFIX}/identifications')
    app.register_blueprint(health_bp, url_prefix=f'{Config.API_PREFIX}/health')
    
    # Error handlers
    @app.errorhandler(APIException)
    def handle_api_exception(error):
        """Gestionnaire d'erreurs API personnalisées"""
        response = error.to_dict()
        return jsonify(response), error.status_code
    
    @app.errorhandler(404)
    def not_found(error):
        """Gestionnaire 404"""
        return jsonify({
            'success': False,
            'error': 'Resource not found'
        }), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        """Gestionnaire 500"""
        return jsonify({
            'success': False,
            'error': 'Internal server error'
        }), 500
    
    # Root endpoint - serve frontend
    @app.route('/')
    def index():
        """Serve the frontend HTML page"""
        return render_template('index.html')
    
    # API info endpoint
    @app.route('/api')
    def api_info():
        """API information endpoint"""
        return jsonify({
            'name': 'Speaker Identification API',
            'version': Config.API_VERSION,
            'endpoints': {
                'speakers': {
                    'list': f'{Config.API_PREFIX}/speakers',
                    'create': f'{Config.API_PREFIX}/speakers',
                    'get': f'{Config.API_PREFIX}/speakers/{{speaker_id}}',
                    'update': f'{Config.API_PREFIX}/speakers/{{speaker_id}}',
                    'delete': f'{Config.API_PREFIX}/speakers/{{speaker_id}}'
                },
                'identifications': {
                    'identify': f'{Config.API_PREFIX}/identifications',
                    'verify': f'{Config.API_PREFIX}/identifications/verify/{{speaker_id}}'
                },
                'health': f'{Config.API_PREFIX}/health'
            }
        })
    
    return app


__all__ = ['create_app']
