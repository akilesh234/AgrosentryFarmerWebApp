// main.js
document.addEventListener('DOMContentLoaded', function() {
    // Sidebar toggle for mobile
    const sidebar = document.querySelector('.sidebar');
    const menuToggle = document.querySelector('.main-header .menu-toggle-btn');
    
    if (menuToggle && sidebar) {
        // Ensure button is visible on small screens initially
        if (window.innerWidth < 769) {
            menuToggle.style.display = 'inline-block';
        } else {
            menuToggle.style.display = 'none';
        }
        window.addEventListener('resize', () => {
            if (window.innerWidth < 769) {
                menuToggle.style.display = 'inline-block';
            } else {
                menuToggle.style.display = 'none';
                sidebar.classList.remove('open'); // Close sidebar if window resized to desktop
            }
        });

        menuToggle.addEventListener('click', () => {
            sidebar.classList.toggle('open');
        });
    }
    // Close sidebar if clicking outside on mobile
    document.addEventListener('click', function(event) {
        if (sidebar && sidebar.classList.contains('open') && window.innerWidth < 769) {
            if (!sidebar.contains(event.target) && !menuToggle.contains(event.target)) {
                sidebar.classList.remove('open');
            }
        }
    });

    // Chatbot Functionality
    const chatbotToggler = document.querySelector('.chatbot-toggler');
    const chatbotWindow = document.querySelector('.chatbot-window');
    const closeChatbotButton = document.querySelector('.close-chatbot');
    const chatbotBody = document.querySelector('.chatbot-body');
    const chatbotInput = document.querySelector('.chatbot-input input[type="text"]');
    const chatbotSendButton = document.querySelector('.chatbot-input button');

    if (chatbotToggler && chatbotWindow) {
        chatbotToggler.addEventListener('click', () => {
            chatbotWindow.classList.toggle('open');
            const icon = chatbotToggler.querySelector('i');
            if (chatbotWindow.classList.contains('open')) {
                icon.classList.remove('fa-comments'); icon.classList.add('fa-times');
                if (chatbotBody.children.length === 0) { // Initial greeting if chat is empty
                    addMessageToChatbot("Hello! I'm AgroBot. How can I assist you with your farm today?", 'bot');
                }
            } else {
                icon.classList.remove('fa-times'); icon.classList.add('fa-comments');
            }
        });
    }
    if(closeChatbotButton && chatbotWindow) {
        closeChatbotButton.addEventListener('click', () => {
            chatbotWindow.classList.remove('open');
            const icon = chatbotToggler.querySelector('i');
            icon.classList.remove('fa-times'); icon.classList.add('fa-comments');
        });
    }

    function addMessageToChatbot(message, sender) {
        const messageElement = document.createElement('div');
        messageElement.classList.add('chat-message', sender === 'user' ? 'user-message' : 'bot-message');
        if (sender === 'bot-typing') {
            messageElement.classList.add('bot-typing');
            messageElement.textContent = message;
        } else {
            messageElement.textContent = message; // Simpler: just the text
        }
        chatbotBody.appendChild(messageElement);
        chatbotBody.scrollTop = chatbotBody.scrollHeight;
    }

    async function handleChatbotSend() {
        const message = chatbotInput.value.trim();
        if (!message) return;
        addMessageToChatbot(message, 'user');
        chatbotInput.value = '';
        let typingIndicator = chatbotBody.querySelector('.bot-typing');
        if (!typingIndicator) {
            addMessageToChatbot("AgroBot is typing...", 'bot-typing');
            typingIndicator = chatbotBody.querySelector('.bot-typing');
        }
        try {
            const response = await fetch('/chat', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ message: message }),
            });
            if (typingIndicator) chatbotBody.removeChild(typingIndicator);
            if (!response.ok) {
                const errorData = await response.json();
                addMessageToChatbot(errorData.error || 'Error from bot.', 'bot'); return;
            }
            const data = await response.json();
            addMessageToChatbot(data.response, 'bot');
        } catch (error) {
            if (typingIndicator) chatbotBody.removeChild(typingIndicator);
            addMessageToChatbot('Cannot connect to AgroBot.', 'bot');
        }
    }

    if (chatbotSendButton && chatbotInput) {
        chatbotSendButton.addEventListener('click', handleChatbotSend);
        chatbotInput.addEventListener('keypress', (e) => { if (e.key === 'Enter') handleChatbotSend(); });
    }

    // Generic Image Preview Logic (used by Satellite and Soil pages via their specific script blocks)
    // This can be refactored into a reusable function if more pages need it.
    // For now, specific handlers are in respective HTML files' script blocks.
});
