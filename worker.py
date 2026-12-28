import pika
import psycopg2
import csv
import time
import os

DB_HOST = os.getenv("DB_HOST", "localhost")
RABBIT_HOST = os.getenv("RABBIT_HOST", "localhost")


def connect_db():
    return psycopg2.connect(
        host=DB_HOST,
        database="quakepulse",
        user="admin",
        password="adminpassword",
        port="5432",
    )


def process_csv(filepath):
    print(f"Processing file: {filepath}")
    time.sleep(0.1)

    with open(filepath, mode="r") as file:
        rows = list(csv.DictReader(file))

    conn = connect_db()
    cursor = conn.cursor()

    for row in rows:
        mag = float(row["magnitude"])
        depth = float(row["depth"])
        event_id = row["event_id"]
        location = row["location"]

        cursor.execute(
            """
            INSERT INTO quake_events (event_id, magnitude, location, depth)
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (event_id) DO UPDATE SET
                magnitude = EXCLUDED.magnitude,
                depth = EXCLUDED.depth;
            """,
            (event_id, mag, location, depth),
        )

    # 🔔 THIS IS THE DOORBELL!
    cursor.execute("NOTIFY quake_batch, 'new batch';")

    conn.commit()
    cursor.close()
    conn.close()
    print(f"Successfully processed {filepath} and NOTIFY sent")


def callback(ch, method, properties, body):
    filepath = body.decode("utf-8")
    try:
        process_csv(filepath)
        ch.basic_ack(delivery_tag=method.delivery_tag)
    except Exception as e:
        print(f"ERROR processing {filepath}: {e}")
        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)


def start_worker():
    print("Starting QuakePulse Worker...")
    for attempt in range(15):
        try:
            connection = pika.BlockingConnection(pika.ConnectionParameters(RABBIT_HOST))
            break
        except pika.exceptions.AMQPConnectionError:
            print(f"RabbitMQ not ready, retrying ({attempt + 1}/15)...")
            time.sleep(3)
    else:
        print("Could not connect to RabbitMQ.")
        return

    channel = connection.channel()
    channel.queue_declare(
        queue="quakes.raw",
        arguments={
            "x-dead-letter-exchange": "",
            "x-dead-letter-routing-key": "quakes.dead",
        },
    )
    channel.queue_declare(queue="quakes.dead")
    channel.basic_qos(prefetch_count=1)
    channel.basic_consume(queue="quakes.raw", on_message_callback=callback)
    print("Waiting for messages...")
    channel.start_consuming()


if __name__ == "__main__":
    start_worker()
