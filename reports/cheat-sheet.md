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