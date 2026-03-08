import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from datetime import datetime, timedelta

# ==========================================
# 1. Page Configuration & UI Setup
# ==========================================
st.set_page_config(
    page_title="Ninja Brain: Demand Forecasting",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for premium aesthetic
st.markdown("""
    <style>
    .main {background-color: #f8fafc;}
    .stMetric {background-color: white; padding: 15px; border-radius: 10px; box-shadow: 0 1px 3px rgba(0,0,0,0.1);}
    .alert-box {padding: 15px; border-radius: 8px; margin-top: 15px; font-weight: bold;}
    .alert-danger {background-color: #fee2e2; color: #991b1b; border-left: 5px solid #ef4444;}
    .alert-safe {background-color: #dcfce7; color: #166534; border-left: 5px solid #22c55e;}
    </style>
""", unsafe_allow_html=True)

# ==========================================
# 2. TFT Model Simulator (Zero-Dependency Engine)
# ==========================================
@st.cache_data
def generate_forecast(hub_name, promo_event, weather_status):
    """
    Simulates the output of a Temporal Fusion Transformer (TFT).
    Generates historical data and P10, P50, P90 quantile forecasts based on covariates.
    """
    np.random.seed(42) # For reproducible UI demos
    
    # Base configuration per hub
    hub_baselines = {
        "Tuas Mega Hub (SG)": {"base": 25000, "cap": 50000},
        "Jakarta Central (ID)": {"base": 40000, "cap": 75000},
        "Manila North (PH)": {"base": 30000, "cap": 55000}
    }
    
    base_vol = hub_baselines[hub_name]["base"]
    capacity = hub_baselines[hub_name]["cap"]
    
    # 1. Generate Historical Data (Past 14 Days)
    today = datetime.today()
    dates_hist = [today - timedelta(days=x) for x in range(14, 0, -1)]
    
    # Simulate weekly seasonality (dips on weekends)
    hist_vol = [base_vol + (np.sin(i) * 5000) + np.random.randint(-2000, 2000) for i in range(14)]
    df_hist = pd.DataFrame({"Date": dates_hist, "Volume": hist_vol, "Type": "Historical"})
    
    # 2. Generate Future Forecast Data (Next 7 Days)
    dates_future = [today + timedelta(days=x) for x in range(7)]
    
    # Apply External Covariates (Multiplier Logic)
    promo_multiplier = 1.0
    if promo_event == "Payday Sale": promo_multiplier = 1.4
    elif promo_event == "11.11 Mega Sale": promo_multiplier = 2.2
    
    weather_variance = 0.1 # Base uncertainty (10%)
    if weather_status == "Light Rain": weather_variance = 0.15
    elif weather_status == "Heavy Monsoon": weather_variance = 0.35 # Monsoon drastically increases uncertainty
    
    # Calculate Quantiles
    base_future = [base_vol * promo_multiplier + (np.sin(i+14) * 5000) for i in range(7)]
    
    p50 = np.array(base_future)
    p10 = p50 * (1 - weather_variance) # Optimistic/Low volume
    p90 = p50 * (1 + weather_variance) # Pessimistic/High volume (Stress case)
    
    df_future = pd.DataFrame({
        "Date": dates_future,
        "P10": p10.astype(int),
        "P50": p50.astype(int),
        "P90": p90.astype(int),
        "Type": "Forecast"
    })
    
    return df_hist, df_future, capacity

# ==========================================
# 3. Sidebar: Telemetry & Exogenous Inputs
# ==========================================
with st.sidebar:
    st.markdown("## 🥷 **Ninja Brain**")
    st.markdown("### 🎛️ Exogenous Variables")
    st.markdown("Adjust these real-time signals to see how the TFT model updates its multi-horizon forecast.")
    
    selected_hub = st.selectbox("📍 Select Sorting Hub", ["Tuas Mega Hub (SG)", "Jakarta Central (ID)", "Manila North (PH)"])
    
    st.markdown("---")
    promo_event = st.radio(
        "🛒 E-commerce Calendar Signal", 
        ["Standard Day", "Payday Sale", "11.11 Mega Sale"],
        help="Simulates API feeds from platforms like Lazada/Shopee."
    )
    
    weather_status = st.select_slider(
        "⛈️ 48-Hour Weather Forecast", 
        options=["Clear", "Light Rain", "Heavy Monsoon"],
        help="Monsoons don't just delay trucks; they increase the uncertainty (variance) of the predictive model."
    )
    
    st.markdown("---")
    st.button("🔄 Force Model Retrain", use_container_width=True)

# Fetch Data based on inputs
df_hist, df_future, MAX_CAPACITY = generate_forecast(selected_hub, promo_event, weather_status)

# Calculate KPIs
current_vol = int(df_hist['Volume'].iloc[-1])
peak_p50 = int(df_future['P50'].max())
peak_p90 = int(df_future['P90'].max())
capacity_utilization = (peak_p90 / MAX_CAPACITY) * 100

# ==========================================
# 4. Main Dashboard UI
# ==========================================
st.title("Anticipating the Surge")
st.markdown("**High-Precision Demand Forecasting Engine** powered by Temporal Fusion Transformers (TFT).")

# KPI Row
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Current Daily Volume", f"{current_vol:,}", "Baseline")
with col2:
    st.metric("Predicted Peak (P50)", f"{peak_p50:,}", f"{(peak_p50-current_vol)/current_vol*100:+.1f}% vs Today")
with col3:
    st.metric("Worst-Case Scenario (P90)", f"{peak_p90:,}", help="The 90th percentile prediction. Hub managers use this for labor scheduling.")
with col4:
    st.metric("Max Hub Capacity", f"{MAX_CAPACITY:,}", "Physical Hard Limit", delta_color="off")

# ==========================================
# 5. Interactive Plotly Charting
# ==========================================
st.markdown("### 📊 21-Day Volume Horizon (Historical + TFT Quantiles)")

fig = go.Figure()

# Plot Historical Data
fig.add_trace(go.Scatter(
    x=df_hist['Date'], y=df_hist['Volume'], 
    mode='lines+markers', name='Actual Volume', 
    line=dict(color='#334155', width=3)
))

# Plot Forecast P90 (Top Band)
fig.add_trace(go.Scatter(
    x=df_future['Date'], y=df_future['P90'], 
    mode='lines', name='P90 (Worst-Case)', 
    line=dict(width=0), showlegend=False
))

# Plot Forecast P10 (Bottom Band) with Shading to P90
fig.add_trace(go.Scatter(
    x=df_future['Date'], y=df_future['P10'], 
    mode='lines', name='Forecast Uncertainty (P10-P90)', 
    line=dict(width=0), fill='tonexty', fillcolor='rgba(59, 130, 246, 0.2)'
))

# Plot Forecast P50 (Expected)
fig.add_trace(go.Scatter(
    x=df_future['Date'], y=df_future['P50'], 
    mode='lines+markers', name='P50 (Expected Forecast)', 
    line=dict(color='#2563eb', width=3, dash='dash')
))

# Plot Hard Capacity Line
fig.add_trace(go.Scatter(
    x=list(df_hist['Date']) + list(df_future['Date']), 
    y=[MAX_CAPACITY] * 21, 
    mode='lines', name='Max Sorting Capacity', 
    line=dict(color='#ef4444', width=2, dash='dot')
))

# Chart Formatting
fig.update_layout(
    height=450,
    margin=dict(l=0, r=0, t=30, b=0),
    plot_bgcolor='white',
    hovermode="x unified",
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
)
fig.update_xaxes(showgrid=True, gridwidth=1, gridcolor='#f1f5f9')
fig.update_yaxes(showgrid=True, gridwidth=1, gridcolor='#f1f5f9', title="Parcels per Day")

st.plotly_chart(fig, use_container_width=True)

# ==========================================
# 6. Agentic Orchestration Hook (Control Tower Link)
# ==========================================
st.markdown("### ⚡ Agentic Orchestration Status")

if capacity_utilization >= 95:
    st.markdown(f"""
    <div class="alert-box alert-danger">
        🚨 CAPACITY BREACH DETECTED: P90 Forecast indicates {capacity_utilization:.1f}% utilization. <br>
        <b>Action Taken:</b> Demand Agent has automatically notified the <i>Pricing Agent</i> to throttle intake via Spot Rate adjustments, and the <i>Route Agent</i> to pre-book 3PL trucks.
    </div>
    """, unsafe_allow_html=True)
else:
    st.markdown(f"""
    <div class="alert-box alert-safe">
        ✅ SYSTEM STABLE: P90 Forecast indicates {capacity_utilization:.1f}% utilization. <br>
        <b>Action Taken:</b> Standard operations. No multi-agent intervention required at this time.
    </div>
    """, unsafe_allow_html=True)