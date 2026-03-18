import streamlit as st
import requests
import pandas as pd

API_URL = "http://localhost:8000"
st.set_page_config(page_title="Recycle Manifest", layout="wide")

if not st.session_state.get("logged_in"): st.stop()
with st.sidebar:
    st.write(f"**{st.session_state.username}**")
    st.divider()
    if st.button("Home"): st.switch_page("home.py")
    if st.button("List Hardware"): st.switch_page("pages/form.py")
    st.divider()
    browse_role = st.selectbox("Switch Role:", ["Select...", "🎓 Student (Reuse)", "🏛️ Staff (Reduce)", "♻️ Recycler (Recycle)"], index=3)
    if browse_role != "Select..." and "Recycler" not in browse_role:
        if "Student" in browse_role: st.switch_page("pages/reuse.py")
        elif "Staff" in browse_role: st.switch_page("pages/reduce.py")

st.title("♻️ Compliance Manifest")
st.write("Ledger of End-of-Life (EOL) hardware routed for raw material extraction.")

try:
    response = requests.get(f"{API_URL}/api/inventory/recycle")
    if response.status_code == 200:
        items = response.json()["items"]
        if not items: st.info("No EOL hardware pending pickup.")
        else:
            df = pd.DataFrame(items)
            st.dataframe(df, use_container_width=True)
            st.download_button("Download CSV", data=df.to_csv(index=False).encode('utf-8'), file_name='ewaste_manifest.csv', mime='text/csv')
except: st.error("Could not connect to database.")