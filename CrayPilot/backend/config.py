# backend/config.py
import os
import yaml
import time
from dotenv import load_dotenv

# 加载 .env 文件（与 config.py 同目录）
load_dotenv()

# ================= 动态配置（YAML 文件） =================
DYNAMIC_CONFIG_FILE = os.path.join(os.path.dirname(__file__), 'dynamic_config.yaml')
_dynamic_cache = None
_cache_time = 0
_CACHE_TTL = 5  # 秒，修改配置后最多5秒自动生效

def _get_dynamic_config():
    """
    从 YAML 文件加载动态配置，带 TTL 缓存。
    如果文件不存在，则创建默认配置并返回。
    """
    global _dynamic_cache, _cache_time
    now = time.time()
    if _dynamic_cache is None or now - _cache_time > _CACHE_TTL:
        try:
            with open(DYNAMIC_CONFIG_FILE, 'r', encoding='utf-8') as f:
                _dynamic_cache = yaml.safe_load(f)
        except FileNotFoundError:
            # 默认配置
            default = {
                "ALLOWED_ORIGINS": ["http://localhost:5500", "http://127.0.0.1:5500"],
                "API_SECRET": "yzzx6688",
                "ENABLE_API_SECRET": True,
                "MODE": "full",
                "NAVIGATION_FORBIDDEN_KEYWORDS": ["填写","输入","提交","登录","注册","设置","修改","删除","上传","保存"],
                "UPLOAD_ENABLED": False
            }
            with open(DYNAMIC_CONFIG_FILE, 'w', encoding='utf-8') as f:
                yaml.dump(default, f, allow_unicode=True, sort_keys=False)
            _dynamic_cache = default
        _cache_time = now
    return _dynamic_cache

class Config:
    """
    应用配置类：
    - 静态配置（需重启生效）从 .env 读取
    - 动态配置（运行时生效）从 dynamic_config.yaml 读取
    """
    
    # ================= 服务器配置（静态） =================
    HOST = os.getenv("HOST", "0.0.0.0")
    PORT = int(os.getenv("PORT", 3000))
    DEBUG = os.getenv("DEBUG", "False").lower() == "true"

    # ================= 安全配置（静态） =================
    # Flask session 密钥（管理后台登录需要，生产环境务必修改）
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key")

    # ================= 管理后台凭证（静态） =================
    ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "admin")
    ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin123")

    # ================= 大模型配置（静态） =================
    LLM_BASE_URL = os.getenv("LLM_BASE_URL", "https://api.deepseek.com/v1")
    LLM_API_KEY = os.getenv("LLM_API_KEY")
    LLM_MODEL = os.getenv("LLM_MODEL", "deepseek-chat")
    LLM_CHAT_URL = f"{LLM_BASE_URL}/chat/completions"

    # ================= 数据库配置（静态） =================
    DB_HOST = os.getenv("DB_HOST", "localhost")
    DB_PORT = int(os.getenv("DB_PORT", 3306))
    DB_USER = os.getenv("DB_USER", "root")
    DB_PASSWORD = os.getenv("DB_PASSWORD", "")
    DB_NAME = os.getenv("DB_NAME", "crayfish")

    # ================= 路径配置（静态） =================
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    SDK_DIR = os.path.join(BASE_DIR, "frontend", "sdk")
    EXAMPLES_DIR = os.path.join(BASE_DIR, "examples")

    # ================= 动态配置访问方法（运行时可变） =================
    @classmethod
    def get_allowed_origins(cls):
        """允许跨域请求的源列表（从 dynamic_config.yaml 读取）"""
        return _get_dynamic_config().get("ALLOWED_ORIGINS", [])

    @classmethod
    def get_api_secret(cls):
        """前后端共享密钥（从 dynamic_config.yaml 读取）"""
        return _get_dynamic_config().get("API_SECRET", "")

    @classmethod
    def is_api_secret_enabled(cls):
        """是否启用 API 密钥验证（从 dynamic_config.yaml 读取）"""
        return _get_dynamic_config().get("ENABLE_API_SECRET", True)

    @classmethod
    def get_mode(cls):
        """运行模式 full / navigation_only（从 dynamic_config.yaml 读取）"""
        return _get_dynamic_config().get("MODE", "full")

    @classmethod
    def get_navigation_forbidden_keywords(cls):
        """导航模式下禁止的关键词列表（从 dynamic_config.yaml 读取）"""
        return _get_dynamic_config().get("NAVIGATION_FORBIDDEN_KEYWORDS", [])

    @classmethod
    def is_upload_enabled(cls):
        """是否允许上传/编辑/删除地图（从 dynamic_config.yaml 读取）"""
        return _get_dynamic_config().get("UPLOAD_ENABLED", False)