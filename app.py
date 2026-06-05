import streamlit as st
from datetime import datetime
import pandas as pd
import urllib.parse
from streamlit_gsheets import GSheetsConnection

# --- PAGE CONFIGURATION ---
st.set_page_config(page_title="Workspace OS", page_icon="✦", layout="wide")

hide_style = """
            <style>
            #MainMenu {visibility: hidden;}
            footer {visibility: hidden;}
            header {visibility: hidden;}
            [data-testid="manage-app-button"] {visibility: hidden;}
            [data-testid="viewerBadge"] {visibility: hidden;}
            div.stButton > button:first-child {
                background: linear-gradient(135deg, #1E88E5 0%, #1565C0 100%);
                color: white; font-weight: bold; border-radius: 8px; border: none;
            }
            </style>
            """
st.markdown(hide_style, unsafe_allow_html=True)

# --- SECURE AUTHENTICATED CONNECTION ---
conn = st.connection("gsheets", type=GSheetsConnection)

# --- YOUR DATABASE LINKS ---
CLIENTS_URL = "https://docs.google.com/spreadsheets/d/1-Q8778AotY_ndRG502tgl7C777oURxOK5-Si8nrWfZw/edit?usp=sharing"
PROJECTS_URL = "https://docs.google.com/spreadsheets/d/1qv7OHjkglTsW5U_56ertwd0q4-RtsktutRZf-SX4kJA/edit?usp=sharing"

def get_clients():
    try: return conn.read(spreadsheet=CLIENTS_URL, ttl=0).dropna(how='all')
    except: return pd.DataFrame()

def get_projects():
    try: return conn.read(spreadsheet=PROJECTS_URL, ttl=0).dropna(how='all')
    except: return pd.DataFrame()

def append_client(new_data_df):
    existing_df = get_clients()
    updated_df = pd.concat([existing_df, new_data_df], ignore_index=True) if not existing_df.empty else new_data_df
    # Authenticated write to Google Sheets
    conn.update(spreadsheet=CLIENTS_URL, data=updated_df)

def append_project(new_data_df):
    existing_df = get_projects()
    updated_df = pd.concat([existing_df, new_data_df], ignore_index=True) if not existing_df.empty else new_data_df
    # Authenticated write to Google Sheets
    conn.update(spreadsheet=PROJECTS_URL, data=updated_df)

# --- APP HEADER ---
st.title("✦ WORKSPACE OS")
st.markdown("### Professional Digital Services Management")
st.divider()

tab1, tab2, tab3, tab4 = st.tabs(["👥 Client Directory", "💸 Log New Project", "📊 Dashboard", "📱 WhatsApp Hub"])

# --- TAB 1: CLIENTS ---
with tab1:
    st.subheader("Register a New Client")
    with st.form("client_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            c_id = st.number_input("Client ID (Unique)", min_value=1, step=1)
            c_name = st.text_input("Client Full Name")
        with col2:
            c_phone = st.text_input("WhatsApp Number (Include Country Code, e.g., 919876543210)")
            st.write("") 
            submit_client = st.form_submit_button("💾 Save Client to Cloud")
        
        if submit_client and c_name:
            clients_df = get_clients()
            if not clients_df.empty and c_id in clients_df.get('client_id', []).values:
                st.error("❌ That Client ID already exists.")
            else:
                new_client = pd.DataFrame([{"client_id": c_id, "name": c_name, "phone": c_phone}])
                append_client(new_client)
                st.balloons()
                st.toast(f"Client {c_name} saved securely to Google Sheets!", icon="✅")

# --- TAB 2: PROJECTS ---
with tab2:
    st.subheader("Log a Project & Billing")
    with st.form("job_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            p_cid = st.number_input("Client ID Reference", min_value=1, step=1)
            p_amt = st.number_input("Total Amount (Rs.)", min_value=0.0, step=500.0)
        with col2:
            p_status = st.selectbox("Project Status", ["Pending", "In Progress", "Completed"])
        
        p_desc = st.text_area("Project Description")
        submit_job = st.form_submit_button("💼 Log Project to Cloud")
        
        if submit_job and p_amt > 0:
            job_id = f"PROJ-{int(datetime.now().timestamp())}"
            current_date = datetime.now().strftime("%Y-%m-%d %H:%M")
            new_project = pd.DataFrame([{"job_id": job_id, "client_id": p_cid, "amount": p_amt, "desc": p_desc, "status": p_status, "date": current_date}])
            append_project(new_project)
            st.toast("Project safely backed up!", icon="🎉")

# --- TAB 3: DASHBOARD ---
with tab3:
    st.subheader("Business Overview")
    projects_df = get_projects()
    clients_df = get_clients()
    
    total_rev = pd.to_numeric(projects_df.get('amount', pd.Series()), errors='coerce').sum() if not projects_df.empty else 0.0
    total_clients = len(clients_df) if not clients_df.empty else 0
    
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Revenue", f"Rs. {total_rev:,.2f}")
    col2.metric("Registered Clients", total_clients)
    col3.metric("Database Security", "Authenticated 🟢")
    
    st.divider()
    st.markdown("#### 📂 Active Projects")
    if not projects_df.empty: st.dataframe(projects_df, use_container_width=True, hide_index=True)
    else: st.info("No projects logged yet.")

# --- TAB 4: WHATSAPP HUB ---
with tab4:
    st.subheader("Automated Client Messaging")
    clients_df = get_clients()
    
    if clients_df.empty:
        st.warning("Please register a client first.")
    else:
        client_dict = dict(zip(clients_df['name'], clients_df['phone']))
        col1, col2 = st.columns(2)
        with col1:
            selected_client = st.selectbox("Select Client", options=list(client_dict.keys()))
            client_number = str(client_dict[selected_client]).strip().replace("+", "").replace("-", "")
            if len(client_number) == 10: client_number = "91" + client_number
        with col2:
            template_type = st.selectbox("Message Template", ["Payment Invoice / Receipt", "Project Update (In Progress)", "Project Delivery (Completed)", "Welcome Message"])
            
        st.divider()
        if template_type == "Payment Invoice / Receipt": msg = f"Hello {selected_client},\n\nPayment successfully recorded. Thank you!\n\nWorkspace OS"
        elif template_type == "Project Update (In Progress)": msg = f"Hi {selected_client},\n\nYour project is 'In Progress' and moving smoothly."
        elif template_type == "Project Delivery (Completed)": msg = f"Hello {selected_client},\n\nYour project is completed! Let me know when you can review."
        else: msg = f"Hi {selected_client},\n\nWelcome! Please save this number for project updates."

        final_message = st.text_area("Edit message:", value=msg, height=150)
        whatsapp_url = f"https://wa.me/{client_number}?text={urllib.parse.quote(final_message)}"
        st.link_button("🚀 Launch WhatsApp & Send", url=whatsapp_url, type="primary")
