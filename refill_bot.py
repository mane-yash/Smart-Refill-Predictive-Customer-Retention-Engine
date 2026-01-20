import pandas as pd
from datetime import datetime, timedelta
from twilio.rest import Client
from dotenv import load_dotenv

load_dotenv()

TWILIO_SID = os.getenv('TWILIO_SID')
TWILIO_TOKEN = os.getenv('TWILIO_TOKEN')
TWILIO_FROM = os.getenv('TWILIO_FROM')
MY_TEST_PHONE = os.getenv('MY_PHONE') 

# Initialize Twilio
client = Client(TWILIO_SID, TWILIO_TOKEN)

# --- BUSINESS LOGIC ---
# Define how many days each product lasts
consumption_map = {
    'Monday-Friday Pack (5 Bottles)': 5,
    'Daily Berry (1 Bottle)': 1,
    'Monthly Sub (20 Bottles)': 20
}

def run_retention_engine():
    print("🚀 Starting Retention Engine...")
    
    # 1. Load Data
    try:
        df = pd.read_csv('orders.csv')
    except FileNotFoundError:
        print("❌ Error: orders.csv not found.")
        return

    # 2. Setup Dates
    # Convert text dates to real Date Objects
    df['purchase_date'] = pd.to_datetime(df['purchase_date'])
    today = datetime.now()
    
    print(f"📅 Today's Date: {today.strftime('%Y-%m-%d')}")
    print("-" * 50)

    # 3. Process Each Customer
    for index, row in df.iterrows():
        name = row['name']
        product = row['product']
        qty = row['quantity']
        purchase_date = row['purchase_date']
        
        # Calculate when they run out
        days_supply = consumption_map.get(product, 1) * qty
        stock_out_date = purchase_date + timedelta(days=days_supply)
        
        # Calculate days remaining from today
        days_left = (stock_out_date - today).days

        # 4. Trigger Logic
        # We trigger if stock runs out in 0, 1, or 2 days
        if 0 <= days_left <= 2:
            print(f"⚡ TRIGGER: {name} needs refill ({days_left} days left).")
            send_whatsapp(name, product, days_left)
        else:
            print(f"⚪ SKIP: {name} is fine.")

def send_whatsapp(name, product, days_left):
    msg_body = (
        f"Hey {name}! 👋\n"
        f"Your {product} is running low (~{days_left} days left).\n"
        f"Reply YES to refill now! 🚀"
    )
    
    try:
        message = client.messages.create(
            from_=TWILIO_FROM,
            body=msg_body,
            to=MY_TEST_PHONE # Sends to YOU for testing
        )
        print(f"   ✅ Message Sent! SID: {message.sid}")
    except Exception as e:
        print(f"   ❌ Twilio Error: {e}")

if __name__ == "__main__":
    run_retention_engine()