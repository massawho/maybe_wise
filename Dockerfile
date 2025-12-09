FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy the extraction script
COPY extract.py .

# Make script executable
RUN chmod +x extract.py

# Create directories for input/output
RUN mkdir -p /data

# Set the working directory to /data where PDFs will be mounted
WORKDIR /data

# Default command shows help
ENTRYPOINT ["python", "/app/extract.py"]
CMD ["--help"]
