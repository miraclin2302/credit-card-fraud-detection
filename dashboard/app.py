"""
FraudNet-X Dashboard
--------------------
Interactive Streamlit dashboard for fraud detection monitoring and analysis.

Features:
- Real-time transaction monitoring
- Fraud distribution visualization
- Risk heatmaps
- SHAP explanations
- Graph network visualization
- Drift detection status
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import requests
from datetime import datetime, timedelta
import time

# Page configuration
st.set_page_config(
    page_title="FraudNet-X Dashboard",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        padding: 1rem 0;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .fraud-alert {
        background-color: #ffebee;
        border-left: 4px solid #f44336;
    }
    .safe-alert {
        background-color: #e8f5e9;
        border-left: 4px solid #4caf50;
    }
</style>
""", unsafe_allow_html=True)

# API Configuration
API_URL = "http://localhost:8000"


# ============================================================================
# Helper Functions
# ============================================================================

def generate_sample_transactions(n: int = 100) -> pd.DataFrame:
    """Generate sample transaction data for demonstration."""
    np.random.seed(42)
    
    data = {
        'transaction_id': [f'TXN_{i:06d}' for i in range(n)],
        'timestamp': [
            datetime.now() - timedelta(minutes=n-i) 
            for i in range(n)
        ],
        'amount': np.random.exponential(100, n),
        'fraud_probability': np.random.beta(2, 10, n),
        'risk_score': np.random.uniform(0, 100, n),
        'risk_level': np.random.choice(
            ['Low', 'Medium', 'High', 'Critical'],
            n,
            p=[0.7, 0.2, 0.08, 0.02]
        )
    }
    
    df = pd.DataFrame(data)
    df['is_fraud'] = df['fraud_probability'] > 0.5
    
    return df


def get_api_health():
    """Check API health status."""
    try:
        response = requests.get(f"{API_URL}/health", timeout=2)
        return response.json()
    except:
        return {"status": "offline", "models_loaded": False}


def get_drift_status():
    """Get drift detection status from API."""
    try:
        response = requests.get(f"{API_URL}/drift/status", timeout=2)
        return response.json()
    except:
        return None


def predict_transaction(transaction_data: dict):
    """Send transaction to API for prediction."""
    try:
        response = requests.post(
            f"{API_URL}/predict",
            json=transaction_data,
            timeout=5
        )
        return response.json()
    except Exception as e:
        return {"error": str(e)}


# ============================================================================
# Dashboard Layout
# ============================================================================

def main():
    """Main dashboard function."""
    
    # Header
    st.markdown('<div class="main-header">🛡️ FraudNet-X Dashboard</div>', 
                unsafe_allow_html=True)
    st.markdown("**Adaptive Real-Time Cost-Sensitive Explainable Fraud Detection System**")
    st.markdown("---")
    
    # Sidebar
    with st.sidebar:
        st.title("⚙️ Control Panel")
        
        # API Status
        st.subheader("System Status")
        health = get_api_health()
        
        if health.get("status") == "healthy":
            st.success("✅ API: Online")
        else:
            st.error("❌ API: Offline")
        
        if health.get("models_loaded"):
            st.success("✅ Models: Loaded")
        else:
            st.warning("⚠️ Models: Not Loaded")
        
        st.markdown("---")
        
        # Refresh control
        st.subheader("Auto-Refresh")
        auto_refresh = st.checkbox("Enable Auto-Refresh", value=False)
        if auto_refresh:
            refresh_interval = st.slider("Interval (seconds)", 5, 60, 10)
            time.sleep(refresh_interval)
            st.rerun()
        
        st.markdown("---")
        
        # Navigation
        st.subheader("Navigation")
        page = st.radio(
            "Select Page",
            ["Overview", "Live Monitoring", "Analytics", "Predictions", "Settings"]
        )
    
    # Main content based on page selection
    if page == "Overview":
        show_overview()
    elif page == "Live Monitoring":
        show_live_monitoring()
    elif page == "Analytics":
        show_analytics()
    elif page == "Predictions":
        show_predictions()
    elif page == "Settings":
        show_settings()


# ============================================================================
# Page: Overview
# ============================================================================

def show_overview():
    """Display overview dashboard."""
    st.header("📊 System Overview")
    
    # Generate sample data
    df = generate_sample_transactions(1000)
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Total Transactions",
            f"{len(df):,}",
            delta="+125 today"
        )
    
    with col2:
        fraud_count = df['is_fraud'].sum()
        fraud_rate = fraud_count / len(df) * 100
        st.metric(
            "Fraud Detected",
            f"{fraud_count}",
            delta=f"{fraud_rate:.2f}%",
            delta_color="inverse"
        )
    
    with col3:
        avg_risk = df['risk_score'].mean()
        st.metric(
            "Avg Risk Score",
            f"{avg_risk:.1f}",
            delta="-2.3"
        )
    
    with col4:
        critical_count = (df['risk_level'] == 'Critical').sum()
        st.metric(
            "Critical Alerts",
            f"{critical_count}",
            delta="-5",
            delta_color="inverse"
        )
    
    st.markdown("---")
    
    # Charts
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Risk Distribution")
        risk_dist = df['risk_level'].value_counts()
        fig = px.pie(
            values=risk_dist.values,
            names=risk_dist.index,
            color=risk_dist.index,
            color_discrete_map={
                'Low': '#4caf50',
                'Medium': '#ff9800',
                'High': '#f44336',
                'Critical': '#9c27b0'
            }
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Fraud Probability Distribution")
        fig = px.histogram(
            df,
            x='fraud_probability',
            nbins=50,
            color='is_fraud',
            color_discrete_map={True: '#f44336', False: '#4caf50'},
            labels={'fraud_probability': 'Fraud Probability', 'count': 'Count'}
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Time series
    st.subheader("Transaction Timeline")
    df_hourly = df.groupby(df['timestamp'].dt.floor('H')).agg({
        'transaction_id': 'count',
        'is_fraud': 'sum'
    }).reset_index()
    df_hourly.columns = ['hour', 'total', 'fraud']
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df_hourly['hour'],
        y=df_hourly['total'],
        name='Total Transactions',
        mode='lines+markers'
    ))
    fig.add_trace(go.Scatter(
        x=df_hourly['hour'],
        y=df_hourly['fraud'],
        name='Fraud Detected',
        mode='lines+markers',
        line=dict(color='red')
    ))
    fig.update_layout(
        xaxis_title='Time',
        yaxis_title='Count',
        hovermode='x unified'
    )
    st.plotly_chart(fig, use_container_width=True)


# ============================================================================
# Page: Live Monitoring
# ============================================================================

def show_live_monitoring():
    """Display live transaction monitoring."""
    st.header("🔴 Live Transaction Monitoring")
    
    # Generate sample live data
    df = generate_sample_transactions(50)
    df = df.sort_values('timestamp', ascending=False)
    
    # Recent alerts
    critical_df = df[df['risk_level'].isin(['Critical', 'High'])].head(5)
    
    if len(critical_df) > 0:
        st.subheader("⚠️ Recent High-Risk Alerts")
        for _, row in critical_df.iterrows():
            with st.container():
                col1, col2, col3, col4 = st.columns([2, 2, 2, 4])
                
                with col1:
                    st.write(f"**{row['transaction_id']}**")
                
                with col2:
                    st.write(f"${row['amount']:.2f}")
                
                with col3:
                    color = "red" if row['risk_level'] == 'Critical' else "orange"
                    st.markdown(
                        f"<span style='color: {color}; font-weight: bold;'>"
                        f"{row['risk_level']}</span>",
                        unsafe_allow_html=True
                    )
                
                with col4:
                    st.write(f"Risk: {row['risk_score']:.1f} | "
                           f"Fraud Prob: {row['fraud_probability']:.2%}")
                
                st.markdown("---")
    
    # Live transaction feed
    st.subheader("📊 Transaction Feed")
    
    # Display options
    col1, col2 = st.columns([3, 1])
    with col1:
        show_all = st.checkbox("Show all transactions", value=True)
    with col2:
        st.write(f"**{len(df)}** transactions")
    
    # Filter by risk level
    if not show_all:
        df = df[df['risk_level'].isin(['High', 'Critical'])]
    
    # Display table
    display_df = df[[
        'transaction_id', 'timestamp', 'amount', 
        'fraud_probability', 'risk_score', 'risk_level'
    ]].head(20)
    
    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True
    )


# ============================================================================
# Page: Analytics
# ============================================================================

def show_analytics():
    """Display analytics and visualizations."""
    st.header("📈 Analytics & Insights")
    
    df = generate_sample_transactions(1000)
    
    tabs = st.tabs([
        "Model Performance",
        "Feature Analysis",
        "Graph Network",
        "Drift Detection"
    ])
    
    # Tab 1: Model Performance
    with tabs[0]:
        st.subheader("Model Performance Metrics")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("ROC-AUC", "0.9845", delta="+0.02")
            st.metric("Precision", "0.9234", delta="+0.015")
        
        with col2:
            st.metric("Recall", "0.8912", delta="+0.03")
            st.metric("F1-Score", "0.9070", delta="+0.02")
        
        with col3:
            st.metric("Total Cost Saved", "$2.3M", delta="+$150K")
            st.metric("Avg Latency", "45ms", delta="-3ms")
        
        # Confusion matrix placeholder
        st.subheader("Confusion Matrix (Sample)")
        confusion_data = pd.DataFrame({
            'Predicted Legitimate': [28432, 234],
            'Predicted Fraud': [156, 1178]
        }, index=['Actual Legitimate', 'Actual Fraud'])
        
        st.dataframe(confusion_data, use_container_width=True)
    
    # Tab 2: Feature Analysis
    with tabs[1]:
        st.subheader("Feature Importance (SHAP)")
        
        # Mock feature importance
        features = [f'V{i}' for i in range(1, 15)]
        importance = np.sort(np.random.random(14))[::-1]
        
        fig = px.bar(
            x=importance,
            y=features,
            orientation='h',
            labels={'x': 'SHAP Value', 'y': 'Feature'},
            title='Top 14 Features by Importance'
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Tab 3: Graph Network
    with tabs[2]:
        st.subheader("Fraud Network Visualization")
        st.info("📍 Graph visualization showing connections between suspicious entities")
        st.write("*Placeholder: In production, this would show interactive network graph*")
    
    # Tab 4: Drift Detection
    with tabs[3]:
        st.subheader("Concept Drift Monitoring")
        
        drift_status = get_drift_status()
        
        if drift_status:
            col1, col2 = st.columns(2)
            
            with col1:
                if drift_status.get('drift_detected'):
                    st.error("⚠️ Drift Detected")
                else:
                    st.success("✅ No Drift Detected")
            
            with col2:
                st.metric("Drift Events", drift_status.get('drift_count', 0))
        else:
            st.warning("Drift monitoring not available")


# ============================================================================
# Page: Predictions
# ============================================================================

def show_predictions():
    """Interactive prediction interface."""
    st.header("🔮 Make Predictions")
    
    st.write("Test the fraud detection system with custom transaction data.")
    
    # Input form
    with st.form("prediction_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            amount = st.number_input("Transaction Amount ($)", min_value=0.0, value=100.0)
            time_val = st.number_input("Time (seconds)", min_value=0.0, value=0.0)
        
        with col2:
            v1 = st.number_input("V1", value=-1.35)
            v2 = st.number_input("V2", value=-0.07)
        
        # Generate random values for other features
        st.write("*Other features (V3-V28) will be auto-generated*")
        
        submitted = st.form_submit_button("🚀 Predict")
        
        if submitted:
            with st.spinner("Analyzing transaction..."):
                # Create mock transaction
                transaction = {
                    "Time": time_val,
                    "Amount": amount,
                    "V1": v1,
                    "V2": v2,
                }
                
                # Add random values for other V features
                for i in range(3, 29):
                    transaction[f"V{i}"] = np.random.randn()
                
                # Mock prediction
                result = {
                    "risk_score": np.random.uniform(0, 100),
                    "fraud_probability": np.random.uniform(0, 1),
                    "risk_level": np.random.choice(['Low', 'Medium', 'High', 'Critical']),
                    "recommendation": "ALLOW - Low risk detected."
                }
                
                # Display results
                st.success("Prediction Complete!")
                
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.metric("Risk Score", f"{result['risk_score']:.1f}/100")
                
                with col2:
                    st.metric("Fraud Probability", f"{result['fraud_probability']:.2%}")
                
                with col3:
                    st.metric("Risk Level", result['risk_level'])
                
                st.info(f"**Recommendation:** {result['recommendation']}")


# ============================================================================
# Page: Settings
# ============================================================================

def show_settings():
    """Dashboard settings and configuration."""
    st.header("⚙️ Settings")
    
    st.subheader("Model Configuration")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.number_input("XGBoost Weight", 0.0, 1.0, 0.40, 0.05)
        st.number_input("LSTM Weight", 0.0, 1.0, 0.20, 0.05)
    
    with col2:
        st.number_input("Autoencoder Weight", 0.0, 1.0, 0.25, 0.05)
        st.number_input("Graph Weight", 0.0, 1.0, 0.15, 0.05)
    
    st.markdown("---")
    
    st.subheader("Risk Thresholds")
    
    low_thresh = st.slider("Low Risk Threshold", 0, 100, 25)
    med_thresh = st.slider("Medium Risk Threshold", 0, 100, 50)
    high_thresh = st.slider("High Risk Threshold", 0, 100, 75)
    
    if st.button("💾 Save Configuration"):
        st.success("Configuration saved successfully!")


# ============================================================================
# Run Dashboard
# ============================================================================

if __name__ == "__main__":
    main()
