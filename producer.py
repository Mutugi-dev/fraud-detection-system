import pika
import json
import time
import random
from faker import Faker

fake = Faker()

def generate_transaction():
    return {
        "id": fake.uuid4(),
        "name": fake.name(),
        "amount": random.choice([10, 20, 50, 100, 5000]), 
        "timestamp": time.time()
    }

# CONNECT TO LOCAL WINDOWS RABBITMQ
try:
    connection = pika.BlockingConnection(pika.ConnectionParameters('localhost'))
    channel = connection.channel()
    channel.queue_declare(queue='transaction_queue')
except Exception as e:
    print(f"❌ Connection Error: Is RabbitMQ running? {e}")
    exit()

print("💳 Fraud Simulator started... Press CTRL+C to stop.")

while True:
    transaction = generate_transaction()
    channel.basic_publish(exchange='', routing_key='transaction_queue', body=json.dumps(transaction))
    print(f" [x] Sent ${transaction['amount']}")
    time.sleep(1)