
const chat = document.getElementById("chat");
const form = document.getElementById("chat-form");
const input = document.getElementById("msg-input");
const sendBtn = document.getElementById("send-btn");
const clearBtn = document.getElementById("clear-btn");

const welcomeHTML = chat.innerHTML;

// Display messages
function addMessage(message, type) {
    const row = document.createElement("div");
    row.className = `row ${type}`;

    const avatar = document.createElement("div");
    avatar.className = "avatar";
    avatar.textContent = type === "user" ? "U" : "♛";

    const bubble = document.createElement("div");
    bubble.className = "bubble";
    bubble.textContent = message;

    row.append(avatar, bubble);
    chat.appendChild(row);

    chat.scrollTop = chat.scrollHeight;
}

// Typing animation
function showTyping() {
    const row = document.createElement("div");
    row.className = "row bot";
    row.id = "typing-indicator";

    row.innerHTML = `
        <div class="avatar">♛</div>
        <div class="bubble">
            <div class="typing">
                <span></span>
                <span></span>
                <span></span>
            </div>
        </div>
    `;

    chat.appendChild(row);
    chat.scrollTop = chat.scrollHeight;
}

// Send message to Flask
async function sendMessage(message) {
    message = message.trim();

    if (!message || sendBtn.disabled) return;

    document.getElementById("welcome")?.remove();

    addMessage(message, "user");

    input.value = "";
    input.style.height = "auto";

    sendBtn.disabled = true;
    showTyping();

    try {
        const response = await fetch("/chat", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                message: message
            })
        });

        if (!response.ok) {
            throw new Error(`Server error: ${response.status}`);
        }

        const data = await response.json();

        document.getElementById("typing-indicator")?.remove();

        addMessage(data.reply, "bot");

    } catch (error) {
        document.getElementById("typing-indicator")?.remove();

        addMessage(
            "Unable to connect to the AI assistant. Please check your Flask chat endpoint.",
            "error"
        );

        console.error(error);

    } finally {
        sendBtn.disabled = false;
        input.focus();
    }
}

// Send button
form.addEventListener("submit", function(event) {
    event.preventDefault();
    sendMessage(input.value);
});

// Enter to send, Shift + Enter for new line
input.addEventListener("keydown", function(event) {
    if (event.key === "Enter" && !event.shiftKey) {
        event.preventDefault();
        form.requestSubmit();
    }
});

// Auto resize input
input.addEventListener("input", function() {
    input.style.height = "auto";
    input.style.height =
        Math.min(input.scrollHeight, 130) + "px";
});

// All topic cards and sidebar buttons
document.addEventListener("click", function(event) {
    const button = event.target.closest("[data-q]");

    if (button) {
        sendMessage(button.dataset.q);
    }
});

// New chat button
clearBtn.addEventListener("click", function() {
    chat.innerHTML = welcomeHTML;
    input.value = "";
    input.style.height = "auto";
    sendBtn.disabled = false;
    input.focus();
});

console.log("Chola AI JavaScript loaded successfully!");
