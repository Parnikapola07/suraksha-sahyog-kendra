// Voice Interaction Logic using Web Speech API

// --- Text-to-Speech (TTS) ---
function speakText(text) {
    if ('speechSynthesis' in window) {
        const utterance = new SpeechSynthesisUtterance(text);
        // Attempt to select a relevant voice (e.g., Indian English)
        const voices = window.speechSynthesis.getVoices();
        const preferredVoice = voices.find(v => v.lang.includes('IN') || v.name.includes('India'));
        if (preferredVoice) utterance.voice = preferredVoice;

        window.speechSynthesis.speak(utterance);
    } else {
        console.warn("TTS not supported in this browser.");
    }
}

// --- Speech-to-Text (STT) ---
let recognition;
let isListening = false;

function initSpeechRecognition() {
    if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
        recognition = new SpeechRecognition();
        recognition.continuous = false;
        recognition.interimResults = false;
        recognition.lang = 'en-IN'; // Default to Indian English, can be dynamic based on session

        recognition.onstart = () => {
            isListening = true;
            // Visual cue could be added here
            console.log("Voice recognition started...");
        };

        recognition.onend = () => {
            isListening = false;
            console.log("Voice recognition ended.");
        };

        recognition.onresult = (event) => {
            const transcript = event.results[0][0].transcript;
            console.log("Recognized:", transcript);
            handleVoiceCommand(transcript);
        };

        recognition.onerror = (event) => {
            console.error("Speech recognition error", event.error);
            alert("Could not recognize voice. Please try again.");
        };

    } else {
        alert("Voice input is not supported in this browser. Please use Chrome/Edge.");
    }
}

function startVoiceInput() {
    if (!recognition) initSpeechRecognition();

    if (isListening) {
        recognition.stop();
    } else {
        try {
            recognition.start();
            speakText("Listening...");
        } catch (e) {
            console.error(e);
        }
    }
}

function handleVoiceCommand(text) {
    // Simple command parsing logic
    const inputLower = text.toLowerCase();

    // Fill active inputs if any
    const activeInput = document.querySelector('input:focus, textarea:focus');
    if (activeInput) {
        activeInput.value = text;
        speakText("I heard " + text);
        return;
    }

    // Global Navigation Commands
    if (inputLower.includes("home")) {
        speakText("Going to home");
        window.location.href = "/";
    } else if (inputLower.includes("health") || inputLower.includes("hospital")) {
        speakText("Opening Health Services");
        window.location.href = "/health";
    } else if (inputLower.includes("bus") || inputLower.includes("transport")) {
        speakText("Opening Transport Services");
        window.location.href = "/transport";
    } else {
        speakText("I didn't catch that. You said " + text);
    }
}

document.addEventListener('DOMContentLoaded', () => {
    console.log("SSK Voice Assistant Loaded (Real API)");
    initSpeechRecognition();

    // Initialize TTS voices (sometimes they load async)
    window.speechSynthesis.onvoiceschanged = () => {
        console.log("TTS Voices loaded");
    };
});
