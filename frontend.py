import streamlit as st
import requests

API_URL = "http://localhost:8000"

st.set_page_config(page_title="Student Project Tracker", page_icon="📚")
st.title("📚 Student Project Tracker")

# --- Session state for token ---
if "token" not in st.session_state:
    st.session_state.token = None
if "username" not in st.session_state:
    st.session_state.username = None

# --- Auth helpers ---
def get_headers():
    return {"Authorization": f"Bearer {st.session_state.token}"}

# --- Sidebar: Login / Register ---
with st.sidebar:
    st.header("🔐 Account")

    if st.session_state.token:
        st.success(f"Logged in as **{st.session_state.username}**")
        if st.button("Logout"):
            st.session_state.token = None
            st.session_state.username = None
            st.rerun()
    else:
        tab1, tab2 = st.tabs(["Login", "Register"])

        with tab1:
            st.subheader("Login")
            login_user = st.text_input("Username", key="login_user")
            login_pass = st.text_input("Password", type="password", key="login_pass")
            if st.button("Login"):
                res = requests.post(f"{API_URL}/login", data={
                    "username": login_user,
                    "password": login_pass
                })
                if res.status_code == 200:
                    st.session_state.token = res.json()["access_token"]
                    st.session_state.username = login_user
                    st.success("Logged in!")
                    st.rerun()
                else:
                    st.error("Invalid username or password")

        with tab2:
            st.subheader("Register")
            reg_user = st.text_input("Username", key="reg_user")
            reg_email = st.text_input("Email", key="reg_email")
            reg_pass = st.text_input("Password", type="password", key="reg_pass")
            if st.button("Register"):
                res = requests.post(f"{API_URL}/register", json={
                    "username": reg_user,
                    "email": reg_email,
                    "password": reg_pass
                })
                if res.status_code == 201:
                    st.success("Account created! Please login.")
                else:
                    st.error(res.json().get("detail", "Registration failed"))

# --- Main content ---
if not st.session_state.token:
    st.info("Please login or register from the sidebar to get started.")
else:
    tab1, tab2 = st.tabs(["📋 View Projects", "➕ Add Project"])

    with tab1:
        st.subheader("Your Projects")
        res = requests.get(f"{API_URL}/projects", headers=get_headers())
        if res.status_code == 200:
            projects = res.json()
            if not projects:
                st.info("No projects yet. Add one!")
            for p in projects:
                with st.expander(f"📁 {p['title']} — `{p['status']}`"):
                    st.write(p.get("description", "No description"))
                    if st.button("🗑 Delete", key=f"del_{p['id']}"):
                        requests.delete(f"{API_URL}/projects/{p['id']}", headers=get_headers())
                        st.rerun()
        else:
            st.error("Failed to load projects")

    with tab2:
        st.subheader("Add a New Project")
        title = st.text_input("Project Title")
        description = st.text_area("Description")
        status = st.selectbox("Status", ["planned", "in_progress", "completed"])
        if st.button("Submit Project"):
            res = requests.post(f"{API_URL}/projects", json={
                "title": title,
                "description": description,
                "status": status
            }, headers=get_headers())
            if res.status_code == 201:
                st.success("Project added!")
                st.rerun()
            else:
                st.error("Failed to add project")