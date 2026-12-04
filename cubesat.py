import os
import time
import json
import numpy as np
import cv2
from itertools import cycle
from tensorflow.keras.models import load_model

# Import the CNN model (already trained)
model = load_model("flood_detection_model_v2.keras")

# === FOLDER SETUP ===
NORMAL_FOLDER = "normal_images"
FLOOD_FOLDER = "flood_images"

def load_image_paths():
    normal_images = sorted([os.path.join(NORMAL_FOLDER, f) for f in os.listdir(NORMAL_FOLDER) if f.lower().endswith(('.png', '.jpg', '.jpeg'))])
    flood_images = sorted([os.path.join(FLOOD_FOLDER, f) for f in os.listdir(FLOOD_FOLDER) if f.lower().endswith(('.png', '.jpg', '.jpeg'))])
    return normal_images, flood_images

def image_generator(normal_images, flood_images):
    count = 0
    normal_cycle = cycle(normal_images)
    flood_cycle = cycle(flood_images)

    while True:
        if count % 20 < 10:  # First 10 = normal, next 10 = flood
            yield next(normal_cycle)
        else:
            yield next(flood_cycle)
        count += 1

# IMAGE CAPTURE from folder
def capture_image_from_file(path):
    image = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
    if image is None:
        raise FileNotFoundError(f"Image not found: {path}")
    return image

# IMAGE PREPROCESSING
def preprocess_for_model(image):
    resized = cv2.resize(image, (224, 224))
    normalized = resized / 255.0
    processed = np.expand_dims(normalized, axis=(0, -1))  # Shape: (1, 224, 224, 1)
    return processed

# CNN PREDICTION
def run_cnn_on_image(image):
    processed_image = preprocess_for_model(image)
    prediction = predict_disaster(processed_image)
    return prediction

def predict_disaster(processed_image):
    prediction = model.predict(processed_image)
    #adjust threshold as needed
    if prediction[0][0] > 0.5:
        return "flood"
    else:
        return "normal"

# GEOLOCATION DATA
def get_geolocation():
    latitude, longitude = 0.0, 0.0
    return latitude, longitude

# PACKAGE DATA
def create_data_packet(prediction, latitude, longitude, timestamp, img_path):
    return json.dumps({
        "prediction": prediction,
        "latitude": latitude,
        "longitude": longitude,
        "timestamp": timestamp,
        "source_image": os.path.basename(img_path)
    })

# RADIO TRANSMISSION
def send_data_via_radio(payload):
    # Placeholder function
    pass

# MAIN LOOP
def cubesat_main():
    normal_images, flood_images = load_image_paths()
    img_gen = image_generator(normal_images, flood_images)

    while True:
        print("Starting new observation cycle...")

        # 1. Capture Image
        img_path = next(img_gen)
        print(f"Loading image from: {img_path}")
        image = capture_image_from_file(img_path)

        # 2. Run CNN
        prediction = run_cnn_on_image(image)
        print(f"✅ CNN Prediction: {prediction}")

        # 3. Get current location
        latitude, longitude = get_geolocation()
        print(f"Location: ({latitude}, {longitude})")

        # 4. Timestamp
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())

        # 5. Package the data
        payload = create_data_packet(prediction, latitude, longitude, timestamp)
        print(f"Payload ready: {payload}")

        # 6. Send via radio
        send_data_via_radio(payload)
        print("Payload transmitted!")

        # 7. Wait for next cycle
        time.sleep(120)  # Adjust as needed

if __name__ == "__main__":
    cubesat_main()
