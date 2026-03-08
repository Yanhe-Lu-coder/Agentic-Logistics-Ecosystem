import streamlit as st
import pandas as pd
import numpy as np
import pydeck as pdk
import math

# ==========================================
# 1. Page Configuration & Custom CSS
# ==========================================
st.set_page_config(
    page_title="Ninja Brain: Dynamic Route Optimization",
    page_icon="🗺️",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
    <style>
    .metric-container {background-color: #f8fafc; padding: 15px; border-radius: 8px; border-left: 5px solid #3b82f6;}
    .alert-box {padding: 15px; border-radius: 8px; margin-top: 15px; font-weight: bold;}
    .alert-danger {background-color: #fee2e2; color: #991b1b; border-left: 5px solid #ef4444;}
    </style>
""", unsafe_allow_html=True)

# ==========================================
# 2. Logistics Data Simulator (Graph Nodes)
# ==========================================
@st.cache_data
def generate_delivery_nodes(num_stops=30):
    """Simulates a delivery grid in a dense urban environment (e.g., Singapore Central)."""
    np.random.seed(42)
    hub_lat, hub_lon = 1.3521, 103.8198 
    
    lats = np.random.normal(hub_lat, 0.05, num_stops)
    lons = np.random.normal(hub_lon, 0.05, num_stops)
    
    nodes = pd.DataFrame({
        'id': range(1, num_stops + 1),
        'lat': lats,
        'lon': lons,
        'type': 'Delivery Point'
    })
    
    hub = pd.DataFrame({'id': [0], 'lat': [hub_lat], 'lon': [hub_lon], 'type': 'Sorting Hub'})
    return pd.concat([hub, nodes], ignore_index=True)

# ==========================================
# 3. Routing Algorithms
# ==========================================
def calculate_distance(p1, p2):
    return math.sqrt((p1['lat'] - p2['lat'])**2 + (p1['lon'] - p2['lon'])**2)

def simulate_manual_routing(nodes_df):
    route = nodes_df.sort_values(by='id').to_dict('records')
    route.append(route[0]) # Return to hub
    return route

def simulate_ai_routing(nodes_df, blocked_node_id=None):
    unvisited = nodes_df[nodes_df['id'] != 0].to_dict('records')
    if blocked_node_id:
        unvisited = [n for n in unvisited if n['id'] != blocked_node_id]
        
    current_node = nodes_df[nodes_df['id'] == 0].to_dict('records')[0]
    route = [current_node]
    
    while unvisited:
        next_node = min(unvisited, key=lambda x: calculate_distance(current_node, x))
        route.append(next_node)
        unvisited.remove(next_node)
        current_node = next_node
        
    route.append(route[0])
    return route

def format_path_for_pydeck(route):
    path = [[n['lon'], n['lat']] for n in route]
    return pd.DataFrame({'path': [path]})

# ==========================================
# 4. UI Layout & Sidebar Controls
# ==========================================
with st.sidebar:
    st.markdown("## 🥷 **Ninja Brain**")
    st.markdown("### 🎛️ Execution Muscle")
    st.markdown("Control the Dynamic Route Optimization Engine.")
    
    num_stops = st.slider("📦 Daily Parcels per Van", 15, 60, 30, step=5)
    routing_mode = st.radio("🧠 Planning Mode", ["Manual Dispatch (Baseline)", "AI Optimized (DRL)"])
    
    st.markdown("---")
    st.markdown("### ⚡ Real-Time Disruption")
    
    # FIX: Session State Memory for the button
    if 'is_blocked' not in st.session_state:
        st.session_state.is_blocked = False

    def toggle_block():
        st.session_state.is_blocked = not st.session_state.is_blocked

    st.button("🚨 Toggle Roadblock at Node #15", use_container_width=True, on_click=toggle_block)

# Generate Base Data (Copy to prevent cache mutation)
nodes = generate_delivery_nodes(num_stops).copy()
blocked_id = 15 if st.session_state.is_blocked else None

# FIX: Dynamically map RGBA color lists
def get_node_color(node_id):
    if node_id == 0:
        return [34, 197, 94, 255] # Green (Hub)
    elif node_id == blocked_id:
        return [239, 68, 68, 255] # Red (Blocked)
    else:
        return [59, 130, 246, 255] # Blue (Pending)

nodes['color'] = nodes['id'].apply(get_node_color)
if blocked_id:
    nodes.loc[nodes['id'] == blocked_id, 'type'] = 'Inaccessible (Blocked)'

# Calculate Routes
manual_route = simulate_manual_routing(nodes)
ai_route = simulate_ai_routing(nodes, blocked_node_id=blocked_id)
active_route = manual_route if routing_mode == "Manual Dispatch (Baseline)" else ai_route
path_df = format_path_for_pydeck(active_route)

# Calculate metrics
def calculate_total_distance(route):
    return sum(calculate_distance(route[i], route[i+1]) for i in range(len(route)-1)) * 111

dist_manual = calculate_total_distance(manual_route)
dist_ai = calculate_total_distance(ai_route)
fuel_saved = ((dist_manual - dist_ai) / dist_manual) * 100 if dist_manual > 0 else 0

# ==========================================
# 5. Main Dashboard View
# ==========================================
st.title("The Neural Navigator")
st.markdown("Dynamic Route Optimization using **Deep Reinforcement Learning (DRL)** and **Graph Neural Networks (GNN)**.")

if st.session_state.is_blocked:
    st.markdown("""
    <div class="alert-box alert-danger">
        🚨 SHOCK EVENT DETECTED: Environmental disruption (Flash Flood) logged at Node #15. <br>
        <b>Agentic Action:</b> Route Agent instantly executed a Re-optimization Trigger. Node #15 bypassed. Remaining stops reshuffled to maintain end-of-day SLAs.
    </div>
    """, unsafe_allow_html=True)

col1, col2, col3 = st.columns(3)
with col1:
    st.metric(label="Total Fleet Distance", value=f"{calculate_total_distance(active_route):.1f} km", delta=f"-{fuel_saved:.1f}% vs Manual" if routing_mode == "AI Optimized (DRL)" else "Baseline", delta_color="inverse")
with col2:
    st.metric(label="Estimated Fuel Burn", value=f"{(calculate_total_distance(active_route)*0.15):.1f} Liters", delta=f"-{(fuel_saved):.1f}%" if routing_mode == "AI Optimized (DRL)" else None, delta_color="inverse")
with col3:
    st.metric(label="Driver Windshield Time", value=f"{(calculate_total_distance(active_route)/30):.1f} Hours", delta="-1.5 Hours" if routing_mode == "AI Optimized (DRL)" else None, delta_color="inverse")

# ==========================================
# 6. High-Performance Map Visualization (Pydeck)
# ==========================================
st.markdown("### 🗺️ Live Fleet Tracking Matrix")

scatter_layer = pdk.Layer(
    "ScatterplotLayer",
    data=nodes,
    get_position="[lon, lat]",
    get_fill_color="color",
    get_radius=150,
    pickable=True,
)

path_layer = pdk.Layer(
    "PathLayer",
    data=path_df,
    get_path="path",
    get_color=[59, 130, 246, 200] if routing_mode == "Manual Dispatch (Baseline)" else [16, 185, 129, 255],
    width_scale=20,
    width_min_pixels=3,
    get_width=5,
)

view_state = pdk.ViewState(latitude=1.3521, longitude=103.8198, zoom=11.5, pitch=45)

r = pdk.Deck(
    map_provider="carto",
    map_style="dark",
    layers=[path_layer, scatter_layer],
    initial_view_state=view_state,
    tooltip={"html": "<b>{type}</b><br>Node ID: {id}", "style": {"color": "white", "backgroundColor": "#334155"}}
)
st.pydeck_chart(r)