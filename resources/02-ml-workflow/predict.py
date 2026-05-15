import os
import tensorflow as tf
import numpy as np
import mlflow.keras

# --- CONFIGURATION ---
MLFLOW_TRACKING_URI = "http://127.0.0.1:5000"
MODEL_URI = "models:/AppleOrangeCNN/1"
IMAGE_SIZE = (150, 150)

def load_and_preprocess_image(image_path):
    if not os.path.exists(image_path):
        raise FileNotFoundError(f"Image not found: {image_path}.")
        
    img = tf.keras.utils.load_img(image_path, target_size=IMAGE_SIZE)
    img_array = tf.keras.utils.img_to_array(img)
    img_array = np.expand_dims(img_array, axis=0)
    return img_array

def main():
    mlflow.set_tracking_uri(MLFLOW_TRACKING_URI)
    
    print(f"Loading model from MLflow Registry ({MODEL_URI})...")
    model = mlflow.keras.load_model(MODEL_URI)
    
    SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
    IMG_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, "../../assignments/img/02-ml-workflow"))
    
    test_images = [
        os.path.join(IMG_DIR, "test-apple.jpeg"), 
        os.path.join(IMG_DIR, "test-orange.jpg")
    ]
    
    class_names = {0: "Apple 🍎", 1: "Orange 🍊"}
    
    print("\n--- Start Predictions ---")
    for img_path in test_images:
        try:
            processed_img = load_and_preprocess_image(img_path)

            predictions = model.predict(processed_img)
            
            predicted_class_idx = np.argmax(predictions[0])
            predicted_class_name = class_names[predicted_class_idx]
            confidence = predictions[0][predicted_class_idx] * 100
            
            print(f"Image '{img_path}' is predicted as: {predicted_class_name} ({confidence:.2f}% confidence)")
            
        except Exception as e:
            print(f"Error processing {img_path}: {e}")

if __name__ == "__main__":
    main()