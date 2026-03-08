import streamlit as st
import time
from datetime import datetime

# ==========================================
# 1. Page Configuration & Custom CSS
# ==========================================
st.set_page_config(
    page_title="Ninja Brain: Control Tower",
    page_icon="🏢",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
    <style>
    .terminal-box {
        background-color: #0f172a; 
        color: #38bdf8; 
        font-family: 'Courier New', Courier, monospace; 
        padding: 20px; 
        border-radius: 10px; 
        height: 450px; 
        overflow-y: auto;
        border: 1px solid #334155;
        box-shadow: inset 0 0 15px #000000;
        line-height: 1.6;
    }
    .log-time {color: #64748b;}
    .log-agent {color: #fbbf24; font-weight: bold;}
    .log-action {color: #10b981;}
    .log-alert {color: #ef4444; font-weight: bold;}
    
    .metric-card {
        background-color: white; 
        padding: 20px; 
        border-radius: 10px; 
        box-shadow: 0 4px 6px rgba(0,0,0,0.05);
        border-top: 4px solid #3b82f6;
    }
    
    div[data-testid="metric-container"] {
        transition: all 0.3s ease;
    }
    </style>
""", unsafe_allow_html=True)

# ==========================================
# 2. Shared State Database (LangGraph Memory)
# ==========================================
if 'global_state' not in st.session_state:
    st.session_state.global_state = {
        "warehouse_capacity": 65.0,
        "fleet_availability": 92.0,
        "spot_rate_multiplier": 1.0,
        "customer_sentiment": 88.0,
        "active_alerts": 0
    }

if 'agent_logs' not in st.session_state:
    st.session_state.agent_logs = []

if 'active_scenario' not in st.session_state:
    st.session_state.active_scenario = None

# ==========================================
# 3. Live Streaming Terminal Logic
# ==========================================
def render_metrics(container):
    """Dynamically updates the top metric row."""
    s = st.session_state.global_state
    with container.container():
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Warehouse Capacity", f"{s['warehouse_capacity']:.1f}%", "CRITICAL" if s['warehouse_capacity'] > 90 else "Normal", delta_color="inverse")
        col2.metric("Fleet Availability", f"{s['fleet_availability']:.1f}%", "DEFICIT" if s['fleet_availability'] < 60 else "Healthy")
        col3.metric("Dynamic Spot Rate", f"{s['spot_rate_multiplier']:.2f}x", "Throttling Active" if s['spot_rate_multiplier'] > 1.0 else "Standard", delta_color="normal")
        col4.metric("CSAT Sentiment Score", f"{s['customer_sentiment']:.1f}/100", "Mitigated" if s['active_alerts'] > 0 else "Stable")

def stream_log(log_container, metric_container, agent, message, level="info", delay=0.7):
    """Appends a log, updates the terminal HTML, and refreshes metrics instantly."""
    timestamp = datetime.now().strftime("%H:%M:%S.%f")[:-3]
    color_class = "log-action" if level == "info" else "log-alert"
    
    log_entry = f"<span class='log-time'>[{timestamp}]</span> <span class='log-agent'>[{agent}]</span> <span class='{color_class}'>{message}</span><br>"
    st.session_state.agent_logs.append(log_entry)
    
    logs_html = "".join(st.session_state.agent_logs)
    log_container.markdown(f"<div class='terminal-box'>{logs_html}</div>", unsafe_allow_html=True)
    
    render_metrics(metric_container)
    time.sleep(delay)

# ==========================================
# 4. Agentic Orchestration Scenarios
# ==========================================
def run_scenario(scenario_id, log_container, metric_container):
    st.session_state.agent_logs = []
    st.session_state.global_state["active_alerts"] += 1
    
    if scenario_id == "A":
        stream_log(log_container, metric_container, "Supervisory Controller", "EXTERNAL SHOCK DETECTED: 11.11 Mega Sale Volume Surge Injected.", "alert")
        stream_log(log_container, metric_container, "🧠 Agent 1: Demand Forecast Agent", "Analyzing API inputs. Forecasting 250% volume spike in next 48 hours.")
        
        st.session_state.global_state["warehouse_capacity"] = 98.5
        stream_log(log_container, metric_container, "🏭 Agent 3: Warehouse Agent", "Evaluating floor space. WARNING: Projected intake exceeds physical capacity (Estimated 98.5%).", "alert")
        
        stream_log(log_container, metric_container, "Supervisory Controller", "Conflict detected. Requesting resolution between Pricing and Route Agents.")
        
        st.session_state.global_state["spot_rate_multiplier"] = 1.18
        stream_log(log_container, metric_container, "💰 Agent 5: Pricing Agent", "EXECUTING YIELD MANAGEMENT: Increasing Spot Rates by 18% for non-contractual shipments to throttle intake.")
        
        st.session_state.global_state["fleet_availability"] = 75.0
        stream_log(log_container, metric_container, "🚚 Agent 2: Route Optimization Agent", "Pre-booking 45x 3PL (Third-Party Logistics) trucks before market 'Panic Rates' activate.")
        stream_log(log_container, metric_container, "Supervisory Controller", "Consensus reached. Silo-Tax avoided. System stabilized under new parameters.")
        st.toast("Scenario A Completed Successfully!", icon="✅")

    elif scenario_id == "B":
        stream_log(log_container, metric_container, "Supervisory Controller", "EXTERNAL SHOCK DETECTED: Severe Monsoon Flooding in Sector 4.", "alert")
        
        st.session_state.global_state["fleet_availability"] = 45.0
        stream_log(log_container, metric_container, "🚚 Agent 2: Route Optimization Agent", "GNN reports 12 major arteries blocked. Re-optimizing 4,500 pending deliveries. Fleet efficiency dropping.", "alert")
        
        st.session_state.global_state["warehouse_capacity"] = 85.0
        stream_log(log_container, metric_container, "🏭 Agent 3: Warehouse Agent", "Scanning manifests. 850 parcels flagged for inaccessible zones. Halting morning load-out for these nodes to save space.")
        
        st.session_state.global_state["customer_sentiment"] = 84.5
        stream_log(log_container, metric_container, "📞 Agent 4: Customer Support Agent", "Action Triggered: Pulling delay contexts. Dispatching 850 proactive WhatsApp SMS via RAG engine with rescheduling links.")
        
        stream_log(log_container, metric_container, "Supervisory Controller", "Risk mitigated. Proactive customer communication executed before WISMO tickets spiked.")
        st.toast("Scenario B Completed Successfully!", icon="✅")

    elif scenario_id == "C":
        stream_log(log_container, metric_container, "Supervisory Controller", "INTERNAL SHOCK DETECTED: Hub Labor Shortage. 20% of sorting staff reported sick.", "alert")
        
        st.session_state.global_state["warehouse_capacity"] = 89.0
        stream_log(log_container, metric_container, "🏭 Agent 3: Warehouse Agent", "Throughput dropping. High risk of sorting backlog accumulating on the floor.", "alert")
        
        stream_log(log_container, metric_container, "🚚 Agent 2: Route Optimization Agent", "Adjusting dispatch schedules. Delaying outbound truck departures by 45 minutes to align with slower sorting speeds.")
        
        st.session_state.global_state["customer_sentiment"] = 86.0
        stream_log(log_container, metric_container, "📞 Agent 4: Customer Support Agent", "Syncing with Route Agent. Dynamically pushing ETA windows back by 1 hour on the tracking portal.")
        
        st.session_state.global_state["spot_rate_multiplier"] = 1.05
        stream_log(log_container, metric_container, "💰 Agent 5: Pricing Agent", "Slightly increasing premium 'Next-Day' delivery prices to naturally reduce urgent volume pressure today.")
        stream_log(log_container, metric_container, "Supervisory Controller", "System realigned. Operational cadence adjusted to match available labor.")
        st.toast("Scenario C Completed Successfully!", icon="✅")

    elif scenario_id == "D":
        stream_log(log_container, metric_container, "Supervisory Controller", "MARKET SHIFT DETECTED: Primary competitor slashed e-commerce delivery rates by 15%.")
        
        stream_log(log_container, metric_container, "💰 Agent 5: Pricing Agent", "Market share at risk. Proposing targeted 12% discount campaign for top-tier merchants to maintain volume.", "alert")
        
        stream_log(log_container, metric_container, "🧠 Agent 1: Demand Forecast Agent", "Simulating price drop. Forecasting a 15% recovery in parcel volume over the next 5 days if discount is applied.")
        
        st.session_state.global_state["warehouse_capacity"] = 78.0
        stream_log(log_container, metric_container, "🏭 Agent 3: Warehouse Agent", "Capacity check complete. Current utilization is 65%. We have physical headroom to absorb the projected 15% volume increase.")
        
        st.session_state.global_state["spot_rate_multiplier"] = 0.88
        stream_log(log_container, metric_container, "Supervisory Controller", "Proposal approved. Pricing Agent authorized to deploy new API contracts. Warehouse on standby for volume influx.")
        st.toast("Scenario D Completed Successfully!", icon="✅")

# ==========================================
# 5. Main UI & Interactive Layout
# ==========================================
st.title("Multi-Agent AI Control Tower")
st.markdown("The digital connective tissue: A Stateful, Cyclic Graph orchestrated via LangGraph to eliminate Operational Silos and unlock dynamic Yield Management.")

# Placeholder for dynamic metrics
st.markdown("### 🌐 Global Shared State Database")
metric_container = st.empty()
render_metrics(metric_container)

st.markdown("---")

# Split into Sidebar (Left, 1.2 ratio) and Main (Right, 2.8 ratio)
col_sidebar, col_main = st.columns([1.2, 2.8])

with col_sidebar:
    st.markdown("### ⚡ Execute Playbooks")
    st.markdown("Trigger cross-functional scenarios to watch the AI agents negotiate.")
    
    # Buttons now only update the session state and trigger a rerun
    if st.button("🛒 A: Demand Surge (11.11)", use_container_width=True):
        st.session_state.active_scenario = "A"
        st.rerun()
    if st.button("⛈️ B: Monsoon Flooding", use_container_width=True):
        st.session_state.active_scenario = "B"
        st.rerun()
    if st.button("👷 C: Labor Shortage", use_container_width=True):
        st.session_state.active_scenario = "C"
        st.rerun()
    if st.button("📉 D: Competitor Price War", use_container_width=True):
        st.session_state.active_scenario = "D"
        st.rerun()
        
    st.markdown("---")
    if st.button("🔄 Reset Global State", use_container_width=True):
        st.session_state.global_state = {"warehouse_capacity": 65.0, "fleet_availability": 92.0, "spot_rate_multiplier": 1.0, "customer_sentiment": 88.0, "active_alerts": 0}
        st.session_state.agent_logs = []
        st.session_state.active_scenario = None
        st.rerun()

with col_main:
    # Use tabs for better UI organization
    tab1, tab2 = st.tabs(["💬 Live Agent Communications", "🧠 LangGraph Architecture"])
    
    with tab1:
        # The terminal is now correctly placed INSIDE the main tab
        terminal_placeholder = st.empty()
        
        # Check if a scenario was triggered by the buttons
        if st.session_state.active_scenario:
            run_scenario(st.session_state.active_scenario, terminal_placeholder, metric_container)
            # Reset scenario state so it doesn't loop infinitely
            st.session_state.active_scenario = None
        else:
            # Render existing logs or default message if idle
            logs_html = "".join(st.session_state.agent_logs)
            if logs_html:
                terminal_placeholder.markdown(f"<div class='terminal-box'>{logs_html}</div>", unsafe_allow_html=True)
            else:
                terminal_placeholder.markdown(f"<div class='terminal-box'><span style='color: gray;'>Awaiting system events... The agentic board of directors is standing by.</span></div>", unsafe_allow_html=True)
            
    with tab2:
        st.markdown("""
        <div style='background-color: white; padding: 30px; border-radius: 10px; border: 1px solid #e2e8f0; box-shadow: 0 4px 6px rgba(0,0,0,0.05);'>
            <h3 style='text-align: center; color: #0f172a; margin-top: 0;'>Supervisory Controller</h3>
            <div style='text-align: center; font-size: 24px; color: #94a3b8;'>⬇️ ⬆️</div>
            <div style='display: flex; justify-content: space-around; align-items: center; margin-top: 15px;'>
                <div style='text-align: center; background: #eff6ff; padding: 15px; border-radius: 8px; width: 30%; border: 1px solid #bfdbfe;'>
                    <b>🧠 Agent 1</b><br>Demand Forecast
                </div>
                <div style='text-align: center; background: #eff6ff; padding: 15px; border-radius: 8px; width: 30%; border: 1px solid #bfdbfe;'>
                    <b>🚚 Agent 2</b><br>Route Optimization
                </div>
                <div style='text-align: center; background: #eff6ff; padding: 15px; border-radius: 8px; width: 30%; border: 1px solid #bfdbfe;'>
                    <b>🏭 Agent 3</b><br>Warehouse Agent
                </div>
            </div>
            <div style='text-align: center; font-size: 20px; font-weight: bold; margin: 25px 0; color: #3b82f6; background: #f8fafc; padding: 10px; border-radius: 5px;'>
                🔄 Shared State Database (Real-time Sync) 🔄
            </div>
            <div style='display: flex; justify-content: space-around; align-items: center;'>
                <div style='text-align: center; background: #eff6ff; padding: 15px; border-radius: 8px; width: 45%; border: 1px solid #bfdbfe;'>
                    <b>📞 Agent 4</b><br>Customer Support
                </div>
                <div style='text-align: center; background: #eff6ff; padding: 15px; border-radius: 8px; width: 45%; border: 1px solid #bfdbfe;'>
                    <b>💰 Agent 5</b><br>Pricing Agent
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)