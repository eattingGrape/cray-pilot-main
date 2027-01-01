# backend/validators/script_validator.py
import re
from config import Config

# 白名单允许的方法调用（仅限这些顶级操作）
ALLOWED_METHODS = re.compile(r'^(document\.getElementById\(.*\)\.click\(\)|document\.querySelector\(.*\)\.click\(\)|window\.scrollTo\(.*\)|window\.scrollBy\(.*\)|element\.scrollIntoView\(.*\)|location\.href\s*=\s*["\'][^"\']+["\']|history\.pushState\(.*\))$', re.MULTILINE)

# 允许 console.error 语句（用于友好错误提示）
CONSOLE_ERROR_PATTERN = re.compile(r'^console\.error\(.*\);?$', re.DOTALL)

# 禁止模式（导航模式下任何匹配的都拒绝）
FORBIDDEN_PATTERNS = [
    r'\.value\s*=',                        # 赋值 value
    r'\.setAttribute\s*\(',                # setAttribute
    r'\.submit\s*\(',                      # 提交表单
    r'\.innerHTML\s*=',                    # 修改 HTML
    r'\.innerText\s*=',                    # 修改文本
    r'\.textContent\s*=',
    r'localStorage\.',                     # localStorage 操作
    r'sessionStorage\.',
    r'document\.cookie',                   # cookie
    r'\.appendChild\s*\(',                 # 动态添加节点
    r'\.remove\s*\(',                      # 移除元素
    r'\.insertBefore\s*\(',
    r'fetch\s*\(',                         # 发起新的网络请求
    r'XMLHttpRequest',
    r'eval\s*\(',                          # eval
    r'new\s+Function\s*\(',                # new Function
    r'setTimeout\s*\(\s*["\']',            # 字符串代码执行
    r'setInterval\s*\(\s*["\']',
    r'\\x', r'\\u',                       # 编码绕过
]

def is_safe_navigation_script(script: str) -> bool:
    # 去除空白行
    script = script.strip()
    
    # 优先检查是否为单独的 console.error 语句
    if CONSOLE_ERROR_PATTERN.match(script):
        return True
    
    # 如果是单条允许的顶级操作（白名单），通过
    if ALLOWED_METHODS.match(script):
        return True
    
    # 多行情况：检查每一行，如果每行都是允许的模式
    lines = script.split(';')
    for line in lines:
        line = line.strip()
        if not line:
            continue
        # 检查是否包含禁止模式
        for pattern in FORBIDDEN_PATTERNS:
            if re.search(pattern, line, re.IGNORECASE):
                return False
        # 检查每个语句是否属于允许的单条操作
        allowed_simple = re.match(r'^(document\.(getElementById|querySelector)\(.*\)\.click\(\)|window\.scroll(To|By)\(.*\)|location\.href\s*=\s*["\'][^"\']+["\']|history\.pushState\(.*\))$', line)
        if not allowed_simple:
            # 再检查一次是否为 console.error 语句（多行情况）
            if not CONSOLE_ERROR_PATTERN.match(line):
                return False
    return True

def validate_script(script: str):
    if Config.get_mode() == "navigation_only":
        if not is_safe_navigation_script(script):
            return False, "脚本包含导航模式下禁止的操作（如填写表单、数据修改、网络请求等）"
    return True, None