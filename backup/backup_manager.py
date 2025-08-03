import json
import os
import shutil
from datetime import datetime
from typing import Dict, List, Any, Optional
from pathlib import Path
import logging

try:
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaIoBaseUpload
    import io
    GOOGLE_DRIVE_AVAILABLE = True
except ImportError:
    GOOGLE_DRIVE_AVAILABLE = False
    logging.warning("Google Drive integration not available. Install google-auth and google-api-python-client")

class BackupManager:
    def __init__(self, backup_dir: str = "backups", google_drive_enabled: bool = False):
        self.backup_dir = Path(backup_dir)
        self.backup_dir.mkdir(exist_ok=True)
        self.google_drive_enabled = google_drive_enabled and GOOGLE_DRIVE_AVAILABLE
        
        if self.google_drive_enabled:
            self.setup_google_drive()
    
    def setup_google_drive(self):
        """Setup Google Drive API credentials"""
        SCOPES = ['https://www.googleapis.com/auth/drive.file']
        
        creds = None
        token_path = Path('token.json')
        credentials_path = Path('credentials.json')
        
        if token_path.exists():
            creds = Credentials.from_authorized_user_file(str(token_path), SCOPES)
        
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            elif credentials_path.exists():
                flow = InstalledAppFlow.from_client_secrets_file(str(credentials_path), SCOPES)
                creds = flow.run_local_server(port=0)
            else:
                logging.warning("Google Drive credentials not found. Please add credentials.json")
                self.google_drive_enabled = False
                return
            
            with open(token_path, 'w') as token:
                token.write(creds.to_json())
        
        self.drive_service = build('drive', 'v3', credentials=creds)
    
    def create_backup(self, db_path: str, include_frozen: bool = True) -> str:
        """Create a JSON backup of the memory system"""
        import sqlite3
        
        backup_data = {
            "backup_timestamp": datetime.now().isoformat(),
            "version": "1.0",
            "nodes": [],
            "tags": [],
            "node_tags": [],
            "frozen_states": [],
            "delta_logs": []
        }
        
        with sqlite3.connect(db_path) as conn:
            cursor = conn.cursor()
            
            # Backup nodes
            cursor.execute('''
                SELECT id, content, node_type, created_at, updated_at, 
                       frozen, parent_id, metadata
                FROM nodes
            ''')
            for row in cursor.fetchall():
                backup_data["nodes"].append({
                    "id": row[0], "content": row[1], "node_type": row[2],
                    "created_at": row[3], "updated_at": row[4],
                    "frozen": bool(row[5]), "parent_id": row[6],
                    "metadata": json.loads(row[7]) if row[7] else {}
                })
            
            # Backup tags
            cursor.execute('SELECT id, name, description, created_at, usage_count FROM tags')
            for row in cursor.fetchall():
                backup_data["tags"].append({
                    "id": row[0], "name": row[1], "description": row[2],
                    "created_at": row[3], "usage_count": row[4]
                })
            
            # Backup node-tag relationships
            cursor.execute('SELECT node_id, tag_id FROM node_tags')
            for row in cursor.fetchall():
                backup_data["node_tags"].append({
                    "node_id": row[0], "tag_id": row[1]
                })
            
            # Backup frozen states if requested
            if include_frozen:
                cursor.execute('''
                    SELECT node_id, frozen_content, frozen_at, version, metadata
                    FROM frozen_states
                ''')
                for row in cursor.fetchall():
                    backup_data["frozen_states"].append({
                        "node_id": row[0], "frozen_content": row[1],
                        "frozen_at": row[2], "version": row[3],
                        "metadata": json.loads(row[4]) if row[4] else {}
                    })
            
            # Backup delta logs
            cursor.execute('''
                SELECT node_id, change_type, old_value, new_value, 
                       timestamp, metadata
                FROM delta_logs
            ''')
            for row in cursor.fetchall():
                backup_data["delta_logs"].append({
                    "node_id": row[0], "change_type": row[1],
                    "old_value": row[2], "new_value": row[3],
                    "timestamp": row[4], "metadata": json.loads(row[5]) if row[5] else {}
                })
        
        # Create backup filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_filename = f"memory_backup_{timestamp}.json"
        backup_path = self.backup_dir / backup_filename
        
        # Save backup
        with open(backup_path, 'w') as f:
            json.dump(backup_data, f, indent=2)
        
        # Upload to Google Drive if enabled
        if self.google_drive_enabled:
            self.upload_to_google_drive(backup_path)
        
        return str(backup_path)
    
    def upload_to_google_drive(self, file_path: Path):
        """Upload backup file to Google Drive"""
        try:
            file_metadata = {
                'name': file_path.name,
                'parents': []  # You can specify folder ID here
            }
            
            media = MediaIoBaseUpload(
                io.BytesIO(file_path.read_bytes()),
                mimetype='application/json',
                resumable=True
            )
            
            file = self.drive_service.files().create(
                body=file_metadata,
                media_body=media,
                fields='id'
            ).execute()
            
            logging.info(f"Backup uploaded to Google Drive: {file.get('id')}")
            
        except Exception as e:
            logging.error(f"Failed to upload to Google Drive: {e}")
    
    def restore_backup(self, backup_path: str, target_db_path: str) -> bool:
        """Restore from a JSON backup"""
        try:
            with open(backup_path, 'r') as f:
                backup_data = json.load(f)
            
            import sqlite3
            
            # Create new database
            if os.path.exists(target_db_path):
                os.remove(target_db_path)
            
            with sqlite3.connect(target_db_path) as conn:
                cursor = conn.cursor()
                
                # Recreate schema
                from database.schema import MemoryDatabase
                db = MemoryDatabase(target_db_path)
                
                # Restore nodes
                for node in backup_data["nodes"]:
                    cursor.execute('''
                        INSERT INTO nodes (id, content, node_type, created_at, 
                                        updated_at, frozen, parent_id, metadata)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        node["id"], node["content"], node["node_type"],
                        node["created_at"], node["updated_at"], node["frozen"],
                        node["parent_id"], json.dumps(node["metadata"])
                    ))
                
                # Restore tags
                for tag in backup_data["tags"]:
                    cursor.execute('''
                        INSERT INTO tags (id, name, description, created_at, usage_count)
                        VALUES (?, ?, ?, ?, ?)
                    ''', (
                        tag["id"], tag["name"], tag["description"],
                        tag["created_at"], tag["usage_count"]
                    ))
                
                # Restore node-tag relationships
                for node_tag in backup_data["node_tags"]:
                    cursor.execute('''
                        INSERT INTO node_tags (node_id, tag_id)
                        VALUES (?, ?)
                    ''', (node_tag["node_id"], node_tag["tag_id"]))
                
                # Restore frozen states
                for frozen_state in backup_data["frozen_states"]:
                    cursor.execute('''
                        INSERT INTO frozen_states (node_id, frozen_content, 
                                                frozen_at, version, metadata)
                        VALUES (?, ?, ?, ?, ?)
                    ''', (
                        frozen_state["node_id"], frozen_state["frozen_content"],
                        frozen_state["frozen_at"], frozen_state["version"],
                        json.dumps(frozen_state["metadata"])
                    ))
                
                # Restore delta logs
                for delta_log in backup_data["delta_logs"]:
                    cursor.execute('''
                        INSERT INTO delta_logs (node_id, change_type, old_value,
                                             new_value, timestamp, metadata)
                        VALUES (?, ?, ?, ?, ?, ?)
                    ''', (
                        delta_log["node_id"], delta_log["change_type"],
                        delta_log["old_value"], delta_log["new_value"],
                        delta_log["timestamp"], json.dumps(delta_log["metadata"])
                    ))
                
                conn.commit()
            
            return True
            
        except Exception as e:
            logging.error(f"Failed to restore backup: {e}")
            return False
    
    def list_backups(self) -> List[Dict[str, Any]]:
        """List all available backups"""
        backups = []
        for backup_file in self.backup_dir.glob("memory_backup_*.json"):
            try:
                with open(backup_file, 'r') as f:
                    backup_data = json.load(f)
                
                backups.append({
                    "filename": backup_file.name,
                    "path": str(backup_file),
                    "timestamp": backup_data.get("backup_timestamp", ""),
                    "node_count": len(backup_data.get("nodes", [])),
                    "frozen_count": len(backup_data.get("frozen_states", [])),
                    "size": backup_file.stat().st_size
                })
            except Exception as e:
                logging.error(f"Error reading backup {backup_file}: {e}")
        
        return sorted(backups, key=lambda x: x["timestamp"], reverse=True)
    
    def cleanup_old_backups(self, keep_count: int = 10):
        """Remove old backups, keeping the most recent ones"""
        backups = self.list_backups()
        
        if len(backups) > keep_count:
            for backup in backups[keep_count:]:
                try:
                    os.remove(backup["path"])
                    logging.info(f"Removed old backup: {backup['filename']}")
                except Exception as e:
                    logging.error(f"Failed to remove backup {backup['filename']}: {e}") 