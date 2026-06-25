# Use an official, lightweight Python base image
FROM python:3.10-slim

# Establish the internal working directory
WORKDIR /app

# Copy dependency mappings and install packages
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Bundle application source files inside the container image
COPY . .

# Expose network port 8000 for internal REST communication
EXPOSE 8000

# Execute server initialization command
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]