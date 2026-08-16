# Lab Report: SUBJECT

## Student information

- Student name: Maxim De Geyter
- Student code: 202410537

## Assignment description

The objective of this lab was to transition a standard machine learning workflow from an experimental Jupyter Notebook environment into a production-ready, automated MLOps pipeline. This architecture decouples task orchestration from experiment and model tracking using two industry-standard tools:
* **Prefect:** Used as the workflow orchestrator to manage task execution, data flow, dependencies, and caching policies.
* **MLflow:** Used for experiment tracking (logging hyperparameters, metrics, and system performance) and as a centralized Model Registry.

## Proof of work done

```text
mlops-2526-maximdegeyter/
├── assignments/
│   └── img/
│       └── 02-ml-workflow/    
│           ├── prefect-run.png
│           ├── mlflow-model-metrics.png
│           ├── mlflow-system-metrics.png
│           ├── test-apple.jpeg
│           └── test-orange.jpg
├── reports/
│   └── report.md                    
└── resources/
    └── 02-ml-workflow/
        ├── ml-workflow.py           # Prefect + MLflow pipeline
        ├── predict.py               # prediction script using model from registry
```

![Prefect Dashboard](assignments/img/02-ml-workflow/prefect-run.png)
![MLFlow Model Metrics](assignments/img/02-mlworkflow/mlflow-model-metrics.png)
![MLFlow System Metrics](assignments/img/02-mlworkflow/mlflow-system-metrics.png)

## Evaluation criteria

## 📝 Acceptance criteria

- [x] Show that you've executed the notebook and pushed it to the repository
- [x] Show that your Jupyter notebook contains all cells' output
- [x] Show that you created a virtual environment for the project
- [x] Show the Prefect and MLFlow dashboards
- [x] Show that your ML pipeline is working
- [x] Show the logs and metrics in the MLFlow dashboard
- [x] Show that you only have one run per pipeline execution
- [x] Show that you registered a model in MLFlow
- [x] Show that you are able to make a prediction with the registered model
- [x] Show that you wrote an elaborate lab report in Markdown and pushed it to the repository
- [x] Provide an answer to all questions marked with :question:
- [x] Discuss the answers during the demo session
- [x] Show that it contains the screenshots of the MLFlow dashboard

## Issues

Issue: MLflow Model Registry Path Inversion (RestException): Initially, model registration was attempted at the very end of the main_flow using mlflow.register_model(model_uri=f"runs://{run_id}/model", ...). However, because the training occurred inside a nested Prefect task, the automated mlflow.autolog() utility stored the Keras artifacts under a slightly modified directory structure. MLflow threw a REST API exception stating the artifact path model could not be located inside the active run.

```text
mlflow.exceptions.RestException: RESOURCE_DOES_NOT_EXIST: Run 'model' not found
15:07:35.249 | INFO    | Flow run 'amaranth-weasel' - Finished in state Failed(...)
```
Fix: The registration logic was completely refactored to be more robust. Instead of guessing the artifact directory structure after the fact in the flow orchestrator, the model registration was moved directly into Task 3 (Train Model) where the trained Keras object still resides live in memory. Using the explicit mlflow.keras.log_model() method with the correct model= keyword argument ensured the architecture was saved and registered simultaneously:

```python
mlflow.keras.log_model(
    model=model, 
    artifact_path="model_artifact", 
    registered_model_name=REGISTERED_MODEL_NAME
)
```

## Reflection

The trickiest part was getting WSL, Prefect, and MLflow to talk to each other without crashing. Dealing with initial ephemeral server timeouts because TensorFlow took too long to boot up was also a classic WSL networking headache.

Once the environment variables and network URIs were sorted out, writing the actual Keras code and wrapping everything in Prefect `@task` and `@flow` decorators was a breeze. The Prefect dashboard is super intuitive—seeing the pipeline graph light up green is very satisfying.

### What did I learn?
- Pipelines: Local notebooks are fine for messing around, but real MLOps needs clean, step-by-step pipelines so you actually know what ran and when.
- Tracking: MLflow logging accuracy and system stats automatically.
- The Registry is super convenient: The script doesn't need the local model files on my machine at all—it just grabs whatever it needs straight from the server.

## Resources

* **Prefect Core Concepts:** [Prefect Docs - Flows & Tasks](https://docs.prefect.io/v3/how-to-guides/workflows/write-and-run)
  * *Used to understand how to structure the `@flow` and `@task` decorators.*
* **MLflow Model Registry Guide:** [MLflow Docs - Keras Model API](https://mlflow.org/docs/latest/models.html#keras-keras)
  * *Referenced to fix the `RestException` by migrating to the explicit `mlflow.keras.log_model()` method for model versioning.*

