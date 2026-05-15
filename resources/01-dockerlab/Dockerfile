FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy code
COPY . .

# Expose Flask port
EXPOSE 5000

# 7. Set command to run the application
CMD ["python3", "app.py"]