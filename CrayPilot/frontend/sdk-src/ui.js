// ui.js
export function createUI(mode = 'full') {
    const div = document.createElement('div');
    div.style.cssText = `
        position: fixed;
        bottom: 20px;
        right: 20px;
        width: 380px;
        max-width: calc(100vw - 40px);
        background: #ffffff;
        border-radius: 24px;
        box-shadow: 0 10px 30px rgba(0,0,0,0.15);
        font-family: system-ui, -apple-system, 'Segoe UI', sans-serif;
        z-index: 9999;
        border: 1px solid rgba(0,0,0,0.05);
    `;

    const isNavOnly = mode === 'navigation_only';
    const modeLabel = isNavOnly ? '🔒 仅导航' : '✨ 完全控制';
    const modeTips = isNavOnly ? '导航模式下建议手动确认' : '可勾选自动执行';

    // 前端交互模式：'chat' 或 'control'，默认对话模式
    let interactionMode = 'chat';

    div.innerHTML = `
        <div style="background: linear-gradient(135deg, #e74c3c 0%, #c0392b 100%); color: white; padding: 12px 20px; border-radius: 24px 24px 0 0; display: flex; justify-content: space-between; align-items: center;">
            <div style="display: flex; align-items: center; gap: 8px;">
                <span style="font-size: 22px;">🦞</span>
                <span style="font-weight: 600;">小龙虾助手</span>
                <span style="background: rgba(255,255,255,0.2); font-size: 11px; padding: 2px 8px; border-radius: 20px; margin-left: 6px;">${modeLabel}</span>
            </div>
            <button id="crayfish-minimize" style="background: rgba(255,255,255,0.2); border: none; color: white; font-size: 20px; width: 28px; height: 28px; border-radius: 50%; cursor: pointer; display: flex; align-items: center; justify-content: center;">−</button>
        </div>
        <div id="crayfish-chat-area" style="display: block;">
            <div id="crayfish-msgs" style="height: 320px; overflow-y: auto; padding: 16px; background: #f8f9fa; display: flex; flex-direction: column; gap: 12px;"></div>
            <div style="padding: 6px 12px; background: #f8f9fa; border-top: 1px solid #eee; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 6px;">
                <div style="display: flex; align-items: center; gap: 8px;">
                    <!-- 模式切换按钮组（简化文字，防止折行） -->
                    <div style="background: #e9ecef; border-radius: 30px; padding: 2px; display: flex;">
                        <button id="crayfish-mode-chat" style="background: #e74c3c; color: white; border: none; border-radius: 30px; padding: 4px 10px; font-size: 12px; cursor: pointer; transition: 0.2s; white-space: nowrap;">💬 对话</button>
                        <button id="crayfish-mode-control" style="background: transparent; color: #6c757d; border: none; border-radius: 30px; padding: 4px 10px; font-size: 12px; cursor: pointer; transition: 0.2s; white-space: nowrap;">🎮 控制</button>
                    </div>
                    <!-- 自动执行复选框 -->
                    <label style="font-size: 12px; display: flex; align-items: center; gap: 4px; white-space: nowrap;">
                        <input type="checkbox" id="crayfish-auto-execute" ${!isNavOnly ? 'checked' : ''} ${isNavOnly ? 'disabled' : ''}>
                        自动执行
                    </label>
                </div>
                <span style="font-size: 11px; color: #666;">${modeTips}</span>
            </div>
            <div style="padding: 12px 16px 16px; background: white; border-top: 1px solid #eee; border-radius: 0 0 24px 24px;">
                <div style="display: flex; gap: 8px;">
                    <input id="crayfish-input" type="text" placeholder="输入指令..." style="flex: 1; padding: 12px 16px; border: 1px solid #ddd; border-radius: 30px; outline: none; font-size: 14px;">
                    <button id="crayfish-send" style="background: linear-gradient(135deg, #e74c3c, #c0392b); border: none; color: white; padding: 10px 20px; border-radius: 30px; cursor: pointer; font-weight: 500;">发送</button>
                </div>
            </div>
        </div>
    `;
    document.body.appendChild(div);

    const msgBox = document.getElementById('crayfish-msgs');
    const input = document.getElementById('crayfish-input');
    const sendBtn = document.getElementById('crayfish-send');
    const minimizeBtn = document.getElementById('crayfish-minimize');
    const chatArea = document.getElementById('crayfish-chat-area');
    const autoExecCheckbox = document.getElementById('crayfish-auto-execute');
    const modeChatBtn = document.getElementById('crayfish-mode-chat');
    const modeControlBtn = document.getElementById('crayfish-mode-control');

    minimizeBtn.onclick = () => {
        const hidden = chatArea.style.display === 'none';
        chatArea.style.display = hidden ? 'block' : 'none';
        minimizeBtn.innerText = hidden ? '−' : '+';
    };

    function setInteractionMode(mode) {
        interactionMode = mode;
        if (mode === 'chat') {
            modeChatBtn.style.background = '#e74c3c';
            modeChatBtn.style.color = 'white';
            modeControlBtn.style.background = 'transparent';
            modeControlBtn.style.color = '#6c757d';
        } else {
            modeControlBtn.style.background = '#e74c3c';
            modeControlBtn.style.color = 'white';
            modeChatBtn.style.background = 'transparent';
            modeChatBtn.style.color = '#6c757d';
        }
    }

    modeChatBtn.onclick = () => setInteractionMode('chat');
    modeControlBtn.onclick = () => setInteractionMode('control');

    function setEnabled(enabled) {
        input.disabled = !enabled;
        sendBtn.disabled = !enabled;
        input.placeholder = enabled ? "输入指令..." : "⏳ 处理中，请稍候...";
    }

    function focusInput() { input.focus(); }

    function isAutoExecuteEnabled() {
        return autoExecCheckbox ? autoExecCheckbox.checked : false;
    }

    function getInteractionMode() {
        return interactionMode;
    }

    return {
        msgBox,
        input,
        sendBtn,
        setEnabled,
        focusInput,
        isAutoExecuteEnabled,
        getInteractionMode
    };
}