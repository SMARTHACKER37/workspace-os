import streamlit as st
import sqlite3
from datetime import datetime

# Set professional layout
st.set_page_config(page_title="Workspace OS", page_icon="✦", layout="wide")

# Database Initialization
def init_db():
    conn = sqlite3.connect('workspace_data.db')
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS clients 
                      (client_id INTEGER PRIMARY KEY, name TEXT, phone TEXT)''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS jobs 
                      (job_id TEXT PRIMARY KEY, client_id INTEGER, amount REAL, desc TEXT, date TEXT)''')
    conn.commit()
    conn.close()

init_db()

st.title("✦ WORKSPACE OS")
st.markdown("Digital Services & Client Management")

# Create smooth navigation tabs
tab1, tab2, tab3 = st.tabs(["👥 Client Directory", "💸 Log New Job", "🗄️ View Records"])

with tab1:
    st.header("Register New Client")
    with st.form("client_form", clear_on_submit=True):
        c_id = st.number_input("Client ID", min_value=1, step=1)
        c_name = st.text_input("Client Name")
        c_phone = st.text_input("Phone Number")
        submit_client = st.form_submit_button("Save Client")
        
        if submit_client and c_name:
            conn = sqlite3.connect('workspace_data.db')
            try:
                conn.execute("INSERT INTO clients VALUES (?, ?, ?)", (c_id, c_name, c_phone))
                conn.commit()
                st.success(f"✅ Successfully registered {c_name}!")
            except sqlite3.IntegrityError:
                st.error("❌ That Client ID already exists.")
            finally:
                conn.close()

with tab2:
    st.header("Log a Project / Payment")
    with st.form("job_form", clear_on_submit=True):
        p_cid = st.number_input("Client ID Reference", min_value=1, step=1)
        p_amt = st.number_input("Amount (Rs.)", min_value=0.0)
        p_desc = st.text_area("Job Description (Wix, Graphic Design, etc.)")
        submit_job = st.form_submit_button("Log Job & Billing")
        
        if submit_job and p_amt > 0:
            job_id = f"JOB-{int(datetime.now().timestamp())}"
            current_date = datetime.now().strftime("%Y-%m-%d %H:%M")
            conn = sqlite3.connect('workspace_data.db')
            conn.execute("INSERT INTO jobs VALUES (?, ?, ?, ?, ?)", (job_id, p_cid, p_amt, p_desc, current_date))
            conn.commit()
            conn.close()
            st.success(f"✅ Logged Rs. {p_amt} under Job ID: {job_id}")

with tab3:
    st.header("Workspace Database")
    conn = sqlite3.connect('workspace_data.db')
    
    st.subheader("Registered Clients")
    clients_df = conn.execute("SELECT * FROM clients").fetchall()
    if clients_df:
        st.table(clients_df)
    else:
        st.info("No clients registered yet.")
        
    st.subheader("Logged Jobs & Revenue")
    jobs_df = conn.execute("SELECT * FROM jobs").fetchall()
    if jobs_df:
        st.table(jobs_df)
    else:
        st.info("No financial records logged yet.")
    conn.close()
hide_style = """
            <style>
            #MainMenu {visibility: hidden;}
            footer {visibility: hidden;}
            header {visibility: hidden;}
            </style>
            """
st.markdown(hide_style, unsafe_allow_html=True)
