from urllib.parse import quote
from datetime import date
from utils import *
import pandas as pd
import streamlit as st
import re

today = date.today()

# ------------------- Streamlit Layout ---------------------
st.set_page_config(page_title="test3_Sales Representative Tracker", layout="wide")

# Initialize memory state in Streamlit
if "last_lead_name" not in st.session_state:
    st.session_state.last_lead_name = None

if "lead_preferences" not in st.session_state:
    st.session_state.lead_preferences = ''

if "lead_profile_summary" not in st.session_state:
    st.session_state.lead_profile_summary = ''

if "call_pitch" not in st.session_state:
    st.session_state.call_pitch = ''
if "car_detail" not in st.session_state:
    st.session_state.car_detail = ''

def render_header(user="Suraj", today=None, fixed_date=False):
    """Reusable header component with optional fixed date."""
    leads_df = pd.read_csv('updated_leads_extended.csv')

    # --- compact + aligned date input styling ---
    st.markdown("""
    <style>
    /* keep the three header columns aligned */
    .header-row [data-testid="column"] > div { display:flex; align-items:center; }

    /* make the date input compact and align baseline with title */
    .header-row div[data-testid="stDateInput"] {
        width: 220px !important;         /* shrink box */
        margin-top: 2px;                 /* nudge vertically to match title */
    }
    .header-row div[data-testid="stDateInput"] input {
        text-align: center;              /* optional: center date text */
    }

    /* right-align the date picker within its column */
    .header-row .date-wrap { width:100%; display:flex; justify-content:flex-end; }

    /* right-align the user label and keep it centered vertically */
    .header-row .user-tag { width:100%; display:flex; justify-content:flex-end; font-size:14px; }
    </style>
    """, unsafe_allow_html=True)

    # --- header row ---
    col_title, col_date, col_user = st.columns([7, 2, 1], gap="small")
    with col_title:
        st.markdown("<h4 style='margin:0;font-size:30px;'>🚗 Maruti Suzuki Sales Tracker</h4>", unsafe_allow_html=True)

    with col_date:
        if fixed_date:
            # Styled container to look like a disabled date box
            st.markdown(
                f"""
                <div class='date-wrap header-row'>
                    <div style="
                        background-color: #262730;
                        border: 1px solid #31333f;
                        border-radius: 8px;
                        padding: 6px 12px;
                        color: #ffffff;
                        font-size: 14px;
                        text-align: center;
                        width: 100%;
                        box-shadow: inset 0 1px 2px rgba(0,0,0,0.4);
                    ">
                        {today.strftime('%Y/%m/%d')}
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

            selected_date = today

        else:
            selected_date = st.date_input(
                label="today",
                value=today,
                key="selected_date",
                label_visibility="collapsed"
            )
    with col_user:
        st.markdown(f"<div class='user-tag header-row'>👤 {user}</div>", unsafe_allow_html=True)

    st.markdown("<hr style='margin: 4px 0 8px 0;'>", unsafe_allow_html=True)

    return selected_date,filtered_data(selected_date,leads_df)

def ai_assistant():
    st.markdown("### 🤖 AutoBot")
    query = st.text_input("Ask the AI Sales Assistant...")

    if query:
        with st.spinner("Thinking..."):
            # classify intent
            intent_prompt = classify_intent_llm(query)
            intent = get_llm_reuslt(intent_prompt).lower()
            agent_fn = AGENT_FUNCTIONS.get(intent)
            # -----------------------
            # CASE 1: Full dataframe agents
            # -----------------------
            if intent in ["lead_intel", "weeks_summary"]:
                if intent == "lead_intel":
                    lead_name,agent_prompt = agent_fn(leads_df=leads_df,query=query)
                    st.session_state.last_lead_name=lead_name
                else:
                    agent_prompt = agent_fn(leads_df=leads_df)
                result = get_llm_reuslt(agent_prompt)
                st.info(result)

            # -----------------------CASE 2: Lead-specific agents------------------
            elif intent in ["genai_pitch", "followup", "schedule_testdrive", "customer_profile", "send_email","delivery_coordinator"]:
                lead_name = st.session_state.get("last_lead_name", None)

                # --- Step 1: Auto-extract lead name ---
                matched_lead = None
                if intent == "delivery_coordinator":
                    with open("Data/delivery_status/delivery_status.json", "r") as f:
                        delivery_data = json.load(f)
                    for name in delivery_data:
                        if re.search(rf"\b{name}\b", query, flags=re.IGNORECASE):
                            matched_lead = name
                            break
                else:
                    for name in leads_df["Name"].values:
                        if re.search(rf"\b{name}\b", query, flags=re.IGNORECASE):
                            matched_lead = name
                            break

                    if matched_lead:
                        st.session_state.last_lead_name = matched_lead
                lead_name = matched_lead

                # --- Step 2: Ask user if still missing ---
                if not lead_name:
                    lead_name_input = st.text_input(
                        "Please enter the lead's name:",
                        key="lead_name_input"
                    )
                    if lead_name_input:
                        if intent == "delivery_coordinator":
                            if lead_name_input in delivery_data:
                                lead_name = lead_name_input
                                st.success(f"✅ Lead selected: {lead_name}")
                            else:
                                st.error("❌ Lead not found in the delivery database. Please try again.")
                                return
                        else:
                            if lead_name_input in leads_df["Name"].values:
                                st.session_state.last_lead_name = lead_name_input
                                lead_name = lead_name_input
                                st.success(f"✅ Lead selected: {lead_name}")
                                st.rerun()
                            else:
                                st.error("❌ Lead not found in the database. Please try again.")
                                return

                # --- Step 3: Run agent ---
                if lead_name:
                    st.caption(f"✅ Using lead: **{lead_name}**")
                    if intent == "send_email":
                        lead = leads_df[leads_df["Name"] == lead_name]
                        agent_fn(lead)
                        st.success("📧 Sent Email Successfully")
                        asyncio.run(send_mail_agent(lead=lead))
                    elif intent == "delivery_coordinator":
                        delivery_prompt = agent_fn(lead_name)
                        result = get_llm_reuslt(delivery_prompt)
                        st.info(result)

                    else:  # followup / test drive
                        lead = leads_df[leads_df["Name"] == lead_name]
                        agent_prompt = agent_fn(lead)
                        result = get_llm_reuslt(agent_prompt)
                        asyncio.run(send_mail_agent(data=result, lead=lead))
                        st.success("📧 Sent Email Successfully")

            # -----------------------CASE 3: Car-details agent (no lead needed)---------------
            elif intent in ["get_car_details","product_inventory"]:
                car_model = get_car_model(query)  # Try extracting model from query

                # If not extracted, fall back to session state or ask user
                if not car_model:
                    car_model = st.session_state.get("selected_car_model", None)

                    if not car_model:  # still missing → show input box
                        car_model_input = st.text_input("Enter the car model:", key="car_model_input")
                        if car_model_input:
                            st.session_state.selected_car_model = car_model_input
                            st.success(f"✅ Car model selected: {car_model_input}")
                            st.rerun()  # hide input box after selection
                    else:
                        st.caption(f"✅ Using car model: **{car_model}**")

                # If we have a car model → run agent
                if car_model:
                    
                    agent_prompt = agent_fn(car_model)
                    result = get_llm_reuslt(agent_prompt)
                    st.info(result)
            
            elif intent == "get_emi_or_discount_offers":
                car_model = get_car_model(query)
                if not car_model:
                    car_model = st.session_state.get("selected_car_model", None)
                    if not car_model:
                        car_model_input = st.text_input("Enter the car model:", key="car_model_offer_input")
                        if car_model_input:
                            st.session_state.selected_car_model = car_model_input
                            st.rerun()
                    else:
                        st.caption(f"✅ Using car model: **{car_model}**")

                if car_model:
                    if "emi" in query.lower():
                        offer_type = "emi"
                    elif "discount" in query.lower() or "offer" in query.lower() or "offers" in query.lower():
                        offer_type = "discount"
                    else:
                        # Default/fallback
                        offer_type = "discount"

                    result = get_emi_or_discount_offers_agent(car_model, offer_type)
                    st.info(result)
            # ----------------Default case---------------
            else:
                result = agent_fn(query=query)
                st.info(result)

            st.caption(f"🔍 Intent: `{intent}_agent`")


def create_metric_block(title, value, delta=None, done=None, pending=None):
    """Create a styled metric block with consistent formatting"""
    # Special case for calls with done/pending breakdown
    if done is not None and pending is not None:
        bottom_content = f"""<div style="font-size: 14px; text-align: center; line-height: 1.3;">
                <span style="color: #00cc66;">● Done</span> {done}<br>
                <span style="color: #ff6666;">● Pending</span> {pending}
            </div>"""
    else:
        # Add a spacer div to match the height of the calls block
        bottom_content = f"""<div style="font-size: 14px; color: #00cc66; line-height: 1.3;">
                ↑ {delta}<br>
                <div style="height: 18px;"></div>
            </div>"""
    
    return f"""<div style="
        padding: 1rem;
        height: 120px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        align-items: center;
        font-family: 'Segoe UI', sans-serif;
        color: white;
    ">
        <div style="font-size: 14px;font-weight: bold;">{title}</div>
        <div style="font-size: 32px; font-weight: bold;">{value}</div>
        {bottom_content}
    </div>"""

# --- Routing ---
selected_lead = st.query_params.get("lead", [None])
selected_lead = selected_lead[0] if isinstance(selected_lead, list) else selected_lead

if not selected_lead:
    selected_date, leads_df = render_header(today=today, fixed_date=False)
    st.markdown("""
        <style>
            /* Layout fix - prevent top content being hidden under deploy bar */
            .block-container {
                padding-top: 3rem;
                padding-bottom: 1rem;
                padding-left: 2rem;
                padding-right: 2rem;
            }

            body {
                background-color: #121212;
                color: #e0e0e0;
            }

            h2, h3, h4 {
                color: #ffffff;
            }

            /* Metric alignment */
            .stMetric {
                text-align: center;
            }

            /* Radio Button Pills */
            div[role="radiogroup"] > label {
                background-color: #2c2f36;
                color: #ccc;
                border: 1px solid #444;
                padding: 0.3rem 1rem;
                border-radius: 999px;
                margin-right: 0.5rem;
            }

            div[role="radiogroup"] > label[data-selected="true"] {
                background-color: #4c9be8;
                color: white;
                font-weight: bold;
                border-color: #4c9be8;
            }

            /* Table Style */
            table {
                width: 100%;
                border-collapse: collapse;
                font-size: 14px;
                color: #e0e0e0;
            }

            th {
                background-color: #1e1e1e;
                color: #f1f1f1;
            }

            td {
                background-color: #121212;
                padding: 0.4rem 0.7rem;
                border-bottom: 1px solid #2c2c2c;
            }

            tr:hover {
                background-color: #1e1e1e;
            }

            /* Legend Card */
            .legend-box {
                background-color: #1e1e1e;
                padding: 1rem;
                border-radius: 12px;
                border: 1px solid #333;
                color: #fff;
            }

            /* Links */
            a {
                color: #4DA6FF;
                text-decoration: none;
                font-weight: 500;
            }

            a:hover {
                text-decoration: underline;
            }
        </style>
    """, unsafe_allow_html=True)

    # --- Compact Summary and Breakdown in One Block ---
    summary_col, breakdown_col = st.columns([3.5, 1.5])  # Wider for metrics
    total_calls, pending, done = calls(leads_df)

    with summary_col:
        st.markdown("### 📊 This Week's Summary")
        
        col1, col2, col3, col4, col5, col6 = st.columns([1.1, 1, 1, 1, 1, 1])
        
        # Use the function for all metric blocks
        with col1:
            st.markdown(create_metric_block("Calls This Week", total_calls, done=done, pending=pending), 
                       unsafe_allow_html=True)
        
        with col2:
            st.markdown(create_metric_block("Awareness", "1425", "12%"), unsafe_allow_html=True)
        
        with col3:
            st.markdown(create_metric_block("Interest", "780", "6.3%"), unsafe_allow_html=True)
        
        with col4:
            st.markdown(create_metric_block("Evaluation", "395", "4.1%"), unsafe_allow_html=True)
        
        with col5:
            st.markdown(create_metric_block("Consideration", "189", "2.8%"), unsafe_allow_html=True)
        
        with col6:
            st.markdown(create_metric_block("Booking", "75", "1.6%"), unsafe_allow_html=True)

    with breakdown_col:
        st.markdown("### 📅 This Week's Breakdown")
        st.markdown("""
            <div style="
                padding: 1rem;
                display: flex;
                flex-direction: column;
                justify-content: space-between;
                font-family: 'Segoe UI', sans-serif;
                color: white;
            ">
                <ul style="list-style: none;">
                    <li style="margin-bottom: 8px;">🟩 Enquiry Registration: <strong>325</strong></li>
                    <li style="margin-bottom: 8px;">🟦 Showroom Visit: <strong>205</strong></li>
                    <li style="margin-bottom: 8px;">🟪 Chatbot Interaction: <strong>245</strong></li>
                    <li style="margin-bottom: 0;">🟨 Test Drive Booking: <strong>105</strong></li>
                </ul>
            </div>
        """, unsafe_allow_html=True)

    # --- Leads Table ---
    lead_header_col1, lead_header_col2 = st.columns([1, 6])  # Adjust ratios

    with lead_header_col1:
        st.markdown("### 👥 Leads")

    with lead_header_col2:
        sort_option = st.radio(
            "Sort by:", 
            ["Score", "Stage"], 
            horizontal=True, 
            key="sort_radio_main",
            label_visibility="collapsed"  # hides duplicate label
        )

    # Sorting
    if sort_option == "Score":
        leads_df_sorted = leads_df.sort_values(by="Lead Score", ascending=False)
    else:
        leads_df_sorted = leads_df.sort_values(by="Lead Stage")

    # Processing leads
    leads_df_display = leads_df_sorted.copy()
    leads_df_display["Name"] = leads_df_display["Name"].apply(
        lambda name: f'<a href="?lead={quote(name)}">{name}</a>'
    )
    leads_df_display = leads_df_display.drop(
        columns=['Age', 'Gender', 'Income Range', 'Mobile', 'Location', 'Lead Summary', 'Email']
    )
    leads_df_display = leads_df_display[leads_df_display['Lead Score'] > 0]

    # Display table
    st.write(leads_df_display.to_html(escape=False, index=False), unsafe_allow_html=True)


    # --- Assistant Box Below Table ---
    ai_assistant()

# --- Lead Detail View ---
else:
    selected_date,leads_df = render_header(today=today, fixed_date=True)
    # Try to fetch lead_data if exists
    if selected_lead in leads_df['Name'].values:
        st.session_state.last_lead_name = selected_lead

        # Get corresponding row from leads_df
        lead = leads_df[leads_df['Name'] == selected_lead].iloc[0]

        # --- Lead Detail Page ---
        st.title(f"📋 Lead: {selected_lead}")

        # ===== Personal Details Card with 3 Columns Inside =====
        st.markdown(f"""
        <div style="
            background-color: #262730;
            padding: 15px;
            border-radius: 10px;
            box-shadow: 2px 2px 8px rgba(0,0,0,0.3);
            color: white;
            display: flex;
            justify-content: space-between;
        ">
            <div style="flex: 1;">
                <div><b>Age:</b> {lead.get("Age", "-")}</div>
                <div><b>Gender:</b> {lead.get("Gender", "-")}</div>
                <div><b>Income range:</b> {lead.get("Income Range", "-")}</div>
            </div>
            <div style="flex: 1;">
                <div><b>Phone:</b> {lead.get("Mobile", "-")}</div>
                <div><b>Location:</b> {lead.get("Location", "-")}</div>
                <div><b>Latest Touch Point:</b> {lead.get("Latest Touch Point", "-")}</div>
            </div>
            <div style="flex: 1;">
                <div><b>Next Best Action:</b> {lead.get("Next Best Action", "-")}</div>
                <div><b>Contact Preference:</b> {lead.get("Contact Preference", "-")}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)  # adds space

        # ===== Action Buttons =====
        btn_col1, btn_col2, btn_col3 = st.columns(3)

        with btn_col1:
            if st.button("📝 Lead Summary", use_container_width=True):
                st.session_state.show_summary = True
                st.session_state.show_preferences = False
                st.session_state.show_pitch = False

        with btn_col2:
            if st.button("📋 Lead Preferences", use_container_width=True):
                st.session_state.show_preferences = True
                st.session_state.show_summary = False
                st.session_state.show_pitch = False

        with btn_col3:
            if st.button("🎤 Sales Pitch", use_container_width=True):
                st.session_state.show_pitch = True
                st.session_state.show_preferences = False
                st.session_state.show_summary = False

        def render_agent_section(agent_func, title="Result"):
            name = st.session_state.last_lead_name
            lead = leads_df[leads_df['Name'] == name]
            agent_prompt = agent_func(lead)
            model = get_car_model(lead['Lead Summary'].values[0])
            if agent_func == genai_pitch_agent:
                with st.spinner("Generating pitch..."):
                    if not st.session_state.get('call_pitch'):
                        result = get_llm_reuslt(agent_prompt)
                        st.session_state.call_pitch = result
                    else:
                        result = st.session_state.call_pitch

            elif agent_func == lead_preferences_agent:
                with st.spinner("Generating Lead Preferences..."):
                    if not st.session_state.get('lead_preferences'):
                        result = get_llm_reuslt(agent_prompt)
                        st.session_state.lead_preferences = result
                    else:
                        result = st.session_state.lead_preferences
            else:
                with st.spinner("Generating Lead Summary..."):
                    if not st.session_state.get('lead_profile_summary'):
                        result = get_llm_reuslt(agent_prompt)
                        st.session_state.lead_profile_summary = result
                    else:
                        result = st.session_state.lead_profile_summary

            st.info(result)

            # --- Action buttons ---
            col1, col2, col3, col4, col5, col6 = st.columns([1.1, 1, 1.1, 1.2, 1.2, 1])
            action_result = None

            with col1:
                if st.button("🚗 Get car details", use_container_width=True, key=f"{title}_details"):
                    with st.spinner("Getting Car Details..."):
                        car_details_prompt = get_car_details_agent(model=model)
                        if not st.session_state.get('car_detail'):
                            action_result = get_llm_reuslt(car_details_prompt)
                            st.session_state.car_detail  = action_result
                        else:
                            action_result = st.session_state.car_detail

            with col2:
                if st.button("📧 Send Brochure", use_container_width=True, key=f"{title}_brochure"):
                    with st.spinner("Sending Brochure..."):
                        if handle_email_sending(type="brochure",lead=lead):
                            st.success("✅ Brochure sent!")

            with col3:
                if st.button("⏰ Send EMI Options", use_container_width=True, key=f"{title}_emi"):
                    with st.spinner("Sending EMI Options..."):
                        if handle_email_sending(type='EMI',lead=lead):
                            st.success("✅ EMI Option Sent!!")

            with col4:
                if st.button("💰 Send Discount offers", use_container_width=True, key=f"{title}_offers"):
                    with st.spinner("Sending Car Offers..."):
                        if handle_email_sending(type='discount',lead=lead):
                            st.success("✅ Car Offer sent!")

            with col5:
                if st.button("📝 Schedule Test Drive", use_container_width=True, key=f"{title}_testdrive"):
                    with st.spinner("Scheduling Test Drive..."):
                        test_drive_data_prompt=testdrive_scheduler_agent(lead)
                        test_drive_data = get_llm_reuslt(test_drive_data_prompt)
                        if handle_email_sending(data=test_drive_data,lead=lead):
                            st.success("✅ Test drive scheduled!")

            with col6:
                if st.button("🔔 Nudge", use_container_width=True, key=f"{title}_nudge"):
                    with st.spinner("Nudging..."):
                        follow_up_agent_prompt = smart_followup_agent(lead=lead)
                        follow_up_result = get_llm_reuslt(follow_up_agent_prompt)
                        if handle_email_sending(data=follow_up_result,lead=lead):
                            st.success("✅ Nudged!")

            # --- Show fetched car details ---
            if action_result:
                st.success("✅ Car details fetched!")
                st.info(action_result)

        # ===== Conditional Sections =====
        if st.session_state.get("show_preferences"):
            render_agent_section(lead_preferences_agent, title="preferences")

        elif st.session_state.get("show_summary"):
            render_agent_section(customer_profile_agent, title="summary")

        elif st.session_state.get("show_pitch"):
            render_agent_section(genai_pitch_agent, title="call_pitch")

        st.markdown("<br>", unsafe_allow_html=True)  # adds space
        ai_assistant()
        st.markdown("<br>", unsafe_allow_html=True)  # adds space

        # Back button
        if st.button("⬅ Back to Leads"):
            st.query_params.clear()
            st.rerun()
        st.stop()
    else:
        st.info("ℹ Please select a lead to view details.")