# backend/routes/health.py
from flask import Blueprint, jsonify
from config import Config

health_bp = Blueprint('health', __name__)

@health_bp.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "ok"})

@health_bp.route('/mode', methods=['GET'])
def get_mode():
    return jsonify({"mode": Config.get_mode()})