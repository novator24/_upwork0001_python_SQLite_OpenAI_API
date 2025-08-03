#!/usr/bin/env python3
"""
Symbolic Memory System - Main Entry Point
GPT Memory Automation & ChatGPT Integration

This is the main entry point for the Symbolic Memory System.
It provides access to all phases of the system including database setup,
GPT integration, and frontend interfaces.
"""

import sys
import argparse
from pathlib import Path

# Add current directory to path for imports
sys.path.append(str(Path(__file__).parent))

from database.schema import MemoryDatabase
from gpt.prompt_handler import PromptHandler
from memory.memory_manager import MemoryManager
from backup.backup_manager import BackupManager

def run_gui():
    """Launch the GUI interface"""
    try:
        from gui.memory_gui import MemoryGUI
        app = MemoryGUI()
        app.run()
    except ImportError as e:
        print(f"GUI not available: {e}")
        print("Please install tkinter: sudo apt-get install python3-tk")

def run_cli():
    """Launch the CLI interface"""
    try:
        from cli.memory_cli import main as cli_main
        cli_main()
    except ImportError as e:
        print(f"CLI not available: {e}")

def run_demo():
    """Run the demo script"""
    try:
        from demo.demo_script import main as demo_main
        demo_main()
    except ImportError as e:
        print(f"Demo not available: {e}")

def create_demo_image():
    """Create the demo image"""
    try:
        from demo.create_demo_image import create_demo_image
        create_demo_image()
    except ImportError as e:
        print(f"Demo image creation not available: {e}")

def test_system():
    """Run basic system tests"""
    print("Testing Symbolic Memory System...")
    
    try:
        # Test database
        print("✓ Testing database...")
        db = MemoryDatabase("test_memory.db")
        node_id = db.create_node("Test memory content", "test")
        print(f"  Created test node: {node_id}")
        
        # Test prompt handler
        print("✓ Testing prompt handler...")
        prompt_handler = PromptHandler(db)
        result = prompt_handler.process_prompt('create node with content "Test prompt"')
        print(f"  Prompt result: {result['success']}")
        
        # Test memory manager
        print("✓ Testing memory manager...")
        memory_manager = MemoryManager(db)
        memory_id = memory_manager.store_memory("Test RAM memory", "ram")
        print(f"  Stored memory: {memory_id}")
        
        # Test backup manager
        print("✓ Testing backup manager...")
        backup_manager = BackupManager()
        backup_path = backup_manager.create_backup(db.db_path)
        print(f"  Created backup: {backup_path}")
        
        print("✓ All tests passed!")
        return True
        
    except Exception as e:
        print(f"✗ Test failed: {e}")
        return False

def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Symbolic Memory System - GPT Memory Automation",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --gui                    # Launch GUI interface
  python main.py --cli --interactive      # Launch CLI in interactive mode
  python main.py --demo                   # Run demo script
  python main.py --test                   # Run system tests
  python main.py --create-demo-image      # Create demo PNG image
        """
    )
    
    parser.add_argument('--gui', action='store_true', 
                       help='Launch GUI interface')
    parser.add_argument('--cli', action='store_true', 
                       help='Launch CLI interface')
    parser.add_argument('--demo', action='store_true', 
                       help='Run demo script')
    parser.add_argument('--test', action='store_true', 
                       help='Run system tests')
    parser.add_argument('--create-demo-image', action='store_true', 
                       help='Create demo PNG image')
    
    args = parser.parse_args()
    
    if not any([args.gui, args.cli, args.demo, args.test, args.create_demo_image]):
        parser.print_help()
        return
    
    if args.gui:
        run_gui()
    elif args.cli:
        run_cli()
    elif args.demo:
        run_demo()
    elif args.test:
        test_system()
    elif args.create_demo_image:
        create_demo_image()

if __name__ == "__main__":
    main() 