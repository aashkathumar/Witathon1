import streamlit as st
import requests

API_URL = "http://localhost:8000"
st.set_page_config(page_title="Campus Reduce", layout="wide")

if not st.session_state.get("logged_in"): st.stop()
with st.sidebar:
    st.write(f"**{st.session_state.username}**")
    st.divider()
    if st.button("Home"): st.switch_page("home.py")
    if st.button("List Hardware"): st.switch_page("pages/form.py")
    st.divider()
    browse_role = st.selectbox("Switch Role:", ["Select...", "🎓 Student (Reuse)", "🏛️ Staff (Reduce)", "♻️ Recycler (Recycle)"], index=2)
    if browse_role != "Select..." and "Staff" not in browse_role:
        if "Student" in browse_role: st.switch_page("pages/reuse.py")
        elif "Recycler" in browse_role: st.switch_page("pages/recycle.py")

st.title("Internal Asset Transfers")
st.write("Secure staff portal: Claim functional tech before procuring new equipment.")

try:
    response = requests.get(f"{API_URL}/api/inventory/reduce")
    if response.status_code == 200:
        items = response.json()["items"]
        if not items: st.info("No internal assets currently available.")
        for idx, item in enumerate(items):
            with st.container(border=True):
                col1, col2 = st.columns([3, 1])
                with col1:
                    st.subheader(item['device'])
                    st.write(f"Condition: {item['condition']} (Age: {item['age']} yrs)")
                with col2:
                    if st.button("Claim Asset", key=f"claim_{idx}"): st.success("Asset secured!")
except: st.error("Could not connect to FastAPI.")