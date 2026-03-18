import streamlit as st

st.set_page_config(page_title="ReNode Hub", layout="centered")

if "logged_in" not in st.session_state: st.session_state.logged_in = False
if "username" not in st.session_state: st.session_state.username = ""

if not st.session_state.logged_in:
    st.title("ReNode Unified Portal")
    st.write("Log in to list enterprise hardware or claim available assets.")
    
    with st.container(border=True):
        st.subheader("Sign In")
        username_input = st.text_input("Username", placeholder="e.g., student_dev")
        password_input = st.text_input("Password", type="password")
        
        if st.button("Log In"):
            if username_input:
                st.session_state.logged_in = True
                st.session_state.username = username_input
                st.rerun()
            else:
                st.warning("Please enter a username.")

if st.session_state.logged_in:
    st.success(f"Welcome back, {st.session_state.username}!")
    st.title("What would you like to do today?")
    
    col1, col2 = st.columns(2)
    with col1:
        with st.container(border=True):
            st.subheader("List Hardware")
            st.write("Retiring old tech? Use our AI form to seamlessly route it.")
            if st.button("Go to Listing Form"):
                st.switch_page("pages/form.py")
                
    with col2:
        with st.container(border=True):
            st.subheader("Find Hardware")
            st.write("Looking for tech? Choose your browsing persona below.")
            browse_role = st.selectbox("I am browsing as a...", ["Select...", "🎓 Student (Reuse)", "🏛️ Staff (Reduce)", "♻️ Recycler (Recycle)"])
            
            if browse_role != "Select...":
                if st.button("Go to Dashboard"):
                    if "Student" in browse_role: st.switch_page("pages/reuse.py")
                    elif "Staff" in browse_role: st.switch_page("pages/reduce.py")
                    elif "Recycler" in browse_role: st.switch_page("pages/recycle.py")
                        
    st.divider()
    if st.button("Log Out"):
        st.session_state.logged_in = False
        st.session_state.username = ""
        st.rerun()