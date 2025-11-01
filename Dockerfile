FROM python:3.11-slim

# Install required packages
RUN apt-get update && apt-get install -y \
    rsync \
    openssh-client \
    iputils-ping \
    && rm -rf /var/lib/apt/lists/*

# Create app directory
WORKDIR /app

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY . .

# Create directories for logs and SSH keys
RUN mkdir -p /app/logs /root/.ssh

# Set proper permissions for SSH
RUN chmod 700 /root/.ssh

CMD ["python", "backup_monitor.py"]