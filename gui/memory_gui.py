import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import threading
import sys
import os
from typing import Dict, List, Any
import json
from datetime import datetime

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.schema import MemoryDatabase
from gpt.prompt_handler import PromptHandler
from memory.memory_manager import MemoryManager
from backup.backup_manager import BackupManager

class MemoryGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Symbolic Memory System")
        self.root.geometry("1200x800")
        self.root.configure(bg='#f0f0f0')
        
        # Initialize components
        self.db = MemoryDatabase()
        self.prompt_handler = PromptHandler(self.db)
        self.memory_manager = MemoryManager(self.db)
        self.backup_manager = BackupManager()
        
        self.setup_ui()
        self.load_initial_data()
    
    def setup_ui(self):
        """Setup the main UI components"""
        # Main frame
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Create notebook for tabs
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        # Create tabs
        self.create_memory_tab()
        self.create_search_tab()
        self.create_backup_tab()
        self.create_stats_tab()
    
    def create_memory_tab(self):
        """Create the main memory management tab"""
        memory_frame = ttk.Frame(self.notebook)
        self.notebook.add(memory_frame, text="Memory Management")
        
        # Left panel - Memory operations
        left_panel = ttk.Frame(memory_frame)
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        
        # Memory input section
        input_frame = ttk.LabelFrame(left_panel, text="Create Memory", padding=10)
        input_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(input_frame, text="Memory Content:").pack(anchor=tk.W)
        self.memory_text = scrolledtext.ScrolledText(input_frame, height=6, width=50)
        self.memory_text.pack(fill=tk.X, pady=(0, 10))
        
        # Memory type selection
        type_frame = ttk.Frame(input_frame)
        type_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(type_frame, text="Memory Type:").pack(side=tk.LEFT)
        self.memory_type = tk.StringVar(value="ram")
        ttk.Radiobutton(type_frame, text="RAM (Temporary)", variable=self.memory_type, value="ram").pack(side=tk.LEFT, padx=(10, 0))
        ttk.Radiobutton(type_frame, text="ROM (Permanent)", variable=self.memory_type, value="rom").pack(side=tk.LEFT, padx=(10, 0))
        
        # Buttons
        button_frame = ttk.Frame(input_frame)
        button_frame.pack(fill=tk.X)
        
        ttk.Button(button_frame, text="Store Memory", command=self.store_memory).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(button_frame, text="Clear", command=self.clear_memory_input).pack(side=tk.LEFT)
        
        # Natural language input
        nl_frame = ttk.LabelFrame(left_panel, text="Natural Language Commands", padding=10)
        nl_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(nl_frame, text="Enter command:").pack(anchor=tk.W)
        self.nl_entry = ttk.Entry(nl_frame, width=50)
        self.nl_entry.pack(fill=tk.X, pady=(0, 5))
        self.nl_entry.bind('<Return>', lambda e: self.process_nl_command())
        
        ttk.Button(nl_frame, text="Execute", command=self.process_nl_command).pack(anchor=tk.W)
        
        # Right panel - Memory list
        right_panel = ttk.Frame(memory_frame)
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5, 0))
        
        # Memory list
        list_frame = ttk.LabelFrame(right_panel, text="Memory Nodes", padding=10)
        list_frame.pack(fill=tk.BOTH, expand=True)
        
        # Treeview for memory nodes
        columns = ('ID', 'Content', 'Type', 'Frozen', 'Created')
        self.memory_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=15)
        
        for col in columns:
            self.memory_tree.heading(col, text=col)
            self.memory_tree.column(col, width=100)
        
        self.memory_tree.column('Content', width=200)
        self.memory_tree.column('Created', width=120)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.memory_tree.yview)
        self.memory_tree.configure(yscrollcommand=scrollbar.set)
        
        self.memory_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Memory actions
        action_frame = ttk.Frame(right_panel)
        action_frame.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Button(action_frame, text="Freeze Selected", command=self.freeze_selected).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(action_frame, text="Unfreeze Selected", command=self.unfreeze_selected).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(action_frame, text="Delete Selected", command=self.delete_selected).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(action_frame, text="Refresh", command=self.refresh_memory_list).pack(side=tk.LEFT)
    
    def create_search_tab(self):
        """Create the search tab"""
        search_frame = ttk.Frame(self.notebook)
        self.notebook.add(search_frame, text="Search & Retrieve")
        
        # Search input
        search_input_frame = ttk.Frame(search_frame)
        search_input_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(search_input_frame, text="Search Query:").pack(anchor=tk.W)
        self.search_entry = ttk.Entry(search_input_frame, width=60)
        self.search_entry.pack(fill=tk.X, pady=(0, 10))
        self.search_entry.bind('<Return>', lambda e: self.perform_search())
        
        ttk.Button(search_input_frame, text="Search", command=self.perform_search).pack(anchor=tk.W)
        
        # Search results
        results_frame = ttk.LabelFrame(search_frame, text="Search Results", padding=10)
        results_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        
        # Results treeview
        columns = ('ID', 'Content', 'Type', 'Importance', 'Last Accessed')
        self.search_tree = ttk.Treeview(results_frame, columns=columns, show='headings', height=15)
        
        for col in columns:
            self.search_tree.heading(col, text=col)
            self.search_tree.column(col, width=100)
        
        self.search_tree.column('Content', width=300)
        self.search_tree.column('Last Accessed', width=120)
        
        scrollbar = ttk.Scrollbar(results_frame, orient=tk.VERTICAL, command=self.search_tree.yview)
        self.search_tree.configure(yscrollcommand=scrollbar.set)
        
        self.search_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    def create_backup_tab(self):
        """Create the backup management tab"""
        backup_frame = ttk.Frame(self.notebook)
        self.notebook.add(backup_frame, text="Backup & Restore")
        
        # Backup controls
        backup_controls = ttk.Frame(backup_frame)
        backup_controls.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Button(backup_controls, text="Create Backup", command=self.create_backup).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(backup_controls, text="List Backups", command=self.list_backups).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(backup_controls, text="Cleanup Old Backups", command=self.cleanup_backups).pack(side=tk.LEFT)
        
        # Backup list
        backup_list_frame = ttk.LabelFrame(backup_frame, text="Available Backups", padding=10)
        backup_list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        
        columns = ('Filename', 'Timestamp', 'Nodes', 'Frozen', 'Size')
        self.backup_tree = ttk.Treeview(backup_list_frame, columns=columns, show='headings', height=10)
        
        for col in columns:
            self.backup_tree.heading(col, text=col)
            self.backup_tree.column(col, width=120)
        
        scrollbar = ttk.Scrollbar(backup_list_frame, orient=tk.VERTICAL, command=self.backup_tree.yview)
        self.backup_tree.configure(yscrollcommand=scrollbar.set)
        
        self.backup_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Restore button
        ttk.Button(backup_frame, text="Restore Selected Backup", command=self.restore_backup).pack(pady=10)
    
    def create_stats_tab(self):
        """Create the statistics tab"""
        stats_frame = ttk.Frame(self.notebook)
        self.notebook.add(stats_frame, text="Statistics")
        
        # Stats display
        stats_display = ttk.LabelFrame(stats_frame, text="Memory System Statistics", padding=10)
        stats_display.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.stats_text = scrolledtext.ScrolledText(stats_display, height=20, width=80)
        self.stats_text.pack(fill=tk.BOTH, expand=True)
        
        # Refresh button
        ttk.Button(stats_frame, text="Refresh Statistics", command=self.refresh_stats).pack(pady=10)
    
    def load_initial_data(self):
        """Load initial data into the UI"""
        self.refresh_memory_list()
        self.refresh_stats()
    
    def store_memory(self):
        """Store a new memory"""
        content = self.memory_text.get("1.0", tk.END).strip()
        if not content:
            messagebox.showwarning("Warning", "Please enter memory content")
            return
        
        memory_type = self.memory_type.get()
        
        try:
            if memory_type == "ram":
                memory_id = self.memory_manager.store_memory(content, "ram")
                messagebox.showinfo("Success", f"Memory stored in RAM with ID: {memory_id}")
            else:
                memory_id = self.memory_manager.store_memory(content, "rom")
                messagebox.showinfo("Success", f"Memory stored in ROM with ID: {memory_id}")
            
            self.clear_memory_input()
            self.refresh_memory_list()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to store memory: {e}")
    
    def clear_memory_input(self):
        """Clear the memory input field"""
        self.memory_text.delete("1.0", tk.END)
    
    def process_nl_command(self):
        """Process natural language command"""
        command = self.nl_entry.get().strip()
        if not command:
            return
        
        try:
            result = self.prompt_handler.process_prompt(command)
            
            if result['success']:
                messagebox.showinfo("Success", result['message'])
                self.refresh_memory_list()
            else:
                messagebox.showwarning("Command Error", result['message'])
                if 'suggestions' in result:
                    suggestions = "\n".join(result['suggestions'])
                    messagebox.showinfo("Suggestions", f"Try these commands:\n{suggestions}")
        
        except Exception as e:
            messagebox.showerror("Error", f"Failed to process command: {e}")
        
        self.nl_entry.delete(0, tk.END)
    
    def refresh_memory_list(self):
        """Refresh the memory nodes list"""
        # Clear existing items
        for item in self.memory_tree.get_children():
            self.memory_tree.delete(item)
        
        # Get all nodes
        nodes = self.db.search_nodes("")
        
        # Add to treeview
        for node in nodes:
            self.memory_tree.insert('', 'end', values=(
                node.id,
                node.content[:50] + "..." if len(node.content) > 50 else node.content,
                node.node_type,
                "Yes" if node.frozen else "No",
                node.created_at.strftime("%Y-%m-%d %H:%M")
            ))
    
    def freeze_selected(self):
        """Freeze the selected memory node"""
        selection = self.memory_tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a node to freeze")
            return
        
        item = self.memory_tree.item(selection[0])
        node_id = item['values'][0]
        
        try:
            if self.db.freeze_node(node_id):
                messagebox.showinfo("Success", f"Node {node_id} frozen successfully")
                self.refresh_memory_list()
            else:
                messagebox.showerror("Error", f"Failed to freeze node {node_id}")
        except Exception as e:
            messagebox.showerror("Error", f"Error freezing node: {e}")
    
    def unfreeze_selected(self):
        """Unfreeze the selected memory node"""
        selection = self.memory_tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a node to unfreeze")
            return
        
        item = self.memory_tree.item(selection[0])
        node_id = item['values'][0]
        
        try:
            if self.db.unfreeze_node(node_id):
                messagebox.showinfo("Success", f"Node {node_id} unfrozen successfully")
                self.refresh_memory_list()
            else:
                messagebox.showerror("Error", f"Failed to unfreeze node {node_id}")
        except Exception as e:
            messagebox.showerror("Error", f"Error unfreezing node: {e}")
    
    def delete_selected(self):
        """Delete the selected memory node"""
        selection = self.memory_tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a node to delete")
            return
        
        if not messagebox.askyesno("Confirm", "Are you sure you want to delete this node?"):
            return
        
        item = self.memory_tree.item(selection[0])
        node_id = item['values'][0]
        
        try:
            # Note: This would need a delete method in the database class
            messagebox.showinfo("Info", "Delete functionality not implemented yet")
        except Exception as e:
            messagebox.showerror("Error", f"Error deleting node: {e}")
    
    def perform_search(self):
        """Perform search and display results"""
        query = self.search_entry.get().strip()
        if not query:
            return
        
        # Clear existing results
        for item in self.search_tree.get_children():
            self.search_tree.delete(item)
        
        try:
            # Search in both RAM and ROM
            results = self.memory_manager.retrieve_memory(query, "both", limit=50)
            
            for item in results:
                self.search_tree.insert('', 'end', values=(
                    item.id,
                    item.content[:100] + "..." if len(item.content) > 100 else item.content,
                    item.memory_type.upper(),
                    f"{item.importance_score:.2f}",
                    item.last_accessed.strftime("%Y-%m-%d %H:%M")
                ))
            
            messagebox.showinfo("Search Complete", f"Found {len(results)} results for '{query}'")
            
        except Exception as e:
            messagebox.showerror("Error", f"Search failed: {e}")
    
    def create_backup(self):
        """Create a new backup"""
        try:
            backup_path = self.backup_manager.create_backup(self.db.db_path)
            messagebox.showinfo("Success", f"Backup created: {backup_path}")
            self.list_backups()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to create backup: {e}")
    
    def list_backups(self):
        """List available backups"""
        # Clear existing items
        for item in self.backup_tree.get_children():
            self.backup_tree.delete(item)
        
        try:
            backups = self.backup_manager.list_backups()
            
            for backup in backups:
                self.backup_tree.insert('', 'end', values=(
                    backup['filename'],
                    backup['timestamp'][:19] if backup['timestamp'] else "Unknown",
                    backup['node_count'],
                    backup['frozen_count'],
                    f"{backup['size'] / 1024:.1f} KB"
                ))
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to list backups: {e}")
    
    def cleanup_backups(self):
        """Cleanup old backups"""
        try:
            self.backup_manager.cleanup_old_backups()
            messagebox.showinfo("Success", "Old backups cleaned up")
            self.list_backups()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to cleanup backups: {e}")
    
    def restore_backup(self):
        """Restore selected backup"""
        selection = self.backup_tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a backup to restore")
            return
        
        if not messagebox.askyesno("Confirm", "This will overwrite current data. Continue?"):
            return
        
        item = self.backup_tree.item(selection[0])
        backup_filename = item['values'][0]
        
        try:
            backup_path = f"backups/{backup_filename}"
            if self.backup_manager.restore_backup(backup_path, self.db.db_path):
                messagebox.showinfo("Success", "Backup restored successfully")
                self.refresh_memory_list()
                self.refresh_stats()
            else:
                messagebox.showerror("Error", "Failed to restore backup")
        except Exception as e:
            messagebox.showerror("Error", f"Error restoring backup: {e}")
    
    def refresh_stats(self):
        """Refresh statistics display"""
        try:
            stats = self.memory_manager.get_memory_stats()
            
            stats_text = f"""Memory System Statistics
{'='*50}

RAM Memory:
- Items: {stats['ram_items']}
- Capacity: {stats['ram_capacity']}
- Utilization: {stats['cache_utilization']:.1%}

ROM Memory:
- Items: {stats['rom_items']}
- Capacity: {stats['rom_capacity']}

Database:
- Total Nodes: {stats['total_nodes']}
- Frozen Nodes: {stats['frozen_nodes']}

System Status:
- Auto-backup enabled: Yes
- Last backup: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

Dormant Memories:
"""
            
            dormant = self.memory_manager.get_dormant_memories()
            for item in dormant[:5]:
                stats_text += f"- {item.content[:50]}... (Last: {item.last_accessed.strftime('%Y-%m-%d')})\n"
            
            self.stats_text.delete("1.0", tk.END)
            self.stats_text.insert("1.0", stats_text)
            
        except Exception as e:
            self.stats_text.delete("1.0", tk.END)
            self.stats_text.insert("1.0", f"Error loading statistics: {e}")
    
    def run(self):
        """Start the GUI application"""
        self.root.mainloop()

if __name__ == "__main__":
    app = MemoryGUI()
    app.run() 