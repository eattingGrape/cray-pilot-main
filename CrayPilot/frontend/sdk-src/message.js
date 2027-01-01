// message.js
export function createMessageManager(msgBox) {
    function addMessage(text, isUser = false) {
        const bubble = document.createElement('div');
        bubble.style.display = 'flex';
        bubble.style.justifyContent = isUser ? 'flex-end' : 'flex-start';
        bubble.style.margin = '4px 0';
        const inner = document.createElement('div');
        inner.style.maxWidth = '80%';
        inner.style.padding = '10px 14px';
        inner.style.borderRadius = '18px';
        inner.style.fontSize = '14px';
        inner.style.backgroundColor = isUser ? '#e74c3c' : '#e9ecef';
        inner.style.color = isUser ? 'white' : '#212529';
        inner.style.wordBreak = 'break-word';
        inner.style.whiteSpace = 'pre-wrap';
        inner.style.overflowWrap = 'break-word';
        inner.style.wordWrap = 'break-word';
        inner.textContent = text;
        bubble.appendChild(inner);
        msgBox.appendChild(bubble);
        msgBox.scrollTop = msgBox.scrollHeight;
    }

    function addMessageElement(element, isUser = false) {
        const bubble = document.createElement('div');
        bubble.style.display = 'flex';
        bubble.style.justifyContent = isUser ? 'flex-end' : 'flex-start';
        bubble.style.margin = '4px 0';
        const inner = document.createElement('div');
        inner.style.maxWidth = '80%';
        inner.style.padding = '10px 14px';
        inner.style.borderRadius = '18px';
        inner.style.backgroundColor = isUser ? '#e74c3c' : '#e9ecef';
        inner.style.color = isUser ? 'white' : '#212529';
        inner.appendChild(element);
        bubble.appendChild(inner);
        msgBox.appendChild(bubble);
        msgBox.scrollTop = msgBox.scrollHeight;
    }

    return { addMessage, addMessageElement };
}