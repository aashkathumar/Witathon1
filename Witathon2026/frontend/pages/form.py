import streamlit as st
import requests
import json

API_URL = "http://localhost:8000"
st.set_page_config(page_title="List Hardware", layout="centered")

# --- AUTH & SIDEBAR ---
if not st.session_state.get("logged_in"):
    st.warning("Please log in from the Home page."); st.stop()

with st.sidebar:
    st.write(f"**{st.session_state.username}**")
    st.divider()
    if st.button("Home"): st.switch_page("home.py")
    if st.button("List Hardware"): st.switch_page("pages/form.py")
    st.divider()
    browse_role = st.selectbox("Switch Role:", ["Select...", "🎓 Student (Reuse)", "🏛️ Staff (Reduce)", "♻️ Recycler (Recycle)"])
    if browse_role != "Select...":
        if "Student" in browse_role: st.switch_page("pages/reuse.py")
        elif "Staff" in browse_role: st.switch_page("pages/reduce.py")
        elif "Recycler" in browse_role: st.switch_page("pages/recycle.py")
    st.divider()
    if st.button("Log Out"): st.session_state.logged_in = False; st.switch_page("home.py")

# --- MAIN UI ---
st.title("E - Waste Enlisting Form")

if "evaluation" not in st.session_state: st.session_state.evaluation = None
if "form_payload" not in st.session_state: st.session_state.form_payload = None

with st.form("input_form"):
    device_name = st.text_input("Device Name", placeholder="e.g., University Lab PC - Dell OptiPlex")
    years_used = st.number_input("Age (Years)", min_value=0, max_value=20, step=1)
    condition = st.text_area("Condition", placeholder="e.g., Boot loop error, but RAM is intact.")
    
    # We pull the submit button logic OUTSIDE the form block to handle errors properly
    submitted = st.form_submit_button("Ask AI to Segregate")

# --- FORM SUBMISSION LOGIC ---
if submitted:
    if not device_name or not condition:
        st.warning("Please fill out both the Device Name and Condition fields!!!!")
    else:
        with st.spinner("AI is analyzing..."):
            payload = {"device": device_name, "age": years_used, "condition": condition}
            try:
                res = requests.post(f"{API_URL}/api/evaluate", json=payload)
                
                # If the backend succeeds:
                if res.status_code == 200:
                    data = res.json()
                    # Fix for potential stringified JSON from Gemini
                    if isinstance(data, str):
                        data = json.loads(data)
                        
                    st.session_state.evaluation = data
                    st.session_state.form_payload = payload
                    st.rerun() # Instantly refresh the page to show the results!
                    
                # If the backend crashes:
                else: 
                    st.error(f"🛑 Backend Error ({res.status_code}): {res.text}")
                    
            except requests.exceptions.ConnectionError: 
                st.error("🛑 Could not connect to FastAPI. Is your backend server running?")
            except Exception as e:
                st.error(f"🛑 Something went wrong: {str(e)}")

# --- RESULT & HITL OVERRIDE PANEL ---
if st.session_state.evaluation:
    st.divider()
    sugg_route = st.session_state.evaluation.get("suggested_route", "recycle").upper()
    reasoning = st.session_state.evaluation.get("reasoning", "No reasoning provided.")
    st.info(f"**AI Suggestion:** {sugg_route}\n\n**Reasoning:** {reasoning}")
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Approve & Publish"):
            commit_payload = {
                **st.session_state.form_payload, 
                "reasoning": reasoning, 
                "final_route": st.session_state.evaluation.get("suggested_route", "recycle")
            }
            res = requests.post(f"{API_URL}/api/commit", json=commit_payload)
            if res.status_code == 200:
                st.success(f"Published to the {sugg_route} dashboard!")
                st.session_state.evaluation = None 
                st.session_state.form_payload = None
            else:
                st.error(f"Commit failed: {res.text}")
                
    with col2:
        override_choice = st.selectbox("Override:", ["reduce", "reuse", "recycle"], label_visibility="collapsed")
        if st.button("Override & Publish"):
            commit_payload = {
                **st.session_state.form_payload, 
                "reasoning": "Manually overridden.", 
                "final_route": override_choice
            }
            res = requests.post(f"{API_URL}/api/commit", json=commit_payload)
            if res.status_code == 200:
                st.warning(f"Hardware forced to {override_choice.upper()}.")
                st.session_state.evaluation = None
                st.session_state.form_payload = None
            else:
                st.error(f"Override failed: {res.text}")