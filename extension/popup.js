// L-Mobile Chatbot Extension - Popup Script

class ChatbotPopup {
    constructor() {
        this.apiUrl = 'http://localhost:8000';
        this.messages = [];
        this.isConnected = false;
        
        this.init();
    }
    
    init() {
        this.bindEvents();
        this.checkConnection();
    }
    
    bindEvents() {
        const sendBtn = document.getElementById('send-btn');
        const userInput = document.getElementById('user-input');
        const popupLogo = document.getElementById('popup-logo');
        
        sendBtn.addEventListener('click', () => this.sendMessage());
        
        userInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.sendMessage();
            }
        });
        
        // Logo click functionality
        popupLogo.addEventListener('click', () => {
            this.showLogoInfo();
        });
        
        // Auto-resize textarea
        userInput.addEventListener('input', () => {
            userInput.style.height = 'auto';
            userInput.style.height = userInput.scrollHeight + 'px';
        });
    }
    
    async checkConnection() {
        try {
            const response = await fetch(`${this.apiUrl}/status`);
            const data = await response.json();
            
            if (data.status === 'healthy') {
                this.updateStatus('Connected', 'success');
                this.isConnected = true;
            } else {
                this.updateStatus('Server Error', 'error');
            }
        } catch (error) {
            this.updateStatus('Not Connected', 'error');
            console.error('Connection error:', error);
        }
    }
    
    updateStatus(message, type) {
        const statusText = document.getElementById('status-text');
        const statusDot = document.querySelector('.status-dot');
        
        statusText.textContent = message;
        statusDot.className = `status-dot ${type}`;
    }
    
    showLogoInfo() {
        // Show a small info popup when logo is clicked
        this.addMessage('🤖 L-Mobile Assistant v1.0 - Powered by AI and RAG technology. Click logo for help and info.', 'info');
    }
    
    async sendMessage() {
        const userInput = document.getElementById('user-input');
        const message = userInput.value.trim();
        
        if (!message) return;
        
        // Add user message to chat
        this.addMessage(message, 'user');
        userInput.value = '';
        userInput.style.height = 'auto';
        
        // Show loading
        this.updateStatus('Thinking...', 'loading');
        
        try {
            const response = await fetch(`${this.apiUrl}/chat`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    query: message,
                    conversation_history: this.messages
                })
            });
            
            const data = await response.json();
            
            if (data.response) {
                this.addMessage(data.response, 'bot');
                
                // Add sources if available
                if (data.sources && data.sources.length > 0) {
                    const sources = data.sources.map(s => {
                        const p = (s && (s.page_number ?? s.page ?? s.pageNumber));
                        return `Page ${p !== undefined ? p : 'unknown'}`;
                    }).join(', ');
                    this.addMessage(`📚 Sources: ${sources}`, 'info');
                }
                
                // Add images if available
                if (data.images && data.images.length > 0) {
                    this.addMessage(`🖼️ Found ${data.images.length} relevant image(s) from the documentation:`, 'info');
                    
                    // Display each image with better formatting
                    data.images.forEach((image, index) => {
                        // Prefer server-provided absolute URL; otherwise build from image_path
                        let url = image && image.url ? image.url : null;
                        if (!url && image && image.image_path) {
                            try {
                                const normalized = String(image.image_path).replace(/\\\\/g, '/');
                                if (normalized.startsWith('images/')) {
                                    url = `${this.apiUrl}/${normalized}`;
                                } else {
                                    const splitIdx = normalized.indexOf('/images/');
                                    url = splitIdx >= 0 ? `${this.apiUrl}${normalized.substring(splitIdx)}` : `${this.apiUrl}/images/${normalized.split('/').pop()}`;
                                }
                            } catch (_) {
                                url = null;
                            }
                        }

                        const page = image && (image.page ?? image.page_number ?? image.pageNumber);
                        const desc = (image && (image.description || image.caption)) || `Image ${index + 1} from page ${page !== undefined ? page : 'unknown'}`;
                        this.addImage(url || '', desc);
                    });
                }
                
                this.updateStatus('Connected', 'success');
            } else {
                this.addMessage('Sorry, I encountered an error. Please try again.', 'bot');
                this.updateStatus('Error', 'error');
            }
            
        } catch (error) {
            console.error('Chat error:', error);
            this.addMessage('Sorry, I cannot connect to the server. Please make sure the chatbot server is running.', 'bot');
            this.updateStatus('Connection Error', 'error');
        }
    }
    
    addMessage(content, type) {
        const messagesContainer = document.getElementById('chat-messages');
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${type}`;
        
        const contentDiv = document.createElement('div');
        contentDiv.className = 'message-content';
        contentDiv.textContent = content;
        
        messageDiv.appendChild(contentDiv);
        messagesContainer.appendChild(messageDiv);
        
        // Scroll to bottom
        messagesContainer.scrollTop = messagesContainer.scrollHeight;
        
        // Store message for conversation history
        if (type === 'user' || type === 'bot') {
            this.messages.push({
                role: type === 'user' ? 'user' : 'assistant',
                content: content
            });
            
            // Keep only last 10 messages
            if (this.messages.length > 10) {
                this.messages = this.messages.slice(-10);
            }
        }
    }
    
    addImage(imageUrl, description) {
        const messagesContainer = document.getElementById('chat-messages');
        const messageDiv = document.createElement('div');
        messageDiv.className = 'message bot';
        
        const imageContainer = document.createElement('div');
        imageContainer.className = 'image-container';
        
        const img = document.createElement('img');
        img.src = imageUrl;
        img.alt = description;
        img.className = 'chat-image';
        img.style.maxWidth = '100%';
        img.style.height = 'auto';
        img.style.borderRadius = '8px';
        img.style.marginTop = '8px';
        
        const caption = document.createElement('div');
        caption.className = 'image-caption';
        caption.textContent = description;
        caption.style.fontSize = '12px';
        caption.style.color = '#666';
        caption.style.marginTop = '4px';
        
        imageContainer.appendChild(img);
        imageContainer.appendChild(caption);
        messageDiv.appendChild(imageContainer);
        messagesContainer.appendChild(messageDiv);
        
        // Scroll to bottom
        messagesContainer.scrollTop = messagesContainer.scrollHeight;
    }
}

// Initialize when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    new ChatbotPopup();
}); 