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

# Copy the extraction and budget tracker scripts
COPY extract.py .
COPY create_budget_tracker.py .

# Copy the generic config template (real config.json is mounted at runtime)
COPY config.example.json .

# Make scripts executable
RUN chmod +x extract.py create_budget_tracker.py

# Create directories for input/output
RUN mkdir -p /data

# Set the working directory to /data where PDFs will be mounted
WORKDIR /data

# Default command shows help
ENTRYPOINT ["python", "/app/extract.py"]
CMD ["--help"]
