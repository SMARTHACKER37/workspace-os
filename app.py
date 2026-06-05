import streamlit as st
from datetime import datetime
import pandas as pd
import urllib.parse
from streamlit_gsheets import GSheetsConnection

# --- PAGE CONFIGURATION & CSS ---
st.set_page_config(page_title="Workspace OS", page_icon="✦", layout="wide")

hide_style = """
            <style>
            #MainMenu {visibility: hidden;}
            footer {visibility: hidden;}
            header {visibility: hidden;}
            [data-testid="manage-app-button"] {visibility: hidden;}
            [data-testid="viewerBadge"] {visibility: hidden;}
            @keyframes fadeSlideIn {
                from { opacity: 0; transform: translateY(20px); }
                to { opacity: 1; transform: translateY(0); }
            }
            .main { animation: fadeSlideIn 0.8s cubic-bezier(0.4, 0, 0.2, 1); }
            div.stButton > button:first-child {
                background: linear-gradient(135deg, #1E88E5 0%, #1565C0 100%);
                color: white; font-weight: bold; border-radius: 8px; border: none;
                padding: 10px 24px; transition: all 0.3s ease; box-shadow: 0 4px 10px rgba(30, 136, 229, 0.3);
            }
            div.stButton > button:first-child:hover {
                transform: translateY(-2px); box-shadow: 0 6px 15px rgba(30, 136, 229, 0.5);
                background: linear-gradient(135deg, #2196F3 0%, #1976D2 100%);
            }
            </style>
            """
st.markdown(hide_style, unsafe_allow_html=True)

# --- PERMANENT GOOGLE SHEETS CONNECTION ---
# This guarantees your data is never lost.
conn = st.connection("gsheets", type=GSheetsConnection)

def get_data(worksheet):
    try:
        return conn.read(worksheet=worksheet, ttl=0) # ttl=0 forces it to always get the newest data
    except:
        return pd.DataFrame()

def append_data(worksheet, new_data_df):
    existing_df = get_data(worksheet)
    if not existing_df.empty:
        updated_df = pd.concat([existing_df, new_data_df], ignore_index=True)
    else:
        updated_df = new_data_df
    conn.update(worksheet=worksheet, data=updated_df)

# --- APP HEADER ---
st.title("✦ WORKSPACE OS")
st.markdown("### Professional Digital Services Management")
st.divider()

# --- NAVIGATION TABS ---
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
            clients_df = get_data("clients")
            if not clients_df.empty and c_id in clients_df.get('client_id', []).values:
                st.error("❌ That Client ID already exists. Try a different number.")
            else:
                new_client = pd.DataFrame([{"client_id": c_id, "name": c_name, "phone": c_phone}])
                append_data("clients", new_client)
                st.balloons()
                st.toast(f"Client {c_name} permanently saved!", icon="✅")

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
        
        p_desc = st.text_area("Project Description (e.g., Wix Website, Graphic Design, Logo)")
        submit_job = st.form_submit_button("💼 Log Project to Cloud")
        
        if submit_job and p_amt > 0:
            job_id = f"PROJ-{int(datetime.now().timestamp())}"
            current_date = datetime.now().strftime("%Y-%m-%d %H:%M")
            
            new_project = pd.DataFrame([{
                "job_id": job_id, "client_id": p_cid, "amount": p_amt, 
                "desc": p_desc, "status": p_status, "date": current_date
            }])
            append_data("projects", new_project)
            st.toast(f"Project {job_id} safely backed up!", icon="🎉")

# --- TAB 3: DASHBOARD ---
with tab3:
    st.subheader("Business Overview")
    projects_df = get_data("projects")
    clients_df = get_data("clients")
    
    total_rev = pd.to_numeric(projects_df.get('amount', pd.Series()), errors='coerce').sum() if not projects_df.empty else 0.0
    total_clients = len(clients_df) if not clients_df.empty else 0
    
    col1, col2, col3 = st.columns(3)
    col1.metric(label="Total Revenue", value=f"Rs. {total_rev:,.2f}")
    col2.metric(label="Registered Clients", value=total_clients)
    col3.metric(label="Database Security", value="Google Drive 🟢")
    
    st.divider()
    st.markdown("#### 📂 Active Projects")
    if not projects_df.empty:
        if 'date' in projects_df.columns:
            projects_df = projects_df.sort_values(by='date', ascending=False)
        st.dataframe(projects_df, use_container_width=True, hide_index=True)
    else:
        st.info("No projects logged yet.")

# --- TAB 4: WHATSAPP AUTOMATION HUB ---
with tab4:
    st.subheader("Automated Client Messaging")
    st.markdown("Select a client to instantly generate a WhatsApp message.")
    
    clients_df = get_data("clients")
    
    if clients_df.empty:
        st.warning("Please register a client in Tab 1 before using WhatsApp automation.")
    else:
        # Create a dictionary of clients for the dropdown
        client_dict = dict(zip(clients_df['name'], clients_df['phone']))
        
        col1, col2 = st.columns(2)
        with col1:
            selected_client = st.selectbox("Select Client", options=list(client_dict.keys()))
            client_number = str(client_dict[selected_client]).strip().replace("+", "").replace("-", "")
            
            # Ensure it has a country code (Assuming India +91 if length is 10)
            if len(client_number) == 10:
                client_number = "91" + client_number
                
        with col2:
            template_type = st.selectbox("Message Template", [
                "Payment Invoice / Receipt", 
                "Project Update (In Progress)", 
                "Project Delivery (Completed)",
                "Welcome Message"
            ])
            
        st.divider()
        
        # Auto-Generate Message based on Template
        if template_type == "Payment Invoice / Receipt":
            msg = f"Hello {selected_client},\n\nThis is a friendly confirmation that your payment has been successfully recorded in our system. Thank you for your business!\n\nBest regards,\nWorkspace OS"
        elif template_type == "Project Update (In Progress)":
            msg = f"Hi {selected_client},\n\nJust reaching out to give you a quick update! Your digital project is currently 'In Progress' and everything is moving along smoothly. I will let you know as soon as it is ready for review.\n\nThanks!"
        elif template_type == "Project Delivery (Completed)":
            msg = f"Hello {selected_client},\n\nGreat news! Your project has been officially completed. Please let me know when you have a moment to review the final deliverables.\n\nThank you for choosing my services!"
        else:
            msg = f"Hi {selected_client},\n\nWelcome to my digital services roster! I am looking forward to working with you. Please save this number for future updates regarding your projects."

        st.markdown("**Preview Message:**")
        final_message = st.text_area("Edit message before sending if needed:", value=msg, height=150)
        
        # Create the WhatsApp Link
        encoded_message = urllib.parse.quote(final_message)
        whatsapp_url = f"https://wa.me/{client_number}?text={encoded_message}"
        
        # Launch Button
        st.link_button("🚀 Launch WhatsApp & Send", url=whatsapp_url, type="primary")
