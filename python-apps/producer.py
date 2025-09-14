import time
import stomp

ACTIVEMQ_HOST = 'queue.messaging.svc.cluster.local'
ACTIVEMQ_PORT = 61613
ACTIVEMQ_USER = 'admin'
ACTIVEMQ_PASSWORD = 'admin'
QUEUE_NAME = '/queue/my_queue'

def main():
    """
    Producer application that sends messages to an ActiveMQ queue every 2 seconds.
    The goal is to maintain a growing queue size for testing purposes.
    """
    conn = stomp.Connection([(ACTIVEMQ_HOST, ACTIVEMQ_PORT)])
    conn.connect(login=ACTIVEMQ_USER, passcode=ACTIVEMQ_PASSWORD, wait=True)

    if not conn.is_connected():
        print("Error: Could not connect to ActiveMQ.")
        return

    try:
        message_counter = 0
        while True:
            message = f"Message from producer at {time.strftime('%Y-%m-%d %H:%M:%S')} - {message_counter}"
            conn.send(body=message, destination=QUEUE_NAME)
            print(f"Sent: {message}")
            message_counter += 1
            time.sleep(0.1)  # Send a message every 2 seconds
    except KeyboardInterrupt:
        print("Producer interrupted. Disconnecting...")
    except Exception as e:
        print(f"An error occurred: {e}")
    finally:
        if conn and conn.is_connected():
            conn.disconnect()
        print("Producer disconnected.")

if __name__ == "__main__":
    main()
