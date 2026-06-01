document.addEventListener('DOMContentLoaded', () => {
    const chatForm       = document.getElementById('chat-form');
    const userInput      = document.getElementById('user-input');
    const chatMessages   = document.getElementById('chat-messages');
    const loadingState   = document.getElementById('loading-state');
    const loadingText    = document.getElementById('loading-text');
    const personaBtns    = document.querySelectorAll('.persona-btn');
    const sendBtn        = document.getElementById('send-btn');
    const newChatBtn     = document.getElementById('new-chat-btn');
    const newChatSideBtn = document.getElementById('new-chat-sidebar-btn');
    const sessionList    = document.getElementById('session-list');

    let currentPersona = 'krishna';
    let currentSessionId = null;

    const personaLoading = {
        krishna: 'Krishna is contemplating your words...',
        karna:   'Karna is reflecting upon your question...',
        default: 'The Scholar is consulting the ancient texts...'
    };
    const personaEmoji = { krishna: '🕉️', karna: '🏹', default: '📜' };

    initParticles();
    showWelcome();
    loadSessions();

    // ── Persona buttons ──
    personaBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            personaBtns.forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            currentPersona = btn.dataset.persona;
        });
    });

    // ── New chat ──
    function startNewChat() {
        currentSessionId = null;
        document.querySelectorAll('.session-item').forEach(i => i.classList.remove('active'));
        showWelcome();
        userInput.focus();
    }
    newChatBtn.addEventListener('click', startNewChat);
    newChatSideBtn.addEventListener('click', startNewChat);

    // ── Send message ──
    chatForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const query = userInput.value.trim();
        if (!query) return;

        // If welcome screen is showing, replace with chat area
        const welcome = chatMessages.querySelector('.welcome-screen');
        if (welcome) chatMessages.removeChild(welcome);

        addMessage(query, 'user');
        userInput.value = '';
        showLoading(true);

        try {
            const res = await fetch('/chat', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ query, session_id: currentSessionId, character: currentPersona }),
            });
            if (!res.ok) throw new Error('Request failed');
            const data = await res.json();

            currentSessionId = data.session_id;
            addMessage(data.answer, 'bot');
            await loadSessions();
            highlightActiveSession(currentSessionId);
        } catch (err) {
            addMessage("I apologize, seeker. The divine connection was interrupted. Please try again.", 'bot');
            console.error(err);
        } finally {
            showLoading(false);
        }
    });

    // ── Load sidebar sessions ──
    async function loadSessions() {
        try {
            const res = await fetch('/sessions');
            const sessions = await res.json();
            renderSessions(sessions);
        } catch (e) { console.error('Failed to load sessions', e); }
    }

    function renderSessions(sessions) {
        if (!sessions || sessions.length === 0) {
            sessionList.innerHTML = '<div class="no-sessions">No chats yet.<br>Start a new conversation!</div>';
            return;
        }
        sessionList.innerHTML = '';
        sessions.forEach(s => {
            const item = document.createElement('div');
            item.className = 'session-item';
            item.dataset.sessionId = s.session_id;
            if (s.session_id === currentSessionId) item.classList.add('active');

            item.innerHTML = `
                <div class="session-item-content">
                    <div class="session-title">${escapeHtml(s.title)}</div>
                    <div class="session-time">${s.message_count} message${s.message_count !== 1 ? 's' : ''} · ${s.created_at}</div>
                </div>
                <button class="session-delete-btn" title="Delete chat">✕</button>
            `;

            item.addEventListener('click', (e) => {
                if (e.target.classList.contains('session-delete-btn')) return;
                loadSession(s.session_id);
            });

            item.querySelector('.session-delete-btn').addEventListener('click', async (e) => {
                e.stopPropagation();
                await deleteSession(s.session_id);
            });

            sessionList.appendChild(item);
        });
    }

    function highlightActiveSession(sessionId) {
        document.querySelectorAll('.session-item').forEach(i => {
            i.classList.toggle('active', i.dataset.sessionId === sessionId);
        });
    }

    // ── Load a past session ──
    async function loadSession(sessionId) {
        try {
            const res = await fetch(`/sessions/${sessionId}/messages`);
            if (!res.ok) return;
            const data = await res.json();
            currentSessionId = sessionId;
            chatMessages.innerHTML = '';
            data.messages.forEach(m => {
                addMessage(m.query, 'user');
                addMessage(m.answer, 'bot');
            });
            highlightActiveSession(sessionId);
        } catch (e) { console.error('Failed to load session', e); }
    }

    // ── Delete a session ──
    async function deleteSession(sessionId) {
        try {
            await fetch(`/sessions/${sessionId}`, { method: 'DELETE' });
            if (currentSessionId === sessionId) {
                currentSessionId = null;
                showWelcome();
            }
            await loadSessions();
        } catch (e) { console.error('Failed to delete session', e); }
    }

    // ── Render messages ──
    function addMessage(text, side) {
        const wrap = document.createElement('div');
        wrap.className = `message ${side}-message`;

        const avatar = document.createElement('div');
        avatar.className = `avatar ${side}-avatar`;
        avatar.textContent = side === 'user' ? '👤' : (personaEmoji[currentPersona] || '🕉️');

        const bubble = document.createElement('div');
        bubble.className = 'message-bubble';
        bubble.innerHTML = side === 'bot' ? formatAnswer(text) : escapeHtml(text);

        const meta = document.createElement('div');
        meta.className = 'message-meta';
        meta.textContent = nowTime();

        const inner = document.createElement('div');
        inner.style.cssText = 'display:flex;flex-direction:column;min-width:0;';
        inner.appendChild(bubble);
        inner.appendChild(meta);

        wrap.appendChild(avatar);
        wrap.appendChild(inner);
        chatMessages.appendChild(wrap);
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    function showWelcome() {
        chatMessages.innerHTML = `
            <div class="welcome-screen">
                <div class="big-emoji">🕉️</div>
                <p>Ask anything about the Mahabharat</p>
            </div>`;
    }

    function formatAnswer(text) {
        const paras = text.split(/\n{2,}/);
        if (paras.length > 1) return paras.map(p => `<p>${p.replace(/\n/g,'<br>')}</p>`).join('');
        return `<p>${text.replace(/\n/g,'<br>')}</p>`;
    }

    function escapeHtml(t) {
        return t.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
    }

    function nowTime() {
        return new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    }

    function showLoading(show) {
        loadingState.style.display = show ? 'flex' : 'none';
        loadingText.textContent = personaLoading[currentPersona];
        sendBtn.disabled = show;
    }

    function initParticles() {
        const container = document.getElementById('particles');
        for (let i = 0; i < 30; i++) {
            const p = document.createElement('div');
            p.className = 'particle';
            const size = Math.random() * 3 + 1;
            p.style.cssText = `width:${size}px;height:${size}px;left:${Math.random()*100}%;animation-delay:${Math.random()*20}s;animation-duration:${Math.random()*12+12}s;`;
            container.appendChild(p);
        }
    }
});
