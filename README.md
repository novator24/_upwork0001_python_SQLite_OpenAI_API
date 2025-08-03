# Symbolic Memory System
## GPT Memory Automation & ChatGPT Integration

A semi-autonomous symbolic memory scaffolding system for ChatGPT that provides persistent memory management with RAM/ROM separation, natural language commands, and automated backup systems.

![Memory System Demo](demo/memory_system_demo.png)

## 🎯 Project Overview

This system implements a **3-phase memory architecture** for GPT models:

- **Phase 1**: Database + File System Setup (SQLite + JSON backup)
- **Phase 2**: GPT ↔ SQLite Bridge (Natural language → Database actions)
- **Phase 3**: Frontend Interface (GUI/CLI for memory management)

## 🚀 Key Features

### 🔧 Core Functionality
- **RAM/ROM Memory Management**: Separate temporary vs permanent GPT memory
- **Natural Language Commands**: "freeze node", "search for memories", etc.
- **Delta Logging**: Track all changes with timestamps and metadata
- **Auto-Backup**: Automatic promotion of important memories to ROM
- **Tag Suggestions**: AI-powered categorization of memories

### 🎨 Automation Goals
- ✅ Auto-backup of frozen nodes
- ✅ Delta logging of node changes  
- ✅ Tag suggestions based on symbolic structure
- ✅ Dormant node review prompts
- ✅ Google Drive integration (optional)

## 📦 Installation

### Prerequisites
```bash
# Install Python dependencies
pip install -r requirements.txt

# For GUI support (Linux)
sudo apt-get install python3-tk

# For Google Drive integration (optional)
pip install google-auth google-api-python-client
```

### Quick Start
```bash
# Clone the repository
git clone <repository-url>
cd symbolic-memory-system

# Run system tests
python main.py --test

# Launch GUI interface
python main.py --gui

# Run demo
python main.py --demo
```

## 🏗️ Architecture

### Phase 1: Database Schema
```sql
-- Core memory units
nodes (id, content, node_type, created_at, updated_at, frozen, parent_id, metadata)

-- Categorization system  
tags (id, name, description, created_at, usage_count)
node_tags (node_id, tag_id)

-- Change tracking
delta_logs (id, node_id, change_type, old_value, new_value, timestamp, metadata)

-- Frozen state backups
frozen_states (id, node_id, frozen_content, frozen_at, version, metadata)
```

### Phase 2: Memory Management
- **RAM Cache**: In-memory temporary storage (100 items default)
- **ROM Storage**: Permanent SQLite storage with frozen states
- **Importance Scoring**: Automatic prioritization based on content analysis
- **Auto-Promotion**: Important RAM memories → ROM automatically

### Phase 3: Interfaces
- **GUI**: Modern tkinter interface with tabs and real-time updates
- **CLI**: Command-line interface with interactive mode
- **Natural Language**: Direct GPT command processing

## 💻 Usage Examples

### GUI Interface
```bash
python main.py --gui
```

**Features:**
- Memory Management Tab: Create, view, freeze/unfreeze memories
- Search & Retrieve Tab: Search across RAM and ROM
- Backup & Restore Tab: Manage JSON backups
- Statistics Tab: System metrics and dormant memories

### CLI Interface
```bash
# Interactive mode
python main.py --cli --interactive

# Direct commands
python cli/memory_cli.py --create "Remember to buy groceries"
python cli/memory_cli.py --search "meeting"
python cli/memory_cli.py --freeze ram_1234567890_1234
python cli/memory_cli.py --stats
```

### Natural Language Commands
```bash
# Supported commands
"create node with content 'Remember to backup project files'"
"search for 'meeting'"
"freeze node 1"
"show node 2"
"list all nodes"
"suggest tags for node 3"
```

### Python API
```python
from database.schema import MemoryDatabase
from memory.memory_manager import MemoryManager
from gpt.prompt_handler import PromptHandler

# Initialize system
db = MemoryDatabase()
memory_manager = MemoryManager(db)
prompt_handler = PromptHandler(db)

# Store memories
memory_id = memory_manager.store_memory("Important meeting tomorrow", "ram")
memory_manager.promote_to_rom(memory_id)  # Freeze to ROM

# Search memories
results = memory_manager.retrieve_memory("meeting", "both", limit=10)

# Process natural language
result = prompt_handler.process_prompt('create node with content "New memory"')
```

## 🔄 Backup & Restore

### Automatic Backups
```python
from backup.backup_manager import BackupManager

backup_manager = BackupManager()
backup_path = backup_manager.create_backup("memory_system.db")
```

### Google Drive Integration
```python
# Setup credentials.json from Google Cloud Console
backup_manager = BackupManager(google_drive_enabled=True)
backup_manager.create_backup("memory_system.db")  # Auto-uploads to Drive
```

### Restore from Backup
```python
backup_manager.restore_backup("backups/memory_backup_20240115_143022.json", "restored.db")
```

## 📊 System Statistics

The system provides comprehensive metrics:

```python
stats = memory_manager.get_memory_stats()
print(f"RAM Items: {stats['ram_items']}/{stats['ram_capacity']}")
print(f"ROM Items: {stats['rom_items']}")
print(f"Cache Utilization: {stats['cache_utilization']:.1%}")
print(f"Total Nodes: {stats['total_nodes']}")
print(f"Frozen Nodes: {stats['frozen_nodes']}")
```

## 🧪 Testing & Demo

### Run Complete Demo
```bash
python main.py --demo
```

**Demo Features:**
- Phase 1: Database setup and sample memories
- Phase 2: Natural language commands and RAM/ROM management
- Phase 3: Frontend interfaces (GUI/CLI)
- Automation: Auto-backup, delta logging, dormant detection

### System Tests
```bash
python main.py --test
```

### Create Demo Image
```bash
python main.py --create-demo-image
```

## 📁 Project Structure

```
symbolic-memory-system/
├── database/
│   └── schema.py              # SQLite database schema and operations
├── memory/
│   └── memory_manager.py      # RAM/ROM memory management
├── gpt/
│   └── prompt_handler.py      # Natural language command processing
├── backup/
│   └── backup_manager.py      # JSON backup and Google Drive integration
├── gui/
│   └── memory_gui.py         # Tkinter GUI interface
├── cli/
│   └── memory_cli.py         # Command-line interface
├── demo/
│   ├── demo_script.py        # Complete system demo
│   └── create_demo_image.py  # Demo PNG generation
├── main.py                   # Main entry point
├── requirements.txt          # Python dependencies
└── README.md                # This file
```

## 🔧 Configuration

### Memory Manager Settings
```python
memory_manager = MemoryManager(
    db=db,
    ram_capacity=100,           # RAM cache size
    rom_capacity=1000,          # ROM storage limit
    auto_backup_interval=3600   # Auto-backup interval (seconds)
)
```

### Backup Settings
```python
backup_manager = BackupManager(
    backup_dir="backups",           # Backup directory
    google_drive_enabled=False      # Enable Google Drive integration
)
```

## 🚀 Advanced Features

### Custom Tag Suggestions
```python
def custom_tag_suggestions(content):
    # Implement custom tag logic
    suggestions = []
    if "meeting" in content.lower():
        suggestions.append("work")
    if "code" in content.lower():
        suggestions.append("technical")
    return suggestions
```

### Delta Log Analysis
```python
logs = db.get_delta_logs(node_id=1, limit=50)
for log in logs:
    print(f"{log.timestamp}: {log.change_type} - {log.new_value}")
```

### Dormant Memory Detection
```python
dormant = memory_manager.get_dormant_memories(days_threshold=7)
for item in dormant:
    print(f"Dormant: {item.content[:50]}... (Last: {item.last_accessed})")
```

## 🤝 Contributing

### Development Setup
```bash
# Install development dependencies
pip install -r requirements.txt

# Run tests
python main.py --test

# Create demo image
python main.py --create-demo-image

# Run full demo
python main.py --demo
```

### Testing Guidelines
- All new features should include tests
- GUI changes should be tested on multiple platforms
- CLI commands should work in both interactive and direct modes
- Natural language parsing should handle edge cases

## 📈 Performance Considerations

### Memory Usage
- RAM cache: ~100 items by default
- ROM storage: Unlimited (SQLite)
- Delta logs: Configurable retention

### Scalability
- Database: SQLite (suitable for single-user applications)
- Backup: JSON files (can be large for many memories)
- Search: Full-text search across all memories

## 🔮 Future Enhancements

### Phase 4: Advanced Features
- **"Dreaming" Sandbox**: AI-powered memory consolidation
- **Docker Integration**: Containerized deployment
- **Multi-User Support**: Shared memory spaces
- **API Endpoints**: RESTful interface for external integration
- **Memory Compression**: Intelligent storage optimization

### Planned Improvements
- [ ] Web interface (Flask/FastAPI)
- [ ] Mobile app integration
- [ ] Advanced search algorithms
- [ ] Memory clustering and relationships
- [ ] Real-time collaboration features

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- **OpenAI GPT**: For natural language processing capabilities
- **SQLite**: For reliable local database storage
- **Tkinter**: For cross-platform GUI development
- **Google Drive API**: For cloud backup integration

---

**Built with ❤️ for GPT memory automation and ChatGPT integration**

*For questions, issues, or contributions, please open an issue or pull request.*
