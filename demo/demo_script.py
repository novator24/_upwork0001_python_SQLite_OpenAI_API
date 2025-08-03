#!/usr/bin/env python3
"""
Demo script for the Symbolic Memory System
This script demonstrates the core functionality of the memory system.
"""

import sys
import os
import time
from datetime import datetime

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.schema import MemoryDatabase
from gpt.prompt_handler import PromptHandler
from memory.memory_manager import MemoryManager
from backup.backup_manager import BackupManager

def print_header(title):
    """Print a formatted header"""
    print("\n" + "="*60)
    print(f" {title}")
    print("="*60)

def print_section(title):
    """Print a section header"""
    print(f"\n--- {title} ---")

def demo_phase1_database():
    """Demo Phase 1: Database and File System Setup"""
    print_header("PHASE 1: Database & File System Setup")
    
    # Initialize database
    print_section("Initializing Database")
    db = MemoryDatabase("demo_memory.db")
    print("✓ Database initialized successfully")
    
    # Create some sample nodes
    print_section("Creating Sample Memory Nodes")
    sample_memories = [
        "Remember to buy groceries: milk, bread, eggs",
        "Important meeting with client tomorrow at 2 PM",
        "Python code for web scraping project - use BeautifulSoup",
        "Personal note: Call mom this weekend",
        "Technical idea: Implement caching for API responses"
    ]
    
    node_ids = []
    for i, memory in enumerate(sample_memories, 1):
        node_id = db.create_node(memory, f"memory_{i}")
        node_ids.append(node_id)
        print(f"✓ Created node {node_id}: {memory[:50]}...")
    
    # Demo freezing nodes
    print_section("Freezing Important Memories")
    important_nodes = [1, 2, 4]  # Freeze nodes 1, 2, and 4
    for node_id in important_nodes:
        if db.freeze_node(node_id):
            print(f"✓ Frozen node {node_id}")
    
    # Demo search functionality
    print_section("Searching Memories")
    search_queries = ["meeting", "groceries", "python"]
    for query in search_queries:
        results = db.search_nodes(query)
        print(f"Search '{query}': Found {len(results)} results")
        for result in results[:2]:  # Show first 2 results
            status = "FROZEN" if result.frozen else "ACTIVE"
            print(f"  - Node {result.id}: {result.content[:40]}... [{status}]")
    
    return db, node_ids

def demo_phase2_gpt_integration():
    """Demo Phase 2: GPT ↔ SQLite Bridge"""
    print_header("PHASE 2: GPT ↔ SQLite Bridge")
    
    db = MemoryDatabase("demo_memory.db")
    prompt_handler = PromptHandler(db)
    memory_manager = MemoryManager(db)
    
    # Demo natural language commands
    print_section("Natural Language Commands")
    nl_commands = [
        'create node with content "Remember to backup project files"',
        'search for "meeting"',
        'freeze node 3',
        'show node 1',
        'list all nodes'
    ]
    
    for command in nl_commands:
        print(f"\nCommand: {command}")
        result = prompt_handler.process_prompt(command)
        print(f"Result: {result['message']}")
        if result['success'] and 'node_id' in result:
            print(f"  Node ID: {result['node_id']}")
    
    # Demo RAM/ROM memory management
    print_section("RAM/ROM Memory Management")
    
    # Store some RAM memories
    ram_memories = [
        "Temporary note: Check email in 10 minutes",
        "Quick idea: Add dark mode to UI",
        "Reminder: Update dependencies"
    ]
    
    for memory in ram_memories:
        memory_id = memory_manager.store_memory(memory, "ram")
        print(f"✓ Stored in RAM: {memory[:40]}... (ID: {memory_id})")
    
    # Promote important RAM to ROM
    print_section("Promoting RAM to ROM")
    important_ram = [item for item in memory_manager.ram_cache.values() 
                    if item.memory_type == "ram" and "idea" in item.content.lower()]
    
    for item in important_ram:
        if memory_manager.promote_to_rom(item.id):
            print(f"✓ Promoted to ROM: {item.content[:40]}...")
    
    # Demo memory retrieval
    print_section("Memory Retrieval")
    search_results = memory_manager.retrieve_memory("idea", "both", limit=5)
    print(f"Found {len(search_results)} memories containing 'idea':")
    for item in search_results:
        print(f"  - {item.content[:50]}... ({item.memory_type.upper()})")
    
    return memory_manager

def demo_phase3_frontend():
    """Demo Phase 3: Frontend (GUI/CLI)"""
    print_header("PHASE 3: Frontend Interface")
    
    print_section("CLI Interface Demo")
    print("The CLI provides the following commands:")
    cli_commands = [
        "python cli/memory_cli.py --interactive",
        "python cli/memory_cli.py --create 'New memory content'",
        "python cli/memory_cli.py --search 'keyword'",
        "python cli/memory_cli.py --list",
        "python cli/memory_cli.py --freeze memory_id",
        "python cli/memory_cli.py --stats",
        "python cli/memory_cli.py --backup"
    ]
    
    for cmd in cli_commands:
        print(f"  {cmd}")
    
    print_section("GUI Interface Demo")
    print("The GUI provides a modern interface with:")
    gui_features = [
        "Memory Management Tab - Create, view, and manage memories",
        "Search & Retrieve Tab - Search across RAM and ROM",
        "Backup & Restore Tab - Manage backups and restorations",
        "Statistics Tab - View system statistics and dormant memories",
        "Natural Language Commands - Type commands in plain English"
    ]
    
    for feature in gui_features:
        print(f"  ✓ {feature}")
    
    print("\nTo launch the GUI:")
    print("  python gui/memory_gui.py")

def demo_automation_features():
    """Demo automation features"""
    print_header("AUTOMATION FEATURES")
    
    db = MemoryDatabase("demo_memory.db")
    memory_manager = MemoryManager(db)
    backup_manager = BackupManager()
    
    # Demo auto-backup
    print_section("Auto-Backup System")
    backup_path = backup_manager.create_backup(db.db_path)
    print(f"✓ Auto-backup created: {backup_path}")
    
    # Demo delta logging
    print_section("Delta Logging")
    logs = db.get_delta_logs(limit=5)
    print(f"Recent changes ({len(logs)} logs):")
    for log in logs:
        print(f"  - {log.change_type}: {log.timestamp.strftime('%H:%M:%S')}")
    
    # Demo dormant memory detection
    print_section("Dormant Memory Detection")
    dormant = memory_manager.get_dormant_memories(days_threshold=1)
    print(f"Found {len(dormant)} dormant memories:")
    for item in dormant[:3]:
        print(f"  - {item.content[:40]}... (Last: {item.last_accessed.strftime('%Y-%m-%d')})")
    
    # Demo tag suggestions
    print_section("Tag Suggestions")
    node = db.get_node(1)
    if node:
        prompt_handler = PromptHandler(db)
        suggestions = prompt_handler._suggest_tags_for_content(node.content)
        print(f"Suggested tags for node 1: {', '.join(suggestions)}")

def demo_backup_restore():
    """Demo backup and restore functionality"""
    print_header("BACKUP & RESTORE DEMO")
    
    db = MemoryDatabase("demo_memory.db")
    backup_manager = BackupManager()
    
    # Create backup
    print_section("Creating Backup")
    backup_path = backup_manager.create_backup(db.db_path)
    print(f"✓ Backup created: {backup_path}")
    
    # List backups
    print_section("Available Backups")
    backups = backup_manager.list_backups()
    for backup in backups:
        print(f"  - {backup['filename']}: {backup['node_count']} nodes, {backup['size']/1024:.1f} KB")
    
    # Demo restore (create a new database)
    print_section("Restore Demo")
    restore_db_path = "demo_restored.db"
    if backup_manager.restore_backup(backup_path, restore_db_path):
        print(f"✓ Restore successful to {restore_db_path}")
        
        # Verify restore
        restored_db = MemoryDatabase(restore_db_path)
        nodes = restored_db.search_nodes("")
        print(f"  Restored database contains {len(nodes)} nodes")
    else:
        print("✗ Restore failed")

def main():
    """Run the complete demo"""
    print("Symbolic Memory System - Complete Demo")
    print("This demo showcases all phases of the memory system.")
    
    try:
        # Phase 1: Database setup
        db, node_ids = demo_phase1_database()
        
        # Phase 2: GPT integration
        memory_manager = demo_phase2_gpt_integration()
        
        # Phase 3: Frontend
        demo_phase3_frontend()
        
        # Automation features
        demo_automation_features()
        
        # Backup and restore
        demo_backup_restore()
        
        print_header("DEMO COMPLETE")
        print("✓ All phases demonstrated successfully!")
        print("\nNext steps:")
        print("1. Run 'python gui/memory_gui.py' for GUI interface")
        print("2. Run 'python cli/memory_cli.py --interactive' for CLI")
        print("3. Check the README.md for detailed documentation")
        
    except Exception as e:
        print(f"Demo error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main() 