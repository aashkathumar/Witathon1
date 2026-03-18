import streamlit as st
import requests

API_URL = "http://localhost:8000"
st.set_page_config(page_title="Student Reuse", layout="wide")

if not st.session_state.get("logged_in"): st.stop()
with st.sidebar:
    st.write(f" **{st.session_state.username}**")
    st.divider()
    if st.button(" Home"): st.switch_page("home.py")
    if st.button(" List Hardware"): st.switch_page("pages/form.py")
    st.divider()
    browse_role = st.selectbox("Switch Role:", ["Select...", "🎓 Student (Reuse)", "🏛️ Staff (Reduce)", "♻️ Recycler (Recycle)"], index=1)
    if browse_role != "Select..." and "Student" not in browse_role:
        if "Staff" in browse_role: st.switch_page("pages/reduce.py")
        elif "Recycler" in browse_role: st.switch_page("pages/recycle.py")

st.title(" Student Innovation Bounty")
st.write("Pitch a technical project to claim retired enterprise hardware.")

try:
    response = requests.get(f"{API_URL}/api/inventory/reuse")
    if response.status_code == 200:
        items = response.json()["items"]
        if not items: st.info("No hardware currently available.")
        for idx, item in enumerate(items):
            with st.container(border=True):
                st.subheader(item['device'])
                st.write(f"Hardware Details: {item['condition']} (Age: {item['age']} yrs)")
                pitch = st.text_input("Project Pitch:", key=f"pitch_{idx}", placeholder="e.g., I'll use this for my Computer Science master's project.")
                if st.button("Submit Pitch", key=f"btn_{idx}"):
                    if pitch: st.success("Pitch submitted to IT admin for review.")
except: st.error("Could not connect to database.")