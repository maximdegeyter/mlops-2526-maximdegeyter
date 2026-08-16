# Lab 4: Hyperparameter tuning

## Student information

- Student name: Maxim De Geyter
- Student code: 202410537

## Assignment description

The goal of this assignment was to get familiar with hyperparameter tuning using the KerasTuner library. Instead of manually guessing the best model configurations, I learned automated strategies like RandomSearch and Hyperband. The assignment required completing official KerasTuner tutorials, adapting the code to compare a baseline model against a tuned model, experimenting with different evaluation objectives (`MeanAbsoluteError` vs `RootMeanSquaredError`), and visualizing the tuning process using TensorBoard.

## Proof of work done

Below are the answers to the tutorial questions, supported by the code I added to the notebooks.

### Tutorial 1: Introduction to the Keras Tuner
**What is the role of `model_builder()`: how does it differ from building a model manually?**
If you build a model normally, everything is fixed. The `model_builder()` function is basically a factory that builds a new model for the tuner every time it tries a new setup. It passes an `hp` object so the tuner can plug in different values (like layer sizes) right before the model is compiled.

**What is the function of `hp.Choice()`? What is the difference with `hp.Int()`?**
`hp.Choice()` lets you pick from a specific list of options that you define, like `[0.01, 0.001]`. `hp.Int()` is used when you want the tuner to pick any whole number between a minimum and a maximum value (for example, anywhere between 32 and 512).

**Why do we use `tf.keras.callbacks.EarlyStopping()`?**
Because training models takes a long time, and if you train them too long, they start to overfit. EarlyStopping checks if the model is actually still improving. If it stops getting better for a few epochs, it just stops the training and restores the best weights. It saves a lot of time during tuning.

**Baseline vs. Tuned Model Comparison:**
I made a normal model with hardcoded values (`units: 512`, `learning_rate: 0.005`) and compared it to the one KerasTuner found. The tuned model performed better. It proved that guessing hyperparameters yourself usually gives worse results than letting the tuner find the sweet spot.

```python
# My baseline model for comparison
baseline_model = keras.Sequential([
    keras.layers.Flatten(input_shape=(28, 28)),
    keras.layers.Dense(units=512, activation='relu'),
    keras.layers.Dense(10)
])

baseline_model.compile(
    optimizer=keras.optimizers.Adam(learning_rate=0.005),
    loss=keras.losses.SparseCategoricalCrossentropy(from_logits=True),
    metrics=['accuracy']
)

print("Training baseline...")
baseline_history = baseline_model.fit(
    img_train, label_train, epochs=50, validation_split=0.2, callbacks=[stop_early]
)

print(f"Baseline Test Accuracy: {baseline_model.evaluate(img_test, label_test)[1]:.4f}")
print(f"Tuned Test Accuracy:    {hypermodel.evaluate(img_test, label_test)[1]:.4f}")
```

Hier is het stukje tekst netjes in Markdown opgemaakt, inclusief de correcte formatting voor de Python-code:

Markdown
### Tutorial 2: Getting started with Keras Tuner

**Whats the difference between `max_trials` and `executions_per_trial`?**
`max_trials` is how many different setups the tuner will try. `executions_per_trial` is how many times it will train each of those setups. Since models initialize with random weights, one run might just get lucky. Running it multiple times gives a better average score for that setup.

**What are the (dis)advantages of using `HyperModel` instead of `build_model()`?**
Using a `build_model()` function is super quick and easy. Making a `HyperModel` class takes more code (more boilerplate), but the advantage is that you can override the `fit()` method to also tune things like data preprocessing, not just the model layers.

**Why would you use `hp.get()`?**
You use this when you already defined a hyperparameter earlier in the code and want to reuse that exact same value somewhere else, instead of making the tuner generate a completely new one.

**MAE vs RMSE Objective Comparison:**
I created a single random dataset and ran two RandomSearch tuners on it: one to minimize MAE and one to minimize RMSE. Because RMSE punishes large errors a lot more than MAE, the tuners actually picked different optimal values for the units and learning rate.

```python
# Builder snippet for RMSE metric
def build_model_rmse(hp):
    model = keras.Sequential([
        keras.layers.Flatten(input_shape=(28, 28)),
        keras.layers.Dense(units=hp.Int("units", 32, 512, step=32), activation="relu"),
        keras.layers.Dense(1, activation="linear")
    ])
    model.compile(
        optimizer=keras.optimizers.Adam(hp.Choice("lr", [1e-2, 1e-3, 1e-4])),
        loss="mse",
        metrics=[keras.metrics.RootMeanSquaredError(name="rmse")] # Changed this part
    )
    return model

**When can you use `HyperResNet` and `HyperXception`? What are they?**
These are ready-made model classes for image classification. You can use them when you want a really good, complex model (like ResNet) for your images, but you don't want to build it from scratch. KerasTuner will automatically figure out the best settings for them.

### Tutorial 3: Visualize the hyperparameter tuning process
The screenshots from my local TensorBoard showing the search process can be found under `/assignments/img/04-hypperparameter-tuning`.


## Issues

1. **Hidden TensorBoard folders:** At first, my TensorBoard logs were saving to `/tmp/tb_logs`. Because I use WSL, this got saved somewhere deep in the Linux filesystem and I couldn't find it in VS Code. I fixed it by using a relative path (`"tb_logs"`) so it saved right next to my notebooks.
2. **Tuner not running:** When I tried to change some code and run the tuner again, it just instantly finished without doing anything. I realized it was caching the old results. I fixed this by adding `overwrite=True` to the tuner setup.
3. **TensorBoard crashing:** When I tried to start TensorBoard in the terminal, it crashed with `ModuleNotFoundError: No module named 'pkg_resources'`. After some searching, I found out this is a bug with newer versions of `setuptools` in Python 3.12. I fixed it by running `pip install "setuptools<70"` to downgrade it.

## Reflection

Overall, I learned how to effectively automate model optimization. The actual machine learning concepts in the KerasTuner tutorials weren't too hard to understand, and the code was pretty straightforward. What I found difficult was getting the tensorboard to work nicely. Troubleshooting the WSL filesystem paths and fixing the Python 3.12 error for TensorBoard took quite a bit of time.

## Resources

- [Official KerasTuner documentation](https://keras.io/api/keras_tuner/)
- [TensorFlow tutorials](https://www.tensorflow.org/tutorials/keras/keras_tuner)
- Gemini (for figuring out the `pkg_resources` Python 3.12 error)
