// API Base URL
const API_BASE = '/api';

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
    loadConfig();
    loadParameters();
    refreshStatus();

    // Auto-refresh status every 5 seconds
    setInterval(refreshStatus, 5000);
});

// Load configuration
async function loadConfig() {
    try {
        const response = await fetch(`${API_BASE}/config`);
        const config = await response.json();

        document.getElementById('browserAddress').value = config.BROWSER_ADDRESS || '';
        document.getElementById('spreadsheetUrl').value = config.SPREADSHEET_URL || '';

        // Don't populate private key for security
        // Show placeholder if it exists
        if (config.PK && config.PK !== '...') {
            document.getElementById('privateKey').placeholder = 'Private key configured (masked)';
        }
    } catch (error) {
        console.error('Error loading config:', error);
        showAlert('Error loading configuration', 'error');
    }
}

// Save configuration
async function saveConfig(event) {
    event.preventDefault();

    const form = event.target;
    const formData = new FormData(form);
    const config = Object.fromEntries(formData.entries());

    // If private key is empty, don't send it (keep existing one)
    if (!config.PK) {
        delete config.PK;
    }

    try {
        const response = await fetch(`${API_BASE}/config`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(config),
        });

        const result = await response.json();

        if (result.success) {
            showAlert('Configuration saved successfully!', 'success');
        } else {
            showAlert(`Error: ${result.error}`, 'error');
        }
    } catch (error) {
        console.error('Error saving config:', error);
        showAlert('Error saving configuration', 'error');
    }
}

// Refresh bot status
async function refreshStatus() {
    try {
        const response = await fetch(`${API_BASE}/bot/status`);
        const status = await response.json();

        updateStatusDisplay(status);
    } catch (error) {
        console.error('Error fetching status:', error);
    }
}

// Update status display
function updateStatusDisplay(status) {
    const statusDot = document.getElementById('statusDot');
    const statusText = document.getElementById('statusText');
    const statusPid = document.getElementById('statusPid');
    const statusUptime = document.getElementById('statusUptime');
    const statusError = document.getElementById('statusError');
    const startBtn = document.getElementById('startBtn');
    const stopBtn = document.getElementById('stopBtn');

    if (status.running) {
        statusDot.className = 'status-dot running';
        statusText.textContent = 'Running';
        statusPid.textContent = status.pid || '-';
        statusUptime.textContent = formatUptime(status.uptime);
        startBtn.disabled = true;
        stopBtn.disabled = false;
    } else {
        statusDot.className = 'status-dot stopped';
        statusText.textContent = 'Stopped';
        statusPid.textContent = '-';
        statusUptime.textContent = '-';
        startBtn.disabled = false;
        stopBtn.disabled = true;
    }

    if (status.error) {
        statusError.textContent = `Error: ${status.error}`;
        statusError.style.display = 'block';
    } else {
        statusError.style.display = 'none';
    }
}

// Format uptime in human-readable format
function formatUptime(seconds) {
    if (!seconds) return '-';

    const hours = Math.floor(seconds / 3600);
    const minutes = Math.floor((seconds % 3600) / 60);
    const secs = seconds % 60;

    if (hours > 0) {
        return `${hours}h ${minutes}m ${secs}s`;
    } else if (minutes > 0) {
        return `${minutes}m ${secs}s`;
    } else {
        return `${secs}s`;
    }
}

// Start bot
async function startBot() {
    const startBtn = document.getElementById('startBtn');
    startBtn.disabled = true;
    startBtn.innerHTML = '<span class="spinner"></span> Starting...';

    try {
        const response = await fetch(`${API_BASE}/bot/start`, {
            method: 'POST',
        });

        const result = await response.json();

        if (result.success) {
            showAlert('Bot started successfully!', 'success');
            refreshStatus();
        } else {
            showAlert(`Error: ${result.error}`, 'error');
            startBtn.disabled = false;
            startBtn.textContent = 'Start Bot';
        }
    } catch (error) {
        console.error('Error starting bot:', error);
        showAlert('Error starting bot', 'error');
        startBtn.disabled = false;
        startBtn.textContent = 'Start Bot';
    }
}

// Stop bot
async function stopBot() {
    const stopBtn = document.getElementById('stopBtn');
    stopBtn.disabled = true;
    stopBtn.innerHTML = '<span class="spinner"></span> Stopping...';

    try {
        const response = await fetch(`${API_BASE}/bot/stop`, {
            method: 'POST',
        });

        const result = await response.json();

        if (result.success) {
            showAlert('Bot stopped successfully!', 'success');
            refreshStatus();
        } else {
            showAlert(`Error: ${result.error}`, 'error');
            stopBtn.disabled = false;
            stopBtn.textContent = 'Stop Bot';
        }
    } catch (error) {
        console.error('Error stopping bot:', error);
        showAlert('Error stopping bot', 'error');
        stopBtn.disabled = false;
        stopBtn.textContent = 'Stop Bot';
    }
}

// Load trading parameters
async function loadParameters() {
    try {
        const response = await fetch(`${API_BASE}/parameters`);
        const parameters = await response.json();

        const paramsGrid = document.getElementById('paramsGrid');
        paramsGrid.innerHTML = '';

        for (const [key, param] of Object.entries(parameters)) {
            const card = document.createElement('div');
            card.className = 'param-card';

            const meta = [];
            if (param.type) meta.push(`<span>Type: ${param.type}</span>`);
            if (param.default !== undefined) meta.push(`<span>Default: ${param.default}</span>`);
            if (param.min !== undefined) meta.push(`<span>Min: ${param.min}</span>`);
            if (param.max !== undefined) meta.push(`<span>Max: ${param.max}</span>`);

            card.innerHTML = `
                <h3>${key}</h3>
                <p>${param.description}</p>
                <div class="param-meta">
                    ${meta.join('')}
                </div>
            `;

            paramsGrid.appendChild(card);
        }
    } catch (error) {
        console.error('Error loading parameters:', error);
    }
}

// Load logs
async function loadLogs() {
    const logsContent = document.getElementById('logsContent');
    logsContent.textContent = 'Loading logs...';

    try {
        const response = await fetch(`${API_BASE}/bot/logs`);
        const result = await response.json();

        logsContent.textContent = result.logs || 'No logs available';

        // Auto-scroll to bottom
        logsContent.scrollTop = logsContent.scrollHeight;
    } catch (error) {
        console.error('Error loading logs:', error);
        logsContent.textContent = 'Error loading logs';
    }
}

// Show alert message
function showAlert(message, type) {
    // Remove existing alerts
    const existingAlerts = document.querySelectorAll('.alert');
    existingAlerts.forEach(alert => alert.remove());

    // Create new alert
    const alert = document.createElement('div');
    alert.className = `alert alert-${type}`;
    alert.textContent = message;

    // Insert at top of container
    const container = document.querySelector('.container');
    container.insertBefore(alert, container.firstChild);

    // Auto-remove after 5 seconds
    setTimeout(() => {
        alert.remove();
    }, 5000);
}
