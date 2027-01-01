# backend/core/state.py
from cachetools import TTLCache
from core.llm import LLMClient

class AppState:
    """全局状态单例（缓存、LLM客户端）"""
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._init_state()
        return cls._instance

    def _init_state(self):
        # 全局缓存（指令 -> 脚本），最多500条，10分钟过期
        self.cache = TTLCache(maxsize=500, ttl=600)
        self.llm_client = LLMClient()

    def get_cache(self):
        return self.cache

    def get_llm_client(self):
        return self.llm_client

state = AppState()