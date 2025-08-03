import json
import time
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
import logging

from database.schema import MemoryDatabase, Node

@dataclass
class MemoryItem:
    id: str
    content: str
    memory_type: str  # 'ram' or 'rom'
    created_at: datetime
    last_accessed: datetime
    access_count: int
    importance_score: float
    metadata: Dict[str, Any]
    frozen: bool = False

class MemoryManager:
    def __init__(self, db: MemoryDatabase, ram_capacity: int = 100, 
                 rom_capacity: int = 1000, auto_backup_interval: int = 3600):
        self.db = db
        self.ram_capacity = ram_capacity
        self.rom_capacity = rom_capacity
        self.auto_backup_interval = auto_backup_interval
        self.last_backup = time.time()
        
        # In-memory RAM cache
        self.ram_cache: Dict[str, MemoryItem] = {}
        
        # Load existing ROM items
        self._load_rom_items()
    
    def _load_rom_items(self):
        """Load frozen nodes as ROM items"""
        try:
            # Get all frozen nodes from database
            frozen_nodes = self.db.search_nodes("", frozen_only=True)
            for node in frozen_nodes:
                memory_item = MemoryItem(
                    id=f"rom_{node.id}",
                    content=node.content,
                    memory_type="rom",
                    created_at=node.created_at,
                    last_accessed=node.updated_at,
                    access_count=0,
                    importance_score=self._calculate_importance(node),
                    metadata=node.metadata,
                    frozen=True
                )
                self.ram_cache[memory_item.id] = memory_item
        except Exception as e:
            logging.error(f"Error loading ROM items: {e}")
    
    def _calculate_importance(self, node: Node) -> float:
        """Calculate importance score for a node"""
        score = 0.0
        
        # Content length factor
        score += min(len(node.content) / 1000, 1.0) * 0.3
        
        # Age factor (newer = higher score)
        age_days = (datetime.now() - node.created_at).days
        score += max(0, 1 - age_days / 365) * 0.2
        
        # Metadata factors
        if node.metadata:
            if node.metadata.get('priority', 0) > 0:
                score += 0.3
            if node.metadata.get('user_rated', False):
                score += 0.2
        
        return min(score, 1.0)
    
    def store_memory(self, content: str, memory_type: str = "ram", 
                    metadata: Dict[str, Any] = None) -> str:
        """Store a memory item"""
        if metadata is None:
            metadata = {}
        
        memory_id = f"{memory_type}_{int(time.time())}_{hash(content) % 10000}"
        
        memory_item = MemoryItem(
            id=memory_id,
            content=content,
            memory_type=memory_type,
            created_at=datetime.now(),
            last_accessed=datetime.now(),
            access_count=1,
            importance_score=self._calculate_importance_from_content(content),
            metadata=metadata
        )
        
        if memory_type == "ram":
            # Store in RAM cache
            self._add_to_ram(memory_item)
        else:
            # Store directly in database as ROM
            node_id = self.db.create_node(content, "memory", metadata=metadata)
            self.db.freeze_node(node_id)
            memory_item.id = f"rom_{node_id}"
            memory_item.frozen = True
            self.ram_cache[memory_item.id] = memory_item
        
        return memory_item.id
    
    def _calculate_importance_from_content(self, content: str) -> float:
        """Calculate importance score from content"""
        score = 0.0
        
        # Content length factor
        score += min(len(content) / 1000, 1.0) * 0.4
        
        # Keyword importance
        important_keywords = ['important', 'critical', 'urgent', 'key', 'essential']
        content_lower = content.lower()
        keyword_count = sum(1 for keyword in important_keywords if keyword in content_lower)
        score += min(keyword_count * 0.2, 0.4)
        
        return min(score, 1.0)
    
    def _add_to_ram(self, memory_item: MemoryItem):
        """Add item to RAM cache with capacity management"""
        if len(self.ram_cache) >= self.ram_capacity:
            # Remove least important item
            least_important = min(
                self.ram_cache.values(),
                key=lambda x: (x.importance_score, -x.access_count)
            )
            del self.ram_cache[least_important.id]
        
        self.ram_cache[memory_item.id] = memory_item
    
    def retrieve_memory(self, query: str, memory_type: str = "both", 
                       limit: int = 10) -> List[MemoryItem]:
        """Retrieve memories based on query"""
        results = []
        
        if memory_type in ["ram", "both"]:
            # Search RAM cache
            for item in self.ram_cache.values():
                if item.memory_type == "ram" and query.lower() in item.content.lower():
                    item.last_accessed = datetime.now()
                    item.access_count += 1
                    results.append(item)
        
        if memory_type in ["rom", "both"]:
            # Search ROM (database)
            nodes = self.db.search_nodes(query, frozen_only=True)
            for node in nodes:
                memory_item = MemoryItem(
                    id=f"rom_{node.id}",
                    content=node.content,
                    memory_type="rom",
                    created_at=node.created_at,
                    last_accessed=datetime.now(),
                    access_count=0,
                    importance_score=self._calculate_importance(node),
                    metadata=node.metadata,
                    frozen=True
                )
                results.append(memory_item)
        
        # Sort by relevance and importance
        results.sort(key=lambda x: (x.importance_score, x.access_count), reverse=True)
        return results[:limit]
    
    def promote_to_rom(self, memory_id: str) -> bool:
        """Promote a RAM memory to ROM (freeze it)"""
        if memory_id in self.ram_cache:
            item = self.ram_cache[memory_id]
            if item.memory_type == "ram":
                # Create node in database and freeze it
                node_id = self.db.create_node(item.content, "memory", metadata=item.metadata)
                if self.db.freeze_node(node_id):
                    # Update memory item
                    item.memory_type = "rom"
                    item.id = f"rom_{node_id}"
                    item.frozen = True
                    return True
        return False
    
    def demote_to_ram(self, memory_id: str) -> bool:
        """Demote a ROM memory to RAM (unfreeze it)"""
        if memory_id.startswith("rom_"):
            node_id = int(memory_id.split("_")[1])
            if self.db.unfreeze_node(node_id):
                # Remove from cache, it will be reloaded as RAM
                if memory_id in self.ram_cache:
                    del self.ram_cache[memory_id]
                return True
        return False
    
    def get_memory_stats(self) -> Dict[str, Any]:
        """Get memory system statistics"""
        ram_count = sum(1 for item in self.ram_cache.values() if item.memory_type == "ram")
        rom_count = sum(1 for item in self.ram_cache.values() if item.memory_type == "rom")
        
        # Get database stats
        total_nodes = len(self.db.search_nodes(""))
        frozen_nodes = len(self.db.search_nodes("", frozen_only=True))
        
        return {
            "ram_items": ram_count,
            "rom_items": rom_count,
            "ram_capacity": self.ram_capacity,
            "rom_capacity": self.rom_capacity,
            "total_nodes": total_nodes,
            "frozen_nodes": frozen_nodes,
            "cache_utilization": len(self.ram_cache) / self.ram_capacity
        }
    
    def cleanup_old_memories(self, days_threshold: int = 30):
        """Clean up old, low-importance memories"""
        cutoff_date = datetime.now() - timedelta(days=days_threshold)
        
        # Clean RAM cache
        to_remove = []
        for memory_id, item in self.ram_cache.items():
            if (item.memory_type == "ram" and 
                item.last_accessed < cutoff_date and 
                item.importance_score < 0.3):
                to_remove.append(memory_id)
        
        for memory_id in to_remove:
            del self.ram_cache[memory_id]
        
        logging.info(f"Cleaned up {len(to_remove)} old RAM memories")
    
    def auto_backup(self):
        """Automatic backup of important memories"""
        current_time = time.time()
        if current_time - self.last_backup > self.auto_backup_interval:
            # Backup important RAM memories to ROM
            important_ram = [
                item for item in self.ram_cache.values()
                if item.memory_type == "ram" and item.importance_score > 0.7
            ]
            
            for item in important_ram:
                self.promote_to_rom(item.id)
            
            self.last_backup = current_time
            logging.info(f"Auto-backup completed: {len(important_ram)} memories promoted to ROM")
    
    def get_dormant_memories(self, days_threshold: int = 7) -> List[MemoryItem]:
        """Get memories that haven't been accessed recently"""
        cutoff_date = datetime.now() - timedelta(days=days_threshold)
        
        dormant = []
        for item in self.ram_cache.values():
            if item.last_accessed < cutoff_date:
                dormant.append(item)
        
        return sorted(dormant, key=lambda x: x.last_accessed)
    
    def suggest_review_prompts(self) -> List[str]:
        """Generate prompts for reviewing dormant memories"""
        dormant = self.get_dormant_memories()
        prompts = []
        
        for item in dormant[:5]:  # Top 5 dormant memories
            if item.importance_score > 0.5:
                prompts.append(f"Review memory '{item.content[:100]}...' - Last accessed {item.last_accessed.strftime('%Y-%m-%d')}")
        
        return prompts
    
    def export_memory_state(self) -> Dict[str, Any]:
        """Export current memory state for backup"""
        return {
            "timestamp": datetime.now().isoformat(),
            "ram_items": [asdict(item) for item in self.ram_cache.values() if item.memory_type == "ram"],
            "rom_items": [asdict(item) for item in self.ram_cache.values() if item.memory_type == "rom"],
            "stats": self.get_memory_stats()
        }
    
    def import_memory_state(self, state: Dict[str, Any]) -> bool:
        """Import memory state from backup"""
        try:
            # Clear current RAM cache
            self.ram_cache.clear()
            
            # Import RAM items
            for item_data in state.get("ram_items", []):
                memory_item = MemoryItem(
                    id=item_data["id"],
                    content=item_data["content"],
                    memory_type=item_data["memory_type"],
                    created_at=datetime.fromisoformat(item_data["created_at"]),
                    last_accessed=datetime.fromisoformat(item_data["last_accessed"]),
                    access_count=item_data["access_count"],
                    importance_score=item_data["importance_score"],
                    metadata=item_data["metadata"],
                    frozen=item_data.get("frozen", False)
                )
                self.ram_cache[memory_item.id] = memory_item
            
            # Import ROM items
            for item_data in state.get("rom_items", []):
                memory_item = MemoryItem(
                    id=item_data["id"],
                    content=item_data["content"],
                    memory_type=item_data["memory_type"],
                    created_at=datetime.fromisoformat(item_data["created_at"]),
                    last_accessed=datetime.fromisoformat(item_data["last_accessed"]),
                    access_count=item_data["access_count"],
                    importance_score=item_data["importance_score"],
                    metadata=item_data["metadata"],
                    frozen=item_data.get("frozen", True)
                )
                self.ram_cache[memory_item.id] = memory_item
            
            return True
        except Exception as e:
            logging.error(f"Error importing memory state: {e}")
            return False 