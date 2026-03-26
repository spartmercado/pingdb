// ==================== Configuration ====================
const CONFIG = {
  API_BASE: '/api',
  REFRESH_INTERVAL: 5000,  // 5 seconds
  CHART_HEIGHT: 400,
  PERIOD_OPTIONS: [
    { days: 1, label: '1D' },
    { days: 7, label: '1W' },
    { days: 30, label: '1M' }
  ]
};

// ==================== Application State ====================
const state = {
  data: [],
  currentPeriodDays: 1,
  autoRefreshTimer: null,
  charts: {}
};

// ==================== API Functions ====================
async function fetchAPI(endpoint, params = {}) {
  try {
    const url = new URL(`${CONFIG.API_BASE}${endpoint}`, window.location.origin);
    Object.entries(params).forEach(([key, value]) => {
      url.searchParams.append(key, value);
    });

    const response = await fetch(url.toString());
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }

    const jsonData = await response.json();
    return jsonData;
  } catch (error) {
    console.error(`API Error: ${error.message}`);
    showErrorToast(`Failed to fetch data: ${error.message}`);
    return null;
  }
}

// ==================== UI Update Functions ====================
function formatDate(dateStr) {
  const date = new Date(dateStr);
  return date.toLocaleString();
}

function formatNumber(value, decimals = 2) {
  return parseFloat(value).toFixed(decimals);
}

async function loadLatestStats() {
  const apiData = await fetchAPI('/latest', { limit: 10 });
  if (!apiData || !apiData.success) {
    console.error('Failed to load latest stats');
    return;
  }

  state.data = apiData.data || [];

  if (state.data.length === 0) {
    console.warn('No data available');
    return;
  }

  const latest = state.data[0];

  // Update stat cards
  document.getElementById('download-card').classList.remove('loading');
  document.getElementById('download-card').querySelector('.stat-value').textContent = 
    formatNumber(latest.download_mbps);

  document.getElementById('upload-card').classList.remove('loading');
  document.getElementById('upload-card').querySelector('.stat-value').textContent = 
    formatNumber(latest.upload_mbps);

  document.getElementById('ping-card').classList.remove('loading');
  document.getElementById('ping-card').querySelector('.stat-value').textContent = 
    formatNumber(latest.ping_ms);

  document.getElementById('tests-card').classList.remove('loading');
  document.getElementById('tests-card').querySelector('.stat-value').textContent = 
    apiData.count || state.data.length;

  // Update last updated time
  document.getElementById('last-updated').textContent = 
    `Last updated: ${formatDate(latest.created_at)}`;
}

async function loadCharts() {
  const periodsData = await fetchAPI('/history', { days: state.currentPeriodDays });
  if (!periodsData || !periodsData.success) {
    console.error('Failed to load chart data');
    return;
  }

  const data = periodsData.data || [];
  
  if (data.length === 0) {
    console.warn('No data available for charts');
    return;
  }

  // Prepare data for charts
  const timestamps = data.map(d => new Date(d.timestamp));
  const downloads = data.map(d => parseFloat(d.download_mbps));
  const uploads = data.map(d => parseFloat(d.upload_mbps));
  const pings = data.map(d => parseFloat(d.ping_ms));

  // Draw speed trend chart
  const speedTrace1 = {
    x: timestamps,
    y: downloads,
    name: 'Download (Mbps)',
    type: 'scatter',
    mode: 'lines+markers',
    line: { color: '#3498db', width: 2 },
    marker: { size: 4 }
  };

  const speedTrace2 = {
    x: timestamps,
    y: uploads,
    name: 'Upload (Mbps)',
    type: 'scatter',
    mode: 'lines+markers',
    line: { color: '#e74c3c', width: 2 },
    marker: { size: 4 }
  };

  const speedLayout = {
    title: 'Speed Trend',
    xaxis: { title: 'Time' },
    yaxis: { title: 'Speed (Mbps)' },
    hovermode: 'x unified',
    height: CONFIG.CHART_HEIGHT
  };

  Plotly.newPlot('chart-speeds', [speedTrace1, speedTrace2], speedLayout, { responsive: true });

  // Draw ping trend chart
  const pingTrace = {
    x: timestamps,
    y: pings,
    name: 'Ping (ms)',
    type: 'scatter',
    mode: 'lines+markers',
    line: { color: '#2ecc71', width: 2 },
    marker: { size: 4 },
    fill: 'tozeroy'
  };

  const pingLayout = {
    title: 'Latency Trend',
    xaxis: { title: 'Time' },
    yaxis: { title: 'Ping (ms)' },
    hovermode: 'x unified',
    height: CONFIG.CHART_HEIGHT
  };

  Plotly.newPlot('chart-ping', [pingTrace], pingLayout, { responsive: true });
}

async function loadStatistics() {
  const statsData = await fetchAPI('/stats', { days: 7 });
  if (!statsData || !statsData.success) {
    console.error('Failed to load statistics');
    return;
  }

  const stats = statsData.statistics || {};

  // Update statistics display
  const statsContainer = document.querySelector('.stats-grid');
  if (statsContainer && stats) {
    statsContainer.innerHTML = `
      <div class="stats-item">
        <div class="stats-label">Download Avg</div>
        <div class="stats-value">${formatNumber(stats.download?.avg || 0)} Mbps</div>
      </div>
      <div class="stats-item">
        <div class="stats-label">Download Min/Max</div>
        <div class="stats-value">${formatNumber(stats.download?.min || 0)} / ${formatNumber(stats.download?.max || 0)} Mbps</div>
      </div>
      <div class="stats-item">
        <div class="stats-label">Upload Avg</div>
        <div class="stats-value">${formatNumber(stats.upload?.avg || 0)} Mbps</div>
      </div>
      <div class="stats-item">
        <div class="stats-label">Upload Min/Max</div>
        <div class="stats-value">${formatNumber(stats.upload?.min || 0)} / ${formatNumber(stats.upload?.max || 0)} Mbps</div>
      </div>
      <div class="stats-item">
        <div class="stats-label">Ping Avg</div>
        <div class="stats-value">${formatNumber(stats.ping?.avg || 0)} ms</div>
      </div>
      <div class="stats-item">
        <div class="stats-label">Ping Min/Max</div>
        <div class="stats-value">${formatNumber(stats.ping?.min || 0)} / ${formatNumber(stats.ping?.max || 0)} ms</div>
      </div>
    `;
  }
}

async function loadDashboard() {
  console.log('Loading dashboard...');
  try {
    await loadLatestStats();
    await loadCharts();
    await loadStatistics();
    console.log('Dashboard loaded successfully');
  } catch (error) {
    console.error('Error loading dashboard:', error);
    showErrorToast('Failed to load dashboard');
  }
}

// ==================== Event Handlers ====================
function setupEventListeners() {
  // Period buttons
  document.querySelectorAll('.period-btn').forEach(btn => {
    btn.addEventListener('click', (e) => {
      document.querySelectorAll('.period-btn').forEach(b => b.classList.remove('active'));
      e.target.classList.add('active');
      state.currentPeriodDays = parseInt(e.target.dataset.days);
      loadCharts();
    });
  });

  // Refresh button
  const refreshBtn = document.getElementById('refresh-btn');
  if (refreshBtn) {
    refreshBtn.addEventListener('click', () => {
      refreshBtn.textContent = '⏳ Refreshing...';
      loadDashboard().then(() => {
        refreshBtn.textContent = '🔄 Refresh';
      });
    });
  }
}

function showErrorToast(message) {
  const toast = document.getElementById('error-toast');
  if (toast) {
    toast.textContent = message;
    toast.style.display = 'block';
    setTimeout(() => {
      toast.style.display = 'none';
    }, 5000);
  }
}

function startAutoRefresh() {
  // Clear existing timer if any
  if (state.autoRefreshTimer) {
    clearInterval(state.autoRefreshTimer);
  }

  // Initial load
  loadDashboard();

  // Set up auto-refresh
  state.autoRefreshTimer = setInterval(() => {
    console.log('Auto-refreshing dashboard...');
    loadDashboard();
  }, CONFIG.REFRESH_INTERVAL);
}

// ==================== Initialization ====================
document.addEventListener('DOMContentLoaded', () => {
  console.log('Dashboard initializing...');
  setupEventListeners();
  startAutoRefresh();
  console.log('Dashboard initialized');
});
