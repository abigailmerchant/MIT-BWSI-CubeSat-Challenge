import os
import time
from picamera import PiCamera
from PIL import Image

# Create the folder if it doesn't exist
folder_name = "UnclassifiedImages"
if not os.path.exists(folder_name):
    os.makedirs(folder_name)

# Initialize the Pi Camera
camera = PiCamera()

# Allow camera to warm up
time.sleep(2)

# Generate a timestamped filename
timestamp = time.strftime("%Y-%m-%d_%H-%M-%S")
image_path = os.path.join(folder_name, f"image_{timestamp}.jpg")

# Capture the image
camera.capture(image_path)
print(f"Image captured at: {image_path}")

# Close the camera
camera.close()

# Check if the image is corrupted
try:
    with Image.open(image_path) as img:
        img.verify()  # Verify image integrity
except Exception as e:
    os.remove(image_path)  # Delete corrupted image
