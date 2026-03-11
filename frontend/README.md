# Credit Card Fraud Detection - Frontend

Modern, responsive web interface for the Credit Card Fraud Detection System with dark cybersecurity theme.

## 🎨 Design Features

### Color Palette
- **Primary Background**: Dark navy (`#0a0e1a`)
- **Secondary Background**: Deep blue (`#0f1420`)
- **Card Background**: Dark slate (`#141b2b`)
- **Accent Green**: `#00ff88` - Success, primary actions
- **Accent Blue**: `#0066ff` - Secondary elements
- **Accent Cyan**: `#00d9ff` - Highlights, gradients

### UI Elements
- Modern cybersecurity/fintech aesthetic
- Smooth animations and transitions
- Floating cards with gradient effects
- Responsive layout (desktop, tablet, mobile)
- Interactive forms with validation
- Real-time status indicators
- Progress bars and metrics
- Toast notifications

## 📁 File Structure

```
frontend/
├── index.html      # Main HTML structure
├── style.css       # Complete styling (dark theme)
├── script.js       # JavaScript logic & API integration
└── README.md       # This file
```

## 🚀 Quick Start

### Option 1: Open Directly in Browser

1. **Navigate to the frontend folder:**
   ```powershell
   cd "d:\credit card\fraudnet-x\frontend"
   ```

2. **Open in your default browser:**
   ```powershell
   Start-Process index.html
   ```

### Option 2: Use Live Server (Recommended)

1. **Install Live Server (if not already installed):**
   - Open VS Code
   - Install "Live Server" extension by Ritwick Dey

2. **Start Live Server:**
   - Right-click on `index.html`
   - Select "Open with Live Server"
   - Browser will open at `http://127.0.0.1:5500/frontend/index.html`

### Option 3: Python HTTP Server

```powershell
# From the fraudnet-x directory
cd "d:\credit card\fraudnet-x"
python -m http.server 3000

# Then open: http://localhost:3000/frontend/
```

## ⚙️ Backend Connection

### Prerequisites
The frontend connects to the FastAPI backend. Ensure the backend is running:

```powershell
# Terminal 1: Start API Server
cd "d:\credit card"
.\venv\Scripts\python.exe "fraudnet-x\api\main.py"

# Terminal 2: (Optional) Start Streamlit Dashboard
.\venv\Scripts\python.exe -m streamlit run "fraudnet-x\dashboard\app.py"
```

### API Configuration
The frontend connects to:
- **API Server**: `http://localhost:8000`
- **Endpoints Used**:
  - `POST /predict` - Fraud detection
  - `GET /health` - System health check
  - `GET /stats` - Dashboard statistics

To change the API URL, edit `script.js`:
```javascript
const API_BASE_URL = 'http://localhost:8000';
```

## 📋 Features & Usage

### 1. Navigation Bar
- **Home**: Hero section with overview
- **Predict**: Transaction analysis form
- **Dashboard**: Real-time statistics
- **About**: System information

### 2. Hero Section
- Animated floating stats cards
- Feature badges (Real-time, 99%+ Accuracy, Explainable AI)
- Call-to-action buttons
- Live transaction counts

### 3. Transaction Analysis Form

#### Basic Fields:
- **Transaction ID**: Auto-generated (read-only)
- **Amount**: Transaction amount in USD (required)
- **Time**: Seconds since first transaction

#### Quick Presets:
- **Normal Transaction**: $50, all V-features = 0
- **Suspicious Transaction**: $500, random V-features
- **High Risk Fraud**: $5000, extreme V-features

#### Advanced Features:
- Click "Show Advanced" to reveal V1-V28 inputs
- PCA-transformed features from original dataset
- Can be manually adjusted or set via presets

### 4. Results Display

After submitting a transaction, you'll see:

#### Fraud Status Badge:
- ✓ **Transaction Safe** (green) - Low fraud probability
- ⚠️ **Fraud Detected** (red) - High fraud probability

#### Risk Metrics:
- **Fraud Probability**: 0-100% with color-coded progress bar
- **Risk Score**: 0-100 calculated by ensemble models
- **Anomaly Score**: Autoencoder anomaly detection

#### Additional Details:
- **Risk Level**: Low, Medium, High, or Critical
- **Confidence**: Model prediction confidence
- **Processing Time**: API response time in milliseconds

### 5. Dashboard Section

Real-time statistics:
- **Total Transactions**: Number of analyzed transactions
- **Fraud Detected**: Count of fraudulent transactions
- **Safe Transactions**: Count of legitimate transactions
- **Avg Response Time**: Average API processing time

### 6. System Status Panel

Live system health monitoring:
- **API Server**: Online/Offline status with pulse animation
- **ML Models**: Loaded/Not Loaded status
- **Frontend**: Always online
- **Refresh Button**: Manual status update

## 🎯 Testing Scenarios

### Test Case 1: Normal Transaction
```
Amount: $50.00
Preset: Normal Transaction
Expected: Transaction Safe, Low risk
```

### Test Case 2: Suspicious Amount
```
Amount: $500.00
Preset: Suspicious Transaction
Expected: Medium risk, review recommended
```

### Test Case 3: High Risk Fraud
```
Amount: $5000.00
Preset: High Risk Fraud
Expected: Fraud Detected, High/Critical risk
```

### Test Case 4: Custom Transaction
```
Amount: $250.00
Time: 12345
V1-V28: Custom values
Expected: Results based on feature patterns
```

## 🔧 Customization

### Change Color Theme

Edit `style.css` variables:
```css
:root {
    --accent-green: #00ff88;  /* Change to your preferred color */
    --accent-blue: #0066ff;
    --bg-primary: #0a0e1a;
}
```

### Modify API Endpoints

Edit `script.js`:
```javascript
const API_BASE_URL = 'http://your-api-url:port';
```

### Add New Features

1. Add HTML element in `index.html`
2. Style in `style.css`
3. Add JavaScript logic in `script.js`

## 📱 Responsive Breakpoints

- **Desktop**: > 1024px (full layout)
- **Tablet**: 768px - 1024px (adjusted grid)
- **Mobile**: < 768px (single column)
- **Small Mobile**: < 480px (compact view)

## 🎨 Icons & Fonts

### External Dependencies:
- **Icons**: Font Awesome 6.4.0 (CDN)
- **Font**: Inter (Google Fonts)

These are loaded via CDN in `index.html`. For offline use, download and host locally.

## 🐛 Troubleshooting

### Issue: "API: Offline" Error
**Solution:**
1. Ensure backend is running: `python fraudnet-x/api/main.py`
2. Check API URL in `script.js` matches backend port
3. Check browser console for CORS errors

### Issue: No Results After Prediction
**Solution:**
1. Check browser console (F12) for errors
2. Verify backend is returning valid JSON
3. Test API directly: `http://localhost:8000/docs`

### Issue: Styling Not Loading
**Solution:**
1. Ensure `style.css` is in same folder as `index.html`
2. Clear browser cache (Ctrl+F5)
3. Check browser console for CSS loading errors

### Issue: Features Not Showing
**Solution:**
1. Click "Show Advanced" to expand V1-V28 inputs
2. Check JavaScript console for errors
3. Ensure `script.js` loaded successfully

## 📊 Performance

### Optimization Features:
- CSS animations use `transform` for GPU acceleration
- Debounced API calls prevent request flooding
- Lazy loading for advanced features
- Efficient DOM manipulation
- Local state management

### Best Practices:
- Keep network tab open to monitor API calls
- Use browser DevTools for debugging
- Test on different devices/browsers
- Monitor memory usage for long sessions

## 🔐 Security Notes

**Important for Production:**
- This is a development frontend
- No authentication/authorization implemented
- CORS must be configured in production
- Validate all inputs on backend
- Use HTTPS in production
- Implement rate limiting
- Add CSRF protection

## 📚 Resources

- **API Documentation**: http://localhost:8000/docs
- **Streamlit Dashboard**: http://localhost:8501
- **Font Awesome Icons**: https://fontawesome.com/icons
- **Inter Font**: https://fonts.google.com/specimen/Inter

## 🤝 Contributing

To extend the frontend:
1. Follow existing code structure
2. Maintain dark theme consistency
3. Add comments for complex logic
4. Test on multiple browsers
5. Update this README with new features

## 📄 License

Part of the FraudNet-X Credit Card Fraud Detection System.

---

**Built with ❤️ using HTML, CSS, and JavaScript**

For issues or questions, check the main project README or API documentation.
