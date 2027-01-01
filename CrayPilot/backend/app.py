# backend/app.py
"""
应用入口：创建 Flask 应用，注册所有蓝图，启动服务器。
注意：此文件需通过 python -m backend.app 运行，不能直接 python backend/app.py
"""
from flask import Flask, request
from config import Config

def create_app():
    app = Flask(__name__)
    app.secret_key = Config.SECRET_KEY

    # 注册蓝图
    from routes.execute import execute_bp
    from routes.static import static_bp
    from routes.health import health_bp
    from routes.admin import admin_bp
    app.register_blueprint(execute_bp)
    app.register_blueprint(static_bp)
    app.register_blueprint(health_bp)
    app.register_blueprint(admin_bp)

    # 动态 CORS 头（根据 dynamic_config.yaml 中的 ALLOWED_ORIGINS 动态添加）
    @app.after_request
    def add_cors_headers(response):
        origin = request.headers.get('Origin')
        allowed_origins = Config.get_allowed_origins()
        if origin and origin in allowed_origins:
            response.headers['Access-Control-Allow-Origin'] = origin
            response.headers['Access-Control-Allow-Headers'] = 'Content-Type, X-API-Key'
            response.headers['Access-Control-Allow-Methods'] = 'GET, POST, PUT, DELETE, OPTIONS'
        return response

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(host=Config.HOST, port=Config.PORT, debug=Config.DEBUG)