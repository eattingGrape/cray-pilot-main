// index.js
import { getConfig } from './config.js';
import { createUI } from './ui.js';
import { createMessageManager } from './message.js';
import { createAPIClient } from './api.js';
import { createCore } from './core.js';

if (!window.__crayfishInjected) {
    window.__crayfishInjected = true;

    (async () => {
        // 获取后端配置（后端地址、API密钥）
        const { BACKEND_URL, API_SECRET } = getConfig();

        // 获取后端运行模式（full / navigation_only）
        let mode = 'full';
        try {
            const modeRes = await fetch(`${BACKEND_URL.replace('/execute', '')}/mode`);
            if (modeRes.ok) {
                const modeData = await modeRes.json();
                mode = modeData.mode;
            }
        } catch (err) {
            console.warn('[Crayfish] 模式获取失败，使用默认 full', err);
        }

        // 创建 UI 组件（包含模式切换按钮）
        const ui = createUI(mode);
        const message = createMessageManager(ui.msgBox);
        ui.addMessage = message.addMessage;
        ui.addMessageElement = message.addMessageElement;

        // 创建 API 客户端（传入获取当前交互模式的函数）
        const api = createAPIClient(BACKEND_URL, API_SECRET, () => ui.getInteractionMode());
        const core = createCore(ui, api);

        // 绑定事件
        const onSend = () => {
            const cmd = ui.input.value.trim();
            if (cmd) {
                core.executeCommand(cmd);
                ui.input.value = '';
            }
        };
        ui.sendBtn.onclick = onSend;
        ui.input.onkeypress = (e) => {
            if (e.key === 'Enter') {
                onSend();
                e.preventDefault();
            }
        };
        ui.setEnabled(true);
    })();
}