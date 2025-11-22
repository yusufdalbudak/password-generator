document.addEventListener('DOMContentLoaded', () => {
    initTheme();
    setupEventListeners();
});

function setupEventListeners() {
    // Theme toggle
    document.getElementById('theme-toggle').addEventListener('click', toggleTheme);

    // Password Generator
    document.getElementById('generate-password-btn').addEventListener('click', generatePassword);

    // Passphrase Generator
    document.getElementById('generate-passphrase-btn').addEventListener('click', generatePassphrase);

    // Copy buttons (delegation)
    document.addEventListener('click', (e) => {
        if (e.target.closest('.copy-btn')) {
            const btn = e.target.closest('.copy-btn');
            const text = btn.dataset.clipboardText;
            copyToClipboard(text, btn);
        }
    });

    // Preset change
    const presetSelect = document.getElementById('preset');
    if (presetSelect) {
        presetSelect.addEventListener('change', handlePresetChange);
    }

    // History actions
    document.getElementById('clear-history').addEventListener('click', clearHistory);
    document.querySelectorAll('.dropdown-content a').forEach(link => {
        link.addEventListener('click', (e) => {
            e.preventDefault();
            exportHistory(e.target.dataset.format);
        });
    });

    // Load history on start
    renderHistory();
}

// Theme Management
function initTheme() {
    const savedTheme = localStorage.getItem('theme') || 'light';
    document.documentElement.setAttribute('data-theme', savedTheme);
    updateThemeIcon(savedTheme);
}

function toggleTheme() {
    const currentTheme = document.documentElement.getAttribute('data-theme');
    const newTheme = currentTheme === 'light' ? 'dark' : 'light';

    document.documentElement.setAttribute('data-theme', newTheme);
    localStorage.setItem('theme', newTheme);
    updateThemeIcon(newTheme);
}

function updateThemeIcon(theme) {
    const icon = document.querySelector('#theme-toggle i');
    if (theme === 'dark') {
        icon.className = 'fas fa-sun';
    } else {
        icon.className = 'fas fa-moon';
    }
}

// Password Generation
async function generatePassword() {
    const btn = document.getElementById('generate-password-btn');
    const originalText = btn.innerHTML;
    setLoading(btn, true);

    try {
        const length = parseInt(document.getElementById('length').value);
        const count = parseInt(document.getElementById('count').value);
        const preset = document.getElementById('preset').value;

        const request = {
            length: length,
            count: count,
            include_lowercase: document.getElementById('lowercase').checked,
            include_uppercase: document.getElementById('uppercase').checked,
            include_digits: document.getElementById('digits').checked,
            include_symbols: document.getElementById('symbols').checked,
            exclude_ambiguous: document.getElementById('exclude-ambiguous').checked,
            preset: preset || null
        };

        const response = await fetch('/api/password', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(request)
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Failed to generate password');
        }

        const data = await response.json();
        displayResults(data.passwords, data.analysis, 'password-results');
    } catch (error) {
        showError('password-results', error.message);
    } finally {
        setLoading(btn, false, originalText);
    }
}

// Passphrase Generation
async function generatePassphrase() {
    const btn = document.getElementById('generate-passphrase-btn');
    const originalText = btn.innerHTML;
    setLoading(btn, true);

    try {
        const request = {
            words: parseInt(document.getElementById('words').value),
            separator: document.getElementById('separator').value,
            capitalize: document.getElementById('capitalize').checked,
            count: parseInt(document.getElementById('phrase-count').value)
        };

        const response = await fetch('/api/passphrase', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(request)
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Failed to generate passphrase');
        }

        const data = await response.json();
        displayResults(data.passphrases, data.analysis, 'passphrase-results', true);
    } catch (error) {
        showError('passphrase-results', error.message);
    } finally {
        setLoading(btn, false, originalText);
    }
}

// UI Helpers
function setLoading(btn, isLoading, originalText) {
    if (isLoading) {
        btn.disabled = true;
        btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Generating...';
    } else {
        btn.disabled = false;
        btn.innerHTML = originalText;
    }
}

function displayResults(items, analysisList, containerId, isPassphrase = false) {
    const container = document.getElementById(containerId);
    container.innerHTML = '';

    items.forEach((item, index) => {
        const analysis = analysisList[index];
        const strengthClass = getStrengthClass(analysis.strength);
        const strengthColor = getStrengthColor(analysis.strength);

        const resultHtml = `
            <div class="password-display">
                <div class="password-text">${escapeHtml(item)}</div>
                <button class="copy-btn" data-clipboard-text="${escapeHtml(item)}" title="Copy to clipboard">
                    <i class="fas fa-copy"></i>
                </button>
            </div>
            
            <div class="strength-meter">
                <div class="strength-bar" style="width: ${getStrengthPercent(analysis.strength)}%; background-color: ${strengthColor}"></div>
            </div>
            
            <div class="strength-text">
                <span>
                    <span class="strength-badge" style="background-color: ${strengthColor}20; color: ${strengthColor}">
                        ${analysis.strength}
                    </span>
                </span>
                <span>${analysis.entropy.toFixed(1)} bits</span>
            </div>
            
            <div class="stats-grid">
                <div class="stat-item">
                    <span class="stat-value">${isPassphrase ? analysis.words : analysis.length}</span>
                    <span class="stat-label">${isPassphrase ? 'Words' : 'Chars'}</span>
                </div>
                <div class="stat-item">
                    <span class="stat-value">${isPassphrase ? 'N/A' : analysis.charset_size}</span>
                    <span class="stat-label">${isPassphrase ? 'Word List' : 'Charset'}</span>
                </div>
                <div class="stat-item">
                    <span class="stat-value">${analysis.entropy.toFixed(0)}</span>
                    <span class="stat-label">Entropy</span>
                </div>
            </div>
        `;

        const div = document.createElement('div');
        div.className = 'result-container';
        div.innerHTML = resultHtml;
        container.appendChild(div);

        // Add to history
        addToHistory(item, isPassphrase ? 'passphrase' : 'password', analysis.strength);
    });
}

function showError(containerId, message) {
    const container = document.getElementById(containerId);
    container.innerHTML = `
        <div style="color: var(--danger-color); padding: 1rem; background: rgba(239, 68, 68, 0.1); border-radius: var(--radius-md); text-align: center;">
            <i class="fas fa-exclamation-circle"></i> ${message}
        </div>
    `;
}

async function copyToClipboard(text, btn) {
    try {
        await navigator.clipboard.writeText(text);
        const originalIcon = btn.innerHTML;
        btn.innerHTML = '<i class="fas fa-check"></i>';
        btn.style.color = 'var(--success-color)';

        setTimeout(() => {
            btn.innerHTML = originalIcon;
            btn.style.color = '';
        }, 2000);
    } catch (err) {
        console.error('Failed to copy:', err);
    }
}

function handlePresetChange(e) {
    const preset = e.target.value;
    if (!preset) return;

    const checkboxes = {
        lowercase: document.getElementById('lowercase'),
        uppercase: document.getElementById('uppercase'),
        digits: document.getElementById('digits'),
        symbols: document.getElementById('symbols'),
        excludeAmbiguous: document.getElementById('exclude-ambiguous')
    };

    switch (preset) {
        case 'default': // Balanced
            checkboxes.lowercase.checked = true;
            checkboxes.uppercase.checked = true;
            checkboxes.digits.checked = true;
            checkboxes.symbols.checked = true;
            checkboxes.excludeAmbiguous.checked = true;
            break;
        case 'admin': // High Security
            checkboxes.lowercase.checked = true;
            checkboxes.uppercase.checked = true;
            checkboxes.digits.checked = true;
            checkboxes.symbols.checked = true;
            checkboxes.excludeAmbiguous.checked = false;
            break;
        case 'human': // Human Readable
            checkboxes.lowercase.checked = true;
            checkboxes.uppercase.checked = true;
            checkboxes.digits.checked = true;
            checkboxes.symbols.checked = false;
            checkboxes.excludeAmbiguous.checked = true;
            break;
    }
}

// History Management
function getHistory() {
    return JSON.parse(localStorage.getItem('password_history') || '[]');
}

function addToHistory(text, type, strength) {
    const history = getHistory();
    const newItem = {
        text,
        type,
        strength,
        timestamp: new Date().toISOString()
    };

    // Add to beginning and limit to 50 items
    history.unshift(newItem);
    if (history.length > 50) history.pop();

    localStorage.setItem('password_history', JSON.stringify(history));
    renderHistory();
}

function clearHistory() {
    if (confirm('Are you sure you want to clear your history?')) {
        localStorage.removeItem('password_history');
        renderHistory();
    }
}

function renderHistory() {
    const history = getHistory();
    const container = document.getElementById('history-list');

    if (history.length === 0) {
        container.innerHTML = '<div class="empty-state">No history yet</div>';
        return;
    }

    container.innerHTML = history.map(item => `
        <div class="history-item">
            <div class="history-content">
                <div class="history-text">${escapeHtml(item.text)}</div>
                <div class="history-meta">
                    <span class="badge badge-${item.type}">${item.type}</span>
                    <span class="badge badge-${item.strength.toLowerCase()}">${item.strength}</span>
                    <span class="history-time">${new Date(item.timestamp).toLocaleString()}</span>
                </div>
            </div>
            <button class="copy-btn" data-clipboard-text="${escapeHtml(item.text)}" title="Copy">
                <i class="fas fa-copy"></i>
            </button>
        </div>
    `).join('');
}

function exportHistory(format) {
    const history = getHistory();
    if (history.length === 0) {
        alert('No history to export');
        return;
    }

    let content = '';
    let mimeType = 'text/plain';
    let extension = 'txt';

    switch (format) {
        case 'json':
            content = JSON.stringify(history, null, 2);
            mimeType = 'application/json';
            extension = 'json';
            break;
        case 'csv':
            content = 'Type,Strength,Timestamp,Content\n' +
                history.map(h => `${h.type},${h.strength},${h.timestamp},"${h.text.replace(/"/g, '""')}"`).join('\n');
            mimeType = 'text/csv';
            extension = 'csv';
            break;
        default: // txt
            content = history.map(h => `[${h.timestamp}] ${h.type} (${h.strength}): ${h.text}`).join('\n');
            break;
    }

    const blob = new Blob([content], { type: mimeType });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `password_history_${new Date().toISOString().slice(0, 10)}.${extension}`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
}

function getStrengthClass(strength) {
    return strength.toLowerCase();
}

function getStrengthColor(strength) {
    const colors = {
        'Weak': '#ef4444',
        'Acceptable': '#f59e0b',
        'Strong': '#10b981',
        'Robust': '#06b6d4'
    };
    return colors[strength] || '#94a3b8';
}

function getStrengthPercent(strength) {
    const percents = {
        'Weak': 25,
        'Acceptable': 50,
        'Strong': 75,
        'Robust': 100
    };
    return percents[strength] || 0;
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}
