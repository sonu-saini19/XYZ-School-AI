import { useState } from "react";
import "./App.css";

function App() {
  const [role, setRole] = useState("student");
  const [message, setMessage] = useState("");
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);
  const [isVoiceInput, setIsVoiceInput] = useState(false);
  const [isListening, setIsListening] = useState(false);
  const [isSpeaking, setIsSpeaking] = useState(false);
  const sendMessage = async () => {
    if (!message.trim() || loading) return;

    const userMessage = message;

    const wasVoiceInput = isVoiceInput;
    setIsVoiceInput(false);

    setMessage("");
    setLoading(true);

    try {
      const response = await fetch(`${import.meta.env.VITE_API_URL}/chat`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({
          message: userMessage,
          role: role,
          user_id: "STU001",
          language: language,
          history: messages
        })
      });

      const data = await response.json();
      console.log(data);
      if (!response.ok) {
        throw new Error(data.detail || "Request failed");
      }

      setMessages((prev) => [
  ...prev,
  { sender: "user", text: userMessage },
  { sender: "ai", text: data.response }
]);
      if (wasVoiceInput) {
        speakResponse(data.response);
      }

      

    } catch (error) {
      setMessages((prev) => [
        ...prev,
        {
          sender: "ai",
          text: "Sorry, I couldn't process your request."
        }
      ]);
    } finally {
      setLoading(false);
    }
  };

  const startListening = () => {
  const SpeechRecognition =
    window.SpeechRecognition || window.webkitSpeechRecognition;

  if (!SpeechRecognition) {
    alert("Speech recognition is not supported. Please use Google Chrome.");
    return;
  }

  const languageCodes = {
    English: "en-US",
    Hindi: "hi-IN",
    Tamil: "ta-IN",
    Telugu: "te-IN",
    Marathi: "mr-IN",
    Bengali: "bn-IN",
    Gujarati: "gu-IN",
    Punjabi: "pa-IN",
    Kannada: "kn-IN",
    Malayalam: "ml-IN",
    Urdu: "ur-IN"
  };

  const recognition = new SpeechRecognition();

  recognition.lang = languageCodes[language] || "en-US";
  recognition.interimResults = false;
  recognition.continuous = false;

  recognition.onstart = () => {
    console.log("Listening...");
    setIsListening(true);
  };

  recognition.onresult = (event) => {
    const transcript = event.results[0][0].transcript;
    console.log("Transcript:", transcript);

    setMessage(transcript);
    setIsVoiceInput(true);
  };

  recognition.onerror = (event) => {
    console.error("Speech recognition error:", event.error);

    if (event.error === "not-allowed") {
      alert("Microphone permission denied. Please allow microphone access.");
    } else {
      alert("Could not recognize your voice. Please try again.");
    }
  };

  recognition.onend = () => {
    console.log("Speech recognition ended.");
    setIsListening(false);
  };

  recognition.start();
};

const speakResponse = (text) => {
  if (!("speechSynthesis" in window)) {
    return;
  }

  const languageCodes = {
    English: "en-IN",
    Hindi: "hi-IN",
    Tamil: "ta-IN",
    Telugu: "te-IN",
    Marathi: "mr-IN",
    Bengali: "bn-IN",
    Gujarati: "gu-IN",
    Punjabi: "pa-IN",
    Kannada: "kn-IN",
    Malayalam: "ml-IN",
    Urdu: "ur-IN"
  };

  const langCode = languageCodes[language] || "en-IN";

  window.speechSynthesis.cancel();

  const speak = () => {
    setIsSpeaking(true);
    const voices = window.speechSynthesis.getVoices();
    console.table(
  voices.map((voice) => ({
    name: voice.name,
    lang: voice.lang
  }))
);

    const matchingVoice = voices.find(
      (voice) =>
        voice.lang.toLowerCase() === langCode.toLowerCase()
    ) || voices.find(
      (voice) =>
        voice.lang.toLowerCase().startsWith(
          langCode.split("-")[0].toLowerCase()
        )
    );

    const utterance = new SpeechSynthesisUtterance(text);

    utterance.lang = langCode;
    utterance.rate = 0.95;
    utterance.pitch = 1;
    utterance.onstart = () => {
  setIsSpeaking(true);
};

utterance.onend = () => {
  setIsSpeaking(false);
};

utterance.onerror = () => {
  setIsSpeaking(false);
};
    if (matchingVoice) {
      utterance.voice = matchingVoice;
    }

    window.speechSynthesis.speak(utterance);
  };

  if (window.speechSynthesis.getVoices().length === 0) {
    window.speechSynthesis.onvoiceschanged = speak;
  } else {
    speak();
  }
};
const [language, setLanguage] = useState("English");
  return (
    <div className="app">
      <div className="chat-container">

        <h1>XYZ School AI</h1>
        <div className="ai-avatar">
  <div
    className={`avatar-face ${
      isListening
        ? "listening"
        : isSpeaking
        ? "speaking"
        : ""
    }`}
  >
    🤖
  </div>

  <div className="avatar-status">
    {isListening
      ? "Listening..."
      : isSpeaking
      ? "Speaking..."
      : loading
      ? "Thinking..."
      : "AI Assistant"}
  </div>
</div>
        <select
  value={language}
  onChange={(e) => setLanguage(e.target.value)}
>
  <option value="English">English</option>
  <option value="Hindi">Hindi</option>
  <option value="Tamil">Tamil</option>
  <option value="Telugu">Telugu</option>
  <option value="Marathi">Marathi</option>
  <option value="Bengali">Bengali</option>
  <option value="Gujarati">Gujarati</option>
  <option value="Punjabi">Punjabi</option>
  <option value="Kannada">Kannada</option>
  <option value="Malayalam">Malayalam</option>
  <option value="Urdu">Urdu</option>
</select>

<select
  value={role}
  onChange={(e) => setRole(e.target.value)}
>
  <option value="student">Student</option>
  <option value="parent">Parent</option>
  <option value="teacher">Teacher</option>
  <option value="principal">Principal</option>
</select>
    
        <div className="chat-box">
          {messages.map((msg, index) => (
            <div
              key={index}
              className={`message ${msg.sender}`}
            >
              <strong>
                {msg.sender === "user" ? "You" : "AI"}
              </strong>

              <p>{msg.text}</p>
            </div>
          ))}

          {loading && (
            <div className="message ai">
              <strong>AI</strong>
              <p>Thinking...</p>
            </div>
          )}
        </div>

        <div className="input-area">
          <input
            value={message}
            onChange={(e) => setMessage(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === "Enter") sendMessage();
            }}
            placeholder="Ask your school assistant..."
          />
          <button
  onClick={startListening}
  className={isListening ? "mic active" : "mic"}
>
  {isListening ? "🔴" : "🎤"}
</button>
          <button
            onClick={sendMessage}
            disabled={loading}
          >
            Send
          </button>
        </div>

      </div>
    </div>
  );
}

export default App;