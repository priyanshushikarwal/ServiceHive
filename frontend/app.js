const API_URL = (typeof API_BASE_URL !== "undefined" && API_BASE_URL) ? API_BASE_URL + "/chat" : "/chat";

const SESSION_ID =
    sessionStorage.getItem("autostream_sid") || crypto.randomUUID();
sessionStorage.setItem("autostream_sid", SESSION_ID);

const messagesContainer = document.getElementById("messages");
const chatArea = document.getElementById("chat-area");
const inputField = document.getElementById("message-input");
const sendBtn = document.getElementById("send-btn");
const typingIndicator = document.getElementById("typing-indicator");

inputField.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
        e.preventDefault();
        sendMessage();
    }
});

function scrollToBottom() {
    requestAnimationFrame(() => {
        chatArea.scrollTop = chatArea.scrollHeight;
    });
}

function createMessageElement(text, role) {
    const wrapper = document.createElement("div");
    wrapper.classList.add("message", role, "animate-in");

    const bubble = document.createElement("div");
    bubble.classList.add("bubble", role === "bot" ? "bot-bubble" : "user-bubble");

    const formatted = text
        .replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>")
        .replace(/(?<!\*)\*(?!\*)(.*?)(?<!\*)\*(?!\*)/g, "<em>$1</em>")
        .replace(/\n/g, "<br>");
    bubble.innerHTML = formatted;

    wrapper.appendChild(bubble);
    return wrapper;
}

function showTyping() {
    typingIndicator.classList.remove("hidden");
    scrollToBottom();
}

function hideTyping() {
    typingIndicator.classList.add("hidden");
}

function setLoading(loading) {
    inputField.disabled = loading;
    sendBtn.disabled = loading;
    if (!loading) inputField.focus();
}

async function sendMessage() {
    const text = inputField.value.trim();
    if (!text) return;

    const userMsg = createMessageElement(text, "user");
    messagesContainer.appendChild(userMsg);
    inputField.value = "";
    scrollToBottom();

    showTyping();
    setLoading(true);

    try {
        const res = await fetch(API_URL, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                message: text,
                session_id: SESSION_ID,
            }),
        });

        if (!res.ok) {
            throw new Error(`Server responded with ${res.status}`);
        }

        const data = await res.json();
        hideTyping();

        const botMsg = createMessageElement(data.response, "bot");
        messagesContainer.appendChild(botMsg);
        scrollToBottom();
    } catch (err) {
        hideTyping();
        console.error("Chat error:", err);

        const errMsg = createMessageElement(
            "Something went wrong. Please make sure the backend is running and try again.",
            "bot"
        );
        messagesContainer.appendChild(errMsg);
        scrollToBottom();
    } finally {
        setLoading(false);
    }
}

window.addEventListener("load", () => {
    inputField.focus();
    scrollToBottom();
});

if (window.visualViewport) {
    window.visualViewport.addEventListener("resize", () => {
        scrollToBottom();
    });
}

inputField.addEventListener("focus", () => {
    setTimeout(scrollToBottom, 300);
});
