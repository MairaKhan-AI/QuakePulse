import pika
import time

connection = pika.BlockingConnection(pika.ConnectionParameters("localhost"))
channel = connection.channel()
channel.queue_declare(
    queue="quakes.raw",
    arguments={
        "x-dead-letter-exchange": "",
        "x-dead-letter-routing-key": "quakes.dead",
    },
)

print("Bursting 1000 messages into RabbitMQ...")
start = time.time()
for i in range(1000):
    channel.basic_publish(
        exchange="", routing_key="quakes.raw", body="csv_inbox/good_quakes.csv"
    )
print(f"Sent 1000 messages in {time.time() - start:.2f} seconds")
connection.close()
