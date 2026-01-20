import pandas as pd
from datetime import datetime
from flask import Flask, request
from twilio.twiml.messaging_response import MessagingResponse
import os

app = Flask(__name__)

def update_order_date(phone_number):
    try:
        # 1. Clean the incoming phone number (Remove 'whatsapp:+')
        clean_phone = phone_number.replace("whatsapp:+", "").strip()
        print(f"🔍 SEARCHING FOR: {clean_phone}")

        # 2. Load the CSV with Strict Text Mode
        # dtype={'phone': str} prevents Python from turning numbers into floats like 9.18E+11
        df = pd.read_csv('orders.csv', dtype={'phone': str})
        
        # 3. Extra Cleaning: Remove any accidentally added '.0' from Excel
        df['phone'] = df['phone'].astype(str).str.replace(r'\.0$', '', regex=True)
        
        # 4. Find the customer
        mask = df['phone'] == clean_phone
        
        if mask.any():
            # Update the date
            new_date = datetime.now().strftime('%Y-%m-%d')
            df.loc[mask, 'purchase_date'] = new_date
            
            # Save the file
            df.to_csv('orders.csv', index=False)
            print(f"✅ FOUND & UPDATED! New date: {new_date}")
            return True, new_date
        else:
            # Debugging Help: Print what phones are actually in the file
            print(f"❌ NO MATCH. Phones in DB: {df['phone'].tolist()}")
            return False, None
            
    except Exception as e:
        print(f"⚠️ Error updating DB: {e}")
        return False, None

@app.route("/whatsapp", methods=['POST'])
def whatsapp_reply():
    incoming_msg = request.values.get('Body', '').lower()
    sender_phone = request.values.get('From')
    
    resp = MessagingResponse()
    msg = resp.message()

    if 'yes' in incoming_msg:
        success, date = update_order_date(sender_phone)
        if success:
            msg.body(f"✅ Order confirmed! Refill date set to {date}.")
        else:
            msg.body("❌ Error: Could not find your number in the database.")
    else:
        msg.body("Type 'YES' to refill.")

    return str(resp)

if __name__ == "__main__":
    app.run(port=5000, debug=True)