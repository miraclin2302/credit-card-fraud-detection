# FraudNet-X: Frequently Asked Questions (FAQ)

## 📚 General Questions

### Q1: What is FraudNet-X?
**A:** FraudNet-X is a production-ready, research-level credit card fraud detection system that combines XGBoost, LSTM, Autoencoders, and Graph-based detection into a hybrid ensemble. It features cost-sensitive learning, drift detection, and SHAP-based explainability.

### Q2: What makes FraudNet-X different from other fraud detection systems?
**A:** Key differentiators:
- **No data leakage**: Proper train-test split architecture
- **Cost-sensitive**: Optimized for real business costs (FN=$100k, FP=$500)
- **Hybrid ensemble**: Combines 4 different model types
- **Explainable**: SHAP integration for regulatory compliance
- **Adaptive**: Automatic drift detection and retraining
- **Production-ready**: FastAPI + Docker deployment

### Q3: Is this suitable for production use?
**A:** Yes! FraudNet-X includes:
- RESTful API with FastAPI
- Docker containerization
- Comprehensive testing
- Logging and monitoring
- Configuration management
- Documentation

However, ensure you:
- Test thoroughly with your specific data
- Tune hyperparameters for your use case
- Implement proper security (authentication, HTTPS)
- Set up production monitoring

---

## 🚀 Setup & Installation

### Q4: What are the system requirements?
**A:**
- **OS**: Windows 10+, macOS 10.14+, or Linux (Ubuntu 18.04+)
- **Python**: 3.10 or higher
- **RAM**: 8GB minimum, 16GB recommended
- **Storage**: 5GB free space
- **CPU**: Multi-core processor recommended

### Q5: How do I install FraudNet-X?
**A:** Quick installation:
```bash
# Clone repository
git clone https://github.com/yourusername/fraudnet-x.git
cd fraudnet-x

# Run quick start (Windows)
quickstart.bat

# Or manually:
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

See [SETUP.md](SETUP.md) for detailed instructions.

### Q6: Where do I get the dataset?
**A:** The dataset is available on Kaggle:
1. Create a Kaggle account at https://www.kaggle.com
2. Get your API token from https://www.kaggle.com/account
3. Run: `python download_data.py`

Or manually download from: https://www.kaggle.com/mlg-ulb/creditcardfraud

### Q7: Installation fails with "ModuleNotFoundError". What should I do?
**A:**
```bash
# Make sure virtual environment is activated
source venv/bin/activate  # Linux/macOS
venv\Scripts\activate     # Windows

# Upgrade pip
pip install --upgrade pip

# Reinstall dependencies
pip install -r requirements.txt

# If specific package fails (e.g., TensorFlow):
pip install tensorflow==2.13.0 --no-cache-dir
```

---

## 🧠 Model Training

### Q8: How long does model training take?
**A:** On a modern laptop (4-core CPU, 16GB RAM):
- XGBoost: 5-10 minutes
- LSTM: 10-15 minutes
- Autoencoder: 5-10 minutes
- Graph building: 2-3 minutes
- **Total: 25-40 minutes**

GPU acceleration can reduce LSTM/Autoencoder training by 3-5x.

### Q9: Do I need a GPU to train the models?
**A:** No, but it helps:
- **CPU**: All models work fine, LSTM/Autoencoder are slower
- **GPU**: Significantly faster for LSTM and Autoencoder (3-5x speedup)

TensorFlow will automatically use GPU if available (CUDA-compatible NVIDIA GPU).

### Q10: Can I use my own dataset?
**A:** Yes! Your dataset should:
- Be in CSV format
- Have a column named 'Class' (0=legitimate, 1=fraud)
- Have numerical features

Modify `src/preprocessing/preprocessor.py` if your dataset has different:
- Column names
- Feature types
- Target encoding

### Q11: How do I tune hyperparameters?
**A:** Edit the training script or create a config file:

```python
# In src/utils/train.py

# XGBoost parameters
xgb_params = {
    'max_depth': 6,           # Tree depth (3-10)
    'learning_rate': 0.1,     # Learning rate (0.01-0.3)
    'n_estimators': 200,      # Number of trees (100-500)
    'subsample': 0.8,         # Sample ratio (0.6-1.0)
}

# LSTM parameters
lstm_params = {
    'sequence_length': 10,    # Sequence length (5-20)
    'lstm_units': 64,         # Hidden units (32-128)
    'dropout': 0.3,           # Dropout rate (0.2-0.5)
    'epochs': 50,             # Training epochs (30-100)
}
```

### Q12: What if I get "Out of Memory" errors during training?
**A:**
```python
# Reduce batch size
batch_size = 16  # Default is 32

# For LSTM, reduce sequence length
sequence_length = 5  # Default is 10

# For SMOTE, reduce oversampling ratio
smote = SMOTE(sampling_strategy=0.3)  # Default is 0.5

# Process data in chunks
for chunk in pd.read_csv('data.csv', chunksize=10000):
    process(chunk)
```

---

## 🔧 Model Usage

### Q13: How do I make predictions on new data?
**A:**

**Option 1: Using API**
```python
import requests

transaction = {
    "Time": 12345,
    "V1": -1.5, "V2": 0.8, ..., "V28": 0.5,
    "Amount": 100.50
}

response = requests.post(
    "http://localhost:8000/predict",
    json=transaction
)
print(response.json())
```

**Option 2: Using Python directly**
```python
from src.risk_engine.risk_scorer import HybridRiskScorer
import joblib

# Load models
xgb_model = joblib.load('models/xgboost_model.pkl')
lstm_model = keras.models.load_model('models/lstm_model.h5')
# ... load other models

# Create risk scorer
scorer = HybridRiskScorer(xgb_model, lstm_model, ae_model, graph_detector)

# Make prediction
result = scorer.calculate_risk_score(
    xgb_proba=0.8,
    lstm_score=0.6,
    anomaly_score=0.7,
    graph_score=0.5
)
print(result)
```

### Q14: What do the risk scores mean?
**A:** Risk scores range from 0-100:
- **0-25**: Low risk (approve transaction)
- **25-50**: Medium risk (additional verification)
- **50-75**: High risk (manual review)
- **75-100**: Critical risk (likely fraud, block)

### Q15: How accurate are the predictions?
**A:** On the ULB Credit Card dataset:
- **Recall**: 93%+ (catches 93% of fraud)
- **Precision**: 5%+ (5% of flagged transactions are fraud)
- **ROC-AUC**: 97%+
- **False Positive Rate**: ~3%

Real-world performance may vary based on your specific data.

### Q16: Why is precision so low (5%)?
**A:** This is expected with highly imbalanced data (0.172% fraud):
- **High Recall (93%)**: We catch most fraud (critical!)
- **Low Precision (5%)**: Some false positives are acceptable

Example: Flag 100 transactions → 5 are actual fraud, 95 are false alarms
- Cost of 5 missed frauds: 5 × $100,000 = $500,000
- Cost of 95 false alarms: 95 × $500 = $47,500
- **Net savings by flagging**: $500,000 - $47,500 = $452,500!

The system is optimized for **total cost**, not just accuracy.

---

## 🌐 Deployment

### Q17: How do I deploy FraudNet-X to production?
**A:**

**Option 1: Docker (Recommended)**
```bash
# Build and run
docker-compose up -d

# Services available:
# API: http://localhost:8000
# Dashboard: http://localhost:8501
```

**Option 2: Cloud Deployment**
```bash
# AWS (Elastic Beanstalk, ECS, or EC2)
# Google Cloud (App Engine, Cloud Run, or GCE)
# Azure (App Service or Container Instances)

# Example Dockerfile is provided
docker build -t fraudnet-x .
docker push your-registry/fraudnet-x:latest
```

**Option 3: Kubernetes**
```yaml
# Create Kubernetes deployment
kubectl apply -f k8s/deployment.yaml
```

### Q18: How do I enable HTTPS?
**A:**
```python
# Option 1: Use reverse proxy (NGINX, Traefik)
# Recommended for production

# Option 2: Use SSL in uvicorn
# In api/main.py
if __name__ == "__main__":
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        ssl_keyfile="/path/to/key.pem",
        ssl_certfile="/path/to/cert.pem"
    )
```

### Q19: How do I add authentication?
**A:**
```python
# Install dependencies
pip install python-jose[cryptography] passlib

# In api/main.py
from fastapi.security import OAuth2PasswordBearer

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

@app.post("/predict")
async def predict(
    transaction: TransactionInput,
    token: str = Depends(oauth2_scheme)
):
    # Verify token
    user = verify_token(token)
    # Process prediction
    ...
```

See FastAPI authentication docs: https://fastapi.tiangolo.com/tutorial/security/

---

## 📊 Performance & Optimization

### Q20: How fast are the predictions?
**A:**
- **Single prediction**: <100ms
- **Batch (100 transactions)**: ~2-3 seconds
- **Throughput**: 100-300 predictions/second

Bottleneck is usually LSTM inference. Use batching for better throughput.

### Q21: How can I improve prediction speed?
**A:**

**1. Use batch predictions:**
```python
# Instead of:
for transaction in transactions:
    predict(transaction)

# Do:
predict_batch(transactions)
```

**2. Optimize LSTM:**
```python
# Use smaller models
lstm_units = 32  # Instead of 64

# Reduce sequence length
sequence_length = 5  # Instead of 10

# Use quantization (TensorFlow Lite)
```

**3. Cache results:**
```python
# Use Redis for caching
import redis
cache = redis.Redis()

if cache.exists(transaction_hash):
    return cache.get(transaction_hash)
```

**4. Use GPU:**
```python
# TensorFlow will automatically use GPU if available
# Ensure CUDA is installed for NVIDIA GPUs
```

### Q22: How much memory does the system use?
**A:**
- **Models loaded**: ~500MB-1GB
- **Per prediction**: ~10-50MB
- **Peak training**: ~4GB

For production, 8GB RAM is sufficient for moderate load.

---

## 🔍 Explainability & Interpretability

### Q23: How do I get explanations for predictions?
**A:**
```python
# Via API
response = requests.post(
    "http://localhost:8000/explain",
    json={"transaction": transaction}
)

explanation = response.json()
print(explanation['top_contributors'])
print(explanation['explanation_text'])

# Via Python
from src.explainability.shap_explainer import SHAPExplainer

explainer = SHAPExplainer(xgb_model, X_train_sample)
explanation = explainer.explain_prediction(transaction)
```

### Q24: What are SHAP values?
**A:** SHAP (SHapley Additive exPlanations) values show feature contributions:
- **Positive values**: Increase fraud probability
- **Negative values**: Decrease fraud probability
- **Magnitude**: Strength of contribution

Example:
```
Top Risk Factors:
  V14: +0.35 (unusual transaction pattern)
  Amount: +0.22 (high amount for this user)
  V10: -0.15 (typical behavior indicator)
```

### Q25: How can I visualize SHAP explanations?
**A:**
```python
import shap
import matplotlib.pyplot as plt

# Force plot for single prediction
shap.force_plot(
    explainer.expected_value,
    shap_values[0],
    X.iloc[0]
)

# Summary plot for global importance
shap.summary_plot(shap_values, X)

# Dependence plot for feature interaction
shap.dependence_plot("V14", shap_values, X)
```

---

## 🔄 Drift Detection & Retraining

### Q26: What is drift detection?
**A:** Drift detection monitors when your model's performance degrades over time due to:
- **Data drift**: Input distribution changes
- **Concept drift**: Fraud patterns evolve
- **Performance drift**: Model accuracy decreases

FraudNet-X uses ADWIN to automatically detect these changes.

### Q27: When should I retrain the model?
**A:** Retrain when:
- **Drift detected**: ADWIN detects significant changes
- **Performance drops**: Recall falls below threshold
- **Time-based**: Every N days (e.g., monthly)
- **Business trigger**: New fraud patterns discovered

### Q28: How do I retrain the model?
**A:**
```bash
# Full retraining
python src/utils/train.py \
    --data_path data/new_data.csv \
    --output_dir models/

# Or automated retraining
# Set up cron job (Linux) or Task Scheduler (Windows)
0 2 * * 0 python src/utils/train.py ...  # Every Sunday at 2 AM
```

---

## 🐛 Troubleshooting

### Q29: API returns "Model not found" error
**A:**
```bash
# Ensure models are trained
ls models/
# Should see: xgboost_model.pkl, lstm_model.h5, etc.

# If missing, train models:
python src/utils/train.py --data_path data/creditcard.csv

# Check MODEL_DIR in .env
MODEL_DIR=./models  # Relative to api/main.py
```

### Q30: Dashboard shows "Connection Error"
**A:**
```bash
# 1. Check if API is running
curl http://localhost:8000/health

# 2. Check API URL in dashboard
# In dashboard/app.py:
API_URL = "http://localhost:8000"

# 3. Restart services
docker-compose restart

# 4. Check firewall/ports
# Ensure ports 8000 and 8501 are not blocked
```

### Q31: Predictions seem random or inaccurate
**A:**
1. **Check if models are trained properly:**
   ```python
   # Load and validate
   model = joblib.load('models/xgboost_model.pkl')
   print(model.get_params())
   ```

2. **Verify data preprocessing:**
   ```python
   # Ensure same scaling as training
   scaler = joblib.load('models/scaler.pkl')
   X_scaled = scaler.transform(X)
   ```

3. **Check feature alignment:**
   ```python
   # Features must match training order
   print(model.feature_names_in_)
   ```

### Q32: Tests are failing
**A:**
```bash
# Install test dependencies
pip install pytest pytest-cov

# Run with verbose output
pytest tests/ -v -s

# Run specific test
pytest tests/test_risk_engine.py::TestHybridRiskScorer::test_risk_score -v

# Common issues:
# - Models not trained → Run train.py first
# - Import errors → Check PYTHONPATH
# - Version mismatch → pip install -r requirements.txt
```

---

## 💡 Advanced Topics

### Q33: Can I add more models to the ensemble?
**A:** Yes! Follow this pattern:
```python
# 1. Create new model class
class RandomForestDetector:
    def predict(self, X):
        return self.model.predict_proba(X)[:, 1]

# 2. Add to HybridRiskScorer
class HybridRiskScorer:
    def __init__(self, ..., rf_model, weight_rf=0.1):
        self.rf_model = rf_model
        self.weight_rf = weight_rf
    
    def calculate_risk_score(self, ..., rf_score):
        risk_score = (
            self.weight_xgb * xgb_proba +
            self.weight_lstm * lstm_score +
            self.weight_ae * anomaly_score +
            self.weight_graph * graph_score +
            self.weight_rf * rf_score
        )
```

### Q34: How do I integrate with a database?
**A:**
```python
# Install database driver
pip install sqlalchemy psycopg2  # PostgreSQL
# or
pip install pymongo  # MongoDB

# In api/main.py
from sqlalchemy import create_engine

engine = create_engine('postgresql://user:pass@localhost/fraudnet')

@app.post("/predict")
async def predict(transaction: TransactionInput):
    # Make prediction
    result = scorer.calculate_risk_score(...)
    
    # Save to database
    with engine.connect() as conn:
        conn.execute("""
            INSERT INTO predictions (transaction_id, risk_score, timestamp)
            VALUES (%s, %s, %s)
        """, (transaction.id, result['risk_score'], datetime.now()))
    
    return result
```

### Q35: Can I use streaming data (Apache Kafka)?
**A:** Yes! Here's a template:
```python
from kafka import KafkaConsumer, KafkaProducer

# Consumer for incoming transactions
consumer = KafkaConsumer(
    'transactions',
    bootstrap_servers='localhost:9092'
)

# Producer for predictions
producer = KafkaProducer(
    bootstrap_servers='localhost:9092'
)

for message in consumer:
    transaction = json.loads(message.value)
    
    # Make prediction
    result = scorer.calculate_risk_score(...)
    
    # Send to predictions topic
    producer.send('predictions', json.dumps(result).encode())
```

---

## 📞 Support & Community

### Q36: Where can I get help?
**A:**
- **Documentation**: Read README.md, SETUP.md, ARCHITECTURE.md
- **GitHub Issues**: https://github.com/yourusername/fraudnet-x/issues
- **Email**: your.email@example.com
- **Community**: Join our Discord/Slack (if available)

### Q37: How can I contribute?
**A:** See [CONTRIBUTING.md](CONTRIBUTING.md) for:
- Code contribution guidelines
- Development setup
- Testing requirements
- Pull request process

### Q38: Can I use FraudNet-X commercially?
**A:** Yes! FraudNet-X is licensed under MIT License, which allows:
- ✅ Commercial use
- ✅ Modification
- ✅ Distribution
- ✅ Private use

Just include the license and copyright notice.

---

## 📚 Additional Resources

- **XGBoost**: https://xgboost.readthedocs.io/
- **TensorFlow**: https://www.tensorflow.org/
- **SHAP**: https://shap.readthedocs.io/
- **FastAPI**: https://fastapi.tiangolo.com/
- **Streamlit**: https://streamlit.io/
- **Dataset**: https://www.kaggle.com/mlg-ulb/creditcardfraud

---

**Last Updated**: 2024  
**Version**: 1.0.0  

*Don't see your question? Open an issue on GitHub!*
