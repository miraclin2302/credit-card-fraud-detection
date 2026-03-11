// ================================
// CONFIGURATION
// ================================

const API_BASE_URL = 'http://localhost:8000';
const API_ENDPOINTS = {
    predict: `${API_BASE_URL}/predict`,
    health: `${API_BASE_URL}/health`,
    stats: `${API_BASE_URL}/stats`
};

// ================================
// STATE MANAGEMENT
// ================================

let appState = {
    totalTransactions: 0,
    fraudDetected: 0,
    safeTransactions: 0,
    avgResponseTime: 0,
    apiOnline: false,
    modelsLoaded: false
};

// ================================
// DOM ELEMENTS
// ================================

const elements = {
    // Form elements
    predictionForm: document.getElementById('prediction-form'),
    transactionId: document.getElementById('transaction-id'),
    amount: document.getElementById('amount'),
    time: document.getElementById('time'),
    presetSelect: document.getElementById('preset-select'),
    toggleFeatures: document.getElementById('toggle-features'),
    featuresGrid: document.getElementById('features-grid'),
    resetBtn: document.getElementById('reset-btn'),
    predictBtn: document.getElementById('predict-btn'),
    
    // Loading overlay
    loadingOverlay: document.getElementById('loading-overlay'),
    
    // Results elements
    resultsCard: document.getElementById('results-card'),
    resultPlaceholder: document.getElementById('result-placeholder'),
    resultContent: document.getElementById('result-content'),
    resultTimestamp: document.getElementById('result-timestamp'),
    fraudStatus: document.getElementById('fraud-status'),
    fraudVerdict: document.getElementById('fraud-verdict'),
    fraudRecommendation: document.getElementById('fraud-recommendation'),
    fraudProbability: document.getElementById('fraud-probability'),
    fraudProbabilityBar: document.getElementById('fraud-probability-bar'),
    riskScore: document.getElementById('risk-score'),
    riskScoreBar: document.getElementById('risk-score-bar'),
    anomalyScore: document.getElementById('anomaly-score'),
    anomalyScoreBar: document.getElementById('anomaly-score-bar'),
    riskLevel: document.getElementById('risk-level'),
    confidence: document.getElementById('confidence'),
    processingTime: document.getElementById('processing-time'),
    
    // Dashboard elements
    totalTransactions: document.getElementById('total-transactions'),
    fraudTransactions: document.getElementById('fraud-transactions'),
    safeTransactions: document.getElementById('safe-transactions'),
    avgResponseTime: document.getElementById('avg-response-time'),
    heroTotalTransactions: document.getElementById('hero-total-transactions'),
    heroFraudDetected: document.getElementById('hero-fraud-detected'),
    
    // Status elements
    apiStatusIndicator: document.getElementById('api-status-indicator'),
    apiStatusText: document.getElementById('api-status-text'),
    modelStatusIndicator: document.getElementById('model-status-indicator'),
    modelStatusText: document.getElementById('model-status-text'),
    refreshStatusBtn: document.getElementById('refresh-status'),
    
    // Toast notification
    toast: document.getElementById('toast'),
    toastMessage: document.getElementById('toast-message'),
    
    // Navigation
    navLinks: document.querySelectorAll('.nav-link'),
    hamburger: document.querySelector('.hamburger')
};

// ================================
// INITIALIZATION
// ================================

document.addEventListener('DOMContentLoaded', () => {
    console.log('🚀 FraudNet-X Frontend initialized');
    
    // Initialize form
    initializeForm();
    
    // Generate V1-V28 feature inputs
    generateFeatureInputs();
    
    // Generate random transaction ID
    generateTransactionId();
    
    // Check API health
    checkAPIHealth();
    
    // Load dashboard stats
    loadDashboardStats();
    
    // Set up event listeners
    setupEventListeners();
    
    // Smooth scrolling for navigation
    setupSmoothScroll();
    
    // Auto-refresh stats every 10 seconds
    setInterval(() => {
        if (appState.apiOnline) {
            loadDashboardStats();
        }
    }, 10000);
});

// ================================
// FORM INITIALIZATION
// ================================

function initializeForm() {
    // Set default time value
    elements.time.value = Math.floor(Date.now() / 1000) % 100000;
}

function generateFeatureInputs() {
    const grid = elements.featuresGrid;
    grid.innerHTML = '';
    
    // Generate V1 to V28 inputs
    for (let i = 1; i <= 28; i++) {
        const featureInput = document.createElement('div');
        featureInput.className = 'feature-input';
        featureInput.innerHTML = `
            <label for="v${i}">V${i}</label>
            <input type="number" id="v${i}" step="0.000001" value="0" placeholder="0.0">
        `;
        grid.appendChild(featureInput);
    }
}

function generateTransactionId() {
    const timestamp = Date.now();
    const random = Math.floor(Math.random() * 10000);
    elements.transactionId.value = `TXN_${timestamp}_${random}`;
}

// ================================
// EVENT LISTENERS
// ================================

function setupEventListeners() {
    // Form submission
    elements.predictionForm.addEventListener('submit', handlePrediction);
    
    // Reset button
    elements.resetBtn.addEventListener('click', resetForm);
    
    // Toggle advanced features
    elements.toggleFeatures.addEventListener('click', toggleAdvancedFeatures);
    
    // Preset selection
    elements.presetSelect.addEventListener('change', handlePresetChange);
    
    // Refresh status button
    elements.refreshStatusBtn.addEventListener('click', () => {
        checkAPIHealth();
        loadDashboardStats();
        showToast('Status refreshed');
    });
    
    // Navigation active state
    elements.navLinks.forEach(link => {
        link.addEventListener('click', function(e) {
            elements.navLinks.forEach(l => l.classList.remove('active'));
            this.classList.add('active');
        });
    });
}

function setupSmoothScroll() {
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
}

// ================================
// FORM HANDLING
// ================================

function toggleAdvancedFeatures() {
    const grid = elements.featuresGrid;
    const icon = elements.toggleFeatures.querySelector('i');
    
    if (grid.classList.contains('expanded')) {
        grid.classList.remove('expanded');
        elements.toggleFeatures.innerHTML = '<i class="fas fa-chevron-down"></i> Show Advanced';
    } else {
        grid.classList.add('expanded');
        elements.toggleFeatures.innerHTML = '<i class="fas fa-chevron-up"></i> Hide Advanced';
    }
}

function handlePresetChange(e) {
    const preset = e.target.value;
    
    if (preset === 'normal') {
        // Normal transaction preset
        elements.amount.value = '50.00';
        elements.time.value = '12345';
        setAllVFeatures(0);
    } else if (preset === 'suspicious') {
        // Suspicious transaction preset
        elements.amount.value = '500.00';
        elements.time.value = '67890';
        setRandomVFeatures(-2, 2);
    } else if (preset === 'fraud') {
        // High risk fraud preset
        elements.amount.value = '5000.00';
        elements.time.value = '98765';
        setRandomVFeatures(-5, 5);
    }
    
    generateTransactionId();
}

function setAllVFeatures(value) {
    for (let i = 1; i <= 28; i++) {
        document.getElementById(`v${i}`).value = value;
    }
}

function setRandomVFeatures(min, max) {
    for (let i = 1; i <= 28; i++) {
        const randomValue = (Math.random() * (max - min) + min).toFixed(6);
        document.getElementById(`v${i}`).value = randomValue;
    }
}

function resetForm() {
    elements.predictionForm.reset();
    initializeForm();
    generateTransactionId();
    setAllVFeatures(0);
    elements.presetSelect.value = '';
    hideResults();
    showToast('Form reset');
}

// ================================
// API CALLS
// ================================

async function handlePrediction(e) {
    e.preventDefault();
    
    // Show loading overlay
    elements.loadingOverlay.classList.add('active');
    
    try {
        // Collect form data
        const transactionData = collectTransactionData();
        
        console.log('📤 Sending prediction request:', transactionData);
        
        // Make API call
        const startTime = Date.now();
        const response = await fetch(API_ENDPOINTS.predict, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(transactionData)
        });
        
        const processingTime = Date.now() - startTime;
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const result = await response.json();
        console.log('📥 Received prediction result:', result);
        
        // Display results
        displayResults(result, processingTime);
        
        // Update stats
        updateStats(result);
        
        // Show success toast
        showToast('Analysis completed successfully');
        
    } catch (error) {
        console.error('❌ Prediction error:', error);
        showToast('Error: Unable to connect to API. Please ensure the backend is running.', 'error');
    } finally {
        // Hide loading overlay
        elements.loadingOverlay.classList.remove('active');
    }
}

function collectTransactionData() {
    const data = {
        Time: parseFloat(elements.time.value) || 0,
        Amount: parseFloat(elements.amount.value) || 0,
    };
    
    // Collect V1-V28 features
    for (let i = 1; i <= 28; i++) {
        const vInput = document.getElementById(`v${i}`);
        data[`V${i}`] = parseFloat(vInput.value) || 0;
    }
    
    return data;
}

// ================================
// RESULTS DISPLAY
// ================================

function displayResults(result, processingTime) {
    // Show results content, hide placeholder
    elements.resultPlaceholder.style.display = 'none';
    elements.resultContent.style.display = 'block';
    
    // Set timestamp
    const now = new Date();
    elements.resultTimestamp.textContent = now.toLocaleString();
    
    // Determine fraud status
    const fraudProb = result.fraud_probability || 0;
    const isFraud = fraudProb >= 0.5;
    const riskLevel = result.risk_level || 'Low';
    const riskScore = result.risk_score || 0;
    const anomalyScore = result.anomaly_score || fraudProb * 100;
    
    // Update fraud status badge
    updateFraudStatus(isFraud, riskLevel, result.recommendation);
    
    // Update metrics
    updateMetric('fraud-probability', fraudProb * 100, fraudProb, 'percentage');
    updateMetric('risk-score', riskScore, riskScore / 100, 'score');
    updateMetric('anomaly-score', anomalyScore, anomalyScore / 100, 'percentage');
    
    // Update additional details
    elements.riskLevel.textContent = riskLevel;
    elements.riskLevel.className = `detail-value risk-badge ${riskLevel.toLowerCase()}`;
    
    const confidence = ((1 - Math.abs(fraudProb - 0.5) * 2) * 100).toFixed(1);
    elements.confidence.textContent = `${confidence}%`;
    elements.processingTime.textContent = `${processingTime}ms`;
    
    // Scroll to results
    elements.resultsCard.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

function updateFraudStatus(isFraud, riskLevel, recommendation) {
    const statusClass = isFraud ? 'danger' : 'success';
    elements.fraudStatus.className = `fraud-status ${statusClass}`;
    
    if (isFraud) {
        elements.fraudVerdict.textContent = '⚠️ Fraud Detected';
        elements.fraudStatus.querySelector('.status-icon i').className = 'fas fa-exclamation-triangle';
    } else {
        elements.fraudVerdict.textContent = '✓ Transaction Safe';
        elements.fraudStatus.querySelector('.status-icon i').className = 'fas fa-shield-alt';
    }
    
    elements.fraudRecommendation.textContent = recommendation || (isFraud ? 'Block this transaction' : 'Allow this transaction');
}

function updateMetric(metricId, displayValue, fillPercentage, type) {
    const valueElement = document.getElementById(metricId);
    const barElement = document.getElementById(`${metricId}-bar`);
    
    // Format display value
    if (type === 'percentage') {
        valueElement.textContent = `${displayValue.toFixed(1)}%`;
    } else if (type === 'score') {
        valueElement.textContent = `${displayValue.toFixed(1)}/100`;
    }
    
    // Update progress bar
    barElement.style.width = `${fillPercentage * 100}%`;
    
    // Set color based on value
    if (fillPercentage > 0.7) {
        barElement.className = 'metric-fill danger';
    } else if (fillPercentage > 0.4) {
        barElement.className = 'metric-fill warning';
    } else {
        barElement.className = 'metric-fill';
    }
}

function hideResults() {
    elements.resultPlaceholder.style.display = 'block';
    elements.resultContent.style.display = 'none';
}

// ================================
// STATS & DASHBOARD
// ================================

async function loadDashboardStats() {
    try {
        const response = await fetch(API_ENDPOINTS.stats);
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const stats = await response.json();
        console.log('📊 Dashboard stats:', stats);
        
        // Update state
        appState.totalTransactions = stats.total_predictions || 0;
        appState.fraudDetected = stats.fraud_detected || 0;
        appState.safeTransactions = appState.totalTransactions - appState.fraudDetected;
        appState.avgResponseTime = stats.avg_response_time_ms || 0;
        
        // Update dashboard cards
        animateNumber(elements.totalTransactions, appState.totalTransactions);
        animateNumber(elements.fraudTransactions, appState.fraudDetected);
        animateNumber(elements.safeTransactions, appState.safeTransactions);
        elements.avgResponseTime.textContent = `${appState.avgResponseTime.toFixed(0)}ms`;
        
        // Update hero section
        animateNumber(elements.heroTotalTransactions, appState.totalTransactions);
        animateNumber(elements.heroFraudDetected, appState.fraudDetected);
        
    } catch (error) {
        console.error('❌ Error loading stats:', error);
    }
}

function updateStats(result) {
    // Increment totals
    appState.totalTransactions++;
    
    const fraudProb = result.fraud_probability || 0;
    if (fraudProb >= 0.5) {
        appState.fraudDetected++;
    } else {
        appState.safeTransactions++;
    }
    
    // Update display
    loadDashboardStats();
}

async function checkAPIHealth() {
    try {
        const response = await fetch(API_ENDPOINTS.health);
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const health = await response.json();
        console.log('💚 API health:', health);
        
        appState.apiOnline = health.status === 'healthy';
        appState.modelsLoaded = health.models_loaded || false;
        
        // Update API status
        if (appState.apiOnline) {
            elements.apiStatusIndicator.className = 'status-indicator online';
            elements.apiStatusText.textContent = 'Online';
        } else {
            elements.apiStatusIndicator.className = 'status-indicator offline';
            elements.apiStatusText.textContent = 'Offline';
        }
        
        // Update model status
        if (appState.modelsLoaded) {
            elements.modelStatusIndicator.className = 'status-indicator online';
            elements.modelStatusText.textContent = 'Loaded & Ready';
        } else {
            elements.modelStatusIndicator.className = 'status-indicator offline';
            elements.modelStatusText.textContent = 'Not Loaded';
        }
        
    } catch (error) {
        console.error('❌ API health check failed:', error);
        appState.apiOnline = false;
        appState.modelsLoaded = false;
        
        elements.apiStatusIndicator.className = 'status-indicator offline';
        elements.apiStatusText.textContent = 'Offline - Check if backend is running';
        elements.modelStatusIndicator.className = 'status-indicator offline';
        elements.modelStatusText.textContent = 'Unknown';
    }
}

// ================================
// UTILITY FUNCTIONS
// ================================

function animateNumber(element, targetValue, duration = 1000) {
    const startValue = parseInt(element.textContent) || 0;
    const increment = (targetValue - startValue) / (duration / 16);
    let currentValue = startValue;
    
    const timer = setInterval(() => {
        currentValue += increment;
        if ((increment > 0 && currentValue >= targetValue) || 
            (increment < 0 && currentValue <= targetValue)) {
            currentValue = targetValue;
            clearInterval(timer);
        }
        element.textContent = Math.floor(currentValue);
    }, 16);
}

function showToast(message, type = 'success') {
    elements.toastMessage.textContent = message;
    
    if (type === 'error') {
        elements.toast.style.borderColor = 'var(--danger)';
        elements.toast.querySelector('i').style.color = 'var(--danger)';
        elements.toast.querySelector('i').className = 'fas fa-exclamation-circle';
    } else {
        elements.toast.style.borderColor = 'var(--accent-green)';
        elements.toast.querySelector('i').style.color = 'var(--accent-green)';
        elements.toast.querySelector('i').className = 'fas fa-check-circle';
    }
    
    elements.toast.classList.add('show');
    
    setTimeout(() => {
        elements.toast.classList.remove('show');
    }, 3000);
}

// ================================
// ERROR HANDLING
// ================================

window.addEventListener('error', (event) => {
    console.error('Global error:', event.error);
});

window.addEventListener('unhandledrejection', (event) => {
    console.error('Unhandled promise rejection:', event.reason);
});

// ================================
// EXPORT FOR TESTING
// ================================

if (typeof module !== 'undefined' && module.exports) {
    module.exports = {
        collectTransactionData,
        updateStats,
        checkAPIHealth
    };
}

console.log('✅ FraudNet-X JavaScript loaded successfully');
