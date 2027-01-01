// api.js
export function createAPIClient(BACKEND_URL, API_SECRET, getModeFn) {
    return {
        async sendCommand(cmd, snapshot) {
            // 获取当前交互模式（chat 或 control）
            const mode = getModeFn ? getModeFn() : 'chat';
            const headers = { 'Content-Type': 'application/json' };
            if (API_SECRET) headers['X-API-Key'] = API_SECRET;
            const res = await fetch(BACKEND_URL, {
                method: 'POST',
                headers,
                body: JSON.stringify({ command: cmd, snapshot, mode })
            });
            const data = await res.json();
            // 根据返回类型处理
            if (data.type === 'message') {
                // 对话模式返回自然语言
                return { type: 'message', content: data.content };
            } else if (data.type === 'script') {
                // 控制模式返回脚本
                return { type: 'script', script: data.script };
            } else {
                // 错误响应（统一处理）
                throw new Error(data.error || '后端返回错误');
            }
        }
    };
}