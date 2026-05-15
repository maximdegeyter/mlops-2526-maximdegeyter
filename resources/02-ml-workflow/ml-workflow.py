import os
import requests
import tensorflow as tf
from prefect import task, flow

import mlflow
import mlflow.keras

# --- CONSTANTS ---
DATA_DIR = "dataset"
BATCH_SIZE = 32
IMAGE_SIZE = (150, 150)
EPOCHS = 5
MODEL_NAME = "apple_orange_model.keras"

MLFLOW_TRACKING_URI = "http://127.0.0.1:5000"
MLFLOW_EXPERIMENT_NAME = "Apple_vs_Orange_Classification"
REGISTERED_MODEL_NAME = "AppleOrangeCNN"

# --- TASKS ---

@task(name="1. Download Data")
def download_data():
    """Downloads the images from the repository."""
    print("Downloading data...")
    
    for path in [
        f"{DATA_DIR}/train/apples",
        f"{DATA_DIR}/val/apples",
        f"{DATA_DIR}/test/apples",
        f"{DATA_DIR}/train/oranges",
        f"{DATA_DIR}/val/oranges",
        f"{DATA_DIR}/test/oranges",
    ]:
        os.makedirs(path, exist_ok=True)

    def download_from_list(img_list, fruit_type):
        for i, img_name in enumerate(img_list):
            response = requests.get(
                f"https://github.com/HOGENT-MLOps/mlops-labs/blob/main/resources/02-ml-workflow/img-lab2/{fruit_type}s/{img_name}?raw=true"
            )
            response.raise_for_status()

            ml_split = "train"
            if i == 9:
                ml_split = "test"
            elif i == 8:
                ml_split = "val"

            with open(f"{DATA_DIR}/{ml_split}/{fruit_type}s/{fruit_type}{i}.jpeg", "wb") as file:
                file.write(response.content)

    download_from_list((f"apple-{i}.jpeg" for i in range(1, 11)), "apple")
    download_from_list((f"orange-{i}.jpeg" for i in range(1, 11)), "orange")

@task(name="2. Preprocess Data")
def preprocess_data():
    """Preprocesses images and splits into train, val, and test generators."""
    print("Preprocessing data...")
    
    train_dataset = tf.keras.utils.image_dataset_from_directory(
        directory=f"{DATA_DIR}/train",
        image_size=IMAGE_SIZE,
        batch_size=BATCH_SIZE,
        label_mode='binary',
        shuffle=True
    )

    validation_dataset = tf.keras.utils.image_dataset_from_directory(
        directory=f"{DATA_DIR}/val",
        image_size=IMAGE_SIZE,
        batch_size=BATCH_SIZE,
        label_mode='binary',
    )

    test_dataset = tf.keras.utils.image_dataset_from_directory(
        directory=f"{DATA_DIR}/test",
        image_size=IMAGE_SIZE,
        batch_size=BATCH_SIZE,
        label_mode='binary',
    )
    
    # Geef de datasets door aan de rest van de pijplijn!
    return train_dataset, validation_dataset, test_dataset

@task(name="3. Train Model")
def train_model(train_ds, val_ds):
    """Trains the model on the training set and saves it to disk."""
    print("Building the model architecture...")
    
    model = tf.keras.models.Sequential()
    model.add(tf.keras.layers.Conv2D(32, (3, 3), input_shape=(IMAGE_SIZE[0], IMAGE_SIZE[1], 3)))
    model.add(tf.keras.layers.Activation('relu'))
    model.add(tf.keras.layers.Flatten())
    model.add(tf.keras.layers.Dense(64))
    model.add(tf.keras.layers.Activation('relu'))
    model.add(tf.keras.layers.Dense(2))
    model.add(tf.keras.layers.Activation('sigmoid'))

    model.compile(
        optimizer='adam',
        loss=tf.keras.losses.SparseCategoricalCrossentropy(from_logits=True),
        metrics=['accuracy']
    )
    
    print(f"Starting training for {EPOCHS} epochs...")
    model.fit(train_ds, validation_data=val_ds, epochs=EPOCHS)
    
    print(f"Training complete. Saving model to {MODEL_NAME}...")
    model.save(MODEL_NAME)

    # --- NIEUW: Log en registreer het model expliciet in MLflow ---
    print("Logging and registering model to MLflow Registry...")
    mlflow.keras.log_model(
        model=model, 
        artifact_path="model_artifact", 
        registered_model_name=REGISTERED_MODEL_NAME
    )
    
    return MODEL_NAME

@task(name="4. Evaluate Model")
def evaluate_model(model_filename, test_ds):
    """Evaluates the model on the test set."""
    print(f"Loading model from {model_filename} for evaluation...")
    
    model = tf.keras.models.load_model(model_filename)
    
    print("Evaluating model on test dataset...")
    test_loss, test_accuracy = model.evaluate(
        test_ds,
        steps=len(test_ds)
    )

    print('Test accuracy:', test_accuracy)
    print('Test Loss:', test_loss)


# --- MAIN FLOW ---

@flow(name="Apple vs Orange ML Pipeline", log_prints=True)
def main_flow():
    """The main orchestrator that connects all tasks and logs to MLflow."""
    
    mlflow.set_tracking_uri(MLFLOW_TRACKING_URI)
    mlflow.set_experiment(MLFLOW_EXPERIMENT_NAME)
    
    mlflow.enable_system_metrics_logging()
    mlflow.autolog() 
    
    with mlflow.start_run(run_name="Prefect-Pipeline-Run"):
        print("MLflow Run gestart. Pijplijn wordt uitgevoerd...")
        
        # Stap 1: Download
        download_data()
        
        # Stap 2: Preprocess
        train_ds, val_ds, test_ds = preprocess_data()
        
        # Stap 3: Train (Dit registreert nu ook direct het model!)
        model_file = train_model(train_ds, val_ds)
        
        # Stap 4: Evaluate
        evaluate_model(model_file, test_ds)


if __name__ == "__main__":
    main_flow()