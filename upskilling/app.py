"""
Dynamic AI Resume Builder - Upskilling Engine Flask Service
Handles course recommendations, learning paths, and skill development tracking
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import os
from dotenv import load_dotenv
from datetime import datetime

# Load environment variables
load_dotenv()

app = Flask(__name__)

# CORS configuration
CORS(app, origins=["http://localhost:8000", "http://127.0.0.1:8000"])

# Configuration
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key')
app.config['ENVIRONMENT'] = os.getenv('ENVIRONMENT', 'development')

# Import API routes
from .api.course_mapper import course_bp
from .api.learning_path import learning_path_bp
from .api.trends import trends_bp
from .api.projects import projects_bp

# Register blueprints
app.register_blueprint(course_bp, url_prefix='/api/courses')
app.register_blueprint(learning_path_bp, url_prefix='/api/learning-path')
app.register_blueprint(trends_bp, url_prefix='/api/trends')
app.register_blueprint(projects_bp, url_prefix='/api/projects')

@app.route('/')
def root():
    """Root endpoint"""
    return {
        "message": "Dynamic AI Resume Builder - Upskilling Engine",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "courses": "/api/courses",
            "learning-path": "/api/learning-path",
            "trends": "/api/trends",
            "projects": "/api/projects"
        }
    }

@app.route('/health')
def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "upskilling-engine",
        "timestamp": datetime.utcnow().isoformat()
    }

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({
        "error": "Not found",
        "message": "The requested resource was not found"
    }), 404

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    return jsonify({
        "error": "Internal server error",
        "message": "An unexpected error occurred"
    }), 500

if __name__ == "__main__":
    debug = app.config['ENVIRONMENT'] == 'development'
    port = int(os.getenv('PORT', 5001))
    app.run(host='0.0.0.0', port=port, debug=debug)