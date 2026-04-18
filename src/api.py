from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from rag_pipeline import build_rag_chain

app = FastAPI()


class Query(BaseModel):
    question: str


_chain = None


def get_chain():
    global _chain
    if _chain is None:
        _chain = build_rag_chain()
    return _chain


@app.on_event("startup")
async def preload_chain():
    """启动时预先构建/加载向量库，避免首个请求等待。"""
    get_chain()


@app.post("/query")
async def query(q: Query):
    chain = get_chain()
    res = chain.invoke({"question": q.question})
    return {"answer": res.content}


@app.on_event("startup")
async def preload_chain():
    # 启动时预先构建/加载向量库，避免首次提问等待
    get_chain()
    print("RAG 链初始化完成")


@app.get("/", response_class=HTMLResponse)
async def index():
    # 前端简易页面，左侧对话列表 + 中部对话框
    return """
    <!DOCTYPE html>
    <html lang="zh">
    <head>
        <meta charset="UTF-8" />
        <title>基于大语言模型的高校人才供需适配系统</title>
        <style>
            :root {
                color-scheme: light;
                --bg: #f4f6fb;
                --card: #ffffff;
                --primary: #2f54eb;
                --text: #111827;
                --muted: #6b7280;
                --border: #e5e7eb;
                --shadow: 0 16px 40px rgba(0, 0, 0, 0.08);
            }
            * { box-sizing: border-box; }
            html, body {
                height: 100%;
            }
            body {
                margin: 0;
                font-family: "Inter", "SF Pro Display", "Helvetica Neue", Arial, sans-serif;
                background: linear-gradient(135deg, #eef2ff, #f7f8fb);
                min-height: 100vh;
                color: var(--text);
                display: flex;
                flex-direction: column;
            }
            header {
                padding: 24px 32px 12px;
                text-align: center;
            }
            h1 {
                margin: 0;
                font-size: 24px;
                letter-spacing: 0.4px;
            }
            p.sub {
                margin: 6px 0 0;
                color: var(--muted);
                font-size: 14px;
            }
            .layout {
                flex: 1;
                display: grid;
                grid-template-columns: 280px 1fr;
                gap: 16px;
                padding: 0 20px 24px;
                max-width: 1200px;
                width: 100%;
                margin: 0 auto;
                height: calc(100vh - 140px);
                overflow: hidden;
            }
            .sidebar {
                background: var(--card);
                border: 1px solid var(--border);
                border-radius: 18px;
                box-shadow: var(--shadow);
                padding: 16px 16px 12px;
                display: flex;
                flex-direction: column;
                min-height: 520px;
                height: 100%;
                max-height: 100%;
            }
            .sidebar h3 {
                margin: 4px 0 12px;
                font-size: 16px;
            }
            .sidebar-actions {
                display: flex;
                justify-content: center;
                margin-bottom: 10px;
            }
            .sidebar button {
                padding: 10px 20px;
                min-width: 180px;
                box-shadow: 0 8px 16px rgba(47, 84, 235, 0.16);
            }
            .session-list {
                flex: 1;
                min-height: 0;
                overflow-y: auto;
                display: flex;
                flex-direction: column-reverse; /* 底部开始堆叠，滚动正常 */
                gap: 8px;
                padding-right: 4px;
                max-height: calc(100% - 56px); /* 留出按钮和标题空间，列表超出则滚动 */
            }
            .session {
                padding: 10px 12px;
                border: 1px solid var(--border);
                border-radius: 12px;
                cursor: pointer;
                transition: all 0.15s ease;
                background: #fafbff;
                min-height: 64px;
                height: 64px;
                display: flex;
                flex-direction: column;
                justify-content: center;
            }
            .session.active {
                border-color: var(--primary);
                background: #eef2ff;
                box-shadow: 0 8px 18px rgba(47, 84, 235, 0.12);
            }
            .session .title {
                font-weight: 600;
                font-size: 14px;
                color: var(--text);
                white-space: nowrap;
                overflow: hidden;
                text-overflow: ellipsis;
            }
            .session .time {
                color: var(--muted);
                font-size: 12px;
                margin-top: 4px;
            }
            .main {
                background: var(--card);
                border: 1px solid var(--border);
                border-radius: 18px;
                box-shadow: var(--shadow);
                padding: 18px;
                display: flex;
                flex-direction: column;
                min-height: 420px;
                height: 100%;
            }
            .prompt-top {
                font-size: 18px;
                font-weight: 700;
                margin-bottom: 12px;
                text-align: center;
                color: #1f2937;
            }
            .chat-box {
                flex: 1;
                border: 1px solid var(--border);
                border-radius: 12px;
                padding: 14px;
                background: #f9fafb;
                overflow-y: auto;
                min-height: 200px;
                max-height: 340px;
                display: flex;
                flex-direction: column;
                gap: 8px;
            }
            .msg {
                margin-bottom: 14px;
                line-height: 1.6;
            }
            .msg .role {
                font-weight: 700;
                color: #374151;
            }
            .input-area {
                margin-top: 14px;
                display: flex;
                flex-direction: column;
                gap: 10px;
            }
            textarea {
                width: 100%;
                padding: 12px 14px;
                border: 1px solid var(--border);
                border-radius: 12px;
                resize: vertical;
                min-height: 110px;
                font-size: 15px;
                outline: none;
                transition: border-color 0.2s, box-shadow 0.2s;
            }
            textarea:focus {
                border-color: var(--primary);
                box-shadow: 0 0 0 3px rgba(47, 84, 235, 0.12);
            }
            .actions {
                display: flex;
                justify-content: space-between;
                align-items: center;
                gap: 12px;
            }
            button {
                padding: 10px 18px;
                border: none;
                border-radius: 12px;
                background: var(--primary);
                color: white;
                font-weight: 600;
                cursor: pointer;
                transition: transform 0.1s ease, box-shadow 0.2s ease, opacity 0.2s;
                box-shadow: 0 12px 24px rgba(47, 84, 235, 0.24);
                min-width: 96px;
            }
            button:hover { transform: translateY(-1px); }
            button:active { transform: translateY(0); opacity: 0.9; }
            .status {
                display: inline-flex;
                align-items: center;
                gap: 6px;
                font-size: 14px;
                color: var(--muted);
            }
            .dot {
                width: 10px;
                height: 10px;
                border-radius: 50%;
                background: #34d399;
                box-shadow: 0 0 0 6px rgba(52, 211, 153, 0.12);
            }
            footer {
                text-align: center;
                color: var(--muted);
                padding: 14px 0 20px;
                font-size: 13px;
            }
            @media (max-width: 960px) {
                .layout { grid-template-columns: 1fr; }
                .sidebar { order: 2; }
                .main { order: 1; }
            }
        </style>
    </head>
    <body>
        <header>
            <h1>基于大语言模型的高校人才供需适配系统</h1>
        </header>

        <div class="layout">
            <aside class="sidebar">
                <h3>对话记录</h3>
                <div class="sidebar-actions">
                    <button onclick="newSession()">新建对话</button>
                </div>
                <div id="session-list" class="session-list"></div>
            </aside>

            <section class="main">
                <div class="prompt-top">今天你有什么就业问题？</div>
                <div id="chat-box" class="chat-box">
                    <div class="msg"><span class="role">系统：</span>等待提问...</div>
                </div>
                <div class="input-area">
                    <textarea id="question" rows="3" placeholder="例：计算机学院的软件工程专业近三年就业趋势如何？"></textarea>
                    <div class="actions">
                        <div class="status"><span class="dot"></span><span id="status-text">就绪</span></div>
                        <div style="display:flex; gap:10px;">
                            <button onclick="ask()">发送</button>
                        </div>
                    </div>
                </div>
            </section>
        </div>

        <footer>LangChain + DeepSeek RAG · Demo</footer>

        <script>
            const sessions = [];
            let currentSession = null;

            function formatTime() {
                const d = new Date();
                const h = String(d.getHours()).padStart(2, '0');
                const m = String(d.getMinutes()).padStart(2, '0');
                return `${h}:${m}`;
            }

            function renderSessions() {
                const list = document.getElementById('session-list');
                list.innerHTML = '';
                sessions.forEach((s, idx) => {
                    const div = document.createElement('div');
                    div.className = 'session' + (idx === currentSession ? ' active' : '');
                    div.onclick = () => switchSession(idx);
                    div.innerHTML = `
                        <div class="title">${s.title || '未命名对话'}</div>
                        <div class="time">${s.time}</div>
                    `;
                    list.appendChild(div);
                });
                // 滚动到底部（column-reverse，scrollTop=0 为最新）
                list.scrollTop = 0;
            }

            function renderChat() {
                const box = document.getElementById('chat-box');
                box.innerHTML = '';
                if (currentSession === null || !sessions[currentSession].messages.length) {
                    box.innerHTML = '<div class="msg"><span class="role">系统：</span>等待提问...</div>';
                    return;
                }
                sessions[currentSession].messages.forEach(msg => {
                    const div = document.createElement('div');
                    div.className = 'msg';
                    div.innerHTML = `<span class="role">${msg.role}：</span>${msg.text}`;
                    box.appendChild(div);
                });
                box.scrollTop = box.scrollHeight;
            }

            function newSession() {
                sessions.push({
                    title: '新对话',
                    time: formatTime(),
                    messages: []
                });
                currentSession = sessions.length - 1;
                renderSessions();
                renderChat();
            }

            function switchSession(idx) {
                currentSession = idx;
                renderSessions();
                renderChat();
            }

            async function ask() {
                const q = document.getElementById('question').value.trim();
                if (!q) {
                    alert('请输入问题');
                    return;
                }
                // 发送后清空输入框
                document.getElementById('question').value = '';
                if (currentSession === null) {
                    newSession();
                }
                const status = document.getElementById('status-text');
                status.textContent = '生成中';

                // 记录提问
                const session = sessions[currentSession];
                session.title = q.slice(0, 18) || '新对话';
                session.time = formatTime();
                session.messages.push({ role: '我', text: q });
                renderSessions();
                renderChat();

                try {
                    const res = await fetch('/query', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ question: q })
                    });
                    if (!res.ok) throw new Error('请求失败: ' + res.status);
                    const data = await res.json();
                    const answer = data.answer || '无内容';
                    session.messages.push({ role: '助手', text: answer });
                    status.textContent = '完成';
                } catch (err) {
                    session.messages.push({ role: '系统', text: '出错：' + err.message });
                    status.textContent = '失败';
                }
                renderChat();
            }

            // 初始化一个对话
            newSession();
        </script>
    </body>
    </html>
    """

