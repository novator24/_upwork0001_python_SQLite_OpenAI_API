#!/usr/bin/env python3
"""
Create a demo PNG image for the Symbolic Memory System
"""

import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch
import numpy as np

def create_demo_image():
    """Create a demo image showing the memory system interface"""
    
    # Set up the figure
    fig, ax = plt.subplots(1, 1, figsize=(12, 8))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 8)
    ax.axis('off')
    
    # Title
    ax.text(6, 7.5, 'Symbolic Memory System', fontsize=20, fontweight='bold', 
            ha='center', va='center')
    ax.text(6, 7, 'GPT Memory Automation & ChatGPT Integration', fontsize=12, 
            ha='center', va='center', style='italic')
    
    # Main interface box
    main_box = FancyBboxPatch((0.5, 0.5), 11, 6.5, 
                              boxstyle="round,pad=0.1", 
                              facecolor='lightblue', 
                              edgecolor='navy', 
                              linewidth=2)
    ax.add_patch(main_box)
    
    # Tabs
    tabs = ['Memory Management', 'Search & Retrieve', 'Backup & Restore', 'Statistics']
    tab_width = 2.5
    for i, tab in enumerate(tabs):
        x = 1 + i * tab_width
        tab_box = FancyBboxPatch((x, 6.2), tab_width - 0.1, 0.6, 
                                 boxstyle="round,pad=0.05", 
                                 facecolor='white', 
                                 edgecolor='gray', 
                                 linewidth=1)
        ax.add_patch(tab_box)
        ax.text(x + tab_width/2, 6.5, tab, fontsize=8, ha='center', va='center')
    
    # Memory input area
    input_box = FancyBboxPatch((1, 4.5), 4, 1.5, 
                               boxstyle="round,pad=0.1", 
                               facecolor='lightgreen', 
                               edgecolor='darkgreen', 
                               linewidth=1)
    ax.add_patch(input_box)
    ax.text(3, 5.8, 'Create Memory', fontsize=10, fontweight='bold', ha='center')
    ax.text(1.2, 5.5, 'Memory Content:', fontsize=8)
    ax.text(1.2, 5.2, 'Remember to buy groceries...', fontsize=8, style='italic', color='gray')
    ax.text(1.2, 4.8, 'Memory Type: RAM ○ ROM ●', fontsize=8)
    
    # Memory list
    list_box = FancyBboxPatch((6, 4.5), 4.5, 1.5, 
                              boxstyle="round,pad=0.1", 
                              facecolor='lightyellow', 
                              edgecolor='orange', 
                              linewidth=1)
    ax.add_patch(list_box)
    ax.text(8.25, 5.8, 'Memory Nodes', fontsize=10, fontweight='bold', ha='center')
    
    # Sample memory items
    memories = [
        'ID: 1 - Buy groceries [ACTIVE]',
        'ID: 2 - Meeting tomorrow [FROZEN]',
        'ID: 3 - Python project idea [ACTIVE]'
    ]
    for i, memory in enumerate(memories):
        ax.text(6.2, 5.2 - i*0.3, memory, fontsize=8)
    
    # Natural language input
    nl_box = FancyBboxPatch((1, 3), 4, 1, 
                            boxstyle="round,pad=0.1", 
                            facecolor='lightcoral', 
                            edgecolor='red', 
                            linewidth=1)
    ax.add_patch(nl_box)
    ax.text(3, 3.8, 'Natural Language Commands', fontsize=10, fontweight='bold', ha='center')
    ax.text(1.2, 3.5, 'Command: freeze node 2', fontsize=8, style='italic')
    ax.text(1.2, 3.2, 'Result: Node 2 frozen successfully', fontsize=8, color='green')
    
    # Search results
    search_box = FancyBboxPatch((6, 3), 4.5, 1, 
                                boxstyle="round,pad=0.1", 
                                facecolor='lavender', 
                                edgecolor='purple', 
                                linewidth=1)
    ax.add_patch(search_box)
    ax.text(8.25, 3.8, 'Search Results', fontsize=10, fontweight='bold', ha='center')
    ax.text(6.2, 3.5, 'Query: "meeting"', fontsize=8)
    ax.text(6.2, 3.2, 'Found 1 result: Meeting tomorrow', fontsize=8, color='blue')
    
    # Statistics
    stats_box = FancyBboxPatch((1, 1.5), 9.5, 1, 
                               boxstyle="round,pad=0.1", 
                               facecolor='lightgray', 
                               edgecolor='black', 
                               linewidth=1)
    ax.add_patch(stats_box)
    ax.text(5.75, 2.3, 'System Statistics', fontsize=10, fontweight='bold', ha='center')
    ax.text(1.2, 2, 'RAM: 5/100 items | ROM: 2 items | Total: 7 nodes', fontsize=8)
    ax.text(1.2, 1.7, 'Auto-backup: Enabled | Last backup: 2024-01-15 14:30', fontsize=8)
    
    # Action buttons
    buttons = [
        ('Store Memory', 1, 0.8, 'green'),
        ('Freeze Selected', 3, 0.8, 'blue'),
        ('Search', 5, 0.8, 'purple'),
        ('Create Backup', 7, 0.8, 'orange'),
        ('Statistics', 9, 0.8, 'gray')
    ]
    
    for text, x, y, color in buttons:
        button = FancyBboxPatch((x-0.4, y-0.2), 1.8, 0.4, 
                               boxstyle="round,pad=0.05", 
                               facecolor=color, 
                               edgecolor='black', 
                               linewidth=1)
        ax.add_patch(button)
        ax.text(x, y, text, fontsize=7, ha='center', va='center', color='white', fontweight='bold')
    
    # Add some icons/symbols
    # Memory icon
    ax.text(0.8, 6.8, '🧠', fontsize=20)
    ax.text(0.8, 6.5, 'GPT', fontsize=8, ha='center')
    
    # Database icon
    ax.text(11.2, 6.8, '🗄️', fontsize=20)
    ax.text(11.2, 6.5, 'SQLite', fontsize=8, ha='center')
    
    # Connection arrows
    ax.annotate('', xy=(2, 6.5), xytext=(0.8, 6.5),
                arrowprops=dict(arrowstyle='<->', color='red', lw=2))
    ax.annotate('', xy=(10.2, 6.5), xytext=(11.2, 6.5),
                arrowprops=dict(arrowstyle='<->', color='red', lw=2))
    
    # Phase indicators
    phases = [
        ('Phase 1', 'Database Setup', 0.5, 0.3),
        ('Phase 2', 'GPT Bridge', 4, 0.3),
        ('Phase 3', 'Frontend', 7.5, 0.3)
    ]
    
    for phase, desc, x, y in phases:
        phase_box = FancyBboxPatch((x-0.8, y-0.15), 1.6, 0.3, 
                                  boxstyle="round,pad=0.05", 
                                  facecolor='yellow', 
                                  edgecolor='black', 
                                  linewidth=1)
        ax.add_patch(phase_box)
        ax.text(x, y, phase, fontsize=8, ha='center', va='center', fontweight='bold')
        ax.text(x, y-0.1, desc, fontsize=6, ha='center', va='center')
    
    plt.tight_layout()
    plt.savefig('demo/memory_system_demo.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    print("Demo image created: demo/memory_system_demo.png")

if __name__ == "__main__":
    create_demo_image() 