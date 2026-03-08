import gradio as gr
import pandas as pd
import numpy as np
from catboost import CatBoostClassifier
import warnings
warnings.filterwarnings('ignore')

# ==========================================
# 1. System Initialization & Mock Training
# ==========================================
def train_mock_model():
    print("Ninja Brain: Initializing and training Last-Mile Risk CatBoost model...")
    np.random.seed(42)
    n_samples = 1000
    
    # Generate representative logistical telemetry
    data = {
        'receiver_success_rate': np.random.uniform(0.2, 1.0, n_samples),
        'payment_type': np.random.choice(['Prepaid', 'COD (Cash on Delivery)'], n_samples, p=[0.7, 0.3]),
        'address_type': np.random.choice(['Residential High-rise', 'Commercial Office', 'Landed House', 'Rural Area'], n_samples),
        'delivery_time': np.random.choice(['Morning (8AM-12PM)', 'Afternoon (12PM-5PM)', 'Evening (5PM-9PM)'], n_samples),
        'driver_experience': np.random.choice(['Veteran (3+ yrs)', 'Standard (1-3 yrs)', 'Freelancer/Gig'], n_samples),
        'weather_condition': np.random.choice(['Clear', 'Light Rain', 'Heavy Monsoon'], n_samples, p=[0.6, 0.3, 0.1])
    }
    df = pd.DataFrame(data)
    
    # Simulate business logic constraints for failure probability
    risk_score = (
        (df['payment_type'] == 'COD (Cash on Delivery)') * 0.3 +
        (df['weather_condition'] == 'Heavy Monsoon') * 0.25 +
        (df['driver_experience'] == 'Freelancer/Gig') * 0.15 +
        (1.0 - df['receiver_success_rate']) * 0.4
    )
    df['failure_label'] = (risk_score + np.random.normal(0, 0.1, n_samples) > 0.6).astype(int)
    
    cat_features = ['payment_type', 'address_type', 'delivery_time', 'driver_experience', 'weather_condition']
    
    # Train lightweight edge model
    model = CatBoostClassifier(iterations=100, learning_rate=0.1, depth=4, verbose=0)
    model.fit(df.drop('failure_label', axis=1), df['failure_label'], cat_features=cat_features)
    
    return model, cat_features

GLOBAL_MODEL, CAT_FEATURES = train_mock_model()

# ==========================================
# 2. Inference & Explainability Logic
# ==========================================
def predict_and_explain(success_rate, payment, address, time, driver, weather):
    input_data = pd.DataFrame([{
        'receiver_success_rate': success_rate,
        'payment_type': payment,
        'address_type': address,
        'delivery_time': time,
        'driver_experience': driver,
        'weather_condition': weather
    }])
    
    # Calculate failure probability
    proba = GLOBAL_MODEL.predict_proba(input_data)[0][1]
    risk_percentage = round(proba * 100, 1)
    
    # Simulate SHAP plain-English risk attribution
    reasons = []
    if payment == 'COD (Cash on Delivery)': reasons.append("⚠️ High-risk payment method (COD)")
    if success_rate < 0.6: reasons.append(f"⚠️ Extremely low historical success rate ({success_rate*100:.0f}%)")
    if weather == 'Heavy Monsoon': reasons.append("⛈️ Severe weather constraints (Monsoon)")
    if driver == 'Freelancer/Gig' and address == 'Commercial Office': 
        reasons.append("🏢 Inexperienced driver assigned to a complex commercial grid")
        
    reason_text = " | \n".join(reasons) if reasons else "✅ Delivery pipeline is healthy based on multi-dimensional features."
    
    # Dynamic UI rendering based on operational thresholds
    if proba > 0.75:
        status_html = f"<div style='padding: 20px; background-color: #ffcccc; color: #cc0000; border-radius: 10px; text-align: center; font-size: 24px; font-weight: bold;'>🚨 HIGH RISK INTERCEPT! Failure Probability: {risk_percentage}%</div>"
        
        # Button becomes active and red ("stop" variant)
        nudge_visibility = gr.update(interactive=True, variant="stop", value="📲 Trigger RAG Customer Nudge")
        
    elif proba > 0.40:
        status_html = f"<div style='padding: 20px; background-color: #fff3cd; color: #856404; border-radius: 10px; text-align: center; font-size: 24px; font-weight: bold;'>⚠️ MODERATE RISK. Failure Probability: {risk_percentage}%</div>"
        
        # Button is locked and gray ("secondary" variant)
        nudge_visibility = gr.update(interactive=False, variant="secondary", value="🔒 Risk Below Threshold: No Action Required")
        
    else:
        status_html = f"<div style='padding: 20px; background-color: #d4edda; color: #155724; border-radius: 10px; text-align: center; font-size: 24px; font-weight: bold;'>✅ DELIVERY SAFE. Failure Probability: {risk_percentage}%</div>"
        
        # Button is locked and gray ("secondary" variant)
        nudge_visibility = gr.update(interactive=False, variant="secondary", value="🔒 Risk Below Threshold: No Action Required")
        
    return status_html, reason_text, nudge_visibility

def trigger_nudge():
    # Orchestration hook triggering the Customer Support Agent
    return "<div style='padding: 15px; border-left: 5px solid green; background-color: #f0fdf4; color: #166534; font-size: 16px; font-weight: bold;'>✅ Agentic Intervention Triggered: Rescheduling link sent to customer via RAG Support Agent. Parcel successfully removed from the morning load-out queue!</div>"

# ==========================================
# 3. Gradio Interface Layout
# ==========================================
custom_theme = gr.themes.Soft(primary_hue="blue", secondary_hue="slate")

with gr.Blocks(theme=custom_theme, title="Ninja Brain: Risk Scanner") as demo:
    gr.Markdown(
        """
        # 🥷 Ninja Brain: Last-Mile Delivery Risk Scanner
        **Multi-Agent Ecosystem: Pre-Dispatch Filter** Operating at the edge of the sorting hub, this CatBoost-powered module intercepts high-risk parcels during morning load-out to proactively eliminate Return-to-Origin (RTO) costs.
        """
    )
    
    with gr.Row():
        # Left Panel: Telemetry Inputs
        with gr.Column(scale=1):
            gr.Markdown("### 📊 1. Telemetry Inputs")
            
            with gr.Group():
                success_rate = gr.Slider(minimum=0.0, maximum=1.0, value=0.85, step=0.05, label="Receiver Success Rate (Rolling 12-month)")
                payment = gr.Radio(choices=['Prepaid', 'COD (Cash on Delivery)'], value='Prepaid', label="Payment Type")
                address = gr.Dropdown(choices=['Residential High-rise', 'Commercial Office', 'Landed House', 'Rural Area'], value='Residential High-rise', label="Address Metadata")
            
            with gr.Group():
                time = gr.Dropdown(choices=['Morning (8AM-12PM)', 'Afternoon (12PM-5PM)', 'Evening (5PM-9PM)'], value='Afternoon (12PM-5PM)', label="Delivery Time Window")
                driver = gr.Radio(choices=['Veteran (3+ yrs)', 'Standard (1-3 yrs)', 'Freelancer/Gig'], value='Standard (1-3 yrs)', label="Assigned Driver Experience")
                weather = gr.Radio(choices=['Clear', 'Light Rain', 'Heavy Monsoon'], value='Clear', label="Micro-climate Weather")
                
            predict_btn = gr.Button("🔍 Run Risk Scan", variant="primary")
            
            gr.Markdown("""
            💡 **Operational Hint**:  
            Try lowering the **Receiver Success Rate**, switching payment to **COD**, and setting the weather to **Heavy Monsoon** to observe the AI triggering a high-risk alert and enabling the orchestration hook.
            """)

        # Right Panel: Diagnostics & Orchestration
        with gr.Column(scale=1):
            gr.Markdown("### 🧠 2. AI Diagnostics")
            status_output = gr.HTML(value="<div style='padding: 20px; background-color: #f8f9fa; color: #6c757d; border-radius: 10px; text-align: center; font-size: 18px;'>Awaiting parcel barcode scan...</div>")
            reason_output = gr.Textbox(label="Explainability (SHAP Risk Attribution)", lines=4, interactive=False, placeholder="System will output the reasoning matrix here...")
            
            gr.Markdown("### ⚡ 3. Agentic Orchestration")
            nudge_btn = gr.Button("📲 Trigger Automated Customer Nudge", variant="stop", interactive=False)
            nudge_result = gr.HTML()

    # Event Listeners
    predict_btn.click(
        fn=predict_and_explain,
        inputs=[success_rate, payment, address, time, driver, weather],
        outputs=[status_output, reason_output, nudge_btn]
    ).then(
        fn=lambda: "", 
        inputs=None,
        outputs=nudge_result
    )
    
    nudge_btn.click(
        fn=trigger_nudge,
        inputs=None,
        outputs=nudge_result
    )

if __name__ == "__main__":
    demo.launch(share=False)