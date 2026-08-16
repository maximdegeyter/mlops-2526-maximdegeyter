# Cheat sheets and checklists

- Student name: NAME
- GitHub repo: URL

## Basic commands

| Task              | Command           |
| :---------------- | :---------------- |
| Change directory  | `cd DIRECTORY`    |
| List files        | `ls -l`           |
| Create directory  | `mkdir DIRECTORY` |
| Create empty file | `touch FILE`      |
| Copy file         | `cp FILE DEST`    |
| Move file         | `mv FILE DEST`    |

## Docker commands

| Task                | Command                 |
| :------------------ | :---------------------- |
| List all containers | `docker ps -a`          |
| List all images     | `docker images`         |
| Stop a container    | `docker stop CONTAINER` |
| Remove a container  | `docker rm CONTAINER`   |

## Git workflow

Simple workflow for a personal project without other contributors:

| Task                                         | Command                   |
| :------------------------------------------- | :------------------------ |
| Current project status                       | `git status`              |
| Select files to be committed                 | `git add FILE...`         |
| Commit changes to local repository           | `git commit -m 'MESSAGE'` |
| Push local changes to remote repository      | `git push`                |
| Pull changes from remote repository to local | `git pull`                |

## Checklist network configuration

1. Is the IP address correct? `ip a`
2. Is the router/default gateway correct? `ip r -n`
3. Is a DNS-server available? `cat /etc/resolv.conf`


# Quantization and pruning
| Task                                   | Command                                                                               |
| :------------------------------------- | :------------------------------------------------------------------------------------ |
| Init TFLite converter                  | `tf.lite.TFLiteConverter.from_keras_model(model)`                                     |
| Enable TFLite quantization             | `converter.optimizations = [tf.lite.Optimize.DEFAULT]`                                |
| Convert model to TFLite                | `converter.convert()`                                                                 |
| Save TFLite model to file              | `with open('model.tflite', 'wb') as f: f.write(tflite_model)`                         |
| Wrap model for QAT                     | `tfmot.quantization.keras.quantize_model(model)`                                      |
| Define pruning schedule                | `tfmot.sparsity.keras.PolynomialDecay(initial_sparsity=0.5, final_sparsity=0.8, ...)` |
| Wrap model for pruning                 | `tfmot.sparsity.keras.prune_low_magnitude(model, pruning_schedule=schedule)`          |
| Pruning callback (for `fit()`)         | `callbacks = [tfmot.sparsity.keras.UpdatePruningStep()]`                              |
| Strip pruning wrappers before save     | `model_for_export = tfmot.sparsity.keras.strip_pruning(model_for_pruning)`            |

# Hyperparameter tuning (KerasTuner)
| Task                                    | Command                                                                    |
| :-------------------------------------- | :------------------------------------------------------------------------- |
| Define Integer hyperparameter           | `hp.Int("units", min_value=32, max_value=512, step=32)`                    |
| Define Choice hyperparameter            | `hp.Choice("learning_rate", values=[1e-2, 1e-3, 1e-4])`                    |
| Retrieve existing hp (e.g., in `fit()`) | `hp.get("parameter_name")`                                                 |
| Init RandomSearch Tuner                 | `tuner = kt.RandomSearch(build_model, objective="val_loss", max_trials=5)` |
| Force tuner to ignore previous runs     | Use `overwrite=True` inside the Tuner initialization                       |
| Start hyperparameter search             | `tuner.search(x_train, y_train, epochs=5, validation_split=0.2)`           |
| Get best hyperparameters                | `best_hps = tuner.get_best_hyperparameters(num_trials=1)[0]`               |
| Get best trained model                  | `best_model = tuner.get_best_models(num_models=1)[0]`                      |
| Add TensorBoard callback                | `callbacks=[keras.callbacks.TensorBoard("tb_logs")]`                       |
| Open TensorBoard in notebook            | `%load_ext tensorboard` followed by `%tensorboard --logdir tb_logs`        |

## Monitoring

| Task                                          | Command / Concept                                                                     |
| :-------------------------------------------- | :------------------------------------------------------------------------------------ |
| Special Docker URL to reach host network      | `host.docker.internal`                                                                |
| Start CPU stress test (2 cores, 5 minuten)    | `stress-ng --cpu 2 --timeout 300s`                                                    |
| Monitor CPU/RAM usage visually in terminal    | `htop` (of `btop`)                                                                    |
| Search for a package (AlmaLinux/RHEL)         | `dnf search PACKAGE_NAME`                                                             |
| Install a package (AlmaLinux/RHEL)            | `sudo dnf install PACKAGE_NAME`                                                       |
| Secure copy (Transfer file to VM)             | `scp PATH`                                                                            |