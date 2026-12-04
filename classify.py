import os
import numpy as np
import tensorflow as tf
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing import image
from PIL import Image

def classify(image_folder, model_path="CNN_Caret.keras"):
    """
    Classifies images in a folder using a trained CNN model.
    
    Parameters:
    - image_folder (str): Path to the folder containing images.
    - model_path (str): Path to the trained Keras model.

    Returns:
    - dict: A dictionary mapping image filenames to their classifications.
    """
    
    # Load the trained model
    model = load_model(model_path)

    # Image preprocessing settings
    img_size = (224, 224) 
    results = {} 
    # Iterate through images in the folder
    for img_name in os.listdir(image_folder):
        img_path = os.path.join(image_folder, img_name)

        # Ensure it's an image file
        if img_name.lower().endswith((".jpg", ".jpeg", ".png")):
            try:
                # Load and preprocess the image
                img = Image.open(img_path).convert("RGB")
                img = img.resize(img_size)
                img_array = image.img_to_array(img)
                img_array = np.expand_dims(img_array, axis=0)  # Add batch dimension
                img_array /= 255.0 

                # Predict using the model
                prediction = model.predict(img_array)

                # Assuming binary classification (0 = Not Flooded, 1 = Flooded)
                label = "Flooded" if prediction[0] > 0.5 else "Not Flooded"
                confidence = float(prediction[0][0])  # Convert to float for readability

                # Store result
                results[img_name] = {"classification": label, "confidence": confidence}

            except Exception as e:
                print(f"Error processing {img_name}: {e}")

    return results  # Return classification results

