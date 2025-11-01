#!/usr/bin/env python3
"""
Comma 3X Backup Monitor
Automatically backs up Comma 3X data when device is detected on home network
"""

import os
import time
import logging
import subprocess
import schedule
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configuration from environment variables
COMMA_IP = os.getenv('COMMA_IP', '192.168.1.100')  # Default IP, adjust as needed
COMMA_USER = os.getenv('COMMA_USER', 'comma')
COMMA_DATA_PATH = os.getenv('COMMA_DATA_PATH', '/data/media/0/realdata/')
BACKUP_DESTINATION = os.getenv('BACKUP_DESTINATION', '/backup/comma3x/')
SSH_KEY_PATH = os.getenv('SSH_KEY_PATH', '/root/.ssh/comma_key')
CHECK_INTERVAL = int(os.getenv('CHECK_INTERVAL', '300'))  # 5 minutes default
RSYNC_OPTIONS = os.getenv('RSYNC_OPTIONS', '-avz --progress --partial')

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('/app/logs/backup.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class CommaBackupMonitor:
    def __init__(self):
        self.last_backup = None
        self.device_online = False
        
    def ping_device(self):
        """Check if Comma 3X is reachable on the network"""
        try:
            result = subprocess.run(
                ['ping', '-c', '1', '-W', '3', COMMA_IP],
                capture_output=True,
                text=True,
                timeout=10
            )
            return result.returncode == 0
        except subprocess.TimeoutExpired:
            return False
        except Exception as e:
            logger.error(f"Error pinging device: {e}")
            return False
    
    def check_ssh_connection(self):
        """Verify SSH connection to Comma 3X"""
        try:
            result = subprocess.run([
                'ssh', '-i', SSH_KEY_PATH,
                '-o', 'ConnectTimeout=10',
                '-o', 'StrictHostKeyChecking=no',
                f'{COMMA_USER}@{COMMA_IP}',
                'echo "SSH OK"'
            ], capture_output=True, text=True, timeout=15)
            
            return result.returncode == 0
        except Exception as e:
            logger.error(f"SSH connection failed: {e}")
            return False
    
    def perform_backup(self):
        """Execute rsync backup from Comma 3X to NAS"""
        logger.info("Starting backup process...")
        
        # Ensure backup destination exists
        os.makedirs(BACKUP_DESTINATION, exist_ok=True)
        
        # Build rsync command
        rsync_cmd = [
            'rsync',
            *RSYNC_OPTIONS.split(),
            '--exclude=\'.tmp\'',  # Exclude temporary files
            '--exclude=\'*.log\'',  # Exclude log files if desired
            '-e', f'ssh -i {SSH_KEY_PATH} -o StrictHostKeyChecking=no',
            f'{COMMA_USER}@{COMMA_IP}:{COMMA_DATA_PATH}',
            BACKUP_DESTINATION
        ]
        
        try:
            logger.info(f"Executing: {' '.join(rsync_cmd)}")
            result = subprocess.run(
                rsync_cmd,
                capture_output=True,
                text=True,
                timeout=3600  # 1 hour timeout
            )
            
            if result.returncode == 0:
                self.last_backup = datetime.now()
                logger.info(f"Backup completed successfully at {self.last_backup}")
                logger.info(f"Rsync output: {result.stdout}")
            else:
                logger.error(f"Backup failed with return code {result.returncode}")
                logger.error(f"Rsync stderr: {result.stderr}")
                
        except subprocess.TimeoutExpired:
            logger.error("Backup timed out after 1 hour")
        except Exception as e:
            logger.error(f"Backup error: {e}")
    
    def check_and_backup(self):
        """Main monitoring logic"""
        logger.info("Checking for Comma 3X device...")
        
        # Check if device is online
        if not self.ping_device():
            if self.device_online:
                logger.info("Comma 3X went offline")
                self.device_online = False
            return
        
        # Device is online, check SSH
        if not self.check_ssh_connection():
            logger.warning("Device is online but SSH connection failed")
            return
        
        # Device just came online
        if not self.device_online:
            logger.info("Comma 3X detected on network!")
            self.device_online = True
            
            # Check if we need to backup (avoid multiple backups per session)
            if self.last_backup is None:
                logger.info("No previous backup found, starting backup...")
                self.perform_backup()
            else:
                time_since_backup = datetime.now() - self.last_backup
                if time_since_backup.total_seconds() > 3600:  # 1 hour minimum between backups
                    logger.info("Starting backup (last backup was over 1 hour ago)...")
                    self.perform_backup()
                else:
                    logger.info("Skipping backup (recent backup exists)")

def main():
    logger.info("Starting Comma 3X Backup Monitor")
    logger.info(f"Monitoring device at {COMMA_IP}")
    logger.info(f"Backup destination: {BACKUP_DESTINATION}")
    
    monitor = CommaBackupMonitor()
    
    # Schedule regular checks
    schedule.every(CHECK_INTERVAL).seconds.do(monitor.check_and_backup)
    
    # Initial check
    monitor.check_and_backup()
    
    # Main loop
    while True:
        schedule.run_pending()
        time.sleep(1)

if __name__ == "__main__":
    main()