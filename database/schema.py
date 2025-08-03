import sqlite3
import json
from datetime import datetime
from typing import Optional, List, Dict, Any
from dataclasses import dataclass
import logging

@dataclass
class Node:
    id: int
    content: str
    node_type: str
    created_at: datetime
    updated_at: datetime
    frozen: bool
    parent_id: Optional[int]
    metadata: Dict[str, Any]

@dataclass
class Tag:
    id: int
    name: str
    description: str
    created_at: datetime
    usage_count: int

@dataclass
class NodeTag:
    node_id: int
    tag_id: int

@dataclass
class DeltaLog:
    id: int
    node_id: int
    change_type: str
    old_value: str
    new_value: str
    timestamp: datetime
    metadata: Dict[str, Any]

class MemoryDatabase:
    def __init__(self, db_path: str = "memory_system.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize the database with all required tables"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Nodes table - core memory units
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS nodes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    content TEXT NOT NULL,
                    node_type TEXT NOT NULL DEFAULT 'memory',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    frozen BOOLEAN DEFAULT FALSE,
                    parent_id INTEGER,
                    metadata TEXT DEFAULT '{}',
                    FOREIGN KEY (parent_id) REFERENCES nodes (id)
                )
            ''')
            
            # Tags table - for categorization
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS tags (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT UNIQUE NOT NULL,
                    description TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    usage_count INTEGER DEFAULT 0
                )
            ''')
            
            # Node-Tag relationships
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS node_tags (
                    node_id INTEGER,
                    tag_id INTEGER,
                    PRIMARY KEY (node_id, tag_id),
                    FOREIGN KEY (node_id) REFERENCES nodes (id),
                    FOREIGN KEY (tag_id) REFERENCES tags (id)
                )
            ''')
            
            # Delta logging for change tracking
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS delta_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    node_id INTEGER,
                    change_type TEXT NOT NULL,
                    old_value TEXT,
                    new_value TEXT,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    metadata TEXT DEFAULT '{}',
                    FOREIGN KEY (node_id) REFERENCES nodes (id)
                )
            ''')
            
            # Frozen states backup
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS frozen_states (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    node_id INTEGER,
                    frozen_content TEXT NOT NULL,
                    frozen_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    version INTEGER DEFAULT 1,
                    metadata TEXT DEFAULT '{}',
                    FOREIGN KEY (node_id) REFERENCES nodes (id)
                )
            ''')
            
            conn.commit()
    
    def create_node(self, content: str, node_type: str = "memory", 
                   parent_id: Optional[int] = None, metadata: Dict[str, Any] = None) -> int:
        """Create a new memory node"""
        if metadata is None:
            metadata = {}
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO nodes (content, node_type, parent_id, metadata)
                VALUES (?, ?, ?, ?)
            ''', (content, node_type, parent_id, json.dumps(metadata)))
            
            node_id = cursor.lastrowid
            
            # Log the creation
            cursor.execute('''
                INSERT INTO delta_logs (node_id, change_type, new_value, metadata)
                VALUES (?, ?, ?, ?)
            ''', (node_id, "CREATE", content, json.dumps({"node_type": node_type})))
            
            conn.commit()
            return node_id
    
    def get_node(self, node_id: int) -> Optional[Node]:
        """Retrieve a node by ID"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT id, content, node_type, created_at, updated_at, 
                       frozen, parent_id, metadata
                FROM nodes WHERE id = ?
            ''', (node_id,))
            
            row = cursor.fetchone()
            if row:
                return Node(
                    id=row[0], content=row[1], node_type=row[2],
                    created_at=datetime.fromisoformat(row[3]),
                    updated_at=datetime.fromisoformat(row[4]),
                    frozen=bool(row[5]), parent_id=row[6],
                    metadata=json.loads(row[7]) if row[7] else {}
                )
            return None
    
    def update_node(self, node_id: int, content: str, metadata: Dict[str, Any] = None) -> bool:
        """Update a node's content and log the change"""
        if metadata is None:
            metadata = {}
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Get old content for delta logging
            cursor.execute('SELECT content FROM nodes WHERE id = ?', (node_id,))
            old_content = cursor.fetchone()
            
            if old_content:
                # Update the node
                cursor.execute('''
                    UPDATE nodes 
                    SET content = ?, updated_at = CURRENT_TIMESTAMP, metadata = ?
                    WHERE id = ?
                ''', (content, json.dumps(metadata), node_id))
                
                # Log the change
                cursor.execute('''
                    INSERT INTO delta_logs (node_id, change_type, old_value, new_value, metadata)
                    VALUES (?, ?, ?, ?, ?)
                ''', (node_id, "UPDATE", old_content[0], content, json.dumps(metadata)))
                
                conn.commit()
                return True
            return False
    
    def freeze_node(self, node_id: int) -> bool:
        """Freeze a node and create a backup"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Get node content
            cursor.execute('SELECT content, metadata FROM nodes WHERE id = ?', (node_id,))
            result = cursor.fetchone()
            
            if result:
                content, metadata = result
                
                # Mark as frozen
                cursor.execute('''
                    UPDATE nodes SET frozen = TRUE, updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                ''', (node_id,))
                
                # Create frozen state backup
                cursor.execute('''
                    INSERT INTO frozen_states (node_id, frozen_content, metadata)
                    VALUES (?, ?, ?)
                ''', (node_id, content, metadata))
                
                # Log the freeze action
                cursor.execute('''
                    INSERT INTO delta_logs (node_id, change_type, new_value, metadata)
                    VALUES (?, ?, ?, ?)
                ''', (node_id, "FREEZE", content, json.dumps({"action": "freeze"})))
                
                conn.commit()
                return True
            return False
    
    def unfreeze_node(self, node_id: int) -> bool:
        """Unfreeze a node"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE nodes SET frozen = FALSE, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', (node_id,))
            
            # Log the unfreeze action
            cursor.execute('''
                INSERT INTO delta_logs (node_id, change_type, new_value, metadata)
                VALUES (?, ?, ?, ?)
            ''', (node_id, "UNFREEZE", "", json.dumps({"action": "unfreeze"})))
            
            conn.commit()
            return True
    
    def search_nodes(self, query: str, node_type: Optional[str] = None, 
                    frozen_only: bool = False) -> List[Node]:
        """Search nodes by content"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            sql = '''
                SELECT id, content, node_type, created_at, updated_at, 
                       frozen, parent_id, metadata
                FROM nodes 
                WHERE content LIKE ?
            '''
            params = [f"%{query}%"]
            
            if node_type:
                sql += " AND node_type = ?"
                params.append(node_type)
            
            if frozen_only:
                sql += " AND frozen = TRUE"
            
            sql += " ORDER BY updated_at DESC"
            
            cursor.execute(sql, params)
            rows = cursor.fetchall()
            
            return [Node(
                id=row[0], content=row[1], node_type=row[2],
                created_at=datetime.fromisoformat(row[3]),
                updated_at=datetime.fromisoformat(row[4]),
                frozen=bool(row[5]), parent_id=row[6],
                metadata=json.loads(row[7]) if row[7] else {}
            ) for row in rows]
    
    def get_delta_logs(self, node_id: Optional[int] = None, 
                      limit: int = 100) -> List[DeltaLog]:
        """Get change history for nodes"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            sql = '''
                SELECT id, node_id, change_type, old_value, new_value, 
                       timestamp, metadata
                FROM delta_logs
            '''
            params = []
            
            if node_id:
                sql += " WHERE node_id = ?"
                params.append(node_id)
            
            sql += " ORDER BY timestamp DESC LIMIT ?"
            params.append(limit)
            
            cursor.execute(sql, params)
            rows = cursor.fetchall()
            
            return [DeltaLog(
                id=row[0], node_id=row[1], change_type=row[2],
                old_value=row[3], new_value=row[4],
                timestamp=datetime.fromisoformat(row[5]),
                metadata=json.loads(row[6]) if row[6] else {}
            ) for row in rows] 