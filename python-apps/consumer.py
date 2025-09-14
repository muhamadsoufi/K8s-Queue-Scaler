import time
import stomp
import threading

ACTIVEMQ_HOST = 'queue.messaging.svc.cluster.local'
ACTIVEMQ_PORT = 61613
ACTIVEMQ_USER = 'admin'
ACTIVEMQ_PASSWORD = 'admin'
QUEUE_NAME = '/queue/my_queue'

class MyListener(stomp.ConnectionListener):
    """
    Listener class for handling messages from ActiveMQ.  This listener
    simulates a very slow consumer to ensure messages accumulate in the queue.
    """
    def on_error(self, headers, message):
        print('received an error "%s"' % message)

    def on_message(self, headers, message):
        """
        Processes each message.  Simulates slow processing by sleeping for 10 seconds.
        """
        print(f"Received message: {message}")
        time.sleep(10)  # Simulate very slow processing (10 seconds)
        print(f"Processed message: {message}") # Add this line

    def on_connected(self, frame):
        print("Consumer connected to ActiveMQ.")

def main():
    """
    Consumer application that connects to ActiveMQ and listens for messages.
    It simulates a very slow consumer, processing each message with a delay.
    """
    conn = stomp.Connection([(ACTIVEMQ_HOST, ACTIVEMQ_PORT)])
    conn.set_listener('', MyListener())
    conn.connect(login=ACTIVEMQ_USER, passcode=ACTIVEMQ_PASSWORD, wait=True)

    if not conn.is_connected():
        print("Error: Could not connect to ActiveMQ.")
        return

    conn.subscribe(destination=QUEUE_NAME, id=1, ack='auto') # changed from 'client-individual' to 'auto'

    try:
        # Keep the consumer running.  Use a simple loop.
        while True:
            time.sleep(60) # Check every 60 seconds to keep connection alive
    except KeyboardInterrupt:
        print("Consumer interrupted. Disconnecting...")
    except Exception as e:
        print(f"An error occurred: {e}")
    finally:
        if conn and conn.is_connected():
            conn.disconnect()
        print("Consumer disconnected.")

if __name__ == '__main__':
    main()
