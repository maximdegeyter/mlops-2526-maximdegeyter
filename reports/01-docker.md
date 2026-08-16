# Lab Report: SUBJECT

## Student information

- Student name: Maxim De Geyter
- Student code: 202410537

## Assignment description

The goal of this assignment was to understand the critical role of Docker and containerization within an MLOps context. The lab was divided into three main parts:
1. Creating an isolated Python environment, training a TensorFlow model, and serving it via a custom Flask API packaged inside a Docker container.
2. Deploying both our custom model and a publicly available model (MobileNetV2) using NVIDIA Triton Inference Server, an enterprise-grade serving solution.
3. Orchestrating the multi-container setup (Flask and Triton) using Docker Compose to streamline the deployment process.

## Proof of work done

Include screenshots, code snippets, etc. to prove that you completed the assignment. If you have a lot of code, you can link to a separate file or repository.

## Evaluation criteria

### Part 1: Docker Basics
- Why is reproducibility crucial? To prevent "it works on my machine" issues. Differences in OS, Python versions, or library dependencies can break models in production. Docker freezes the exact environment so it runs identically everywhere.
- python -m venv venv: The first venv is the Python module being executed. The second venv is the directory name (which can be customized). We ignore it in Git by adding venv/ to .gitignore. Dependencies are installed in venv/lib/.
- Copying requirements.txt first: Docker uses layer caching. By copying requirements first and running pip install, Docker caches this heavy layer. If we only change app.py, Docker doesn't need to reinstall all libraries.
- python:3.12 vs slim: The standard image includes a full OS with compilers and tools (very large). slim only contains the bare minimum to run Python, resulting in a much smaller and more secure container.
- Docker flags: -t names/tags the image. -p 5000:5000 maps host port 5000 to container port 5000. Without -p, the API is inaccessible from the host. docker ps shows running containers; docker ps -a also shows stopped/crashed ones.
- Container Registries: Tagging (docker tag) assigns the image to your specific hub username. Registries are central hubs for storing images, making it easy for production servers to pull and run the code via CI/CD pipelines.
  
- [x] Show that you installed Docker and Docker Compose
- [x] Show that you created a Dockerfile to host an ML model using Flask
- [x] Show that you can build the Docker image using your Dockerfile
- [x] Show that you can run the Docker container from your image
- [x] Show that you can get an inference from your model using the provided HTTP endpoint
- [x] Show how you push and pull the Docker image to your container registry
- [x] Show that the image exists in your registry

### Part 2: Triton Serving
- Folder 1: Represents the model version. This allows Triton to serve multiple versions or perform zero-downtime updates.
- config.pbtxt: Triton needs to know the exact specifications (framework, batch size, input/output tensors) upfront to allocate memory efficiently.
- Volume mapping (-v): Mounts a local directory directly into the container. This allows us to add or update models without having to rebuild the Docker image.
- Model status endpoint: Returns READY or specific error messages (e.g., mismatched tensor names). Crucial for debugging without stopping the server.
- Output format: Triton returns a strictly structured JSON containing the model name, version, datatype, and shape. Flask's output was custom-made and simpler.
- HTTP vs gRPC: HTTP is text-based (JSON) and easy to debug. gRPC is binary, more complex, but much faster and more efficient, making it ideal for high-performance production environments.

- [x] Show that you have deployed a TensorFlow model via a Triton container
- [x] Show that you can get an inference from your model using the Triton HTTP endpoint
- [x] Show how you can run a publicly available model of your choice
- [x] Explain the model repository structure and the config.pbtxt file

### Part 3: Docker Compose
- -d flag: Runs the containers in "detached" mode (in the background). You wouldn't use it if you actively want to monitor the live logs in your current terminal.
- Logging & Stopping: Use docker compose logs to view output. Use docker compose down to stop all services and cleanly remove the associated containers and networks.

- [x] Show that you created a docker-compose.yml file to orchestrate your services
- [x] Show that you can start, stop, and view logs of your services using Docker Compose

### General
- [x] Show that you wrote an elaborate lab report in Markdown and pushed it to the repository
- [x] Provide an answer to all questions marked with :question:
- [x] Discuss the answers during the demo session
- [x] Include screenshots of key steps and results
- [x] Show that you updated the cheat sheet with the commands you need to remember

## Issues

1. WSL Missing ensurepip: When creating the virtual environment in Ubuntu via WSL, I encountered an error stating ensurepip is not available.
    - Fix: Ran sudo apt update and sudo apt install python3.12-venv to install the missing system package.

2. TensorFlow __dict__ Export Error: The create_tf_model.py script crashed at the very end with TypeError: this __dict__ descriptor does not support '_DictWrapper' objects. This is a compatibility bug between Python 3.12 and the specific TensorFlow version in the requirements.txt.
    - Fix: Upgraded the libraries inside the venv using pip install --upgrade tensorflow keras.

3. Triton --gpus all failure in WSL: Running the Triton container failed with WSL environment detected but no adapters were found. My WSL environment does not have the CUDA drivers configured to pass GPU access to Docker.
    - Fix: Removed the --gpus all flag from the docker run command, forcing Triton to successfully fall back to CPU inference.

4. MobileNet Unavailable in Triton: The public MobileNet model failed to load in Triton, giving the error unexpected inference input 'inputs', allowed inputs are: keras_tensor.
    - Fix: The recent TensorFlow export() method automatically named the input layer keras_tensor. I updated the config.pbtxt to match this exact tensor name, after which the model loaded perfectly (READY).

## Reflection

The lab provided a great hands-on understanding of how different components in MLOps connect. Since I already had prior experience with Docker basics and Docker Compose, setting up the Flask API and orchestrating the containers felt relatively straightforward. However, NVIDIA Triton was entirely new to me. Transitioning to it really highlighted the strictness required in production environments (such as exact tensor naming and structured configurations). Troubleshooting the GPU issues in WSL and the TensorFlow compatibility bugs was challenging but ultimately very educational, as it emphasized exactly why we use containerization in the first place: to control the environment.

## Resources

- Docker Documentation: https://docs.docker.com/
- Python Virtual Environments: https://docs.python.org/3/library/venv.html
- NVIDIA Triton Server Docs: https://github.com/triton-inference-server/server
- TensorFlow MobileNetV2 API: https://www.tensorflow.org/api_docs/python/tf/keras/applications/MobileNetV2
