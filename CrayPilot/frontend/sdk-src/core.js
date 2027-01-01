// core.js
export function createCore(ui, api) {
    let isProcessing = false;

    // 检测危险操作（数据修改、提交、存储、网络请求等）
    function isDangerousScript(script) {
        const dangerousPatterns = [
            /\.value\s*=/,
            /\.setAttribute\s*\(/,
            /\.submit\s*\(/,
            /\.innerHTML\s*=/,
            /\.innerText\s*=/,
            /\.textContent\s*=/,
            /localStorage\./,
            /sessionStorage\./,
            /document\.cookie/,
            /\.appendChild\s*\(/,
            /\.remove\s*\(/,
            /\.insertBefore\s*\(/,
            /fetch\s*\(/,
            /XMLHttpRequest/,
            /eval\s*\(/,
            /new\s+Function\s*\(/,
            /setTimeout\s*\(\s*["\']/,
            /setInterval\s*\(\s*["\']/,
            /\\x/, /\\u/
        ];
        return dangerousPatterns.some(pattern => pattern.test(script));
    }

    async function executeCommand(cmd) {
        if (isProcessing) {
            ui.addMessage("⚠️ 请等待上一条指令完成", false);
            return;
        }
        isProcessing = true;
        ui.setEnabled(false);
        ui.addMessage(cmd, true);

        const elements = Array.from(document.querySelectorAll('button, input, a, [role="button"]')).map(el => ({
            tag: el.tagName,
            id: el.id,
            text: (el.innerText || el.value || el.placeholder || '').substring(0, 50),
            type: el.type
        }));
        const snapshot = { url: location.href, elements };

        try {
            const result = await api.sendCommand(cmd, snapshot);
            
            // 对话模式返回消息
            if (result.type === 'message') {
                ui.addMessage(result.content, false);
                return;
            }
            
            // 控制模式返回脚本
            if (result.type === 'script') {
                const script = result.script;
                ui.addMessage(`🤖 AI 生成的脚本: ${script.substring(0, 100)}...`, false);

                // 处理 console.error 类型的脚本（表示未找到页面等友好错误）
                if (script.trim().startsWith('console.error')) {
                    const match = script.match(/console\.error\(['"](.*)['"]\)/);
                    const errMsg = match ? match[1] : '未知错误';
                    ui.addMessage(`❌ ${errMsg}`, false);
                    return;
                }

                const autoExecute = ui.isAutoExecuteEnabled ? ui.isAutoExecuteEnabled() : false;
                const dangerous = isDangerousScript(script);

                if (autoExecute && !dangerous) {
                    try {
                        const fn = new Function(script);
                        const resultExec = fn();
                        ui.addMessage(`✅ 执行完成，结果: ${resultExec === undefined ? '无返回值' : resultExec}`, false);
                    } catch (err) {
                        ui.addMessage(`❌ 脚本执行错误: ${err.message}`, false);
                    }
                } else {
                    if (dangerous) ui.addMessage("⚠️ 检测到危险操作（如修改数据、提交表单等），请确认后执行", false);
                    else if (!autoExecute) ui.addMessage("🔘 自动执行已关闭，请确认后执行", false);

                    const container = document.createElement('div');
                    container.style.display = 'flex';
                    container.style.flexDirection = 'column';
                    container.style.gap = '8px';
                    container.style.marginTop = '8px';

                    const codeBlock = document.createElement('pre');
                    codeBlock.style.backgroundColor = '#f1f3f5';
                    codeBlock.style.padding = '8px';
                    codeBlock.style.borderRadius = '8px';
                    codeBlock.style.fontSize = '12px';
                    codeBlock.style.overflowX = 'auto';
                    codeBlock.style.maxWidth = '100%';
                    codeBlock.textContent = script;

                    const execBtn = document.createElement('button');
                    execBtn.textContent = '▶ 执行脚本';
                    execBtn.style.padding = '4px 12px';
                    execBtn.style.borderRadius = '16px';
                    execBtn.style.backgroundColor = '#e74c3c';
                    execBtn.style.color = 'white';
                    execBtn.style.border = 'none';
                    execBtn.style.cursor = 'pointer';

                    execBtn.onclick = () => {
                        try {
                            const fn = new Function(script);
                            const resultExec = fn();
                            ui.addMessage(`✅ 执行完成，结果: ${resultExec === undefined ? '无返回值' : resultExec}`, false);
                            execBtn.disabled = true;
                            execBtn.textContent = '✓ 已执行';
                        } catch (err) {
                            ui.addMessage(`❌ 脚本执行错误: ${err.message}`, false);
                        }
                    };

                    container.appendChild(codeBlock);
                    container.appendChild(execBtn);
                    ui.addMessageElement(container, false);
                }
            } else {
                // 未知类型，抛出错误
                throw new Error('后端返回类型未知');
            }
        } catch (err) {
            ui.addMessage(`❌ ${err.message}`, false);
        } finally {
            isProcessing = false;
            ui.setEnabled(true);
            ui.focusInput();
        }
    }

    return { executeCommand };
}