#!/bin/bash

# Comma 3X Backup Setup Script
# Run this on your Synology NAS to set up the backup system

echo "Setting up Comma 3X Backup System..."

# Create necessary directories
mkdir -p logs ssh-keys

# Set proper permissions
chmod 700 ssh-keys
chmod 755 logs

echo "Directories created successfully!"
echo ""
echo "Next steps:"
echo "1. Copy your SSH private key to ./ssh-keys/comma_key"
echo "2. Set proper permissions: chmod 600 ./ssh-keys/comma_key"
echo "3. Update the COMMA_IP in docker-compose.yml with your device's IP"
echo "4. Update the backup destination path in docker-compose.yml"
echo "5. Run: docker-compose up -d"
echo ""
echo "To generate SSH keys for your Comma 3X:"
echo "ssh-keygen -t rsa -b 4096 -f ./ssh-keys/comma_key -N ''"
echo "Then copy the public key (comma_key.pub) to your Comma 3X device"