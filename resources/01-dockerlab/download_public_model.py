import tensorflow as tf

print("Downloading public MobileNetV2 model...")
model = tf.keras.applications.MobileNetV2(weights='imagenet')

print("Saving model for Triton...")
model.export('model_repository/mobilenet/1/model.savedmodel', format='tf_saved_model')
print("Done!")