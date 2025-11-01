# Comma 3X Automatic Backup System

Automatically backs up your Comma 3X drive data when it connects to your home WiFi network using Docker on Synology NAS.

## Features

- **Automatic Detection**: Monitors network for Comma 3X device presence
- **Incremental Backups**: Uses rsync for efficient, incremental file transfers
- **SSH Security**: Secure connection using SSH keys
- **Docker Ready**: Runs in Docker container on Synology NAS
- **Comprehensive Logging**: Detailed logs for monitoring and troubleshooting
- **Configurable**: Easy configuration via environment variables

## Quick Start

1. **Setup directories and permissions:**
   ```bash
   chmod +x setup.sh
   ./setup.sh
   ```

2. **Configure SSH access to your Comma 3X:**
   ```bash
   # Generate SSH key pair
   ssh-keygen -t rsa -b 4096 -f ./ssh-keys/comma_key -N ''
   
   # Copy public key to Comma 3X (replace IP with your device's IP)
   ssh-copy-id -i ./ssh-keys/comma_key.pub comma@192.168.1.100
   ```

3. **Update configuration:**
   - Edit `docker-compose.yml` and update `COMMA_IP` with your device's IP address
   - Update the backup destination path (`/volume1/comma3x-backup`) to match your NAS

4. **Start the backup service:**
   ```bash
   docker-compose up -d
   ```

## Configuration

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `COMMA_IP` | `192.168.1.100` | IP address of your Comma 3X device |
| `COMMA_USER` | `comma` | SSH username for Comma 3X |
| `COMMA_DATA_PATH` | `/data/media/0/realdata/` | Path to data on Comma 3X |
| `BACKUP_DESTINATION` | `/backup/comma3x/` | Local backup destination |
| `SSH_KEY_PATH` | `/root/.ssh/comma_key` | Path to SSH private key |
| `CHECK_INTERVAL` | `300` | Check interval in seconds (5 minutes) |
| `RSYNC_OPTIONS` | `-avz --progress --partial` | Rsync options |

### Directory Structure

```
comma3x-backup/
├── Dockerfile
├── docker-compose.yml
├── backup_monitor.py
├── requirements.txt
├── setup.sh
├── logs/                 # Backup logs
├── ssh-keys/            # SSH keys for Comma 3X access
│   └── comma_key        # Private key (you need to add this)
└── README.md
```

## How It Works

1. **Network Monitoring**: Container pings your Comma 3X device every 5 minutes
2. **Connection Verification**: When device is detected, verifies SSH connectivity
3. **Automatic Backup**: Initiates rsync backup of new/changed files
4. **Smart Scheduling**: Prevents multiple backups per session (1-hour minimum interval)
5. **Incremental Sync**: Only transfers new or modified files

## Monitoring

### View Logs
```bash
# Real-time logs
docker-compose logs -f comma-backup

# Log files
tail -f logs/backup.log
```

### Check Status
```bash
docker-compose ps
```

## Troubleshooting

### Common Issues

1. **SSH Connection Failed**
   - Verify SSH key is properly copied to Comma 3X
   - Check SSH key permissions: `chmod 600 ssh-keys/comma_key`
   - Test manual SSH: `ssh -i ssh-keys/comma_key comma@YOUR_COMMA_IP`

2. **Device Not Detected**
   - Verify Comma 3X IP address in docker-compose.yml
   - Ensure both devices are on same network
   - Check if Comma 3X has SSH enabled

3. **Backup Fails**
   - Check available disk space on NAS
   - Verify backup destination path exists and is writable
   - Review rsync error messages in logs

### Manual Testing

Test individual components:

```bash
# Test ping
docker-compose exec comma-backup ping -c 1 YOUR_COMMA_IP

# Test SSH
docker-compose exec comma-backup ssh -i /root/.ssh/comma_key comma@YOUR_COMMA_IP echo "test"

# Test rsync (dry run)
docker-compose exec comma-backup rsync -avz --dry-run -e "ssh -i /root/.ssh/comma_key" comma@YOUR_COMMA_IP:/data/media/0/realdata/ /backup/comma3x/
```

## Security Notes

- SSH keys are stored in `ssh-keys/` directory with restricted permissions
- Container runs with minimal required privileges
- Network access is limited to backup operations
- All connections use SSH encryption

## Customization

You can modify the backup behavior by:
- Adjusting `CHECK_INTERVAL` for more/less frequent checks
- Modifying `RSYNC_OPTIONS` for different sync behavior
- Adding file exclusions in the rsync command
- Changing backup retention policies

## Support

For issues specific to:
- **Comma 3X setup**: Check OpenPilot community forums
- **Synology NAS**: Refer to Synology documentation
- **Docker issues**: Check Docker logs and container status