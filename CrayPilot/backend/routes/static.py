# backend/routes/static.py
from flask import Blueprint, send_from_directory
from config import Config

static_bp = Blueprint('static', __name__)

@static_bp.route('/crayfish-sdk.js', methods=['GET'])
def serve_sdk():
    return send_from_directory(Config.SDK_DIR, 'crayfish-sdk.js')

@static_bp.route('/examples/<path:filename>', methods=['GET'])
def serve_examples(filename):
    return send_from_directory(Config.EXAMPLES_DIR, filename)