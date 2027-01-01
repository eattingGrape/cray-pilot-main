# backend/core/llm/client.py
import requests
import re
from config import Config
from .prompts import get_system_prompt, get_user_prompt

class LLMClient:
    def __init__(self):
        self.base_url = Config.LLM_CHAT_URL
        self.api_key = Config.LLM_API_KEY
        self.model = Config.LLM_MODEL
        self.timeout = 30

    def generate_script(self, user_cmd: str, snapshot: dict, page_map: list = None) -> str:
        """调用大模型生成脚本，返回纯 JS 代码字符串"""
        system_prompt = get_system_prompt()
        user_prompt = get_user_prompt(user_cmd, snapshot, page_map=page_map)

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            "temperature": 0
        }

        resp = requests.post(self.base_url, headers=headers, json=payload, timeout=self.timeout)
        resp.raise_for_status()
        script = resp.json()["choices"][0]["message"]["content"]
        script = re.sub(r'```javascript\n?', '', script)
        script = re.sub(r'```\n?', '', script).strip()
        return script

    def chat_reply(self, user_cmd: str, snapshot: dict) -> str:
        system_prompt = "你是一个友好的网页助手，可以回答用户问题、提供帮助。请用自然语言、简洁地回复。"
        url = snapshot.get('url', '')
        elements = snapshot.get('elements', [])
        elem_summary = "\n".join([f"- {el.get('tag')}: {el.get('text')}" for el in elements[:10]])
        user_prompt = f"用户说：{user_cmd}\n当前页面URL：{url}\n页面主要元素：\n{elem_summary}"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            "temperature": 0.7,
            "max_tokens": 500
        }
        resp = requests.post(self.base_url, headers=headers, json=payload, timeout=self.timeout)
        resp.raise_for_status()
        reply = resp.json()["choices"][0]["message"]["content"]
        return reply.strip()