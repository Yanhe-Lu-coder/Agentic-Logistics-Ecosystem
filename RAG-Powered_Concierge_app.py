import gradio as gr
import time
import re
import json

# ==========================================
# 1. Mock Knowledge Base (Vector DB Simulation)
# In production, this would be Pinecone/Weaviate [cite: 280]
# ==========================================
KNOWLEDGE_BASE = {
    "refund damage broken": {
        "source": "SOP-104: Damage & Refund Policy",
        "content": "Damaged parcels must be reported within 48 hours of delivery. Customers must provide photo evidence. Approved refunds are processed to the original payment method within 5-7 business days."
    },
    "address change redirect": {
        "source": "SOP-021: Routing Modifications",
        "content": "Delivery addresses can only be modified if the parcel has not yet reached the final Last-Mile Sorting Hub. Once out for delivery, address changes require a Return-to-Hub cycle, adding 24-48 hours."
    },
    "working hours weekend sunday": {
        "source": "FAQ-005: Operational Hours",
        "content": "Ninja Van delivers from Monday to Saturday, 8:00 AM to 8:00 PM. Sunday deliveries are only available for priority/premium SLA merchants."
    }
}

# ==========================================
# 2. Mock Internal API (WMS/TMS Tracking Simulation)
# In production, this is accessed via LLM Function Calling [cite: 282]
# ==========================================
MOCK_API_DATABASE = {
    "NV12345": {"status": "In Transit", "location": "Tuas Sorting Hub", "eta": "Tomorrow, 2:00 PM - 4:00 PM", "issue": "None"},
    "NV99999": {"status": "Delayed", "location": "Jakarta Hub", "eta": "Pending Update", "issue": "Severe weather (Monsoon) delaying fleet departure."}
}

# ==========================================
# 3. RAG Agent Logic (Intent Routing & Generation)
# ==========================================
def retrieve_knowledge(query):
    """Simulates cosine similarity search in a Vector DB"""
    # Convert query to lowercase for case-insensitive matching
    clean_query = query.lower()
    best_match = None
    max_overlap = 0
    
    for keywords, data in KNOWLEDGE_BASE.items():
        overlap = 0
        for word in keywords.split():
            # Check if the keyword exists anywhere inside the query string
            # This easily handles punctuation (refund?) and word forms (damaged -> damage)
            if word in clean_query:
                overlap += 1
                
        if overlap > max_overlap:
            max_overlap = overlap
            best_match = data
            
    # Ensure at least one keyword matched to prevent false positives
    return best_match if max_overlap > 0 else None

def ninja_rag_agent(user_message, history):
    """Core reasoning loop representing the LangChain orchestrator [cite: 278]"""
    
    # UI Elements for the "Agent Brain" side-panel
    diagnostics_html = ""
    agent_response = ""
    
    # 1. Intent Detection: Check if user provided a tracking number (e.g., NVxxxxx)
    tracking_match = re.search(r"NV\d{5}", user_message.upper())
    
    if tracking_match:
        # --- API TOOL-USE MODE ---
        tracking_id = tracking_match.group(0)
        api_result = MOCK_API_DATABASE.get(tracking_id)
        
        diagnostics_html = f"""
        <div style='padding: 15px; background-color: #e0f2fe; border-left: 5px solid #0284c7; margin-bottom: 10px;'>
            <h4 style='margin-top: 0; color: #0369a1;'>⚡ Intent: API Function Calling</h4>
            <b>Action:</b> <code>GET /api/v1/tracking/{tracking_id}</code><br>
            <b>Payload Returned:</b><br>
            <pre style='background: #f1f5f9; padding: 5px; border-radius: 5px; font-size: 12px;'>{json.dumps(api_result, indent=2) if api_result else "404 Not Found"}</pre>
        </div>
        """
        
        if api_result:
            if api_result['issue'] != "None":
                agent_response = f"I've checked the system for **{tracking_id}**. It is currently at the {api_result['location']}. However, there is a delay due to: *{api_result['issue']}*. We will update your ETA as soon as it's safe to dispatch. Would you like me to set up SMS alerts for this parcel?"
            else:
                agent_response = f"Good news! Your parcel **{tracking_id}** is on track. It is currently at the {api_result['location']} and is estimated to arrive **{api_result['eta']}**. Can I help you with anything else?"
        else:
            agent_response = f"I couldn't find a parcel with tracking number **{tracking_id}** in our active system. Please ensure the number is correct, or note that it may take up to 12 hours for a newly scanned barcode to appear."
            
    else:
        # --- RAG RETRIEVAL MODE ---
        retrieved_data = retrieve_knowledge(user_message)
        
        if retrieved_data:
            diagnostics_html = f"""
            <div style='padding: 15px; background-color: #f0fdf4; border-left: 5px solid #16a34a; margin-bottom: 10px;'>
                <h4 style='margin-top: 0; color: #15803d;'>📚 Intent: Vector DB Retrieval</h4>
                <b>Source Grounding:</b> <code>{retrieved_data['source']}</code><br>
                <b>Extracted Context:</b> <i>"{retrieved_data['content']}"</i>
            </div>
            """
            agent_response = f"Based on our internal policy ({retrieved_data['source']}): {retrieved_data['content']} \n\nDoes this answer your question?"
        else:
            # Strict Grounding Ethical Constraint: Do not hallucinate [cite: 315, 316]
            diagnostics_html = f"""
            <div style='padding: 15px; background-color: #fef2f2; border-left: 5px solid #dc2626; margin-bottom: 10px;'>
                <h4 style='margin-top: 0; color: #b91c1c;'>⚠️ Intent: Escalation</h4>
                <b>Reason:</b> No matching SOP found in Vector DB. Strict grounding enforced. Prevented hallucination.
            </div>
            """
            agent_response = "I'm sorry, I couldn't find an exact answer to your specific query in our standard policies. To ensure you get the right information, I am transferring this chat to a human resolution manager. Please hold on for a moment."

    # Simulate LLM streaming/typing effect 
    history.append({"role": "user", "content": user_message})
    history.append({"role": "assistant", "content": ""})
    
    for i in range(len(agent_response)):
        time.sleep(0.01) # Typing delay
        history[-1]["content"] += agent_response[i]
        yield history, diagnostics_html

def clear_chat():
    return [], "<div style='color: gray; font-style: italic;'>Awaiting user input...</div>"

# ==========================================
# 4. Gradio Interface Layout
# ==========================================
custom_theme = gr.themes.Soft(primary_hue="indigo", secondary_hue="slate")

with gr.Blocks(title="Ninja Brain: RAG Concierge") as demo:
    gr.Markdown(
        """
        # 🥷 Ninja Brain: RAG-Powered Customer Concierge
        **Multi-Agent Ecosystem: The Voice** This module deflects Tier-1 support tickets. It seamlessly switches between querying a Vector Database for policy questions (RAG) and executing Function Calls to retrieve real-time parcel telemetry.
        """
    )
    
    with gr.Row():
        # Left Panel: Customer Facing Chat
        with gr.Column(scale=6):
            gr.Markdown("### 📱 Customer Interaction Interface")
            chatbot = gr.Chatbot(height=450)
            
            with gr.Row():
                msg = gr.Textbox(scale=8, show_label=False, placeholder="Type a message (e.g., 'Where is NV12345?' or 'How do I get a refund for a damaged item?')...")
                submit_btn = gr.Button("Send", scale=1, variant="primary")
            clear_btn = gr.Button("Clear Chat", variant="secondary")
            
        # Right Panel: System Diagnostics
        with gr.Column(scale=4):
            gr.Markdown('### 🧠 Agentic "Thought Process" (Admin View)')
            gr.Markdown("Watch how the LangGraph orchestrator routes the query, retrieves context, and strictly grounds its answers to prevent hallucinations.")
            
            diagnostics_panel = gr.HTML("<div style='color: gray; font-style: italic;'>Awaiting user input...</div>")
            
            gr.Markdown("""
            ---
            💡 **Operational Hints (Try these inputs):**
            
            1. **API Tool Use:** `"Where is my package NV12345?"` *(Simulates a happy-path API call)*
            2. **API Exception:** `"Any updates on NV99999?"` *(Simulates pulling delayed telemetry)*
            3. **RAG Retrieval:** `"My box is damaged, how do I get a refund?"` *(Simulates querying the SOP Vector DB)*
            4. **Strict Grounding / Escalation:** `"Who is the CEO of Ninja Van?"` *(Triggers the anti-hallucination safeguard and escalates to a human)*
            """)

    # Event Listeners
    msg.submit(ninja_rag_agent, [msg, chatbot], [chatbot, diagnostics_panel])
    submit_btn.click(ninja_rag_agent, [msg, chatbot], [chatbot, diagnostics_panel])
    
    # Clear input box after sending
    msg.submit(lambda: "", None, msg)
    submit_btn.click(lambda: "", None, msg)
    
    clear_btn.click(clear_chat, None, [chatbot, diagnostics_panel])

if __name__ == "__main__":
    demo.launch(share=False, theme=custom_theme)