#!/usr/bin/env python3
import argparse
import sys
import json
import os
from typing import Dict, List, Any
from datetime import datetime

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.schema import MemoryDatabase
from gpt.prompt_handler import PromptHandler
from memory.memory_manager import MemoryManager
from backup.backup_manager import BackupManager

class MemoryCLI:
    def __init__(self):
        self.db = MemoryDatabase()
        self.prompt_handler = PromptHandler(self.db)
        self.memory_manager = MemoryManager(self.db)
        self.backup_manager = BackupManager()
    
    def create_memory(self, content: str, memory_type: str = "ram") -> Dict[str, Any]:
        """Create a new memory"""
        try:
            memory_id = self.memory_manager.store_memory(content, memory_type)
            return {
                'success': True,
                'memory_id': memory_id,
                'message': f"Memory stored in {memory_type.upper()} with ID: {memory_id}"
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'message': f"Failed to store memory: {e}"
            }
    
    def search_memories(self, query: str, memory_type: str = "both", limit: int = 10) -> Dict[str, Any]:
        """Search for memories"""
        try:
            results = self.memory_manager.retrieve_memory(query, memory_type, limit)
            return {
                'success': True,
                'results': [
                    {
                        'id': item.id,
                        'content': item.content,
                        'type': item.memory_type,
                        'importance': item.importance_score,
                        'last_accessed': item.last_accessed.isoformat()
                    } for item in results
                ],
                'count': len(results),
                'message': f"Found {len(results)} memories matching '{query}'"
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'message': f"Search failed: {e}"
            }
    
    def freeze_memory(self, memory_id: str) -> Dict[str, Any]:
        """Freeze a memory (promote to ROM)"""
        try:
            if self.memory_manager.promote_to_rom(memory_id):
                return {
                    'success': True,
                    'message': f"Memory {memory_id} frozen successfully"
                }
            else:
                return {
                    'success': False,
                    'message': f"Failed to freeze memory {memory_id}"
                }
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'message': f"Error freezing memory: {e}"
            }
    
    def unfreeze_memory(self, memory_id: str) -> Dict[str, Any]:
        """Unfreeze a memory (demote to RAM)"""
        try:
            if self.memory_manager.demote_to_ram(memory_id):
                return {
                    'success': True,
                    'message': f"Memory {memory_id} unfrozen successfully"
                }
            else:
                return {
                    'success': False,
                    'message': f"Failed to unfreeze memory {memory_id}"
                }
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'message': f"Error unfreezing memory: {e}"
            }
    
    def list_memories(self, memory_type: str = "both", limit: int = 50) -> Dict[str, Any]:
        """List all memories"""
        try:
            # Get all nodes from database
            nodes = self.db.search_nodes("")
            
            # Filter by type if specified
            if memory_type == "frozen":
                nodes = [n for n in nodes if n.frozen]
            elif memory_type == "unfrozen":
                nodes = [n for n in nodes if not n.frozen]
            
            return {
                'success': True,
                'memories': [
                    {
                        'id': node.id,
                        'content': node.content[:100] + "..." if len(node.content) > 100 else node.content,
                        'type': node.node_type,
                        'frozen': node.frozen,
                        'created_at': node.created_at.isoformat(),
                        'updated_at': node.updated_at.isoformat()
                    } for node in nodes[:limit]
                ],
                'count': len(nodes),
                'message': f"Found {len(nodes)} memories"
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'message': f"Failed to list memories: {e}"
            }
    
    def get_stats(self) -> Dict[str, Any]:
        """Get system statistics"""
        try:
            stats = self.memory_manager.get_memory_stats()
            dormant = self.memory_manager.get_dormant_memories()
            
            return {
                'success': True,
                'stats': stats,
                'dormant_count': len(dormant),
                'dormant_memories': [
                    {
                        'id': item.id,
                        'content': item.content[:50] + "...",
                        'last_accessed': item.last_accessed.isoformat()
                    } for item in dormant[:5]
                ],
                'message': "Statistics retrieved successfully"
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'message': f"Failed to get stats: {e}"
            }
    
    def create_backup(self) -> Dict[str, Any]:
        """Create a backup"""
        try:
            backup_path = self.backup_manager.create_backup(self.db.db_path)
            return {
                'success': True,
                'backup_path': backup_path,
                'message': f"Backup created: {backup_path}"
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'message': f"Failed to create backup: {e}"
            }
    
    def list_backups(self) -> Dict[str, Any]:
        """List available backups"""
        try:
            backups = self.backup_manager.list_backups()
            return {
                'success': True,
                'backups': backups,
                'message': f"Found {len(backups)} backups"
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'message': f"Failed to list backups: {e}"
            }
    
    def restore_backup(self, backup_filename: str) -> Dict[str, Any]:
        """Restore from backup"""
        try:
            backup_path = f"backups/{backup_filename}"
            if self.backup_manager.restore_backup(backup_path, self.db.db_path):
                return {
                    'success': True,
                    'message': "Backup restored successfully"
                }
            else:
                return {
                    'success': False,
                    'message': "Failed to restore backup"
                }
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'message': f"Error restoring backup: {e}"
            }
    
    def process_nl_command(self, command: str) -> Dict[str, Any]:
        """Process natural language command"""
        try:
            result = self.prompt_handler.process_prompt(command)
            return result
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'message': f"Failed to process command: {e}"
            }
    
    def interactive_mode(self):
        """Run interactive CLI mode"""
        print("Symbolic Memory System CLI")
        print("=" * 40)
        print("Commands:")
        print("  create <content> [--type ram|rom]  - Create memory")
        print("  search <query> [--type ram|rom|both] - Search memories")
        print("  list [--type all|frozen|unfrozen]  - List memories")
        print("  freeze <id>                        - Freeze memory")
        print("  unfreeze <id>                      - Unfreeze memory")
        print("  stats                              - Show statistics")
        print("  backup                             - Create backup")
        print("  backups                            - List backups")
        print("  restore <filename>                 - Restore backup")
        print("  nl <command>                       - Natural language command")
        print("  quit                               - Exit")
        print()
        
        while True:
            try:
                command = input("memory> ").strip()
                if not command:
                    continue
                
                if command.lower() == 'quit':
                    break
                
                parts = command.split()
                if not parts:
                    continue
                
                cmd = parts[0].lower()
                
                if cmd == 'create':
                    if len(parts) < 2:
                        print("Usage: create <content> [--type ram|rom]")
                        continue
                    
                    content = ' '.join(parts[1:])
                    if '--type' in parts:
                        type_idx = parts.index('--type')
                        if type_idx + 1 < len(parts):
                            memory_type = parts[type_idx + 1]
                            content = ' '.join(parts[1:type_idx])
                        else:
                            print("Error: --type requires a value")
                            continue
                    else:
                        memory_type = "ram"
                    
                    result = self.create_memory(content, memory_type)
                    print(result['message'])
                
                elif cmd == 'search':
                    if len(parts) < 2:
                        print("Usage: search <query> [--type ram|rom|both]")
                        continue
                    
                    query = ' '.join(parts[1:])
                    memory_type = "both"
                    if '--type' in parts:
                        type_idx = parts.index('--type')
                        if type_idx + 1 < len(parts):
                            memory_type = parts[type_idx + 1]
                            query = ' '.join(parts[1:type_idx])
                    
                    result = self.search_memories(query, memory_type)
                    if result['success']:
                        print(f"Found {result['count']} results:")
                        for item in result['results']:
                            print(f"  {item['id']}: {item['content'][:50]}... ({item['type']})")
                    else:
                        print(f"Error: {result['message']}")
                
                elif cmd == 'list':
                    memory_type = "both"
                    if '--type' in parts:
                        type_idx = parts.index('--type')
                        if type_idx + 1 < len(parts):
                            memory_type = parts[type_idx + 1]
                    
                    result = self.list_memories(memory_type)
                    if result['success']:
                        print(f"Found {result['count']} memories:")
                        for item in result['memories']:
                            status = "FROZEN" if item['frozen'] else "ACTIVE"
                            print(f"  {item['id']}: {item['content']} [{status}]")
                    else:
                        print(f"Error: {result['message']}")
                
                elif cmd == 'freeze':
                    if len(parts) < 2:
                        print("Usage: freeze <memory_id>")
                        continue
                    
                    memory_id = parts[1]
                    result = self.freeze_memory(memory_id)
                    print(result['message'])
                
                elif cmd == 'unfreeze':
                    if len(parts) < 2:
                        print("Usage: unfreeze <memory_id>")
                        continue
                    
                    memory_id = parts[1]
                    result = self.unfreeze_memory(memory_id)
                    print(result['message'])
                
                elif cmd == 'stats':
                    result = self.get_stats()
                    if result['success']:
                        stats = result['stats']
                        print(f"RAM Items: {stats['ram_items']}/{stats['ram_capacity']}")
                        print(f"ROM Items: {stats['rom_items']}")
                        print(f"Total Nodes: {stats['total_nodes']}")
                        print(f"Frozen Nodes: {stats['frozen_nodes']}")
                        print(f"Dormant Memories: {result['dormant_count']}")
                    else:
                        print(f"Error: {result['message']}")
                
                elif cmd == 'backup':
                    result = self.create_backup()
                    print(result['message'])
                
                elif cmd == 'backups':
                    result = self.list_backups()
                    if result['success']:
                        print("Available backups:")
                        for backup in result['backups']:
                            print(f"  {backup['filename']} - {backup['node_count']} nodes, {backup['size']/1024:.1f} KB")
                    else:
                        print(f"Error: {result['message']}")
                
                elif cmd == 'restore':
                    if len(parts) < 2:
                        print("Usage: restore <backup_filename>")
                        continue
                    
                    backup_filename = parts[1]
                    result = self.restore_backup(backup_filename)
                    print(result['message'])
                
                elif cmd == 'nl':
                    if len(parts) < 2:
                        print("Usage: nl <natural_language_command>")
                        continue
                    
                    nl_command = ' '.join(parts[1:])
                    result = self.process_nl_command(nl_command)
                    print(result['message'])
                    if not result['success'] and 'suggestions' in result:
                        print("Suggestions:")
                        for suggestion in result['suggestions']:
                            print(f"  {suggestion}")
                
                else:
                    print(f"Unknown command: {cmd}")
                    print("Type 'help' for available commands")
            
            except KeyboardInterrupt:
                print("\nExiting...")
                break
            except Exception as e:
                print(f"Error: {e}")

def main():
    parser = argparse.ArgumentParser(description="Symbolic Memory System CLI")
    parser.add_argument('--interactive', '-i', action='store_true', 
                       help='Run in interactive mode')
    parser.add_argument('--create', help='Create memory with content')
    parser.add_argument('--type', choices=['ram', 'rom'], default='ram',
                       help='Memory type (default: ram)')
    parser.add_argument('--search', help='Search for memories')
    parser.add_argument('--list', action='store_true', help='List all memories')
    parser.add_argument('--freeze', help='Freeze memory by ID')
    parser.add_argument('--unfreeze', help='Unfreeze memory by ID')
    parser.add_argument('--stats', action='store_true', help='Show statistics')
    parser.add_argument('--backup', action='store_true', help='Create backup')
    parser.add_argument('--backups', action='store_true', help='List backups')
    parser.add_argument('--restore', help='Restore from backup filename')
    parser.add_argument('--nl', help='Natural language command')
    parser.add_argument('--json', action='store_true', help='Output in JSON format')
    
    args = parser.parse_args()
    
    cli = MemoryCLI()
    
    if args.interactive:
        cli.interactive_mode()
        return
    
    result = None
    
    if args.create:
        result = cli.create_memory(args.create, args.type)
    elif args.search:
        result = cli.search_memories(args.search)
    elif args.list:
        result = cli.list_memories()
    elif args.freeze:
        result = cli.freeze_memory(args.freeze)
    elif args.unfreeze:
        result = cli.unfreeze_memory(args.unfreeze)
    elif args.stats:
        result = cli.get_stats()
    elif args.backup:
        result = cli.create_backup()
    elif args.backups:
        result = cli.list_backups()
    elif args.restore:
        result = cli.restore_backup(args.restore)
    elif args.nl:
        result = cli.process_nl_command(args.nl)
    else:
        parser.print_help()
        return
    
    if result:
        if args.json:
            print(json.dumps(result, indent=2))
        else:
            print(result['message'])

if __name__ == "__main__":
    main() 