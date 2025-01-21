//script.js

document.addEventListener('DOMContentLoaded', function() {
    const form = document.getElementById('ai-form');
    const sendButton = document.getElementById('send-button');
    const userInput = document.getElementById('user-input');
    const responseDiv = document.getElementById('response');
    const chatBox = document.getElementById('chat-box');
    const loadingIndicator = document.getElementById('loading-indicator');

    form.addEventListener('submit', function(event) {
        event.preventDefault();
        handleSendMessage();
    });

    sendButton.addEventListener('click', function(event) {
        event.preventDefault();
        handleSendMessage();
    });

    function handleSendMessage() {
        const userMessage = userInput.value.trim();
        if (userMessage === "") {
            alert("Please enter a message.");
            return;
        }

        // Show loading indicator
        loadingIndicator.style.display = 'block';

        // Add user message to chat box
        chatBox.innerHTML += `<div class="message user-message">${userMessage}</div>`;
        userInput.value = '';

        // Emit message to server
        const socket = io.connect('http://' + document.domain + ':' + location.port);
        socket.emit('send_message', {user_input: userMessage});

        socket.on('receive_message', function(data) {
            chatBox.innerHTML += `<div class="message ai-message">${data.message}</div>`;
            chatBox.scrollTop = chatBox.scrollHeight; // Auto-scroll to bottom
            loadingIndicator.style.display = 'none';
        });
    }
});