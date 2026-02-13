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

function updateVoiceStatus(state, transcript = "") {
    const statusEl = document.getElementById('voiceStatus');
    const textEl = document.getElementById('voiceStatusText');
    const transcriptEl = document.getElementById('voiceTranscript');
    if (!statusEl || !textEl || !transcriptEl) return;

    statusEl.classList.remove('listening', 'error');
    if (state === 'listening') statusEl.classList.add('listening');
    if (state === 'error') statusEl.classList.add('error');

    textEl.textContent = `Voice: ${state}`;
    transcriptEl.textContent = transcript ? `Heard: "${transcript}"` : '';
}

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
            updateVoiceStatus('listening');
        };

        recognition.onend = () => {
            isListening = false;
            console.log("Voice recognition ended.");
            updateVoiceStatus('idle');
        };

        recognition.onresult = (event) => {
            const transcript = event.results[0][0].transcript;
            console.log("Recognized:", transcript);
            updateVoiceStatus('heard', transcript);
            handleVoiceCommand(transcript);
        };

        recognition.onerror = (event) => {
            console.error("Speech recognition error", event.error);
            alert("Could not recognize voice. Please try again.");
            updateVoiceStatus('error');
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

    // Special handling for "ambulance" on health page
    if (inputLower.includes("ambulance")) {
        if (window.location.pathname === '/health') {
            speakText("Finding nearest ambulance for you.");
            if (navigator.geolocation) {
                navigator.geolocation.getCurrentPosition(
                    (position) => {
                        const lat = position.coords.latitude;
                        const lng = position.coords.longitude;
                        fetch('/api/nearest_ambulance', {
                            method: 'POST',
                            headers: {'Content-Type': 'application/json'},
                            body: JSON.stringify({latitude: lat, longitude: lng})
                        })
                        .then(r => r.json())
                        .then(data => {
                            if (data.status === 'success') {
                                speakText(`Nearest ambulance found at ${data.name}, ${data.distance} away. Calling now.`);
                                dialHospital(data.phone);
                                if (window.showHospitalOnMap) {
                                    window.showHospitalOnMap(data.name, data.lat, data.lng);
                                }
                            } else {
                                speakText("Sorry, no ambulance available at the moment.");
                            }
                        })
                        .catch(e => {
                            console.error(e);
                            speakText("Could not find ambulance. Please try again.");
                        });
                    },
                    () => {
                        speakText("Please allow location access to find ambulances.");
                    }
                );
            }
            return;
        }
    }

    // Fill active inputs if any
    const activeInput = document.querySelector('input:focus, textarea:focus');
    if (activeInput) {
        activeInput.value = text;
        activeInput.dispatchEvent(new Event('input', { bubbles: true }));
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
    updateVoiceStatus('idle');

    // Initialize TTS voices (sometimes they load async)
    window.speechSynthesis.onvoiceschanged = () => {
        console.log("TTS Voices loaded");
    };
});
