// ===== LawBuddy — Frontend Application =====

// --- DOM References ---
const dropZone = document.getElementById('drop-zone');
const fileInput = document.getElementById('file-input');
const uploadStatus = document.getElementById('upload-status');
const docListInner = document.getElementById('doc-list-inner');
const clearBtn = document.getElementById('clear-btn');
const queryInput = document.getElementById('query-input');
const askBtn = document.getElementById('ask-btn');
const answerSection = document.getElementById('answer-section');
const answerText = document.getElementById('answer-text');
const transparencyPanel = document.getElementById('transparency-panel');
const chunksList = document.getElementById('chunks-list');
const pipelineLogEl = document.getElementById('pipeline-log');
const promptText = document.getElementById('prompt-text');
const uploadLogPanel = document.getElementById('upload-log-panel');
const uploadPipelineLog = document.getElementById('upload-pipeline-log');
const pipelineFlow = document.getElementById('pipeline-flow');
const toastContainer = document.getElementById('toast-container');
const historyList = document.getElementById('history-list');
const indexStats = document.getElementById('index-stats');

// --- Toast Notifications ---
function showToast(message, type = 'info', duration = 4000) {
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    const icons = { success: '✓', error: '✗', info: 'ℹ' };
    toast.innerHTML = `<span style="font-weight:600">${icons[type] || 'ℹ'}</span> ${escapeHtml(message)}`;
    toastContainer.appendChild(toast);
    setTimeout(() => {
        toast.style.opacity = '0';
        toast.style.transform = 'translateX(100px)';
        toast.style.transition = '0.3s ease';
        setTimeout(() => toast.remove(), 300);
    }, duration);
}

// --- Health Check ---
async function checkHealth() {
    const dot = document.getElementById('api-dot');
    const statusText = document.getElementById('api-status-text');
    try {
        const res = await fetch('/api/health');
        const data = await res.json();
        if (data.gemini_configured) {
            dot.classList.remove('offline');
            statusText.textContent = 'Gemini Connected';
        } else {
            dot.classList.add('offline');
            statusText.textContent = 'API Key Missing';
        }
        document.getElementById('chunk-count').textContent = `${data.index_size} chunks indexed`;
    } catch {
        dot.classList.add('offline');
        statusText.textContent = 'Server Offline';
    }
}

// --- Query History (localStorage) ---
function getHistory() {
    try { return JSON.parse(localStorage.getItem('lawbuddy_history') || '[]'); }
    catch { return []; }
}

function addHistory(question) {
    const history = getHistory();
    history.unshift({ q: question, time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }) });
    if (history.length > 20) history.pop();
    localStorage.setItem('lawbuddy_history', JSON.stringify(history));
    renderHistory();
}

function renderHistory() {
    const history = getHistory();
    if (history.length === 0) {
        historyList.innerHTML = '<div class="empty-state"><p>Your queries will appear here.</p></div>';
        return;
    }
    historyList.innerHTML = history.map(h =>
        `<div class="history-item" onclick="replayQuery(this)" data-query="${escapeAttr(h.q)}">
            <span class="q-icon">→</span>
            <span class="q-text">${escapeHtml(h.q)}</span>
            <span class="q-time">${h.time}</span>
        </div>`
    ).join('');
}

function replayQuery(el) {
    queryInput.value = el.dataset.query;
    queryInput.focus();
}

// --- Pipeline Flow Animation ---
const stageMap = {
    'File Upload': 'stage-upload',
    'Text Extraction': 'stage-extract',
    'Chunking': 'stage-chunk',
    'Embedding & Indexing': 'stage-embed',
    'Vector Retrieval': 'stage-retrieve',
    'Answer Generation': 'stage-generate'
};

function resetPipeline() {
    document.querySelectorAll('.pipeline-stage').forEach(s => {
        s.classList.remove('active', 'done');
        s.querySelector('.stage-time').textContent = '';
    });
}

function activateStage(stageName) {
    const id = stageMap[stageName];
    if (!id) return;
    const el = document.getElementById(id);
    if (el) {
        el.classList.remove('done');
        el.classList.add('active');
    }
}

function completeStage(stageName, durationMs) {
    const id = stageMap[stageName];
    if (!id) return;
    const el = document.getElementById(id);
    if (el) {
        el.classList.remove('active');
        el.classList.add('done');
        const timeEl = el.querySelector('.stage-time');
        if (timeEl && durationMs !== undefined) {
            timeEl.textContent = durationMs >= 1000 ? `${(durationMs / 1000).toFixed(1)}s` : `${durationMs}ms`;
        }
    }
}

function showPipelineForUpload(log) {
    pipelineFlow.style.display = 'flex';
    resetPipeline();
    if (log && log.stages) {
        log.stages.forEach(s => {
            const duration = s.detail?.duration_ms;
            completeStage(s.stage, duration);
        });
    }
}

function showPipelineForQuery(log) {
    pipelineFlow.style.display = 'flex';
    resetPipeline();
    if (log && log.stages) {
        log.stages.forEach(s => {
            const duration = s.detail?.duration_ms;
            completeStage(s.stage, duration);
        });
    }
}

// --- Drag and Drop ---
dropZone.addEventListener('dragover', e => { e.preventDefault(); dropZone.classList.add('drag-over'); });
dropZone.addEventListener('dragleave', () => dropZone.classList.remove('drag-over'));
dropZone.addEventListener('drop', e => {
    e.preventDefault();
    dropZone.classList.remove('drag-over');
    handleFiles(e.dataTransfer.files);
});
dropZone.addEventListener('click', () => {
    fileInput.click();
});
fileInput.addEventListener('change', (e) => {
    if (e.target.files.length > 0) {
        handleFiles(e.target.files);
        e.target.value = ''; // Reset value so same file can trigger 'change' again if needed
    }
});

// --- File Upload ---
async function handleFiles(files) {
    for (const file of files) {
        const item = document.createElement('div');
        item.className = 'upload-item loading';
        item.innerHTML = `<span class="spinner"></span> Processing ${escapeHtml(file.name)}...`;
        uploadStatus.appendChild(item);

        // Show pipeline flow during upload
        pipelineFlow.style.display = 'flex';
        resetPipeline();
        activateStage('File Upload');

        try {
            const form = new FormData();
            form.append('file', file);
            const res = await fetch('/api/upload', { method: 'POST', body: form });
            const data = await res.json();

            if (!res.ok) throw new Error(data.detail || 'Upload failed');

            item.className = 'upload-item success';
            item.textContent = `✓ ${file.name} — ${data.chunks_created} chunks indexed`;

            // Animate pipeline stages
            showPipelineForUpload(data.pipeline_log);

            // Show processing log
            uploadLogPanel.style.display = 'block';
            uploadPipelineLog.textContent = JSON.stringify(data.pipeline_log, null, 2);

            showToast(`${file.name} processed — ${data.chunks_created} chunks indexed`, 'success');
        } catch (err) {
            item.className = 'upload-item error';
            item.textContent = `✗ ${file.name} — ${err.message}`;
            showToast(`Failed to upload ${file.name}: ${err.message}`, 'error');
        }
    }
    refreshDocList();
    checkHealth();
}

// --- Document List ---
async function refreshDocList() {
    try {
        const res = await fetch('/api/documents');
        const data = await res.json();

        if (data.documents.length === 0) {
            docListInner.innerHTML = '<em>No documents uploaded yet.</em>';
            clearBtn.style.display = 'none';
            indexStats.style.display = 'none';
            return;
        }

        const typeIcons = { '.pdf': '📕', '.txt': '📄', '.csv': '📊', '.xlsx': '📗', '.xls': '📗' };

        docListInner.innerHTML = data.documents.map(d => {
            const icon = typeIcons[d.type] || '📄';
            return `<div class="doc-entry">
                <span class="doc-icon">${icon}</span>
                <span class="name">${escapeHtml(d.name)}</span>
                <span class="meta">
                    <span class="doc-type-badge">${d.type.replace('.', '')}</span>
                    <span>${formatSize(d.size)}</span>
                </span>
            </div>`;
        }).join('');

        clearBtn.style.display = 'block';

        // Update stats
        if (data.index_stats) {
            indexStats.style.display = 'grid';
            document.getElementById('stat-chunks').textContent = data.index_stats.total_chunks;
            document.getElementById('stat-dim').textContent = data.index_stats.embedding_dim;
        }
    } catch (e) {
        console.error(e);
    }
}

// --- Clear All ---
clearBtn.addEventListener('click', async () => {
    if (!confirm('Remove all documents and clear the vector index?')) return;
    await fetch('/api/documents', { method: 'DELETE' });
    uploadStatus.innerHTML = '';
    uploadLogPanel.style.display = 'none';
    transparencyPanel.style.display = 'none';
    answerSection.style.display = 'none';
    pipelineFlow.style.display = 'none';
    refreshDocList();
    checkHealth();
    showToast('All documents cleared', 'info');
});

// --- Query ---
askBtn.addEventListener('click', submitQuery);
queryInput.addEventListener('keydown', e => {
    if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); submitQuery(); }
});

async function submitQuery() {
    const q = queryInput.value.trim();
    if (!q) return;

    askBtn.disabled = true;
    askBtn.innerHTML = '<span class="spinner"></span> <span>Searching...</span>';

    answerSection.style.display = 'block';
    answerText.innerHTML = '<div style="display:flex;align-items:center;gap:0.5rem;color:var(--text-muted)"><span class="spinner"></span> Retrieving relevant chunks and generating answer...</div>';
    transparencyPanel.style.display = 'none';

    // Show pipeline flow
    pipelineFlow.style.display = 'flex';
    resetPipeline();
    activateStage('Vector Retrieval');

    try {
        const res = await fetch('/api/query', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ question: q })
        });
        const data = await res.json();
        if (!res.ok) throw new Error(data.detail || 'Query failed');

        // Render answer with basic markdown
        answerText.innerHTML = renderMarkdown(data.answer);

        // Animate pipeline
        showPipelineForQuery(data.pipeline_log);

        // Show transparency panel
        transparencyPanel.style.display = 'block';
        renderChunks(data.retrieved_chunks);
        pipelineLogEl.textContent = JSON.stringify(data.pipeline_log, null, 2);

        // Show the full prompt
        const genStage = data.pipeline_log.stages.find(s => s.stage === 'Answer Generation');
        promptText.textContent = genStage ? genStage.detail.full_prompt : 'N/A';

        // Save to history
        addHistory(q);

        // Scroll to answer
        answerSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
    } catch (err) {
        answerText.innerHTML = `<div style="color:var(--danger)">Error: ${escapeHtml(err.message)}</div>`;
        showToast(err.message, 'error');
    } finally {
        askBtn.disabled = false;
        askBtn.innerHTML = '<span>Ask</span><span>→</span>';
    }
}

// --- Render Retrieved Chunks ---
function renderChunks(chunks) {
    chunksList.innerHTML = chunks.map((c, i) => {
        const pct = Math.round(c.score * 100);
        return `<div class="chunk-card">
            <div class="chunk-header">
                <div class="chunk-source">
                    <span class="src-icon">📄</span>
                    <span>Chunk ${i + 1} — ${escapeHtml(c.source)}, Page ${c.page}</span>
                </div>
                <div class="chunk-score-wrap">
                    <div class="score-bar-bg">
                        <div class="score-bar-fill" style="width:${pct}%"></div>
                    </div>
                    <span class="chunk-score-value">${(c.score * 100).toFixed(1)}%</span>
                </div>
            </div>
            <div class="chunk-text">${escapeHtml(c.text)}</div>
            <div class="chunk-meta">
                <span class="chunk-meta-item">📑 Index: ${c.chunk_index}</span>
            </div>
        </div>`;
    }).join('');
}

// --- Tabs ---
document.querySelectorAll('.tab').forEach(tab => {
    tab.addEventListener('click', () => {
        document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
        document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));
        tab.classList.add('active');
        document.getElementById(tab.dataset.tab).classList.add('active');
    });
});

// --- Basic Markdown Renderer ---
function renderMarkdown(text) {
    let html = escapeHtml(text);
    // Bold
    html = html.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
    // Italic
    html = html.replace(/\*(.*?)\*/g, '<em>$1</em>');
    // Inline code
    html = html.replace(/`(.*?)`/g, '<code style="background:rgba(108,140,255,0.1);padding:0.1rem 0.3rem;border-radius:3px;font-family:JetBrains Mono,monospace;font-size:0.82em;color:var(--accent)">$1</code>');
    // Headers (## and ###)
    html = html.replace(/^### (.+)$/gm, '<div style="font-weight:600;font-size:0.95rem;margin-top:0.75rem;margin-bottom:0.25rem;color:var(--text-primary)">$1</div>');
    html = html.replace(/^## (.+)$/gm, '<div style="font-weight:700;font-size:1rem;margin-top:1rem;margin-bottom:0.3rem;color:var(--text-primary)">$1</div>');
    // Bullet points
    html = html.replace(/^[-•] (.+)$/gm, '<div style="padding-left:1rem;position:relative;margin:0.15rem 0"><span style="position:absolute;left:0;color:var(--accent)">•</span>$1</div>');
    // Source citations
    html = html.replace(/\[Source: ([^\]]+)\]/g, '<span style="background:rgba(108,140,255,0.12);color:var(--accent);padding:0.1rem 0.4rem;border-radius:4px;font-size:0.78em;font-weight:500">[Source: $1]</span>');
    return html;
}

// --- Utilities ---
function formatSize(bytes) {
    if (bytes < 1024) return bytes + ' B';
    if (bytes < 1048576) return (bytes / 1024).toFixed(1) + ' KB';
    return (bytes / 1048576).toFixed(1) + ' MB';
}

function escapeHtml(str) {
    const d = document.createElement('div');
    d.textContent = str;
    return d.innerHTML;
}

function escapeAttr(str) {
    return str.replace(/"/g, '&quot;').replace(/'/g, '&#39;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
}

// --- Init ---
checkHealth();
refreshDocList();
renderHistory();
