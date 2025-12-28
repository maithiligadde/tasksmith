
document.addEventListener('DOMContentLoaded', function() {
    const chatInput = document.getElementById('chat-input');
    const sendButton = document.getElementById('send-button');
    const chatMessages = document.getElementById('chat-messages');
    const themeToggle = document.getElementById('theme-toggle');

    // Theme toggle
    themeToggle.addEventListener('click', function() {
        const currentTheme = document.documentElement.getAttribute('data-theme');
        const newTheme = currentTheme === 'light' ? 'dark' : 'light';

        fetch(`/api/theme/${newTheme}`, { method: 'POST' })
            .then(response => response.json())
            .then(data => {
                document.documentElement.setAttribute('data-theme', newTheme);
                themeToggle.textContent = newTheme === 'light' ? '[Dark]' : '[Light]';
                localStorage.setItem('theme', newTheme);
            });
    });

    // Load saved theme
    const savedTheme = localStorage.getItem('theme') || 'light';
    document.documentElement.setAttribute('data-theme', savedTheme);
    themeToggle.textContent = savedTheme === 'light' ? '[Dark]' : '[Light]';

    // Chat functionality
    function sendMessage() {
        const message = chatInput.value.trim();
        if (!message) return;

        // Add user message
        addMessage('You', message, 'user');
        chatInput.value = '';

        // Send to API
        fetch('/api/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ message: message })
        })
        .then(response => response.json())
        .then(data => {
            if (data.error) {
                addMessage('TASKSMITH', data.error, 'error');
            } else {
                addMessage('TASKSMITH', data.response, 'assistant');
                updateAutonomyLevel(data.autonomy_level);
            }
        })
        .catch(error => {
            addMessage('TASKSMITH', 'Error: ' + error.message, 'error');
        });
    }

    function addMessage(sender, message, type) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message message-${type}`;
        messageDiv.innerHTML = `<strong>${sender}:</strong> ${message}`;
        chatMessages.appendChild(messageDiv);
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    function updateAutonomyLevel(level) {
        const badge = document.querySelector('.autonomy-badge');
        if (badge) {
            badge.textContent = `Level: ${level}`;
        }
    }

    sendButton.addEventListener('click', sendMessage);
    chatInput.addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            sendMessage();
        }
    });
});
