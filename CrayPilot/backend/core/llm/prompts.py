# backend/core/llm/prompts.py
"""
提示词构建模块：根据后端运行模式（full / navigation_only）生成系统提示和用户提示。
主要用于控制模式（脚本生成），对话模式使用独立的 chat_reply 方法。
"""
import json
from config import Config

def get_system_prompt() -> str:
    """返回系统提示词，根据动态配置中的 MODE 决定角色行为"""
    if Config.get_mode() == "navigation_only":
        return (
            "你是一个只能执行导航操作的网页控制助手。"
            "绝对不能操作表单输入框（如 input、textarea、select）的 value 属性，"
            "不能提交表单，不能修改页面内容。只能执行点击、滚动、页面跳转等导航类操作。"
        )
    else:
        return (
            "你是一个网页控制助手，可以执行任何操作，包括填写表单、点击提交、登录等。"
        )

def get_user_prompt(user_cmd: str, snapshot: dict, page_map: list = None) -> str:
    """
    构造用户提示词，包含指令、页面元素快照（用于控制模式）和可选的页面地图。
    
    Args:
        user_cmd: 用户输入的指令
        snapshot: 页面快照，包含 url 和 elements 列表
        page_map: 可选，从数据库读取的页面地图列表
    
    Returns:
        拼接好的提示词字符串
    """
    # 基础要求 (根据模式不同)
    if Config.get_mode() == "navigation_only":
        requirements = """
请只输出一段可以直接在浏览器控制台运行的JavaScript代码，实现用户指令。

要求：
0. **最高优先级**：如果下方提供了页面地图，并且地图中存在与用户指令匹配的URL，你必须直接输出 `location.href = '对应的URL';`，不要生成任何查找链接的脚本。
1. **重要**：如果地图中不存在匹配的URL，请输出一条 `console.error('未找到与“{用户指令}”匹配的页面，请检查地图或尝试其他关键词');`，不要生成任何其他操作代码。
2. 只允许以下操作：点击元素、滚动页面、跳转URL。
3. 禁止任何赋值操作（包括但不限于 .value=、.innerHTML=、.innerText= 等），禁止网络请求，禁止存储操作。
4. 必须使用标准CSS选择器，禁止使用 :contains、:has 等非标准伪类。如需根据文本内容查找元素，请使用 Array.from(...).find() 的方式。
5. 不要输出任何解释，不要用markdown包裹。
"""
    else:
        requirements = """
请只输出一段可以直接在浏览器控制台运行的JavaScript代码，实现用户指令。

要求：
1. 优先使用 getElementById 或 querySelector。
2. 如果指令涉及填写表单，请设置value并触发点击。
3. 必须使用标准CSS选择器，禁止使用 :contains、:has 等非标准伪类。如需根据文本内容查找元素，请使用 Array.from(...).find() 的方式。
4. 不要输出任何解释，不要用markdown包裹。
"""

    # 页面地图部分（仅当存在时添加）
    map_section = ""
    if page_map and len(page_map) > 0:
        map_section = "\n\n网站页面地图（供导航参考）：\n"
        for page in page_map[:50]:  # 限制数量避免token过多
            url = page.get('url', '')
            title = page.get('title', '')
            keywords = ','.join(page.get('keywords', []))
            map_section += f"- {title} → {url} (关键词: {keywords})\n"
        map_section += (
            "\n**强制要求**：你必须优先使用上述地图。如果用户指令的目标页面在地图中存在，"
            "必须输出 `location.href = '对应的URL';`；如果不存在，必须输出 "
            "`console.error('未找到与“{用户指令}”匹配的页面');`。禁止尝试在当前页面查找链接。"
        )
    else:
        map_section = "\n\n当前页面没有提供页面地图，你可以根据页面中的链接进行导航。"

    # 页面元素快照
    elements_str = json.dumps(snapshot.get('elements', []), indent=2, ensure_ascii=False)

    # 最终组装
    prompt = f"""
{requirements}

{map_section}

用户指令：{user_cmd}

当前页面的重要元素（简化列表，包含标签、id、文本）：
{elements_str}
"""
    return prompt.strip()