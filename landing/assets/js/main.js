const API_BASE = "https://rastreiacancer.com.br/api/v1";

const state = {
  token: localStorage.getItem("c4c_prod_token") || null,
  mediaRecorder: null,
  recordedChunks: [],
  recordedBlob: null,
};

const registerForm = document.getElementById("register-form");
const loginForm = document.getElementById("login-form");
const chatForm = document.getElementById("chat-form");
const registerFeedback = document.getElementById("register-feedback");
const loginFeedback = document.getElementById("login-feedback");
const chatFeedback = document.getElementById("chat-feedback");
const authStatus = document.getElementById("auth-status");
const chatTrigger = document.getElementById("chat-trigger");
const heroChatBtn = document.getElementById("hero-chat-btn");
const loginModalEl = document.getElementById("loginModal");
const registerModalEl = document.getElementById("registerModal");
const chatModalEl = document.getElementById("chatModal");
const chatLog = document.getElementById("chat-log");
const startRecordingBtn = document.getElementById("voice-start");
const stopRecordingBtn = document.getElementById("voice-stop");
const sendRecordingBtn = document.getElementById("voice-send");

function setFeedback(element, message, type = "info") {
  if (!element) return;
  element.textContent = message;
  element.className = `alert alert-${type}`;
  if (!message) {
    element.classList.add("d-none");
  } else {
    element.classList.remove("d-none");
  }
}

function showModalElement(element) {
  if (!element || typeof bootstrap === "undefined") {
    return;
  }
  const modalInstance = bootstrap.Modal.getOrCreateInstance(element);
  modalInstance.show();
}

function hideModalElement(element) {
  if (!element || typeof bootstrap === "undefined") {
    return;
  }
  const modalInstance = bootstrap.Modal.getInstance(element);
  if (modalInstance) {
    modalInstance.hide();
  }
}

function setThinkingState(isThinking) {
  if (!chatFeedback) return;
  if (isThinking) {
    chatFeedback.classList.remove("d-none");
    chatFeedback.className = "alert alert-info thinking";
    chatFeedback.innerHTML = 'Pensando<span class="thinking-dots"></span>';
  } else {
    if (chatFeedback.classList.contains("thinking")) {
      chatFeedback.classList.remove("thinking");
      if (chatFeedback.textContent.trim().toLowerCase() === "pensando") {
        chatFeedback.className = "alert alert-info d-none";
        chatFeedback.innerHTML = "";
      }
    }
  }
}

function toggleChatAccess() {
  if (chatTrigger) {
    if (state.token) {
      chatTrigger.classList.remove("d-none");
      chatTrigger.removeAttribute("disabled");
    } else {
      chatTrigger.classList.add("d-none");
      chatTrigger.setAttribute("disabled", "disabled");
    }
  }
}

function openChatModal() {
  if (!state.token) {
    showModalElement(loginModalEl);
    return;
  }
  if (chatFeedback) {
    chatFeedback.innerHTML = "";
    chatFeedback.className = "alert alert-info d-none";
  }
  showModalElement(chatModalEl);
}

if (chatTrigger) {
  chatTrigger.addEventListener("click", (event) => {
    event.preventDefault();
    openChatModal();
  });
}

if (heroChatBtn) {
  heroChatBtn.addEventListener("click", (event) => {
    event.preventDefault();
    openChatModal();
  });
}

function updateAuthStatus() {
  if (!authStatus) return;
  if (state.token) {
    authStatus.textContent = "Conectado";
    authStatus.className = "badge bg-success";
  } else {
    authStatus.textContent = "Desconectado";
    authStatus.className = "badge bg-secondary";
  }
  toggleChatAccess();
}

function appendMessage(role, text, extra = null) {
  if (!chatLog) return;
  const wrapper = document.createElement("div");
  wrapper.classList.add("message");
  wrapper.innerHTML = `<strong class="${role === "user" ? "message-user" : "message-assistant"}">${role === "user" ? "Voce" : "Assistente"}</strong><br>${text}`;
  if (extra) {
    wrapper.appendChild(extra);
  }
  chatLog.appendChild(wrapper);
  chatLog.scrollTop = chatLog.scrollHeight;
}

async function apiRequest(path, options = {}) {
  const config = {
    headers: {
      "Content-Type": "application/json",
    },
    ...options,
  };

  if (state.token) {
    config.headers = config.headers || {};
    config.headers.Authorization = `Bearer ${state.token}`;
  }

  const response = await fetch(`${API_BASE}${path}`, config);
  const contentType = response.headers.get("Content-Type") || "";
  let payload = null;

  if (contentType.includes("application/json")) {
    payload = await response.json();
  } else {
    payload = await response.text();
  }

  if (!response.ok) {
    const errorMessage = typeof payload === "string" ? payload : (payload?.detail || JSON.stringify(payload));
    throw new Error(errorMessage);
  }

  return payload;
}

if (registerForm) {
  registerForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    setFeedback(registerFeedback, "Cadastrando...", "info");

    const formData = new FormData(registerForm);
    const payload = {};
    formData.forEach((value, key) => {
      if (!value) return;
      if (key === "age") {
        const ageNumber = Number(value);
        if (!Number.isNaN(ageNumber)) {
          payload[key] = ageNumber;
        }
      } else {
        payload[key] = value;
      }
    });

    try {
      await apiRequest("/auth/register", {
        method: "POST",
        body: JSON.stringify(payload),
      });
      setFeedback(registerFeedback, "Conta criada! Agora faça login para usar o agente.", "success");
      registerForm.reset();
      hideModalElement(registerModalEl);
      if (loginFeedback) {
        setFeedback(loginFeedback, "Conta criada! Entre com seu e-mail e senha.", "info");
      }
      showModalElement(loginModalEl);
    } catch (error) {
      const message = error.message || "Não foi possível cadastrar.";
      setFeedback(registerFeedback, `Falha no cadastro: ${message}`, "danger");
    }
  });
}

if (loginForm) {
  loginForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    setFeedback(loginFeedback, "Autenticando...", "info");

    const formData = new FormData(loginForm);
    const params = new URLSearchParams();
    params.set("username", formData.get("email"));
    params.set("password", formData.get("password"));

    try {
      const response = await fetch(`${API_BASE}/auth/login`, {
        method: "POST",
        headers: { "Content-Type": "application/x-www-form-urlencoded" },
        body: params.toString(),
      });
      const data = await response.json();
      if (!response.ok) {
        throw new Error(data?.detail || "Nao foi possivel autenticar.");
      }
      state.token = data.access_token;
      localStorage.setItem("c4c_prod_token", state.token);
      updateAuthStatus();
      setFeedback(loginFeedback, "", "info");
      loginForm.reset();
      hideModalElement(loginModalEl);
      openChatModal();
    } catch (error) {
      setFeedback(loginFeedback, `Falha no login: ${error.message}`, "danger");
    }
  });
}

if (chatForm) {
  chatForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    if (!state.token) {
      setFeedback(chatFeedback, "Realize login antes de conversar com o assistente.", "warning");
      return;
    }
    const messageInput = document.getElementById("chat-message");
    const question = messageInput.value.trim();
    if (!question) {
      setFeedback(chatFeedback, "Digite sua pergunta.", "warning");
      return;
    }

    appendMessage("user", question);
    setThinkingState(true);

    try {
      const data = await apiRequest("/rag/query", {
        method: "POST",
        body: JSON.stringify({ query: question }),
      });
      let answerText = data.answer || "Sem resposta.";
      if (data.context && data.context.length > 0) {
        answerText += "\n\nContexto usado:\n" + data.context.map((item) => `- ${item.title} (score: ${item.score.toFixed(2)})`).join("\n");
      }
      appendMessage("assistant", answerText.replace(/\n/g, "<br>").replace(/\*/g, ""));
      setThinkingState(false); setFeedback(chatFeedback, "Resposta recebida.", "success");
      messageInput.value = "";
    } catch (error) {
      setThinkingState(false);
      setFeedback(chatFeedback, `Erro ao consultar: ${error.message}`, "danger");
    }
  });
}

async function setupMediaRecorder() {
  if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
    throw new Error("Captura de audio nao suportada neste navegador.");
  }
  const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
  state.mediaRecorder = new MediaRecorder(stream);
  state.recordedChunks = [];

  state.mediaRecorder.ondataavailable = (event) => {
    if (event.data.size > 0) {
      state.recordedChunks.push(event.data);
    }
  };

  state.mediaRecorder.onstop = () => {
    stream.getTracks().forEach((track) => track.stop());
    state.recordedBlob = new Blob(state.recordedChunks, { type: "audio/webm" });
    setFeedback(chatFeedback, "Gravacao concluida. Clique em enviar para consultar o assistente.", "info");
    sendRecordingBtn.removeAttribute("disabled");
  };
}

if (startRecordingBtn) {
  startRecordingBtn.addEventListener("click", async () => {
    if (!state.token) {
      setFeedback(chatFeedback, "Realize login antes de gravar audio.", "warning");
      return;
    }
    try {
      await setupMediaRecorder();
      state.mediaRecorder.start();
      setFeedback(chatFeedback, "Gravando...", "info");
      startRecordingBtn.setAttribute("disabled", "disabled");
      stopRecordingBtn.removeAttribute("disabled");
      sendRecordingBtn.setAttribute("disabled", "disabled");
    } catch (error) {
      setFeedback(chatFeedback, `Nao foi possivel iniciar a gravacao: ${error.message}`, "danger");
    }
  });
}

if (stopRecordingBtn) {
  stopRecordingBtn.addEventListener("click", () => {
    if (state.mediaRecorder && state.mediaRecorder.state !== "inactive") {
      state.mediaRecorder.stop();
      stopRecordingBtn.setAttribute("disabled", "disabled");
      startRecordingBtn.removeAttribute("disabled");
    }
  });
}

if (sendRecordingBtn) {
  sendRecordingBtn.addEventListener("click", async () => {
    if (!state.token) {
      setFeedback(chatFeedback, "Realize login antes de enviar audio.", "warning");
      return;
    }
    if (!state.recordedBlob) {
      setFeedback(chatFeedback, "Nenhuma gravacao disponivel.", "warning");
      return;
    }

    const formData = new FormData();
    formData.append("audio", state.recordedBlob, "voz.webm");

    setThinkingState(true);

    try {
      const response = await fetch(`${API_BASE}/rag/voice`, {
        method: "POST",
        headers: {
          Authorization: `Bearer ${state.token}`,
        },
        body: formData,
      });
      const data = await response.json();
      if (!response.ok) {
        throw new Error(data?.detail || "Erro ao processar audio.");
      }

      if (data.transcript) {
        appendMessage("user", `[Audio] ${data.transcript}`);
      }

      let answerText = data.answer || "Sem resposta.";
      if (data.context && data.context.length > 0) {
        answerText += "\n\nContexto usado:\n" + data.context.map((item) => `- ${item.title} (score: ${item.score.toFixed(2)})`).join("\n");
      }

      let audioElement = null;
      if (data.audio_base64) {
        const binary = atob(data.audio_base64);
        const buffer = new Uint8Array(binary.length);
        for (let i = 0; i < binary.length; i += 1) {
          buffer[i] = binary.charCodeAt(i);
        }
        const audioBlob = new Blob([buffer], { type: data.audio_content_type || "audio/mpeg" });
        const audioUrl = URL.createObjectURL(audioBlob);
        audioElement = document.createElement("audio");
        audioElement.controls = true;
        audioElement.src = audioUrl;
      }

      appendMessage("assistant", answerText.replace(/\n/g, "<br>").replace(/\*/g, ""), audioElement);
      setThinkingState(false);
      setFeedback(chatFeedback, "Resposta de audio recebida.", "success");
      state.recordedBlob = null;
      sendRecordingBtn.setAttribute("disabled", "disabled");
    } catch (error) {
      setThinkingState(false);
      setFeedback(chatFeedback, `Erro ao enviar audio: ${error.message}`, "danger");
    }
  });
}

updateAuthStatus();
toggleChatAccess();

if (window.AOS) {
  AOS.init({
    duration: 700,
    once: true,
  });
}
