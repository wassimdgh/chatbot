// L-Mobile Chatbot Extension - Content Script

// Inject chatbot interface into web pages
class ChatbotContent {
    constructor() {
        this.isVisible = false;
        this.init();
    }
    
    init() {
        // Create floating chat button
        this.createChatButton();
        
        // Listen for messages from popup
        chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
            if (request.type === 'toggleChat') {
                this.toggleChat();
                sendResponse({ success: true });
            }
        });
    }
    
    createChatButton() {
        const button = document.createElement('div');
        button.id = 'lmobile-chat-button';
        button.innerHTML = '🤖';
        button.style.cssText = `
            position: fixed;
            bottom: 20px;
            right: 20px;
            width: 60px;
            height: 60px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 24px;
            cursor: pointer;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
            z-index: 10000;
            transition: transform 0.2s;
        `;
        
        button.addEventListener('click', () => {
            this.toggleChat();
        });
        
        button.addEventListener('mouseenter', () => {
            button.style.transform = 'scale(1.1)';
        });
        
        button.addEventListener('mouseleave', () => {
            button.style.transform = 'scale(1)';
        });
        
        document.body.appendChild(button);
    }
    
    toggleChat() {
        if (this.isVisible) {
            this.hideChat();
        } else {
            this.showChat();
        }
    }
    
    showChat() {
        if (document.getElementById('lmobile-chat-widget')) {
            return; // Already exists
        }
        
        const widget = document.createElement('div');
        widget.id = 'lmobile-chat-widget';
        widget.style.cssText = `
            position: fixed;
            bottom: 100px;
            right: 20px;
            width: 350px;
            height: 500px;
            background: white;
            border-radius: 12px;
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.2);
            z-index: 10001;
            display: flex;
            flex-direction: column;
            overflow: hidden;
        `;
        
        widget.innerHTML = `
            <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 16px; text-align: center;">
                <h3 style="margin: 0; font-size: 16px;">🤖 L-Mobile Assistant</h3>
                <p style="margin: 4px 0 0 0; font-size: 12px; opacity: 0.9;">Ask me anything about L-Mobile</p>
            </div>
            <div id="lmobile-chat-messages" style="flex: 1; overflow-y: auto; padding: 16px; background: #f8f9fa;">
                <div style="background: white; padding: 12px; border-radius: 8px; margin-bottom: 12px;">
                    Hello! I'm your L-Mobile assistant. How can I help you today?
                </div>
            </div>
            <div style="padding: 16px; border-top: 1px solid #e1e5e9; display: flex; gap: 8px;">
                <textarea id="lmobile-chat-input" placeholder="Ask a question..." style="flex: 1; border: 1px solid #e1e5e9; border-radius: 20px; padding: 12px; font-size: 14px; resize: none; outline: none; font-family: inherit;" rows="2"></textarea>
                <button id="lmobile-chat-send" style="background: #667eea; color: white; border: none; border-radius: 20px; padding: 12px 16px; font-size: 14px; cursor: pointer;">Send</button>
            </div>
            <button id="lmobile-chat-close" style="position: absolute; top: 8px; right: 8px; background: rgba(255,255,255,0.2); border: none; color: white; border-radius: 50%; width: 24px; height: 24px; cursor: pointer; font-size: 12px;">×</button>
            <div id="lmobile-chat-logo" style="position: absolute; bottom: 8px; right: 8px; width: 24px; height: 24px; cursor: pointer; display: flex; align-items: center; justify-content: center; font-size: 16px; color: #667eea; transition: transform 0.2s; background: rgba(255,255,255,0.9); border-radius: 50%; box-shadow: 0 2px 8px rgba(0,0,0,0.1);" title="Click for help and info">🤖</div>
        `;
        
        document.body.appendChild(widget);
        
        // Add event listeners
        const sendBtn = document.getElementById('lmobile-chat-send');
        const input = document.getElementById('lmobile-chat-input');
        const closeBtn = document.getElementById('lmobile-chat-close');
        const logo = document.getElementById('lmobile-chat-logo');
        
        sendBtn.addEventListener('click', () => this.sendMessage());
        input.addEventListener('keypress', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.sendMessage();
            }
        });
        closeBtn.addEventListener('click', () => this.hideChat());
        
        // Make logo clickable and add hover effects
        logo.addEventListener('click', () => {
            // Logo click action - could open help, refresh, or show info
            this.showLogoInfo();
        });
        
        logo.addEventListener('mouseenter', () => {
            logo.style.transform = 'scale(1.2)';
        });
        
        logo.addEventListener('mouseleave', () => {
            logo.style.transform = 'scale(1)';
        });
        
        this.isVisible = true;
    }
    
    hideChat() {
        const widget = document.getElementById('lmobile-chat-widget');
        if (widget) {
            widget.remove();
        }
        this.isVisible = false;
    }
    
    showLogoInfo() {
        // Show a small info popup when logo is clicked
        const messagesContainer = document.getElementById('lmobile-chat-messages');
        if (!messagesContainer) return;
        
        const infoMsg = document.createElement('div');
        infoMsg.style.cssText = 'background: #e3f2fd; color: #1976d2; padding: 12px; border-radius: 8px; margin-bottom: 12px; font-size: 12px; text-align: center;';
        infoMsg.innerHTML = `
            <strong>🤖 L-Mobile Assistant v1.0</strong><br>
            Powered by AI and RAG technology<br>
            Click logo for help and info
        `;
        
        messagesContainer.appendChild(infoMsg);
        messagesContainer.scrollTop = messagesContainer.scrollHeight;
        
        // Auto-remove after 5 seconds
        setTimeout(() => {
            if (infoMsg.parentNode) {
                infoMsg.remove();
            }
        }, 5000);
    }
    
    async sendMessage() {
        const input = document.getElementById('lmobile-chat-input');
        const messagesContainer = document.getElementById('lmobile-chat-messages');
        const message = input.value.trim();
        
        if (!message) return;
        
        // Add user message
        const userMsg = document.createElement('div');
        userMsg.style.cssText = 'background: #667eea; color: white; padding: 12px; border-radius: 8px; margin-bottom: 12px; margin-left: 20%; text-align: right;';
        userMsg.textContent = message;
        messagesContainer.appendChild(userMsg);
        
        input.value = '';
        messagesContainer.scrollTop = messagesContainer.scrollHeight;
        
        // Show loading
        const loadingMsg = document.createElement('div');
        loadingMsg.style.cssText = 'background: white; padding: 12px; border-radius: 8px; margin-bottom: 12px; text-align: center; color: #666;';
        loadingMsg.textContent = '🤔 Thinking...';
        messagesContainer.appendChild(loadingMsg);
        messagesContainer.scrollTop = messagesContainer.scrollHeight;
        
        try {
            const response = await fetch('http://localhost:8000/chat', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ query: message })
            });
            
            const data = await response.json();
            
            // Remove loading message
            loadingMsg.remove();
            
            // Add bot response
            const botMsg = document.createElement('div');
            botMsg.style.cssText = 'background: white; padding: 12px; border-radius: 8px; margin-bottom: 12px;';
            botMsg.textContent = data.response || 'Sorry, I encountered an error.';
            messagesContainer.appendChild(botMsg);
            
            // Add images if available
            if (data.images && data.images.length > 0) {
                const imageMsg = document.createElement('div');
                imageMsg.style.cssText = 'background: white; padding: 12px; border-radius: 8px; margin-bottom: 12px;';
                imageMsg.innerHTML = `<div style="margin-bottom: 8px; font-weight: bold; color: #667eea;">🖼️ Found ${data.images.length} relevant image(s):</div>`;
                
                data.images.forEach((image, index) => {
                    const imgContainer = document.createElement('div');
                    imgContainer.style.cssText = 'margin-bottom: 12px; text-align: center;';
                    
                    const img = document.createElement('img');
                    img.src = image.url;
                    img.alt = image.description || `Image ${index + 1}`;
                    img.style.cssText = 'max-width: 100%; height: auto; border-radius: 6px; border: 1px solid #e1e5e9;';
                    
                    const caption = document.createElement('div');
                    caption.style.cssText = 'font-size: 11px; color: #666; margin-top: 4px; text-align: center;';
                    caption.textContent = image.description || `Page ${image.page} from documentation`;
                    
                    imgContainer.appendChild(img);
                    imgContainer.appendChild(caption);
                    imageMsg.appendChild(imgContainer);
                });
                
                messagesContainer.appendChild(imageMsg);
            }
            
            messagesContainer.scrollTop = messagesContainer.scrollHeight;
            
        } catch (error) {
            loadingMsg.remove();
            const errorMsg = document.createElement('div');
            errorMsg.style.cssText = 'background: #ffebee; color: #c62828; padding: 12px; border-radius: 8px; margin-bottom: 12px;';
            errorMsg.textContent = 'Sorry, I cannot connect to the server. Please make sure the chatbot server is running.';
            messagesContainer.appendChild(errorMsg);
            messagesContainer.scrollTop = messagesContainer.scrollHeight;
        }
    }
}

// Initialize content script
new ChatbotContent(); 