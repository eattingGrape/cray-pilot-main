# backend/routes/execute.py
from flask import Blueprint, request, jsonify
from urllib.parse import urlparse
import json
from config import Config
from validators.script_validator import validate_script
from core.state import state
from core.db import get_db_connection

execute_bp = Blueprint('execute', __name__)

def _is_allowed_origin():
    origin = request.headers.get('Origin')
    referer = request.headers.get('Referer')
    if origin:
        return origin in Config.get_allowed_origins()
    elif referer:
        ref_domain = urlparse(referer).netloc
        allowed = Config.get_allowed_origins()
        return any(ref_domain in allowed or allowed in ref_domain for allowed in allowed)
    return False

def get_page_map(domain):
    print(f"[DEBUG] Querying page map for domain: {domain}")
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT pages_json FROM sites WHERE domain = %s", (domain,))
            row = cursor.fetchone()
            if row:
                pages_json = row['pages_json']
                pages = json.loads(pages_json) if isinstance(pages_json, str) else pages_json
                print(f"[DEBUG] Found {len(pages)} pages for domain {domain}")
                return pages
            else:
                print(f"[DEBUG] No map found for domain {domain}")
                return []
    finally:
        conn.close()

@execute_bp.route('/execute', methods=['POST'])
def execute():
    # 1. 来源检查
    if not _is_allowed_origin():
        return jsonify({"error": "Access denied: origin not allowed"}), 403

    # 2. API 密钥验证（使用动态配置）
    if Config.is_api_secret_enabled():
        client_key = request.headers.get('X-API-Key')
        if not client_key or client_key != Config.get_api_secret():
            return jsonify({"error": "Invalid or missing API Key"}), 401

    # 3. 解析请求体
    data = request.get_json()
    if not data:
        return jsonify({"error": "Invalid JSON"}), 400

    user_cmd = data.get('command')
    snapshot = data.get('snapshot')
    mode = data.get('mode', 'chat')   # 默认对话模式

    # 4. 对话模式：检测是否为导航/控制意图，若是则引导切换模式
    if mode == 'chat':
        nav_keywords = ['去', '到', '跳转', '点击', '打开', '进入', '查看', '滚动', '申请', '提交', '填写', '登录', '注册', '搜索', '下一页', '返回']
        is_nav_intent = any(kw in user_cmd for kw in nav_keywords)
        if is_nav_intent:
            reply = "💡 检测到您可能想操作网页（如跳转、点击等）。请切换到「网页控制」模式，我可以帮您自动执行。点击顶部的「🎮 控制」按钮即可切换。"
            return jsonify({"type": "message", "content": reply})
        try:
            llm_client = state.get_llm_client()
            reply = llm_client.chat_reply(user_cmd, snapshot)
            return jsonify({"type": "message", "content": reply})
        except Exception as e:
            print(f"[Error] Chat mode failed: {e}")
            return jsonify({"error": str(e)}), 500

    # 5. 控制模式：原有的导航/自动化流程
    # 获取域名以加载地图
    origin = request.headers.get('Origin')
    domain = None
    if origin:
        domain = urlparse(origin).netloc

    page_map = get_page_map(domain) if domain else []

    cache = state.get_cache()
    llm_client = state.get_llm_client()

    # 缓存命中
    if user_cmd in cache:
        print(f"[Cache] Hit: {user_cmd}")
        return jsonify({"type": "script", "script": cache[user_cmd]})

    # 导航模式下，尝试从地图中直接匹配关键词（不依赖动词）
    if Config.get_mode() == "navigation_only" and page_map:
        cmd_lower = user_cmd.lower()
        best_match = None
        best_score = 0
        for page in page_map:
            title = page.get('title', '').lower()
            keywords = [k.lower() for k in page.get('keywords', [])]
            all_text = [title] + keywords
            for txt in all_text:
                if txt and txt in cmd_lower:
                    score = len(txt)
                    if score > best_score:
                        best_score = score
                        best_match = page.get('url')
        if best_match:
            script = f"location.href = '{best_match}';"
            cache[user_cmd] = script
            print(f"[Direct] Matched '{user_cmd}' -> {best_match}")
            return jsonify({"type": "script", "script": script})
        # 未匹配时不返回错误，继续走 AI 流程

    # 导航模式下关键词拦截（仅当指令包含禁止词时）
    if Config.get_mode() == "navigation_only":
        cmd_lower = user_cmd.lower()
        for keyword in Config.get_navigation_forbidden_keywords():
            if keyword.lower() in cmd_lower:
                error_msg = f"当前为仅导航模式，不支持涉及“{keyword}”的操作。如需执行该操作，请切换到完全控制模式。"
                print(f"[Blocked] Navigation mode: {error_msg}")
                return jsonify({"error": error_msg}), 400

    # 调用大模型生成脚本（控制模式）
    try:
        script = llm_client.generate_script(user_cmd, snapshot, page_map=page_map)

        # 脚本安全验证
        is_valid, error_msg = validate_script(script)
        if not is_valid:
            print(f"[Blocked] Script violates mode: {script[:100]}")
            return jsonify({"error": error_msg}), 400

        # 存入缓存
        cache[user_cmd] = script
        print(f"[API] Generated script for: {user_cmd[:50]}")
        return jsonify({"type": "script", "script": script})

    except Exception as e:
        print(f"[Error] {e}")
        return jsonify({"error": str(e)}), 500