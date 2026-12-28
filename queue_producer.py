import pika
import os


def send_to_queue():
    connection = pika.BlockingConnection(pika.ConnectionParameters("localhost"))
    channel = connection.channel()

    channel.queue_declare(
        queue="quakes.raw",
        arguments={
            "x-dead-letter-exchange": "",
            "x-dead-letter-routing-key": "quakes.dead",
        },
    )
    channel.queue_declare(queue="quakes.dead")

    inbox = "csv_inbox"
    for filename in os.listdir(inbox):
        if filename.endswith(".csv"):
            # Use forward slash path inside container (Linux)
            container_path = f"csv_inbox/{filename}"
            print(f"Sending {filename} to RabbitMQ queue...")
            channel.basic_publish(
                exchange="",
                routing_key="quakes.raw",
                body=container_path,
            )
            print(f"Sent {filename}!")

    connection.close()
    print("All files queued successfully. Go check the RabbitMQ dashboard!")


if __name__ == "__main__":
    send_to_queue()
