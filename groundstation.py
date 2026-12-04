# ========================
# Ground Station Receiver and Forwarder
# ========================

import json
import time
import smtplib
from email.mime.text import MIMEText

# RADIO SETUP
def setup_radio():
    # Example placeholder
    # radio = RadioReceiver(port="COM3", baudrate=9600)
    # return radio

    # TODO: Insert radio receiver initialization code here
    pass

# 📡 RECEIVE PAYLOAD
def receive_payload(radio):
    # Example placeholder
    # payload = radio.receive()

    # TODO: Insert method to receive data from the radio
    payload = '{"prediction":"Flood Detected","latitude":28.6139,"longitude":77.2090,"timestamp":"2025-04-28 00:00:00"}'
    return payload

# 📦 PARSE INCOMING DATA
def parse_payload(payload):
    try:
        data = json.loads(payload)
        prediction = data["prediction"]
        latitude = data["latitude"]
        longitude = data["longitude"]
        timestamp = data["timestamp"]
        return prediction, latitude, longitude, timestamp
    except Exception as e:
        print(f"Error parsing payload: {e}")
        return None, None, None, None

# 📬 NOTIFY FIRST RESPONDERS
def notify_first_responders(prediction, latitude, longitude, timestamp):
    # Setup Email Server (example using Gmail SMTP)
    smtp_server = "smtp.gmail.com"
    smtp_port = 587
    sender_email = "yourstation@example.com"  # TODO: Insert your ground station email
    sender_password = "yourpassword"          # TODO: Insert email password or app password
    receiver_email = "firstresponders@example.com"  # TODO: Insert responders' email

    # Craft Email
    subject = "CubeSat Disaster Alert"
    body = f"""
    Disaster Detected by CubeSat!

    Type: {prediction}
    Location: Latitude {latitude}, Longitude {longitude}
    Time Detected: {timestamp}

    Immediate action is advised.
    """

    msg = MIMEText(body)
    msg['Subject'] = subject
    msg['From'] = sender_email
    msg['To'] = receiver_email

    try:
        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.starttls()
            server.login(sender_email, sender_password)
            server.send_message(msg)
        print("✅ First responders notified!")
    except Exception as e:
        print(f"Failed to send email: {e}")

# ROUND STATION MAIN LOOP
def ground_station_main():
    radio = setup_radio()
    while True:
        print("📡 Waiting for incoming CubeSat data...")

        # 1. Receive payload
        payload = receive_payload(radio)
        if not payload:
            print(" No data received, retrying...")
            time.sleep(5)
            continue
        
        print(f"✅ Payload received: {payload}")

        # 2. Parse payload
        prediction, latitude, longitude, timestamp = parse_payload(payload)
        if prediction is None:
            print("Payload parsing failed, ignoring this packet...")
            continue

        # 3. Notify first responders
        notify_first_responders(prediction, latitude, longitude, timestamp)

        # 4. Wait before listening again (or immediately restart loop)
        time.sleep(10)

if __name__ == "__main__":
    ground_station_main()
