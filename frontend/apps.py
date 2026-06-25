import streamlit as st
import requests
import pandas as pd

# Configure the system rendering blueprint topology
st.set_page_config(page_title="Support AI Dashboard", page_icon="🤖", layout="wide")

# --- INSTANTIATE PERSISTENT COMPUTE MEMORY ---
if "tickets" not in st.session_state:
    st.session_state.tickets = []
if "total_cost" not in st.session_state:
    st.session_state.total_cost = 0.0
if "total_tokens_saved" not in st.session_state:
    st.session_state.total_tokens_saved = 0

st.title("🎯 Customer Support Triage AI")
st.markdown("Automated Ticket Classification with Live Token Optimization & Cost Tracking")

# --- CONTROL INTERFACE: CONFIGURATION SIDEBAR ---
with st.sidebar:
    st.header("⚙️ Configuration")
    
    # User Input Selectors mapping downstream API payloads
    ai_model = st.selectbox("Select Model:", ["llama3", "llama3.2", "mistral"])
    prompt_technique = st.radio("Prompt Strategy:", ["Zero-Shot", "Few-Shot", "Chain-of-Thought"])
    temp = st.slider("Temperature:", 0.0, 1.0, 0.0)
    
    st.divider()
    
    # Telemetry Visualizations Tracking Budget Utilization
    st.header("📊 Global Analytics")
    st.metric("Total Tickets Processed", len(st.session_state.tickets))
    st.metric("Estimated API Cost", f"${st.session_state.total_cost:.5f}")
    st.metric("Tokens Saved (Trimming)", st.session_state.total_tokens_saved)
    st.caption("Note: Local models run freely. Displayed costs reflect equivalent cloud execution rates.")

# --- INTERACTIVE DASHBOARD MATRIX SYSTEM ---
col1, col2 = st.columns([1, 1.5])

# Left Display Field: Request Pipeline Compilation Form
with col1:
    st.subheader("📝 Incoming Ticket")
    with st.form("ticket_form"):
        user_input = st.text_area("Paste customer ticket here:", height=200, 
                                  placeholder="Hello Team, the app crashed when I clicked pay. Please help! Thanks.")
        submitted = st.form_submit_button("Classify Ticket 🚀")

    if submitted and user_input:
        with st.spinner("Processing request and executing AI pipeline..."):
            
            # Form payload compilation architecture
            payload = {
                "ticket_text": user_input,
                "model": ai_model,
                "temperature": temp,
                "prompt_type": prompt_technique
            }
            
            try:
                # Transmit outbound transactional POST network routing requests
                res = requests.post("http://backend:8000/classify", json=payload, timeout=60)
                
                if res.status_code == 200:
                    api_resp = res.json()
                    
                    # Deconstruct composite structural schema elements
                    cat_data = api_resp["data"]
                    tok_data = api_resp["tokens"]
                    trim_data = api_resp["context_trimming"]
                    cost = api_resp["cost_estimate_usd"]
                    
                    # Commit calculated differentials back into main state layers
                    st.session_state.total_cost += cost
                    st.session_state.total_tokens_saved += trim_data["tokens_saved"]
                    
                    # Structure structured row components matching matrix grids
                    new_entry = {
                        "Ticket": user_input[:30] + "...",
                        "Category": cat_data.get("category", "Unknown"),
                        "Model": ai_model,
                        "Method": prompt_technique,
                        "Trimmed": f"{trim_data['percent_saved']}%",
                        "In (Tok)": tok_data["input"],
                        "Out (Tok)": tok_data["output"],
                        "Cost ($)": f"{cost:.5f}"
                    }
                    
                    # Capture trace files mapping CoT structural paths
                    if "reasoning_steps" in cat_data:
                        new_entry["AI Logic"] = cat_data["reasoning_steps"]
                        
                    # Queue new row object vectors directly onto visualization systems
                    st.session_state.tickets.insert(0, new_entry)
                    
                    # Push explicit verification outputs to user console interface
                    st.success(f"✅ Classified as **{cat_data.get('category', 'Unknown')}** | Trimming removed {trim_data['percent_saved']}% of input tokens.")
                else:
                    st.error(f"Backend Server Error: {res.text}")
            except Exception as e:
                st.error(f"Network Connection Failed: {e}")

# Right Display Field: High-Definition Analytical Rendering Layout
with col2:
    st.subheader("🗂️ Live Processing Queue")
    
    if len(st.session_state.tickets) == 0:
        st.info("Queue is empty. Submit a ticket to initialize processing.")
    else:
        # Build clean dynamic matrices using active memory layers
        df = pd.DataFrame(st.session_state.tickets)
        
        # Applied functional color maps for UI accent definitions
        def highlight_cat(val):
            if val == 'Bug': return 'background-color: #ffcccc; color: black'
            elif val == 'Billing': return 'background-color: #ccffcc; color: black'
            elif val == 'Feature Request': return 'background-color: #ccccff; color: black'
            return ''
        
        st.dataframe(df.style.map(highlight_cat, subset=['Category']), use_container_width=True, hide_index=True)
        
        # Display contextual expanders highlighting structural model tracing logic
        st.divider()
        st.subheader("🧠 Diagnostic Logs (AI Logic)")
        for item in st.session_state.tickets[:3]:
            if "AI Logic" in item:
                with st.expander(f"Trace for: {item['Ticket']}"):
                    st.write(item["AI Logic"])