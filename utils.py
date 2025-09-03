import streamlit as st
import pandas as pd
import asyncio
from typing import Any
import json
import os
import aiosmtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import ast
import pandas as pd
from sklearn.feature_extraction.text import HashingVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import math
from langchain_openai import AzureChatOpenAI
import re
from langchain_community.tools.tavily_search import TavilySearchResults
from langchain.agents import initialize_agent, AgentType, Tool

os.environ["TAVILY_API_KEY"] = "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"
# ------------------- LLM Setup ---------------------
llm = AzureChatOpenAI(
    api_key="8pMbzNxkLMMfuU3jBRpvRgpqi1TBwRpYAG5yKHwZRDl0iA3ZtahIJQQJ99BEACi0881XJ3w3AAABACOGL3ZK",
    azure_endpoint="https://zaim-honda.openai.azure.com",
    azure_deployment="Zaim-honda-gpt-4o-mini",
    openai_api_version="2023-05-15"
    # temperature=0.6
)

def get_llm_reuslt(agent_prompt):
    result = llm.predict(agent_prompt).strip()
    result_clean = re.sub(r"\*\*", "", result)
    return result_clean

def calls(df):
    total_calls = 45
    pending = len(df)
    done = total_calls - pending 
    return total_calls, pending, done

def parse_summary(summary_str):
    # Case 1: already a list of dicts
    if isinstance(summary_str, list):
        return summary_str

    # Case 2: string representation -> try JSON first
    if isinstance(summary_str, str):
        try:
            summary_str = summary_str.replace("'", '"')  # fix quotes
            return json.loads(summary_str)
        except Exception:
            try:
                return ast.literal_eval(summary_str)
            except Exception as e:
                print("Parse error:", e, summary_str)
                return []

    # Case 3: unexpected type
    return []

# Define relative weights (not final scores, just relative importance)
weights = {
    "explored features": 3,
    "compared variants": 5,
    "submitted interest form": 7,
    "downloaded brochure": 8,
    "test drive scheduled": 12,
    "test drive completed": 15,
    "shared documents for finance": 18,
    "waiting for approval": 20,
    "discussed finance": 14,
    "considering insurance": 10,
}

# --- Calculate Lead Score + Stage ---
def calculate_lead_scores(df, weights, threshold=0.3):
    vectorizer = HashingVectorizer(n_features=256, alternate_sign=False, norm="l2")

    scores = []
    stages = []

    for _, row in df.iterrows():
        total_score = 0
        actions = parse_summary(row["Lead Summary"])

        for entry in actions:
            action_text = entry["action"]

            best_match, best_sim = None, 0
            for canonical, weight in weights.items():
                vecs = vectorizer.transform([action_text, canonical])
                sim = cosine_similarity(vecs[0], vecs[1])[0][0]
                if sim > best_sim:
                    best_match, best_sim = canonical, sim

            if best_match and best_sim >= threshold:
                total_score += weights[best_match]

        # --- Normalize score to 0–100 ---
        max_possible = sum(weights.values())   # 55 here
        normalized = min(100, (total_score / max_possible) * 100)
        scores.append(math.ceil(normalized))
        # --- Assign stage based on score ---
        if normalized <= 30:
            stage = "Interest"
        elif normalized <= 70:
            stage = "Evaluation"
        else:
            stage = "Consideration"

        stages.append(stage)

    df["Lead Score"] = scores
    df["Lead Stage"] = stages
    return df

def filtered_data(selected_date, df, return_as_string=False):
    # Convert string date into Timestamp
    selected_date = pd.to_datetime(selected_date)

    df = df.copy()

    trimmed_summaries = []
    for i, row in df.iterrows():
        summary = row["Lead Summary"]

        # Case 1: already a Python list
        if isinstance(summary, list):
            parsed = summary
        # Case 2: string representation -> parse
        elif isinstance(summary, str):
            parsed = ast.literal_eval(summary)
        else:
            parsed = []

        # Trim entries <= selected_date
        trimmed = [
            {**entry, "date": pd.to_datetime(entry["date"])}
            for entry in parsed
            if pd.to_datetime(entry["date"]) <= selected_date
        ]

        # Convert back to string if required
        if return_as_string:
            trimmed_summaries.append(str(trimmed))
        else:
            trimmed_summaries.append(trimmed)

    df["Lead Summary"] = trimmed_summaries
    df = calculate_lead_scores(df,weights=weights)
    return df

# ------------------- Mail Functions ---------------------
async def send_mail_agent(type='generic',data=None,lead=None):
    print('Mailing....')
    model = get_car_model(lead['Lead Summary'].values[0])
    print(' Car Model: ',model)
    # -------- Email Content --------
    if not data:
        subject, body = generate_email(model_value=model, email_type=type)
    else:
        if "Subject:" in data and "Body:" in data:
            parts = data.split("Body:", 1)
            subject = parts[0].replace("Subject:", "").strip()
            body = parts[1].strip()
            final_data={"subject":subject, "body":body}
        else:
            print("⚠️ Invalid LLM response format")
            return
        subject=final_data.get("subject")
        body=final_data.get("body")

    # -------- Prepare Email --------
    from_email = "prusty17suraj@gmail.com"
    to_email = "suraj.prusty@accenture.com"
    app_password = "mnqjmlwvxehvitsv"

    msg = MIMEMultipart()
    msg["From"] = from_email
    msg["To"] = to_email
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain"))

    # Attach brochure if available
    pdf_path = f"Data/maruti_suzuki_cars_brochure/{model}.pdf"
    if os.path.exists(pdf_path):
        with open(pdf_path, "rb") as attachment:
            part = MIMEBase("application", "octet-stream")
            part.set_payload(attachment.read())
        encoders.encode_base64(part)
        part.add_header("Content-Disposition", f"attachment; filename={os.path.basename(pdf_path)}")
        msg.attach(part)

    # -------- Send Email Async --------
    try:
        await aiosmtplib.send(
            msg,
            hostname="smtp.gmail.com",
            port=587,
            start_tls=True,
            username=from_email,
            password=app_password,
        )
        return {"status": "success", "message": "✅ Email sent successfully!"}

    except aiosmtplib.errors.SMTPAuthenticationError as e:
        return {"status": "error", "message": f"❌ Authentication failed: {e}"}
    except Exception as e:
        return {"status": "error", "message": f"❌ Error: {e}"}
    
def handle_email_sending(*args, **kwargs):
    """
    Wrapper to send email and display Streamlit messages.
    Returns True if success, False if failure.
    """
    response = asyncio.run(send_mail_agent(*args, **kwargs))

    if response["status"] == "success":
        return True
    else:
        return False

def clean_data(result):
    # If it's a DataFrame with one column, flatten it
    if isinstance(result, pd.DataFrame):
        summary_text = "\n".join(result.iloc[:, 0].astype(str))
    elif isinstance(result, pd.Series):
        summary_text = "\n".join(result.astype(str))
    else:
        summary_text = str(result)

    # Fix escaped newlines if any
    summary_text = summary_text.replace("\\n", "\n")

    return summary_text

def get_car_model(text):
    # Normalize input → always string
    found_model =None
    if isinstance(text, list):
        # join list items into one string
        text = " ".join(map(str, text))
    elif not isinstance(text, str):
        text = str(text)

    car_models = [
        'Alto', 'Baleno', 'Brezza', 'Celerio', 'Ciaz', 'Dzire', 'Ertiga',
        'Fronx', 'Grand Vitara', 'Ignis', 'Invicto', 'Jimny', 'Spresso',
        'Swift', 'WagonR'
    ]
    for model in car_models:   # <-- maintain a list of models
        if re.search(rf"\b{model}\b", text, flags=re.IGNORECASE):
            found_model = model
            break
    return found_model if found_model else None

def generate_email(model_value, email_type):
    fname = st.session_state.last_lead_name.split(' ')[0]

    if email_type == "brochure":
        subject = f"[Brochure] Explore the New Maruti Suzuki {model_value}"
        body = f"""
Hello {fname},

Please find attached the brochure for the Maruti Suzuki {model_value}.
It contains complete details on specifications, features, and available variants.

If you have any questions or would like to book a test drive, feel free to reach out.

Best regards,  
Suraj Prusty
"""
        return subject, body

    elif email_type == "discount":
        with open("Data/cars_offers_and_emi/maruti_suzuki_car_discount_offers.json", "r") as f:
            cars_data = json.load(f)

        if model_value not in cars_data:
            return None, f"No discount offers found for {model_value}."

        discount_amount = cars_data[model_value]['discount_amount']
        expiry_date = cars_data[model_value]['expiry_date']

        subject = f"[Special Offer] Get ₹{discount_amount} Off on Maruti Suzuki {model_value}"
        body = f"""
Hello {fname},

We are excited to offer you an exclusive discount of ₹{discount_amount} on the Maruti Suzuki {model_value}.
This limited-time offer is valid until {expiry_date}.

Don't miss out — book your car today and enjoy additional benefits.

Best regards,  
Suraj Prusty
"""
        return subject, body

    elif email_type == "emi":
        with open("Data/cars_offers_and_emi/maruti_suzuki_car_emi_options.json", "r") as f:
            cars_emi_data = json.load(f)

        if model_value not in cars_emi_data:
            return None, f"No EMI options found for {model_value}."

        options = cars_emi_data[model_value]
        emi_details = []
        for i, (key, opt) in enumerate(options.items(), start=1):
            emi_details.append(
                f"Option {i}:\n"
                f"- Tenure: {opt['tenure_months']} months\n"
                f"- Down Payment: ₹{opt['down_payment']}\n"
                f"- Interest Rate: {opt['interest_rate']}\n"
                f"- Monthly EMI: ₹{opt['monthly_emi']}\n"
            )

        emi_text = "\n".join(emi_details)

        subject = f"[EMI Offer] Easy Payment Plans for Maruti Suzuki {model_value}"
        body = f"""
Hello {fname},

Drive home the Maruti Suzuki {model_value} with our flexible EMI plans:

{emi_text}

Choose the plan that suits your budget and enjoy the ride!

Best regards,  
Suraj Prusty
"""
        return subject, body

    elif email_type == "generic":
        # --- Load discount offers ---
        try:
            with open("Data/cars_offers_and_emi/maruti_suzuki_car_discount_offers.json", "r") as f:
                cars_data = json.load(f)
            discount_info = cars_data.get(model_value, None)
        except FileNotFoundError:
            discount_info = None

        # --- Load EMI options ---
        try:
            with open("Data/cars_offers_and_emi/maruti_suzuki_car_emi_options.json", "r") as f:
                cars_emi_data = json.load(f)
            emi_info = cars_emi_data.get(model_value, None)
        except FileNotFoundError:
            emi_info = None

        # --- Subject ---
        subject = f"[Maruti Suzuki {model_value}] Brochure, Offers & EMI Options Inside"

        # --- Body parts ---
        body_parts = [f"Hello {fname},\n"]

        # Brochure mention
        body_parts.append(f"📘 Please find attached the brochure for the Maruti Suzuki {model_value}, containing complete specifications and features.\n")

        # Discount offer (if available)
        if discount_info:
            body_parts.append(
                f"💰 Special Offer: Get ₹{discount_info['discount_amount']} off on the {model_value}.\n"
                f"This offer is valid until {discount_info['expiry_date']}.\n"
            )

        # EMI options (if available)
        if emi_info:
            emi_details = []
            for i, (key, opt) in enumerate(emi_info.items(), start=1):
                emi_details.append(
                    f"Option {i}:\n"
                    f"- Tenure: {opt['tenure_months']} months\n"
                    f"- Down Payment: ₹{opt['down_payment']}\n"
                    f"- Interest Rate: {opt['interest_rate']}\n"
                    f"- Monthly EMI: ₹{opt['monthly_emi']}\n"
                )
            body_parts.append("📊 Flexible EMI Plans:\n" + "\n".join(emi_details) + "\n")

        # Closing
        body_parts.append(
            "If you have any questions or would like to book a test drive, feel free to reach out.\n\n"
            "Best regards,\nSuraj Prusty"
        )

        body = "\n".join(body_parts)
        return subject, body
    else:
        return None, f"⚠️ Unknown email type: {email_type}"

def get_car_details_agent(model):
# --- Step 2: Build prompt ---
    prompt = f"""
You are an automotive information extractor. 
Get and structure the details into these sections if available:
- Car Model
- Model variant(show all available variant)
- Engine & Performance
- Mileage & Fuel
- Dimensions & Weight
- Seating & Comfort
- Exterior Features
- Infotainment & Connectivity
- Safety & Security
- Variants & Feature Highlights
- Unique Highlights & Lifestyle
- colors available for the car

Rules:
- Only use facts from site:cardekho.com/maruti/{model}/specs.
- Skip sections not mentioned.
- Keep the output clean and structured.
- Avoid any greetings or sign-offs or any headings.
"""
    return prompt

def smart_followup_agent(lead):
    name = lead['Name']
    summary_text = clean_data(lead['Lead Summary'])
    if lead.empty:
        return f"No data for {name}."

    return f"""
You are a smart follow-up assistant helping a salesperson decide the next best move.
Now, instead of just a follow-up message, generate a **professional follow-up email**.

Lead Name: {name}

Current Stage: {lead['Lead Stage'].values[0]}
Lead Score: {lead['Lead Score'].values[0]}
Contact Preference: {lead['Contact Preference'].values[0]}
Recommended Action: {lead['Next Best Action'].values[0]}

Additional Context:
{summary_text}

Email Requirements:
- Include a clear, relevant **Subject line**.
- Write a concise, personalized **Body**.
- Make it polite yet action-oriented.
- The email will be from **Suraj Prusty**.
- End with "Regards, Suraj Prusty".

Output format:
Subject: <email subject>
Body:
<email body>
"""

def customer_profile_agent(lead):
    name = lead['Name'].values[0]
    summary_text = clean_data(lead['Lead Summary'])
    if lead.empty:
        return f"No data for {name}."

    return f"""
You are a lead profiling assistant.

Lead Name: {name}
Current Stage: {lead['Lead Stage'].values[0]}
Lead Score: {lead['Lead Score'].values[0]}
Contact Preference: {lead['Contact Preference'].values[0]}
Recommended Action: {lead['Next Best Action'].values[0]}

Additional Context:
{summary_text}

Instructions:
- Summarize the lead profile clearly and helpfully using the above information.
- Give Output like- 
Lead Profile Summary for - {name}- 
Summary of the Current Stage, Lead Score, there Contact Preference and Recommended Action.

Behaviour Insights Summary - 
Based on the actions from summary_text.

Sales Approach - 
Giving a curated approach based on the summary_text, Contact Preference and Recommended Action.

- Give output in bullet points.
- Avoid greetings or closings.
- Emphasize the lead's behavior, intent, and how sales should approach them.
"""

def lead_intelligence_agent(leads_df, query):
    lead = leads_df[leads_df['Lead Score'] == leads_df['Lead Score'].max()].head(1)
    name = lead["Name"].values[0]
    score = lead["Lead Score"].values[0]
    stage = lead["Lead Stage"].values[0]
    action = lead["Next Best Action"].values[0]
    preference = lead["Contact Preference"].values[0]
    gender = lead["Gender"].values[0]

    if 'profile' in query.lower() or 'summary' in query.lower() or 'about' in query.lower():
        return name,customer_profile_agent(lead)
    elif 'pitch' in query.lower() or 'talking points' in query.lower() or 'sales' in query.lower():
        return name,genai_pitch_agent(lead)
    else:
        if gender.lower == 'male':
            pronoun = 'He'
        else:
            pronoun = 'She'
        return name,f"""
You are a sales assistant. Based on the provided lead details, 
identify and confirm the single best lead to contact next. 
Do not generate extra explanation.
Output in a clear format like this.

You should reach out next to: {name}
{pronoun} has a Lead Score of: {score}
{pronoun} is in the : {stage} stage
Recommended Action is to {preference} and {action}
"""

def get_available_slots(model: str, day: str, filename="Data/test_drive_docs/test_drive_schedule.json"):
    # Load JSON schedule
    with open(filename, "r") as f:
        schedule = json.load(f)
    
    # Validate model and day
    if model not in schedule:
        raise ValueError(f"❌ Model '{model}' not found in schedule.")
    if day not in schedule[model]:
        raise ValueError(f"❌ Day '{day}' not found in schedule for model '{model}'.")
    
    # Extract available slots
    slots = [
        time for time, status in schedule[model][day].items()
        if status == "available"
    ]
    
    return slots

def testdrive_scheduler_agent(lead):
    print('Scheduling Test Drive....')
    name = lead['Name']
    model = get_car_model(lead['Lead Summary'].values[0])
    summary_text = clean_data(lead['Lead Summary'])

    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    # check if any day name is mentioned in Next Best Action
    test_drive_day = next((day for day in days if day in lead['Next Best Action'].values[0]), "Saturday")

    if not test_drive_day:
        return f"No suitable day found for test drive in Next Best Action for {name}."

    slots = get_available_slots(model, test_drive_day)

    return f"""
You are an AI assistant helping to schedule a test drive.

Lead Name: {name}
Preferred Model: {model}
Day: {test_drive_day}
Available Slots: {", ".join(slots) if slots else "No slots available"}

Additional Context:
{summary_text}

Email Requirements:
- Include a clear, relevant **Subject line**.
- Write a concise, personalized **Body** confirming a test drive slot.
- Make it polite yet action-oriented.
- The email will be from **Suraj Prusty**.
- End with "Regards, Suraj Prusty".

Output format:
Subject: <email subject>
Body:
<email body>
"""

def lead_preferences_agent(lead) -> Any:
    name = lead['Name']
    summary_text = clean_data(lead['Lead Summary'])

    return f"""
    You are a helpful AI Sales Assistant.
    Your task is to get all the car preferences for a lead :{name}
    from lead_summary data: {summary_text}

    Instructions:
    - Start with The Lead Preferences are:
    - Craft all the car preferences in bullet points only.
    - Include information like Brand, model, variants, color, transmission,
    Contact Preference: {lead['Contact Preference'].values[0]}
    Recommended Action: {lead['Next Best Action'].values[0]}
    and 
    Financing: (Full EMI/Full Payment/EMI with Down Payment) if available only else NA.
    - Avoid greetings and sign-offs.
    - Be direct, action-oriented, and helpful.
    """

def genai_pitch_agent(lead) -> Any:
    #for a telephonic conversation
    name = lead['Name']
    summary_text = clean_data(lead['Lead Summary'])

    return f"""
    You are a helpful AI Sales Assistant.

    Task: Generate a personalized sales pitch.

    Lead Name: {name}

    Next best Action:
    Contact Preference: {lead['Contact Preference']}
    Recommended Action: {lead['Next Best Action']}

    Behavioral Insights:
    {summary_text}

    Instructions:
    - Use only the insights and Next best Action data from above.
    - Agent name - Suraj, company name- Maruti Suzuki Auto Dealers in NewTown, Kolkata.
    - return output in bullet points.
    - Be persuasive, natural, and human-like.
    - Focus on addressing key concerns or motivations of the lead.
    - Avoid any headings or sign-offs. Just the content
    - Start with- Here is the personalised sales pitch for {name}:
    """

def weeks_summary_agent(leads_df) -> Any:
    total_calls, pending, done = calls(leads_df)
    return f"""
        You are a sales manager assistant. Here is this week's lead activity data:

        {leads_df}
        and week's call data : 
        total_calls: {total_calls}
        pending: {pending}
        done: {done}
        Generate a short, professional morning sales update that includes:
        - Total calls this week, with done vs pending
        - Stage-wise lead count
        - The single hottest lead this week (based on Evaluation Stage and score)
        - 1-2 actionable recommendations for the sales team

        Keep it concise but informative.
        """

def get_emi_or_discount_offers_agent(car_model: str, offer_type: str = "discount"):
    """
    Returns EMI or Discount offers for the given car model.
    """
    car_model = car_model.strip().title()  # normalize case
    if offer_type == "emi":
        with open("Data/cars_offers_and_emi/maruti_suzuki_car_emi_options.json", "r") as f:
            emi_offers = json.load(f)
        data = emi_offers.get(car_model)
        label = "EMI Options"
        if not data:
            return f"❌ No {label} found for **{car_model}**"

        response = [f"### {label} for {car_model}"]
        for option, details in data.items():
            response.append(
                f"**{option.replace('_', ' ').title()}**  \n"
                f"- Tenure: {details['tenure_months']} months  \n"
                f"- Down Payment: {details['down_payment']}  \n"
                f"- Interest Rate: {details['interest_rate']}  \n"
                f"- Monthly EMI: {details['monthly_emi']}"
            )
    else:  # Discount
        with open("Data/cars_offers_and_emi/maruti_suzuki_car_discount_offers.json", "r") as f:
            discount_offers = json.load(f)
        data = discount_offers.get(car_model)
        label = "Discount Offers"
        if not data:
            return f"❌ No {label} found for **{car_model}**"

        response = [f"### {label} for {car_model}"]
        response.append(f"- Price: {data['amount']}  ")
        response.append(f"- Discount: {data['discount_amount']}  ")
        response.append(f"- Expiry: {data['expiry_date']}  ")
        if "additional_offer" in data:
            response.append(f"- Additional Offer: {data['additional_offer']}")

    return "\n".join(response)

def generic_agent(query: str) -> str:
    # --- Tavily Tool ---
    tavily_tool = TavilySearchResults(
        max_results=1,
        include_answer=True,
        search_depth="advanced", 
        tavily_api_key=os.getenv("TAVILY_API_KEY")
    )

    # Wrap Tavily so agent can call it
    tools = [
        Tool(
            name="Tavily Search",
            func=tavily_tool.invoke,
            description="Useful for answering questions about current events or general world knowledge"
        )
    ]

    # --- Initialize Agent ---
    agent = initialize_agent(
        tools=tools,
        llm=llm,
        agent=AgentType.ZERO_SHOT_REACT_DESCRIPTION,
        verbose=True
    )
    # --- Example Queries ---
    response =agent.invoke({"input": query})
    return response['output']

def delivery_coordinator_agent(lead_name: str):
    with open("Data/delivery_status/delivery_status.json", "r") as f:
        delivery_data = json.load(f)

    if lead_name not in delivery_data:
        return f"No delivery status found for {lead_name}. Generate a polite response explaining this."

    data = delivery_data[lead_name]

    return f"""
You are a delivery coordination assistant.
Present the delivery update in a **point-wise, factual format** (not like an email). 
Keep the tone clear, professional, and polite. Avoid greetings or sign-offs.

Lead Name: {lead_name}
Car Model: {data['car']}
Current Status: {data['status']}
Expected Delivery: {data['expected_delivery']}

Output format (example):
- 👤 Lead: Amit Khanna
- 🚗 Car Model: Swift ZXi+
- 📋 Current Status: Documents verified, awaiting RTO registration
- 📅 Expected Delivery: 2025-09-18
"""

def product_inventory_agent(car_model: str):
    with open("Data/inventory_data/cars_inventory.json", "r") as f:
        inventory = json.load(f)

    car_model = car_model.strip().title()

    if car_model not in inventory:
        return f"No inventory data found for {car_model}. Generate a polite response explaining unavailability."

    data = inventory[car_model]
    stock = data.get("stock", 0)
    variants = ", ".join(data.get("variants", []))
    colors = ", ".join(data.get("available_colors", []))
    wait = data.get("waiting_period", "NA")

    return f"""
You are an inventory assistant. 
Present the inventory details in a **point-wise, factual format** (not like an email). 
Keep the tone clear and professional. Do not add greetings or sign-offs.

Car Model: {car_model}
Stock Available: {stock}
Available Variants: {variants}
Available Colors: {colors}
Waiting Period: {wait}

Output format (example):
Here are the options available for the {car_model}:
- ✅ Stock Available: 12
- 📌 Variants: VXi, ZXi, ZXi+
- 🎨 Colors: Red, Blue, White
- ⏳ Waiting Period: 3 weeks
"""

def classify_intent_llm(query: str) -> str:
    system_prompt = """You are an AI assistant that routes sales assistant queries to the correct tool.
You must classify the user's query into one of the following categories:

1. lead_intel – If the user asks who to contact next, top priority lead, or best lead to reach out.
2. genai_pitch – If the user wants a pitch or sales content for a lead.
3. followup – If the user wants to send a reminder or follow-up a lead.
4. schedule_testdrive – If the user wants to book or suggest a test drive/demo for a lead.
5. customer_profile – If the user wants to know about the lead, their profile, or summary.
6. todays_summary – If user asks for this week's summary or pending task.
7. send_email – If user asks to send email, brochure, discount offer, or EMI options.
8. get_car_details – If user asks for car details, car specifications, car features.
9. get_emi_or_discount_offers – If user asks for emi options or discount offers for a car model.
10. product_inventory – If user asks about stock availability, colors, or variants of a car.
11. delivery_coordinator – If user asks about booking or delivery status, car delivery timelines, or delivery tracking.
12. generic – If the query does not fit any of the above categories.

Respond only with the category name: 
lead_intel, genai_pitch, followup, schedule_testdrive, customer_profile, send_email, 
get_car_details, get_emi_or_discount_offers, product_inventory, delivery_coordinator, 
todays_summary or generic.
No explanations."""

    full_prompt = f"{system_prompt}\n\nUser Query: \"{query}\""
    return full_prompt

AGENT_FUNCTIONS = {
    "lead_intel": lead_intelligence_agent,
    "genai_pitch": genai_pitch_agent,
    "followup": smart_followup_agent,
    "schedule_testdrive": testdrive_scheduler_agent,
    "customer_profile": customer_profile_agent,
    "weeks_summary": weeks_summary_agent,
    "send_email": send_mail_agent,
    "get_car_details": get_car_details_agent,
    "get_emi_or_discount_offers": get_emi_or_discount_offers_agent,
    "product_inventory": product_inventory_agent,
    "delivery_coordinator": delivery_coordinator_agent,
    "generic": generic_agent,
}