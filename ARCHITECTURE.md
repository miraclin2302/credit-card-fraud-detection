# FraudNet-X: System Architecture

## 🏗️ High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                         FraudNet-X System                           │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  ┌──────────────┐      ┌──────────────┐      ┌──────────────┐    │
│  │   Frontend   │      │   Backend    │      │    Models    │    │
│  │  (Streamlit) │◄────►│  (FastAPI)   │◄────►│  (ML/DL)     │    │
│  └──────────────┘      └──────────────┘      └──────────────┘    │
│        │                      │                      │             │
│        │                      │                      │             │
│        └──────────────────────┴──────────────────────┘             │
│                               │                                    │
│                               ▼                                    │
│                    ┌──────────────────┐                           │
│                    │  Data Pipeline   │                           │
│                    └──────────────────┘                           │
└─────────────────────────────────────────────────────────────────────┘
```

## 📊 Data Flow

```
Raw Transaction
      │
      ▼
┌──────────────────┐
│  Preprocessing   │  ➜ Remove duplicates, create temporal features
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ Feature Engineer │  ➜ Behavioral features, rolling windows
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  Model Ensemble  │  ➜ XGBoost, LSTM, Autoencoder, Graph
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  Risk Scoring    │  ➜ Weighted combination, risk level
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  Explainability  │  ➜ SHAP values, feature contributions
└────────┬─────────┘
         │
         ▼
   Final Prediction
```

## 🧠 Model Architecture

### 1. XGBoost Classifier
```
Input Features (30)
      │
      ▼
┌─────────────────────┐
│  XGBoost Ensemble   │
│  - max_depth: 6     │
│  - n_estimators: 200│
│  - Cost Matrix      │
│    FN: $100,000     │
│    FP: $500         │
└──────────┬──────────┘
           │
           ▼
    Fraud Probability
```

### 2. LSTM Network
```
Transaction Sequence (10 timesteps)
      │
      ▼
┌────────────────────┐
│ Bidirectional LSTM │
│   (64 units)       │
└─────────┬──────────┘
          │
          ▼
┌────────────────────┐
│   Dropout (0.3)    │
└─────────┬──────────┘
          │
          ▼
┌────────────────────┐
│      LSTM          │
│   (32 units)       │
└─────────┬──────────┘
          │
          ▼
┌────────────────────┐
│   Dense (32)       │
│   + Dropout        │
└─────────┬──────────┘
          │
          ▼
┌────────────────────┐
│  Dense (1, sigmoid)│
└─────────┬──────────┘
          │
          ▼
   Sequence Risk Score
```

### 3. Autoencoder
```
Input Features (30)
      │
      ▼
┌────────────────────┐
│  Encoder           │
│  30 → 24 → 18 → 14 │
└─────────┬──────────┘
          │
          ▼
    Latent Space (14)
          │
          ▼
┌────────────────────┐
│  Decoder           │
│  14 → 18 → 24 → 30 │
└─────────┬──────────┘
          │
          ▼
  Reconstructed Output
          │
          ▼
  Reconstruction Error
  (Anomaly Score)
```

### 4. Graph Detector
```
Transaction
      │
      ▼
┌─────────────────────────┐
│  Extract Entities       │
│  - Card ID              │
│  - Device ID            │
│  - Merchant ID          │
└──────────┬──────────────┘
           │
           ▼
┌─────────────────────────┐
│  Build Graph            │
│  - Nodes: Entities      │
│  - Edges: Transactions  │
└──────────┬──────────────┘
           │
           ▼
┌─────────────────────────┐
│  Calculate Metrics      │
│  - Degree Centrality    │
│  - PageRank             │
│  - Community Detection  │
└──────────┬──────────────┘
           │
           ▼
      Graph Risk Score
```

## 🎯 Risk Scoring Engine

```
┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐
│  XGBoost    │  │    LSTM     │  │ Autoencoder │  │    Graph    │
│  (40%)      │  │    (20%)    │  │   (25%)     │  │    (15%)    │
└──────┬──────┘  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘
       │                │                │                │
       └────────────────┴────────────────┴────────────────┘
                               │
                               ▼
                    ┌──────────────────┐
                    │ Weighted Average │
                    └────────┬─────────┘
                             │
                             ▼
                    ┌──────────────────┐
                    │  Risk Score      │
                    │  (0-100)         │
                    └────────┬─────────┘
                             │
              ┌──────────────┼──────────────┐
              ▼              ▼              ▼
        Low (<25)     Medium (25-50)   High (50-75)
                             │
                             ▼
                      Critical (>75)
```

## 🔄 Training Pipeline

```
Raw Data (creditcard.csv)
      │
      ▼
┌──────────────────────┐
│  Load & Validate     │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│  Temporal Features   │
│  - Hour, Day, Week   │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│  Stratified Split    │
│  Train: 60%          │
│  Val: 20%            │
│  Test: 20%           │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│  Feature Engineering │
│  (on train only)     │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│  Scale + SMOTE       │
│  (on train only)     │
└──────────┬───────────┘
           │
           ├─────────────────┬─────────────────┬──────────────┐
           ▼                 ▼                 ▼              ▼
    ┌──────────┐      ┌──────────┐     ┌──────────┐  ┌──────────┐
    │ XGBoost  │      │   LSTM   │     │Autoencoder│  │  Graph   │
    │ Training │      │ Training │     │ Training  │  │ Building │
    └────┬─────┘      └────┬─────┘     └────┬─────┘  └────┬─────┘
         │                 │                 │             │
         └─────────────────┴─────────────────┴─────────────┘
                           │
                           ▼
                    ┌──────────────┐
                    │ Save Models  │
                    └──────────────┘
```

## 🌐 Deployment Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      Docker Compose                         │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌────────────────────────┐    ┌────────────────────────┐ │
│  │    API Container       │    │  Dashboard Container   │ │
│  │  ┌──────────────────┐  │    │  ┌──────────────────┐  │ │
│  │  │   FastAPI        │  │    │  │   Streamlit      │  │ │
│  │  │   (Port 8000)    │  │    │  │   (Port 8501)    │  │ │
│  │  └──────────────────┘  │    │  └──────────────────┘  │ │
│  │  ┌──────────────────┐  │    │                        │ │
│  │  │   Models         │  │    │                        │ │
│  │  │   (Volume)       │  │    │                        │ │
│  │  └──────────────────┘  │    │                        │ │
│  └────────────────────────┘    └────────────────────────┘ │
│              │                            │                │
│              └────────────┬───────────────┘                │
│                           │                                │
└───────────────────────────┼────────────────────────────────┘
                            │
                            ▼
                    External Requests
```

## 📁 Module Dependencies

```
src/
│
├── preprocessing/
│   └── preprocessor.py  ────┐
│                            │
├── feature_engineering/     │
│   └── behavioral_features.py ──┐
│                                │
├── models/                      │
│   ├── xgboost_model.py  ◄──────┤
│   ├── lstm_model.py  ◄─────────┤
│   └── autoencoder.py  ◄────────┤
│                                │
├── graph/                       │
│   └── graph_detector.py  ◄─────┤
│                                │
├── drift/                       │
│   └── drift_detector.py        │
│                                │
├── risk_engine/                 │
│   └── risk_scorer.py  ◄────────┴─── All Models
│                                │
├── explainability/              │
│   └── shap_explainer.py  ◄─────┤
│                                │
└── utils/                       │
    ├── train.py  ◄──────────────┴─── Orchestrates All
    ├── config.py
    └── evaluation.py
```

## 🔍 API Endpoints

```
FastAPI Server (localhost:8000)
│
├── GET /
│   └── Welcome message
│
├── GET /health
│   └── System health status
│
├── POST /predict
│   └── Single transaction prediction
│
├── POST /predict/batch
│   └── Batch predictions
│
├── POST /explain
│   └── SHAP explanation for prediction
│
├── GET /drift/status
│   └── Drift detection status
│
└── GET /metrics
    └── System performance metrics
```

## 📊 Dashboard Pages

```
Streamlit Dashboard (localhost:8501)
│
├── 🏠 Overview
│   ├── Key metrics (Total, Fraud %, High Risk)
│   ├── Fraud vs Legitimate chart
│   └── Recent transactions timeline
│
├── 🔴 Live Monitoring
│   ├── High-risk alerts
│   ├── Real-time transaction feed
│   └── Auto-refresh
│
├── 📊 Analytics
│   ├── Model performance metrics
│   ├── SHAP feature importance
│   ├── Graph network visualization
│   └── Drift detection status
│
├── 🎯 Predictions
│   ├── Interactive transaction testing
│   ├── Custom feature input
│   └── Instant risk assessment
│
└── ⚙️ Settings
    ├── Model weight configuration
    ├── Risk threshold adjustment
    └── System parameters
```

---

## Key Design Principles

1. **Modularity**: Each component is independent and testable
2. **No Data Leakage**: Strict train/test separation
3. **Cost-Sensitivity**: Optimized for business impact
4. **Explainability**: SHAP for model interpretation
5. **Adaptability**: Drift detection for model updates
6. **Scalability**: Docker-ready deployment
7. **Monitoring**: Comprehensive logging and metrics

---

**Version**: 1.0.0
**Last Updated**: 2024
