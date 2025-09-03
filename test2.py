from urllib.parse import quote
from langchain_openai import AzureChatOpenAI
import re
import datetime
import asyncio
from utils import *
import pandas as pd
import streamlit as st

def render_header(user="Suraj", today=None, fixed_date=False):
    """Reusable header component with optional fixed date."""
    leads_df = pd.read_csv('updated_leads_extended.csv')
    if today is None:
        today = datetime.date.today()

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
        st.markdown("<h4 style='margin:0;font-size:30px;'>🚗 Sales Tracker</h4>", unsafe_allow_html=True)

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

today = datetime.date.today()

# ------------------- LLM Setup ---------------------
llm = AzureChatOpenAI(
    api_key="8pMbzNxkLMMfuU3jBRpvRgpqi1TBwRpYAG5yKHwZRDl0iA3ZtahIJQQJ99BEACi0881XJ3w3AAABACOGL3ZK",
    azure_endpoint="https://zaim-honda.openai.azure.com",
    azure_deployment="Zaim-honda-gpt-4o-mini",
    openai_api_version="2023-05-15"
    # temperature=0.6
)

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
# ------------------- Streamlit Layout ---------------------
st.set_page_config(page_title="test2_Sales Representative Tracker", layout="wide")

def get_llm_reuslt(agent_prompt):
    result = llm.predict(agent_prompt).strip()
    result_clean = re.sub(r"\*\*", "", result)
    return result_clean

def ai_assistant():
    st.markdown("### 🤖 AI Sales Assistant")
    query = st.text_input("Ask the AI Assistant...")

    if query:
        lead_name = st.session_state.last_lead_name
        with st.spinner("Thinking..."):
            intent_prompt = classify_intent_llm(query)
            intent = get_llm_reuslt(intent_prompt).lower()
            if not lead_name:
                result = leads_df.sort_values(by=['Lead Score'], ascending=[False]).iloc[0]['Name']
                st.success(result)
                st.write(f"🔁 Remembered Lead: `{result}`")
                st.write(f"🔍 Intent: `{intent}_agent`")
                st.session_state.last_lead_name = result
            else:
                agent_fn = AGENT_FUNCTIONS.get(intent)
                lead = leads_df[leads_df['Name'] == st.session_state.last_lead_name]
                model = get_car_model(lead['Lead Summary'].values[0])
                if intent == 'send_email':
                    send_mail_agent(reminder=False, type='generic',model=model)
                else:
                    if intent in ['todays_summary','lead_intel']:
                        agent_prompt = agent_fn(leads_df=leads_df)
                    else:
                        agent_prompt = agent_fn(lead)
                    result =get_llm_reuslt(agent_prompt)
                    st.info(result)
                st.caption(f"🔍 Intent: `{intent}_agent`")

# --- Routing ---
selected_lead = st.query_params.get("lead", [None])
selected_lead = selected_lead[0] if isinstance(selected_lead, list) else selected_lead

if not selected_lead:
    selected_date,leads_df = render_header(today=today, fixed_date=False)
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

            /* Specific style for "Today's Breakdown" */
            h3:has(span:contains("Today’s Breakdown")) {
                color: black !important;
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
        st.markdown("### 📊 This Week’s Summary")

        col1, col2, col3, col4, col5, col6 = st.columns(6)

        # ✅ Custom card template
        def metric_card(title, value, extra=None, color="white"):
            return f"""
            <div style="
                padding: 1rem;
                border-radius: 0.5rem;
                height: 100px;
                display: flex;
                flex-direction: column;
                justify-content: center;
                align-items: center;
                font-family: 'Segoe UI', sans-serif;
                color: {color};
                border: 1px solid #333;
            ">
                <div style="font-size: 12px;">{title}</div>
                <div style="font-size: 26px; font-weight: bold; margin: 2px 0;">{value}</div>
                <div style="font-size: 12px;">{extra if extra else ""}</div>
            </div>
            """

        with col1:
            st.markdown(metric_card(
                "Calls This Week",
                total_calls,
                f"<span style='color: #00cc66;'>● Done</span> {done}<br><span style='color: #ff6666;'>● Pending</span> {pending}"
            ), unsafe_allow_html=True)

        with col2:
            st.markdown(metric_card("Awareness", "58", "↑ 8.6%"), unsafe_allow_html=True)

        with col3:
            st.markdown(metric_card("Interest", "31", "↑ 5.2%"), unsafe_allow_html=True)

        with col4:
            st.markdown(metric_card("Consideration", "17", "↑ 3.4%"), unsafe_allow_html=True)

        with col5:
            st.markdown(metric_card("Evaluation", "9", "↑ 2.1%"), unsafe_allow_html=True)

        with col6:
            st.markdown(metric_card("Booking", "3", "↑ 1.2%"), unsafe_allow_html=True)


    with breakdown_col:
        st.markdown("### 📅 <span style='color:white;'>This Week’s Breakdown</span>", unsafe_allow_html=True)
        st.markdown("""
            <div style="
                /*background-color: #1e1e1e;*/
                color: white;
                padding: 1rem;
                border-radius: 10px;
                border: 1px solid #ccc;
                font-size: 15px;
                font-weight: 500;
            ">
                <ul style="list-style: none; padding-left: 0; margin-bottom: 0;">
                    <li>🟩 Enquiry Registration: <strong>2</strong></li>
                    <li>🟦 Showroom Visit: <strong>3</strong></li>
                    <li>🟪 Chatbot Interaction: <strong>4</strong></li>
                    <li>🟨 Test Drive Booking: <strong>1</strong></li>
                </ul>
            </div>
        """, unsafe_allow_html=True)


    # --- Leads Table ---
    st.markdown("### 👥 Leads")
    sort_option = st.radio("Sort by:", ["Score","Stage" ], horizontal=True, key="sort_radio_main")
    if sort_option == "Score":
        leads_df_sorted = leads_df.sort_values(by="Lead Score", ascending=False)
    else:
        leads_df_sorted = leads_df.sort_values(by="Lead Stage")

    leads_df_display = leads_df_sorted.copy()
    leads_df_display["Name"] = leads_df_display["Name"].apply(
        lambda name: f'<a href="?lead={quote(name)}">{name}</a>'
    )
    leads_df_display = leads_df_display.drop(
        columns=['Age', 'Gender','Income Range', 'Mobile', 'Location', 'Lead Summary', 'Email'])
    leads_df_display = leads_df_display[leads_df_display['Lead Score'] > 0]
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
                <div><b>Next Action:</b> {lead.get("Next Action", "-")}</div>
                <div><b>Contact Preference:</b> {lead.get("Contact Preference", "-")}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)  # adds space

        # ===== Action Buttons =====
        btn_col1, btn_col2, btn_col3 = st.columns(3)

        with btn_col1:
            if st.button("📝 Get Lead Summary", use_container_width=True):
                st.session_state.show_summary = True
                st.session_state.show_preferences = False
                st.session_state.show_pitch = False

        with btn_col2:
            if st.button("📋 Get Lead Preferences", use_container_width=True):
                st.session_state.show_preferences = True
                st.session_state.show_summary = False
                st.session_state.show_pitch = False

        with btn_col3:
            if st.button("🎤 Call Pitch", use_container_width=True):
                st.session_state.show_pitch = True
                st.session_state.show_preferences = False
                st.session_state.show_summary = False

        def render_agent_section(agent_func, title="Result"):
            name = st.session_state.last_lead_name
            lead = leads_df[leads_df['Name'] == name]
            model = get_car_model(lead['Lead Summary'].values[0])
            agent_prompt = agent_func(lead)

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
                        car_details_prompt = get_car_details_prompt(model=model)
                        if not st.session_state.get('car_detail'):
                            action_result = get_llm_reuslt(car_details_prompt)
                            st.session_state.car_detail  = action_result
                        else:
                            action_result = st.session_state.car_detail

            with col2:
                if st.button("📧 Send Brochure", use_container_width=True, key=f"{title}_brochure"):
                    with st.spinner("Sending Brochure..."):
                        asyncio.run(send_mail_agent(type="brochure",model=model))
                    st.success("✅ Brochure sent!")

            with col3:
                if st.button("⏰ Send EMI Options", use_container_width=True, key=f"{title}_emi"):
                    with st.spinner("Sending EMI Options..."):
                        asyncio.run(send_mail_agent(type='EMI',model=model))
                    st.success("✅ EMI Option Sent!!")

            with col4:
                if st.button("💰 Send Discount offers", use_container_width=True, key=f"{title}_offers"):
                    with st.spinner("Sending Car Offers..."):
                        asyncio.run(send_mail_agent(type='discount',model=model))
                    st.success("✅ Car Offer sent!")

            with col5:
                if st.button("📝 Schedule Test Drive", use_container_width=True, key=f"{title}_testdrive"):
                    with st.spinner("Scheduling Test Drive..."):
                        asyncio.run(send_mail_agent(type='test_drive',model=model))
                    st.success("✅ Test drive scheduled!")

            with col6:
                if st.button("🔔 Nudge", use_container_width=True, key=f"{title}_nudge"):
                    with st.spinner("Nudging..."):
                        follow_up_agent_prompt = smart_followup_agent(lead=lead)
                        follow_up_result = get_llm_reuslt(follow_up_agent_prompt)

                        if "Subject:" in follow_up_result and "Body:" in follow_up_result:
                            parts = follow_up_result.split("Body:", 1)
                            subject = parts[0].replace("Subject:", "").strip()
                            body = parts[1].strip()
                            data={subject:subject, body:body}
                        else:
                            print("⚠️ Invalid LLM response format")
                            return
                        asyncio.run(send_mail_agent(reminder=True,data=data,model=model))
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