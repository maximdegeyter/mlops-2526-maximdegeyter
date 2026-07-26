# Lab 3: Quantization and Pruning 

**Student:** Maxim De Geyter  
**Course:** MLOps  
**Academic Year:** 2025–2026  

---

## 📋 Overview
In this lab, I learned how to take a standard Keras model (trained on the MNIST dataset) and shrink it down so it can actually run on edge devices like smartphones or Raspberry Pis. Using TensorFlow Lite and the Model Optimization Toolkit, I tested out Post-Training Quantization (PTQ), Quantization Aware Training (QAT), and Weight Pruning to see how small I could make the file without completely ruining the accuracy.

---

## ❓ Lab Questions

### 1. What is the role of `model_builder()`: how does it differ from building a model manually?
It basically acts like a factory or a blueprint. Instead of creating the model once in the global memory, calling `model_builder()` gives me a brand new, clean version of the model every time. 

If I built the model manually and then applied a pruning or quantization wrapper to it, I would permanently change that model. By using the builder function, I can easily create identical baseline models to compare my different optimization experiments fairly.

### 2. What is the purpose of the TensorFlow Lite format? How does it differ from the TensorFlow format?
* **Regular TensorFlow (`.keras`):** This format is heavy. It saves the architecture and the weights, but also all the extra stuff needed for training, like optimizer states and gradients. It's meant for PCs and servers.
* **TensorFlow Lite (`.tflite`):** This is meant for edge devices. It strips away all the training baggage so it runs super fast on mobile CPUs and uses way less memory.

### 3. What changes in the model's layers after making it quantization aware?
When I ran `tfmot.quantization.keras.quantize_model()`, the toolkit wrapped my standard layers. In the model summary, I noticed the layer names changed (for example, `conv2d` became `quant_conv2d_1`). These layers simulate the precision loss (rounding to 8-bit) during the forward pass of the training, so the model can get used to the noise.

### 4. What is quantization and pruning?
* **Quantization:** It's basically shrinking the data types. Instead of saving a weight as a heavy 32-bit float, we convert it into a lightweight 8-bit integer. It makes the math faster and the file much smaller.
* **Pruning:** This means finding the weights in the neural network that are super close to zero (meaning they don't really matter for the prediction) and forcing them to be exactly `0.0`. It's like cutting useless connections in the brain.

### 5. Why should you use quantization aware training (QAT) instead of simply quantizing a model after training (PTQ)?
PTQ just chops off the decimal precision after the model is fully trained. This sudden shock can mess up the model's accuracy. QAT fakes the rounding errors during training. Because the model sees these errors while it's still learning, it adjusts its remaining weights to compensate for them, keeping the accuracy much higher.

### 6. When do you see a difference in the model's size when using quantization: after conversion to TFLite or after model compression using gzip? Why is that?
You see the massive size drop right after converting to TFLite. 
This is because we literally change the data types. A 32-bit float takes up 4 bytes, but an 8-bit integer only takes 1 byte. So just by converting it, the file instantly becomes about 4 times smaller, even before zipping it.

### 7. And when in the case of pruning: after conversion or after compression? Why is that?
For pruning, the size only drops after we compress it with Gzip. 
When we prune, we change a bunch of weights to `0.0`. But in a standard file, a `0.0` still takes up a full 32 bits of space, so the `.keras` file size doesn't change at all. However, because the file is now full of zeros (it's "sparse"), Gzip compression can pack it incredibly tightly.

### 8. What is the role of the `sparsity` and `step` parameters in the `PolynomialDecay` function?
We don't want to delete 80% of the model's brain on the very first step, or it will forget how to classify anything. `PolynomialDecay` is the schedule for our pruning:
* **Sparsity:** We tell it to start by pruning 50% (`initial_sparsity`) and slowly work its way up to 80% (`final_sparsity`).
* **Step:** The `begin_step` and `end_step` tell the algorithm exactly when to start and stop cutting connections during the training epochs.

### 9. Why do we need to remove the pruning layer before saving the model?
The pruning process adds a bunch of extra tracking variables (like masks to remember which weights are zeroed out). If we don't run `strip_pruning()`, all that extra training scaffolding gets saved into the final file. It bloats the file size and can break the TFLite conversion.

---

## 📊 My Results

Here is what I got when running the notebook:

| Model Version | Test Accuracy | Uncompressed Size | Gzipped Size |
| :--- | :--- | :--- | :--- |
| **Baseline Keras** | 0.9726 (97.26%) | 272,602 bytes (~272 KB) | 233,329 bytes (~233 KB) |
| **Normal TFLite** | 0.9726 (97.26%) | 85,040 bytes (~85 KB) | - |
| **PTQ TFLite** (Quantized) | 0.9726 (97.26%) | **24,384 bytes (~24 KB)** | - |
| **QAT (Non-Quantized)** | 0.9722 (97.22%) | - | - |
| **QAT TFLite** (Quantized) | 0.9722 (97.22%) | **25,448 bytes (~25 KB)** | - |
| **Pruned Keras** | 0.9309 (93.09%) | 97,898 bytes (~98 KB) | **25,472 bytes (~25 KB)** |
| **Pruned + Quantized TFLite** | 0.9313 (93.13%) | ~24,000 bytes (~24 KB) | **8,721 bytes (~8.7 KB)** |

**Conclusion:** It was pretty cool to see this in action. By combining pruning, quantization, and basic Gzip compression, I made the final model almost 10 times smaller (~78 KB down to ~8 KB) while barely losing any accuracy.

---

## 📚 Sources
* TensorFlow Lite Guide: [tensorflow.org/lite/guide](https://www.tensorflow.org/lite/guide)
* TF Model Optimization Docs: [tensorflow.org/model_optimization](https://www.tensorflow.org/model_optimization)
* Post-Training Quantization: [ai.google.dev/edge/litert/models/post_training_quantization](https://ai.google.dev/edge/litert/models/post_training_quantization)