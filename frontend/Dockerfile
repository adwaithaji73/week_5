# Use an official, lightweight Python base image
FROM python:3.10-slim

# Establish the internal working directory
WORKDIR /app

# Install explicit software dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy user interface scripts into layout context
COPY . .

# Expose default networking port for Streamlit engines
EXPOSE 8501

# Execute runtime user interface command mapping
CMD ["streamlit", "run", "app.py", "--server.address=0.0.0.0"]