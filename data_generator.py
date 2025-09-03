import json
import pandas as pd
selected_date_str ='2025-08-08'
date_str = f'leads_{selected_date_str}'
df = pd.read_csv(f'data/raw_data/{date_str}.csv')
print()
# st.markdown("""
# <style>
# .stApp {
#   background-color: white;
# }
# </style>
# """, unsafe_allow_html=True)
# # Load your enriched JSON (replace with your actual file path)
# with open("lead_details_data_V2.json", "r") as f:
#     data = json.load(f)
#
# # Convert to flat records
# records = []
# for name, details in data.items():
#     record = {"Name": name}
#
#     # Flatten non-summary fields
#     for key, value in details.items():
#         if key == "lead_summary":
#             # Extract list of action:date dicts into strings
#             summary_actions = [f"{item['date']}: {item['action']}" for item in value]
#             record["Lead Summary"] = "\n".join(summary_actions)
#         else:
#             record[key.replace("_", " ").title()] = value
#
#     records.append(record)
#
# # Create DataFrame
# df = pd.DataFrame(records)
#
# # Preview
# print(df.head())
#
# # Optionally, export to CSV
#df.to_csv("enriched_leads_flat.csv", index=False)
leads_df=pd.read_csv('enriched_leads_flat.csv')
name='Ravi Verma'
lead = leads_df[leads_df['Name'] == name]
car_models = [
    'Alto', 'Baleno', 'Brezza', 'celerio', 'Ciaz', 'Dzire', 'Ertiga',
    'Fronx', 'Grand Vitara', 'Ignis', 'Invicto', 'Jimny', 'Spresso',
    'Swift', 'WagonR'
]

def find_car_models_in_text(text):
    found_models = [model for model in car_models if model in text]
    return found_models

# Example usage
#sample_text = "We have great offers on the Swift and the Grand Vitara this month."
matches = find_car_models_in_text(lead['Lead Summary'].values[0])

print("Car models found:", matches)

#print(lead['Next Step'].values[0])
#print(lead['Lead Summary'].values[0])
#print(leads_df[leads_df['Name'] == name].iloc[0]['Next Step'].values)
#ldf=leads_df.drop(columns="Lead Summary")
# ldf.to_csv('ldf.csv', index=False)
#df1=leads_df['Lead Summary']
#print(df1[df1.index]==0)
# name='Sneha Iyer'
# lead = leads_df[leads_df['Name']==name]
# ls=lead['Lead Summary']
#2025-07-01: Visited Maruti Suzuki website to explore Swift\\n2025-07-02: Browsed Swift variants and used EMI calculator\\n2025-07-03: Downloaded brochure for Swift ZXi+\\n2025-07-04: Checked exchange offers for old vehicle\\n2025-07-05: Booked test drive for Swift ZXi+\\n2025-07-06: Test drive completed at Andheri dealership\\n2025-07-07: Discussed finance and down payment options\\n2025-07-08: Considering insurance and accessories add-ons
# df = pd.read_csv('ldf_with_demographics.csv')
# df['Lead Summary']= leads_df['Lead Summary']
# df.to_csv('enriched_leads_flat.csv', index=False)
import pandas as pd


# def add_email_column(df, domain="example.com"):
#     # Ensure the 'name' column exists
#     if 'Name' not in df.columns:
#         raise ValueError("DataFrame must have a 'name' column.")
#
#     def make_email(full_name):
#         parts = full_name.strip().lower().split()
#         if len(parts) >= 2:
#             first, last = parts[0], parts[-1]  # Take first and last words
#         else:
#             first, last = parts[0], "unknown"  # Handle single-name cases
#         return f"{first}.{last}@{domain}"
#
#     df['Email'] = df['Name'].apply(make_email)
#     return df
# df = add_email_column(leads_df, domain="example.com")
# print(df)
# df.to_csv('enriched_leads_flat.csv',index=False)
#lead_summary = leads_df["Lead Summary"]
#lead = leads_df[leads_df['Name'] == 'Sneha Iyer']
# val = lead['Lead Summary']
# summary_text = val.replace("\\n", "\n")
#
# print(val)
# st.markdown(
#                 """
#                 <div style="display: flex; gap: 10px;">
#     <button style="background-color:#00cc44;color:white;padding:8px 16px;border:none;border-radius:5px;cursor:pointer;width:170px;white-space:nowrap;">
#         📱 Send WhatsApp
#     </button>
#     <button style="background-color:#0066cc;color:white;padding:8px 16px;border:none;border-radius:5px;cursor:pointer;width:170px;white-space:nowrap;">
#         📧 Send Email
#     </button>
#     <button style="background-color:#F59F27;color:white;padding:8px 16px;border:none;border-radius:5px;cursor:pointer;width:170px;white-space:nowrap;">
#         📧 Send Reminder
#     </button>
# </div>
#
#                 """,
#                 unsafe_allow_html=True
#             )
#-----------------------------WhatsApp Start----------------------------------
# pip install pywhatkit
# import pywhatkit as pwk
#
#
# # Send instantly (opens a browser window and sends). May require a small delay.
# def send_instant_whatsapp(phone_with_country, message):
#     # E.g. "+919876543210"
#     pwk.sendwhatmsg_instantly(phone_with_country, message, wait_time=5, tab_close=True)
#
# # Example
# send_instant_whatsapp("+917980934961", "Kya re")

# from twilio.rest import Client
# import requests

# # Twilio credentials
# account_sid = "AC8a146bc52299f28b228f82abbfa286b4"
# auth_token = "440a3245fe9bed9cc6bda39c100fa416"
# from_whatsapp = "whatsapp:+14155238886"
# to_whatsapp = "whatsapp:+917908270524"
#
# # Step 1: Upload local PDF to file.io
# local_file = "Data/maruti_suzuki_cars_brochure/Alto.pdf"
# with open(local_file, "rb") as f:
#     response = requests.put(f"https://transfer.sh/{local_file}", data=f)
#
# if response.status_code == 200:
#     file_url = response.text.strip()
#     print("Uploaded to:", file_url)
#
#     # Step 2: Send via Twilio WhatsApp
#     client = Client(account_sid, auth_token)
#     message = client.messages.create(
#         from_=from_whatsapp,
#         to=to_whatsapp,
#         body="Here’s your PDF 📄",
#         media_url=[file_url]
#     )
#     print("Message SID:", message.sid)
# else:
#     print("Upload failed:", response.status_code, response.text)

#-----------------------------WhatsApp End---------------------------------

#-----------------------------Email Start----------------------------------

#mnqjmlwvxehvitsv
#ubineethtjqmbkvr

# import smtplib
# from email.mime.multipart import MIMEMultipart
# from email.mime.text import MIMEText
# from email.mime.base import MIMEBase
# from email import encoders
# import os
#
# # Sender & Receiver details
# from_email = "prusty17suraj@gmail.com"
# to_email = "suraj.prusty@accenture.com"
# app_password = "mnqjmlwvxehvitsv"  # from Google
#
# # Email content
# subject = "Ciaz Brochure"
# body = "Hi,\n\nPlease find attached the brochure for your reference.\n\nRegards,\nSuraj"
#
# # File to attach
# file_path = "Data/maruti_suzuki_cars_brochure/Ciaz.pdf"
#
# # Create the email
# msg = MIMEMultipart()
# msg['From'] = from_email
# msg['To'] = to_email
# msg['Subject'] = subject
#
# # Attach body text
# msg.attach(MIMEText(body, 'plain'))
#
# # Attach PDF file
# if os.path.exists(file_path):
#     with open(file_path, "rb") as f:
#         part = MIMEBase("application", "octet-stream")
#         part.set_payload(f.read())
#         encoders.encode_base64(part)
#         part.add_header(
#             "Content-Disposition",
#             f"attachment; filename={os.path.basename(file_path)}"
#         )
#         msg.attach(part)
# else:
#     print("❌ File not found:", file_path)
#     exit()
#
# # Send the email via Gmail SMTP
# try:
#     server = smtplib.SMTP("smtp.gmail.com", 587)
#     server.starttls()
#     server.login(from_email, app_password)
#     server.send_message(msg)
#     server.quit()
#     print("✅ Email sent successfully!")
# except Exception as e:
#     print("❌ Error:", e)
# import os
#
# # Path to the directory
# folder_path = "Data/maruti_suzuki_cars_brochure"
#
# # List only files (not folders)
# files = [f[0:-4] for f in os.listdir(folder_path) if os.path.isfile(os.path.join(folder_path, f))]
#
# print(files)
d={
  "Alto": {
    "amount": "6,00,000",
    "discount_amount": "25,000"
  },
  "Baleno": {
    "amount": "8,20,000",
    "discount_amount": "35,000",
    "additional_offer": "Free accessories worth ₹10,000"
  },
  "Brezza": {
    "amount": "12,50,000",
    "discount_amount": "60,000"
  },
  "celerio": {
    "amount": "6,80,000",
    "discount_amount": "20,000"
  },
  "Ciaz": {
    "amount": "11,70,000",
    "discount_amount": "55,000",
    "additional_offer": "Extended warranty for 2 years"
  },
  "Dzire": {
    "amount": "8,90,000",
    "discount_amount": "40,000"
  },
  "Ertiga": {
    "amount": "13,20,000",
    "discount_amount": "70,000",
    "additional_offer": "Free insurance for 1 year"
  },
  "Fronx": {
    "amount": "11,50,000",
    "discount_amount": "50,000"
  },
  "Grand Vitara": {
    "amount": "18,80,000",
    "discount_amount": "1,20,000",
    "additional_offer": "Exchange bonus ₹50,000"
  },
  "Ignis": {
    "amount": "7,40,000",
    "discount_amount": "30,000"
  },
  "Invicto": {
    "amount": "19,90,000",
    "discount_amount": "1,50,000",
    "additional_offer": "Free service package for 3 years"
  },
  "Jimny": {
    "amount": "14,20,000",
    "discount_amount": "80,000"
  },
  "Spresso": {
    "amount": "6,30,000",
    "discount_amount": "25,000"
  },
  "Swift": {
    "amount": "8,10,000",
    "discount_amount": "35,000",
    "additional_offer": "Free accessories worth ₹7,500"
  },
  "WagonR": {
    "amount": "6,90,000",
    "discount_amount": "20,000"
  }
}


with open("maruti_suzuki_car_offers.json", "w") as f:
    json.dump(d, f, indent=2)

# with open("maruti_suzuki_car_offers.json", "r") as f:
#   cars_data = json.load(f)
# print(cars_data.keys())
de={
  "Alto": {
    "option_1": { "tenure_months": 36, "down_payment": "90,000", "interest_rate": "9.0%", "monthly_emi": "14,621" },
    "option_2": { "tenure_months": 48, "down_payment": "1,20,000", "interest_rate": "9.0%", "monthly_emi": "11,217" },
    "option_3": { "tenure_months": 60, "down_payment": "60,000", "interest_rate": "9.0%", "monthly_emi": "10,027" }
  },
  "Baleno": {
    "option_1": { "tenure_months": 36, "down_payment": "1,23,000", "interest_rate": "8.8%", "monthly_emi": "19,903" },
    "option_2": { "tenure_months": 48, "down_payment": "1,64,000", "interest_rate": "8.8%", "monthly_emi": "14,352" },
    "option_3": { "tenure_months": 60, "down_payment": "82,000", "interest_rate": "8.8%", "monthly_emi": "13,713" }
  },
  "Brezza": {
    "option_1": { "tenure_months": 36, "down_payment": "1,87,500", "interest_rate": "9.0%", "monthly_emi": "28,735" },
    "option_2": { "tenure_months": 48, "down_payment": "2,50,000", "interest_rate": "9.0%", "monthly_emi": "21,428" },
    "option_3": { "tenure_months": 60, "down_payment": "1,25,000", "interest_rate": "9.0%", "monthly_emi": "19,158" }
  },
  "celerio": {
    "option_1": { "tenure_months": 36, "down_payment": "1,02,000", "interest_rate": "8.9%", "monthly_emi": "15,203" },
    "option_2": { "tenure_months": 48, "down_payment": "1,36,000", "interest_rate": "8.9%", "monthly_emi": "11,457" },
    "option_3": { "tenure_months": 60, "down_payment": "68,000", "interest_rate": "8.9%", "monthly_emi": "10,441" }
  },
  "Ciaz": {
    "option_1": { "tenure_months": 36, "down_payment": "1,75,500", "interest_rate": "9.0%", "monthly_emi": "26,077" },
    "option_2": { "tenure_months": 48, "down_payment": "2,34,000", "interest_rate": "9.0%", "monthly_emi": "19,428" },
    "option_3": { "tenure_months": 60, "down_payment": "1,17,000", "interest_rate": "9.0%", "monthly_emi": "17,318" }
  },
  "Dzire": {
    "option_1": { "tenure_months": 36, "down_payment": "1,33,500", "interest_rate": "8.7%", "monthly_emi": "18,612" },
    "option_2": { "tenure_months": 48, "down_payment": "1,78,000", "interest_rate": "8.7%", "monthly_emi": "14,025" },
    "option_3": { "tenure_months": 60, "down_payment": "89,000", "interest_rate": "8.7%", "monthly_emi": "12,780" }
  },
  "Ertiga": {
    "option_1": { "tenure_months": 36, "down_payment": "1,98,000", "interest_rate": "9.0%", "monthly_emi": "29,428" },
    "option_2": { "tenure_months": 48, "down_payment": "2,64,000", "interest_rate": "9.0%", "monthly_emi": "22,043" },
    "option_3": { "tenure_months": 60, "down_payment": "1,32,000", "interest_rate": "9.0%", "monthly_emi": "19,712" }
  },
  "Fronx": {
    "option_1": { "tenure_months": 36, "down_payment": "1,72,500", "interest_rate": "8.8%", "monthly_emi": "24,901" },
    "option_2": { "tenure_months": 48, "down_payment": "2,30,000", "interest_rate": "8.8%", "monthly_emi": "18,730" },
    "option_3": { "tenure_months": 60, "down_payment": "1,15,000", "interest_rate": "8.8%", "monthly_emi": "16,772" }
  },
  "Grand Vitara": {
    "option_1": { "tenure_months": 36, "down_payment": "2,82,000", "interest_rate": "9.0%", "monthly_emi": "40,495" },
    "option_2": { "tenure_months": 48, "down_payment": "3,76,000", "interest_rate": "9.0%", "monthly_emi": "30,321" },
    "option_3": { "tenure_months": 60, "down_payment": "1,88,000", "interest_rate": "9.0%", "monthly_emi": "27,108" }
  },
  "Ignis": {
    "option_1": { "tenure_months": 36, "down_payment": "1,11,000", "interest_rate": "8.8%", "monthly_emi": "16,037" },
    "option_2": { "tenure_months": 48, "down_payment": "1,48,000", "interest_rate": "8.8%", "monthly_emi": "12,056" },
    "option_3": { "tenure_months": 60, "down_payment": "74,000", "interest_rate": "8.8%", "monthly_emi": "10,792" }
  },
  "Invicto": {
    "option_1": { "tenure_months": 36, "down_payment": "2,98,500", "interest_rate": "9.0%", "monthly_emi": "42,905" },
    "option_2": { "tenure_months": 48, "down_payment": "3,98,000", "interest_rate": "9.0%", "monthly_emi": "32,098" },
    "option_3": { "tenure_months": 60, "down_payment": "1,99,000", "interest_rate": "9.0%", "monthly_emi": "28,680" }
  },
  "Jimny": {
    "option_1": { "tenure_months": 36, "down_payment": "2,13,000", "interest_rate": "8.9%", "monthly_emi": "30,621" },
    "option_2": { "tenure_months": 48, "down_payment": "2,84,000", "interest_rate": "8.9%", "monthly_emi": "23,104" },
    "option_3": { "tenure_months": 60, "down_payment": "1,42,000", "interest_rate": "8.9%", "monthly_emi": "20,661" }
  },
  "Spresso": {
    "option_1": { "tenure_months": 36, "down_payment": "94,500", "interest_rate": "8.8%", "monthly_emi": "13,639" },
    "option_2": { "tenure_months": 48, "down_payment": "1,26,000", "interest_rate": "8.8%", "monthly_emi": "10,258" },
    "option_3": { "tenure_months": 60, "down_payment": "63,000", "interest_rate": "8.8%", "monthly_emi": "9,183" }
  },
  "Swift": {
    "option_1": { "tenure_months": 36, "down_payment": "1,21,500", "interest_rate": "9.0%", "monthly_emi": "17,614" },
    "option_2": { "tenure_months": 48, "down_payment": "1,62,000", "interest_rate": "9.0%", "monthly_emi": "13,188" },
    "option_3": { "tenure_months": 60, "down_payment": "81,000", "interest_rate": "9.0%", "monthly_emi": "11,785" }
  },
  "WagonR": {
    "option_1": { "tenure_months": 36, "down_payment": "1,03,500", "interest_rate": "8.7%", "monthly_emi": "15,035" },
    "option_2": { "tenure_months": 48, "down_payment": "1,38,000", "interest_rate": "8.7%", "monthly_emi": "11,260" },
    "option_3": { "tenure_months": 60, "down_payment": "69,000", "interest_rate": "8.7%", "monthly_emi": "10,042" }
  }
}

with open("maruti_suzuki_car_emi_options.json", "w") as f:
  json.dump(d, f, indent=2)

