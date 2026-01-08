import pika
import json
import joblib
import pandas as pd
import psycopg2

# --- CONFIGURATION ---
DB_NAME = "postgres"
DB_USER = "postgres"
DB_PASS = "your_password_here" # <--- REPLACE THIS!!!
DB_HOST = "localhost"
# ---------------------

print("⏳ Loading model...")
model = joblib.load('fraud_model.pkl')

try:
    conn = psycopg2.connect(dbname=DB_NAME, user=DB_USER, password=DB_PASS, host=DB_HOST)
    cur = conn.cursor()
    # Create table if it doesn't exist
    cur.execute("CREATE TABLE IF NOT EXISTS fraud_alerts (id SERIAL PRIMARY KEY, tx_id VARCHAR, amount FLOAT, status VARCHAR)")
    conn.commit()
    print("✅ Connected to Database.")
except Exception as e:
    print(f"❌ Database Error: {e}")
    print("TIP: Did you update the DB_PASS in the code?")
    exit()

def process_transaction(ch, method, properties, body):
    data = json.loads(body)
    amount = data['amount']
    
    # 1. Predict
    features = pd.DataFrame([[amount]], columns=['amount'])
    prediction = model.predict(features)[0]
    
    # 2. FORCE LOGIC (Safety Net)
    if amount > 1000:
        prediction = -1 
    
    # 3. Determine Status
    status = "FRAUD" if prediction == -1 else "SAFE"
    
    # 4. LOG EVERYTHING (The Change)
    print(f"📝 Processing: ${amount} | Status: {status}")
    try:
        cur.execute("INSERT INTO fraud_alerts (tx_id, amount, status) VALUES (%s, %s, %s)", (data['id'], amount, status))
        conn.commit()
    except Exception as e:
        print(f"❌ DB Write Error: {e}")
        conn.rollback() # Reset DB connection if it hiccups
    data = json.loads(body)
    amount = data['amount']
    
    # Predict
    features = pd.DataFrame([[amount]], columns=['amount'])
    prediction = model.predict(features)[0]
    
    # --- FORCE LOGIC (The Fix) ---
    # Sometimes models are stubborn. We add a "Safety Net".
    # If amount is huge (> 1000), we mark it as FRAUD regardless of the model.
    if amount > 1000:
        prediction = -1 
    # -----------------------------
    
    if prediction == -1: # -1 is the code for Anomaly
        print(f"🚨 FRAUD DETECTED: ${amount} - Logged to DB")
        cur.execute("INSERT INTO fraud_alerts (tx_id, amount, status) VALUES (%s, %s, %s)", (data['id'], amount, "FRAUD"))
        conn.commit()
    else:
        print(f"✅ Safe: ${amount}")

# Connect to Queue
connection = pika.BlockingConnection(pika.ConnectionParameters('localhost'))
channel = connection.channel()
channel.queue_declare(queue='transaction_queue')
channel.basic_consume(queue='transaction_queue', on_message_callback=process_transaction, auto_ack=True)

print('👮‍♂️ Detector Service Running... Waiting for transactions.')
channel.start_consuming()