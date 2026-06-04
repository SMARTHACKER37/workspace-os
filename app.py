import streamlit as st
import sqlite3
from datetime import datetime
import pandas as pd

# --- 1. PAGE CONFIGURATION & HIDING DEFAULT MENUS ---
st.set_page_config(page_title="Workspace OS", page_icon="✦", layout="wide")

# --- 2. PREMIUM PROFESSIONAL BLUE THEME & ANIMATIONS ---
custom_css = """
<style>
    /* Hide Streamlit Branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    [data-testid="manage-app-button"] {visibility: hidden;}
    [data-testid="viewerBadge"] {visibility: hidden;}

    /* Smooth Fade-In Animation for the whole app */
    @keyframes fadeSlideIn {
        from { opacity: 0; transform: translateY(20px); }
        to { opacity: 1; transform: translateY(0); }
    }
    .main {
        animation: fadeSlideIn 0.8s cubic-bezier(0.4, 0, 0.2, 1);
    }

    /* Premium Blue Button Styling */
    div.stButton > button:first-child {
        background: linear-gradient(135deg, #1E88E5 0%, #1565C0 100%);
        color: white;
        font-weight: bold;
        border-radius: 8px;
        border: none;
        padding: 10px 24px;
        transition: all 0.3s ease;
        box-shadow: 0 4px 10px rgba(30, 136, 229, 0.3);
    }
    div.stButton > button:first-child:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 15px rgba(30, 136, 229, 0.5);
        background: linear-gradient(135deg, #2196F3 0%, #1976D2 100%);
    }

    /* Clean up input boxes */
    .stTextInput>div>div>input, .stNumberInput>div>div>input, .stTextArea>div>div>textarea {
        border-radius: 6px;
        border: 1px solid #E0E0E0;
    }
</style>
"""
st.markdown(custom_css, unsafe_allow_html=True)

# --- 3. DATABASE SETUP (Upgraded with Status) ---
def init_db():
    conn = sqlite3.connect('workspace_premium.db')
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS clients 
                      (client_id INTEGER PRIMARY KEY, name TEXT, phone TEXT)''')
    # Renamed to 'projects' to avoid conflicts with your old 'jobs' table
    cursor.execute('''CREATE TABLE IF NOT EXISTS projects 
                      (job_id TEXT PRIMARY KEY, client_id INTEGER, amount REAL, desc TEXT, status TEXT, date TEXT)''')
    conn.commit()
    conn.close()

init_db()

# --- 4. APP HEADER ---
st.title("✦ WORKSPACE OS")
st.markdown("### Professional Digital Services Management")
st.divider()

# --- 5. NAVIGATION TABS ---
tab1, tab2, tab3 = st.tabs(["👥 Client Directory", "💸 Log New Project", "📊 Dashboard & Records"])

# --- TAB 1: CLIENTS ---
with tab1:
    st.subheader("Register a New Client")
    with st.form("client_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            c_id = st.number_input("Client ID (Unique)", min_value=1, step=1)
            c_name = st.text_input("Client Full Name")
        with col2:
            c_phone = st.text_input("Phone / WhatsApp Number")
            st.write("") # Spacing
            submit_client = st.form_submit_button("💾 Save Client")
        
        if submit_client and c_name:
            conn = sqlite3.connect('workspace_premium.db')
            try:
                conn.execute("INSERT INTO clients VALUES (?, ?, ?)", (c_id, c_name, c_phone))
                conn.commit()
                st.balloons() # ANIMATION: Balloons for a new client!
                st.toast(f"Client {c_name} saved successfully!", icon="✅")
            except sqlite3.IntegrityError:
                st.error("❌ That Client ID already exists. Try a different number.")
            finally:
                conn.close()

# --- TAB 2: PROJECTS & STATUS ---
with tab2:
    st.subheader("Log a Project & Billing")
    with st.form("job_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            p_cid = st.number_input("Client ID Reference", min_value=1, step=1)
            p_amt = st.number_input("Total Amount (Rs.)", min_value=0.0, step=500.0)
        with col2:
            # THE RESTORED STATUS OPTION
            p_status = st.selectbox("Project Status", ["Pending", "In Progress", "Completed"])
        
        p_desc = st.text_area("Project Description (e.g., Wix Website, Graphic Design)")
        submit_job = st.form_submit_button("💼 Log Project")
        
        if submit_job and p_amt > 0:
            job_id = f"PROJ-{int(datetime.now().timestamp())}"
            current_date = datetime.now().strftime("%Y-%m-%d %H:%M")
            conn = sqlite3.connect('workspace_premium.db')
            conn.execute("INSERT INTO projects VALUES (?, ?, ?, ?, ?, ?)", 
                         (job_id, p_cid, p_amt, p_desc, p_status, current_date))
            conn.commit()
            conn.close()
            st.toast(f"Project {job_id} logged successfully!", icon="🎉") # ANIMATION: Slide-in toast notification

# --- TAB 3: PROFESSIONAL DASHBOARD ---
with tab3:
    st.subheader("Business Overview")
    conn = sqlite3.connect('workspace_premium.db')
    
    # Calculate metrics for a professional look
    try:
        total_rev = conn.execute("SELECT SUM(amount) FROM projects").fetchone()[0] or 0.0
        total_clients = conn.execute("SELECT COUNT(*) FROM clients").fetchone()[0] or 0
    except:
        total_rev, total_clients = 0.0, 0
    
    # Display animated metric counters
    col1, col2, col3 = st.columns(3)
    col1.metric(label="Total Revenue", value=f"Rs. {total_rev:,.2f}")
    col2.metric(label="Registered Clients", value=total_clients)
    col3.metric(label="System Status", value="Online 🟢")
    
    st.divider()
    
    st.markdown("#### 📂 Active Projects")
    projects_df = pd.read_sql_query("SELECT job_id as 'ID', client_id as 'Client ID', desc as 'Description', status as 'Status', amount as 'Amount', date as 'Date' FROM projects ORDER BY date DESC", conn)
    if not projects_df.empty:
        st.dataframe(projects_df, use_container_width=True, hide_index=True)
    else:
        st.info("No projects logged yet.")
        
    st.markdown("#### 👥 Client Roster")
    clients_df = pd.read_sql_query("SELECT client_id as 'Client ID', name as 'Name', phone as 'Contact' FROM clients", conn)
    if not clients_df.empty:
        st.dataframe(clients_df, use_container_width=True, hide_index=True)
    else:
        st.info("No clients registered yet.")
        
    conn.close()
