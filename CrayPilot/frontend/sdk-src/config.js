// config.js
export function getConfig() {
    // 优先使用全局配置
    if (window.__crayfishConfig) {
        return {
            BACKEND_URL: window.__crayfishConfig.backend || 'http://localhost:3000/execute',
            API_SECRET: window.__crayfishConfig.apiSecret || 'yzzx6688',
        };
    }

    // 否则从 script 标签的 data-* 属性读取
    let BACKEND_URL = 'http://localhost:3000/execute';
    let API_SECRET = 'yzzx6688';
    const scripts = document.getElementsByTagName('script');
    for (let script of scripts) {
        if (script.src && script.src.includes('crayfish-sdk.js')) {
            const customBackend = script.getAttribute('data-backend');
            if (customBackend) BACKEND_URL = customBackend;
            const secret = script.getAttribute('data-api-secret');
            if (secret) API_SECRET = secret;
            break;
        }
    }
    if (!API_SECRET) console.warn('[Crayfish] API SECRET not provided. Requests may be rejected.');
    return { BACKEND_URL, API_SECRET };
}