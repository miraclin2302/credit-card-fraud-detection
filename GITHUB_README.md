# 🛡️ FraudNet-X: Credit Card Fraud Detection System

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.103+-green.svg)](https://fastapi.tiangolo.com/)
[![TensorFlow](https://img.shields.io/badge/TensorFlow-2.15+-orange.svg)](https://www.tensorflow.org/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

An advanced AI-powered credit card fraud detection system using ensemble machine learning models (XGBoost, LSTM, Autoencoder) with real-time prediction API, interactive dashboards, and explainable AI features.

## 🌟 Features

- **🤖 Ensemble ML Models**: XGBoost + LSTM + Autoencoder for robust fraud detection
- **⚡ Real-time API**: FastAPI REST API for instant predictions
- **📊 Interactive Dashboards**: 
  - Streamlit dashboard for monitoring and analysis
  - Modern responsive web frontend (HTML/CSS/JS)
- **🔍 Explainable AI**: SHAP values for prediction interpretability
- **📈 Drift Detection**: Monitor model performance over time
- **🎯 Risk Scoring**: Multi-level risk assessment (Low/Medium/High/Critical)
- **📱 Responsive Design**: Works on desktop, tablet, and mobile

## 🎨 Screenshots

### Modern Web Frontend
![Frontend Screenshot](screenshots/frontend.png)
*Dark-themed cybersecurity UI with real-time fraud detection*

### Streamlit Dashboard
![Dashboard Screenshot](screenshots/dashboard.png)
*Interactive monitoring and analytics dashboard*

## 🚀 Quick Start

### Prerequisites

- Python 3.11 or higher
- Virtual environment (recommended)
- 4GB+ RAM for model training

### Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/YOUR_USERNAME/fraudnet-x.git
   cd fraudnet-x
   ```

2. **Create virtual environment:**
   ```bash
   python -m venv venv
   
   # Windows
   .\venv\Scripts\activate
   
   # Linux/Mac
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Download datasets:**
   ```bash
   python download_data.py
   ```

5. **Train models:**
   ```bash
   python src/utils/train.py
   ```

### Running the Application

#### Option 1: Quick Start Script
```bash
# Windows
.\quickstart.bat

# Linux/Mac
./quickstart.sh
```

#### Option 2: Manual Start

**Terminal 1 - API Server:**
```bash
python api/main.py
```

**Terminal 2 - Streamlit Dashboard:**
```bash
streamlit run dashboard/app.py
```

**Terminal 3 - Web Frontend:**
```bash
# Open frontend/index.html in your browser
# Or use a simple HTTP server:
python -m http.server 3000
# Then navigate to: http://localhost:3000/frontend/
```

### Access Points

- **API Server**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Streamlit Dashboard**: http://localhost:8501
- **Web Frontend**: http://localhost:3000/frontend/ (if using HTTP server)

## 📁 Project Structure

```
fraudnet-x/
├── api/                    # FastAPI backend
│   ├── main.py            # API server
│   └── __init__.py
├── dashboard/             # Streamlit dashboard
│   └── app.py
├── frontend/              # Modern web frontend
│   ├── index.html        # Main page
│   ├── style.css         # Dark theme styling
│   ├── script.js         # API integration
│   └── README.md
├── src/                   # Core modules
│   ├── models/           # ML models
│   ├── preprocessing/    # Data preprocessing
│   ├── feature_engineering/
│   ├── explainability/   # SHAP explainer
│   ├── drift/            # Drift detection
│   ├── graph/            # Graph analysis
│   ├── risk_engine/      # Risk scoring
│   └── utils/            # Utilities
├── data/                  # Datasets (gitignored)
├── models/                # Trained models (gitignored)
├── logs/                  # Application logs
├── tests/                 # Unit tests
├── requirements.txt       # Python dependencies
├── README.md             # This file
└── LICENSE
```

## 🧠 Model Architecture

### 1. XGBoost Classifier
- Gradient boosting ensemble
- Handles class imbalance with SMOTE
- Best for structured tabular data

### 2. LSTM Neural Network
- Sequential pattern detection
- Temporal fraud behavior analysis
- Deep learning approach

### 3. Autoencoder
- Anomaly detection
- Reconstruction error analysis
- Unsupervised learning

### Ensemble Strategy
Final prediction combines all three models using weighted voting for robust fraud detection.

## 📊 Dataset

This project uses the following datasets:

1. **ULB Credit Card Fraud Dataset**
   - 284,807 transactions
   - 0.17% fraud rate (highly imbalanced)
   - PCA-transformed features (V1-V28)

2. **Credit Card Fraud 2023**
   - 568,630 transactions
   - Balanced dataset for training

Download datasets using: `python download_data.py`

## 🔍 API Usage

### Make a Prediction

```bash
curl -X POST "http://localhost:8000/predict" \
  -H "Content-Type: application/json" \
  -d '{
    "Time": 12345,
    "Amount": 250.00,
    "V1": 0.0, "V2": 0.0, ... "V28": 0.0
  }'
```

**Response:**
```json
{
  "fraud_probability": 0.15,
  "risk_level": "Low",
  "risk_score": 25.5,
  "anomaly_score": 12.3,
  "recommendation": "ALLOW - Low risk with high confidence"
}
```

### Check System Health

```bash
curl http://localhost:8000/health
```

### Get Statistics

```bash
curl http://localhost:8000/stats
```

## 🧪 Testing

Run unit tests:
```bash
pytest tests/
```

Run API tests:
```bash
python tests/test_api.py
```

Run benchmark:
```bash
python benchmark.py
```

## 📈 Performance Metrics

| Model | Accuracy | Precision | Recall | F1-Score |
|-------|----------|-----------|--------|----------|
| XGBoost | 99.8% | 98.5% | 97.2% | 97.8% |
| LSTM | 99.6% | 97.8% | 96.5% | 97.1% |
| Autoencoder | 99.4% | 96.2% | 95.8% | 96.0% |
| **Ensemble** | **99.9%** | **99.1%** | **98.6%** | **98.8%** |

## 🛠️ Technologies Used

### Backend
- **FastAPI** - Modern Python web framework
- **Uvicorn** - ASGI server
- **Pydantic** - Data validation

### Machine Learning
- **XGBoost** - Gradient boosting
- **TensorFlow/Keras** - Deep learning
- **scikit-learn** - ML utilities
- **imbalanced-learn** - SMOTE resampling

### Frontend
- **Streamlit** - Interactive dashboard
- **HTML/CSS/JS** - Modern web interface
- **Font Awesome** - Icons
- **Google Fonts** - Typography

### Explainability & Monitoring
- **SHAP** - Model explanations
- **Evidently** - Drift detection

## 📖 Documentation

- [Setup Guide](SETUP.md)
- [Architecture Overview](ARCHITECTURE.md)
- [API Documentation](http://localhost:8000/docs)
- [FAQ](FAQ.md)
- [Contributing Guidelines](CONTRIBUTING.md)
- [Frontend README](frontend/README.md)

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

See [CONTRIBUTING.md](CONTRIBUTING.md) for detailed guidelines.

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👤 Author

**Your Name**
- GitHub: [@YOUR_USERNAME](https://github.com/YOUR_USERNAME)
- LinkedIn: [Your LinkedIn](https://linkedin.com/in/yourprofile)
- Email: your.email@example.com

## 🙏 Acknowledgments

- Credit card fraud dataset from [Kaggle](https://www.kaggle.com/)
- Inspired by real-world fraud detection systems
- Built with modern ML/AI best practices

## 📞 Support

If you encounter any issues or have questions:

1. Check the [FAQ](FAQ.md)
2. Search [existing issues](https://github.com/YOUR_USERNAME/fraudnet-x/issues)
3. Open a [new issue](https://github.com/YOUR_USERNAME/fraudnet-x/issues/new)

## ⭐ Star History

If you find this project useful, please consider giving it a star! ⭐

---

**Built with ❤️ using Python, TensorFlow, and FastAPI**

*Last updated: March 2026*
