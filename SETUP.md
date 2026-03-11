# Setup Guide for FraudNet-X

This guide will walk you through setting up FraudNet-X from scratch.

## Table of Contents
1. [System Requirements](#system-requirements)
2. [Installation](#installation)
3. [Data Preparation](#data-preparation)
4. [Training Models](#training-models)
5. [Running the System](#running-the-system)
6. [Troubleshooting](#troubleshooting)

---

## System Requirements

### Minimum Requirements
- **OS**: Windows 10/11, macOS 10.15+, or Linux (Ubuntu 20.04+)
- **RAM**: 8 GB
- **Storage**: 10 GB free space
- **Python**: 3.10 or higher

### Recommended Requirements
- **RAM**: 16 GB
- **Storage**: 20 GB SSD
- **GPU**: NVIDIA GPU with CUDA support (optional, for faster training)

---

## Installation

### Step 1: Install Python

**Windows:**
1. Download Python from [python.org](https://www.python.org/downloads/)
2. Run installer, check "Add Python to PATH"
3. Verify: `python --version`

**macOS:**
```bash
brew install python@3.10
```

**Linux (Ubuntu):**
```bash
sudo apt update
sudo apt install python3.10 python3.10-venv python3-pip
```

### Step 2: Clone Repository

```bash
git clone https://github.com/yourusername/fraudnet-x.git
cd fraudnet-x
```

### Step 3: Create Virtual Environment

**Windows:**
```powershell
python -m venv venv
venv\Scripts\activate
```

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### Step 4: Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

**Expected installation time**: 5-10 minutes

### Step 5: Verify Installation

```bash
python -c "import tensorflow, xgboost, fastapi, streamlit; print('All packages installed successfully!')"
```

---

## Data Preparation

### Option 1: Download from Kaggle (Recommended)

1. **Install Kaggle CLI:**
```bash
pip install kaggle
```

2. **Setup Kaggle API:**
   - Go to [https://www.kaggle.com/account](https://www.kaggle.com/account)
   - Click "Create New API Token"
   - Download `kaggle.json`
   - Place it in:
     - Windows: `C:\Users\<YourUsername>\.kaggle\kaggle.json`
     - macOS/Linux: `~/.kaggle/kaggle.json`

3. **Download Dataset:**
```bash
kaggle datasets download -d mlg-ulb/creditcardfraud
unzip creditcardfraud.zip -d data/
```

### Option 2: Manual Download

1. Go to [Kaggle Credit Card Fraud Dataset](https://www.kaggle.com/mlg-ulb/creditcardfraud)
2. Click "Download"
3. Extract `creditcard.csv`
4. Place in `data/` folder

### Verify Data

```bash
python -c "import pandas as pd; df = pd.read_csv('data/creditcard.csv'); print(f'Loaded {len(df)} transactions')"
```

---

## Training Models

### Quick Training (Default Settings)

```bash
python src/utils/train.py --data_path data/creditcard.csv --output_dir models/
```

**Expected time**: 15-30 minutes

### Training with Custom Settings

```bash
# Use temporal split instead of stratified
python src/utils/train.py \
    --data_path data/creditcard.csv \
    --output_dir models/ \
    --temporal_split

# Disable SMOTE
python src/utils/train.py \
    --data_path data/creditcard.csv \
    --output_dir models/ \
    --use_smote False
```

### Monitor Training Progress

Training will output:
- ✅ Data loading status
- ✅ Preprocessing steps
- ✅ Model training progress
- ✅ Evaluation metrics
- ✅ Model save locations

### Expected Outputs in `models/` folder:

```
models/
├── preprocessor.pkl
├── feature_pipeline.pkl
├── xgboost_model.pkl
├── lstm_model.h5
├── lstm_config.pkl
├── autoencoder.h5
├── autoencoder_config.pkl
├── graph_detector.pkl
├── risk_scorer.pkl
├── shap_explainer.pkl
└── drift_monitor.pkl
```

---

## Running the System

### Start API Server

**Terminal 1:**
```bash
cd api
python main.py
```

API will start at: `http://localhost:8000`

Documentation: `http://localhost:8000/docs`

### Start Dashboard

**Terminal 2:**
```bash
cd dashboard
streamlit run app.py
```

Dashboard will open at: `http://localhost:8501`

### Test the System

**Test API Health:**
```bash
curl http://localhost:8000/health
```

**Make a Prediction:**
```bash
curl -X POST "http://localhost:8000/predict" \
  -H "Content-Type: application/json" \
  -d @tests/sample_transaction.json
```

---

## Docker Deployment (Alternative)

### Prerequisites
- Docker Desktop installed
- Docker Compose installed

### Build and Run

```bash
# Build images
docker-compose build

# Start services
docker-compose up -d

# Check status
docker-compose ps
```

### Access Services

- API: `http://localhost:8000`
- Dashboard: `http://localhost:8501`

### Stop Services

```bash
docker-compose down
```

---

## Troubleshooting

### Issue: "Module not found" errors

**Solution:**
```bash
# Ensure virtual environment is activated
# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate

# Reinstall packages
pip install -r requirements.txt
```

### Issue: "Out of memory" during training

**Solutions:**
1. Close other applications
2. Reduce batch size in `src/utils/train.py`
3. Use smaller SMOTE strategy (e.g., 0.3 instead of 0.5)

### Issue: Training is very slow

**Solutions:**
1. Use GPU if available (install tensorflow-gpu)
2. Reduce number of epochs
3. Use smaller dataset sample for testing

### Issue: API returns "Models not loaded"

**Solution:**
1. Ensure models are trained: Check `models/` folder
2. Update model paths in `api/main.py`
3. Restart API server

### Issue: Dashboard shows "API offline"

**Solution:**
1. Ensure API is running: `http://localhost:8000/health`
2. Check `API_URL` in dashboard config
3. Disable firewall temporarily for testing

### Issue: CUDA errors (GPU)

**Solution:**
```bash
# Use CPU-only TensorFlow
pip uninstall tensorflow
pip install tensorflow-cpu
```

---

## FAQ

**Q: How long does training take?**
A: 15-30 minutes on a modern CPU. With GPU, 5-10 minutes.

**Q: Can I use my own dataset?**
A: Yes! Follow the same format as the Kaggle dataset (30 features + Class column).

**Q: How do I retrain models?**
A: Simply run the training script again. It will overwrite old models.

**Q: Can I deploy to cloud?**
A: Yes! Use Docker images on AWS, GCP, or Azure. See deployment guides.

**Q: How do I update model weights?**
A: Edit `src/utils/config.py` or use environment variables.

---

## Next Steps

1. ✅ Complete setup and training
2. 📊 Explore dashboard features
3. 🧪 Run tests: `pytest tests/ -v`
4. 📖 Read component documentation in each module
5. 🚀 Deploy to production using Docker

---

## Getting Help

- **Documentation**: See README.md
- **Issues**: [GitHub Issues](https://github.com/yourusername/fraudnet-x/issues)
- **Email**: your.email@example.com

---

**Good luck! 🚀**
