import re
import json
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
import logging

from database.schema import MemoryDatabase, Node

@dataclass
class ParsedCommand:
    action: str
    target: Optional[str] = None
    content: Optional[str] = None
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}

class PromptHandler:
    def __init__(self, db: MemoryDatabase):
        self.db = db
        self.action_patterns = {
            'create': [
                r'create\s+(?:a\s+)?(?:new\s+)?(?:memory\s+)?node\s+(?:with\s+)?(?:content\s+)?["\']([^"\']+)["\']',
                r'add\s+(?:a\s+)?(?:new\s+)?(?:memory\s+)?node\s+(?:with\s+)?(?:content\s+)?["\']([^"\']+)["\']',
                r'store\s+(?:this\s+)?(?:as\s+)?(?:a\s+)?(?:memory\s+)?node\s*[:.]?\s*["\']([^"\']+)["\']',
                r'remember\s+(?:this\s+)?(?:as\s+)?(?:a\s+)?(?:memory\s+)?node\s*[:.]?\s*["\']([^"\']+)["\']'
            ],
            'freeze': [
                r'freeze\s+(?:node\s+)?(\d+)',
                r'freeze\s+(?:the\s+)?(?:node\s+)?(?:with\s+)?(?:id\s+)?(\d+)',
                r'lock\s+(?:node\s+)?(\d+)',
                r'preserve\s+(?:node\s+)?(\d+)'
            ],
            'unfreeze': [
                r'unfreeze\s+(?:node\s+)?(\d+)',
                r'unlock\s+(?:node\s+)?(\d+)',
                r'thaw\s+(?:node\s+)?(\d+)'
            ],
            'update': [
                r'update\s+(?:node\s+)?(\d+)\s+(?:with\s+)?(?:content\s+)?["\']([^"\']+)["\']',
                r'change\s+(?:node\s+)?(\d+)\s+(?:to\s+)?["\']([^"\']+)["\']',
                r'modify\s+(?:node\s+)?(\d+)\s+(?:with\s+)?["\']([^"\']+)["\']'
            ],
            'search': [
                r'search\s+(?:for\s+)?["\']([^"\']+)["\']',
                r'find\s+(?:nodes\s+)?(?:containing\s+)?["\']([^"\']+)["\']',
                r'look\s+(?:for\s+)?(?:nodes\s+)?(?:with\s+)?["\']([^"\']+)["\']'
            ],
            'show': [
                r'show\s+(?:node\s+)?(\d+)',
                r'display\s+(?:node\s+)?(\d+)',
                r'get\s+(?:node\s+)?(\d+)'
            ],
            'list': [
                r'list\s+(?:all\s+)?(?:nodes?)?',
                r'show\s+(?:all\s+)?(?:nodes?)?',
                r'display\s+(?:all\s+)?(?:nodes?)?'
            ],
            'history': [
                r'show\s+(?:history\s+)?(?:for\s+)?(?:node\s+)?(\d+)',
                r'history\s+(?:of\s+)?(?:node\s+)?(\d+)',
                r'changes\s+(?:for\s+)?(?:node\s+)?(\d+)'
            ],
            'suggest_tags': [
                r'suggest\s+(?:tags?\s+)?(?:for\s+)?(?:node\s+)?(\d+)',
                r'what\s+(?:tags?\s+)?(?:should\s+)?(?:I\s+)?(?:add\s+)?(?:to\s+)?(?:node\s+)?(\d+)',
                r'recommend\s+(?:tags?\s+)?(?:for\s+)?(?:node\s+)?(\d+)'
            ]
        }
    
    def parse_prompt(self, prompt: str) -> Optional[ParsedCommand]:
        """Parse natural language prompt into structured command"""
        prompt = prompt.strip().lower()
        
        for action, patterns in self.action_patterns.items():
            for pattern in patterns:
                match = re.search(pattern, prompt, re.IGNORECASE)
                if match:
                    if action == 'create':
                        return ParsedCommand(
                            action='create',
                            content=match.group(1),
                            metadata={'source': 'prompt_parser'}
                        )
                    elif action in ['freeze', 'unfreeze', 'show', 'history', 'suggest_tags']:
                        return ParsedCommand(
                            action=action,
                            target=match.group(1),
                            metadata={'source': 'prompt_parser'}
                        )
                    elif action == 'update':
                        return ParsedCommand(
                            action='update',
                            target=match.group(1),
                            content=match.group(2),
                            metadata={'source': 'prompt_parser'}
                        )
                    elif action == 'search':
                        return ParsedCommand(
                            action='search',
                            content=match.group(1),
                            metadata={'source': 'prompt_parser'}
                        )
                    elif action == 'list':
                        return ParsedCommand(
                            action='list',
                            metadata={'source': 'prompt_parser'}
                        )
        
        return None
    
    def execute_command(self, command: ParsedCommand) -> Dict[str, Any]:
        """Execute parsed command and return result"""
        try:
            if command.action == 'create':
                node_id = self.db.create_node(
                    content=command.content,
                    metadata=command.metadata
                )
                return {
                    'success': True,
                    'action': 'create',
                    'node_id': node_id,
                    'message': f"Created node {node_id} with content: {command.content}"
                }
            
            elif command.action == 'freeze':
                node_id = int(command.target)
                success = self.db.freeze_node(node_id)
                if success:
                    return {
                        'success': True,
                        'action': 'freeze',
                        'node_id': node_id,
                        'message': f"Frozen node {node_id}"
                    }
                else:
                    return {
                        'success': False,
                        'action': 'freeze',
                        'message': f"Failed to freeze node {node_id}"
                    }
            
            elif command.action == 'unfreeze':
                node_id = int(command.target)
                success = self.db.unfreeze_node(node_id)
                if success:
                    return {
                        'success': True,
                        'action': 'unfreeze',
                        'node_id': node_id,
                        'message': f"Unfrozen node {node_id}"
                    }
                else:
                    return {
                        'success': False,
                        'action': 'unfreeze',
                        'message': f"Failed to unfreeze node {node_id}"
                    }
            
            elif command.action == 'update':
                node_id = int(command.target)
                success = self.db.update_node(node_id, command.content, command.metadata)
                if success:
                    return {
                        'success': True,
                        'action': 'update',
                        'node_id': node_id,
                        'message': f"Updated node {node_id} with: {command.content}"
                    }
                else:
                    return {
                        'success': False,
                        'action': 'update',
                        'message': f"Failed to update node {node_id}"
                    }
            
            elif command.action == 'search':
                nodes = self.db.search_nodes(command.content)
                return {
                    'success': True,
                    'action': 'search',
                    'query': command.content,
                    'results': [{'id': n.id, 'content': n.content, 'frozen': n.frozen} for n in nodes],
                    'count': len(nodes),
                    'message': f"Found {len(nodes)} nodes matching '{command.content}'"
                }
            
            elif command.action == 'show':
                node_id = int(command.target)
                node = self.db.get_node(node_id)
                if node:
                    return {
                        'success': True,
                        'action': 'show',
                        'node': {
                            'id': node.id,
                            'content': node.content,
                            'node_type': node.node_type,
                            'frozen': node.frozen,
                            'created_at': node.created_at.isoformat(),
                            'updated_at': node.updated_at.isoformat(),
                            'metadata': node.metadata
                        },
                        'message': f"Node {node_id}: {node.content}"
                    }
                else:
                    return {
                        'success': False,
                        'action': 'show',
                        'message': f"Node {node_id} not found"
                    }
            
            elif command.action == 'list':
                # Get all nodes (limit to recent ones)
                nodes = self.db.search_nodes("", limit=50)
                return {
                    'success': True,
                    'action': 'list',
                    'nodes': [{'id': n.id, 'content': n.content[:100], 'frozen': n.frozen} for n in nodes],
                    'count': len(nodes),
                    'message': f"Found {len(nodes)} nodes"
                }
            
            elif command.action == 'history':
                node_id = int(command.target)
                logs = self.db.get_delta_logs(node_id)
                return {
                    'success': True,
                    'action': 'history',
                    'node_id': node_id,
                    'logs': [{
                        'change_type': log.change_type,
                        'timestamp': log.timestamp.isoformat(),
                        'old_value': log.old_value,
                        'new_value': log.new_value
                    } for log in logs],
                    'message': f"History for node {node_id}: {len(logs)} changes"
                }
            
            elif command.action == 'suggest_tags':
                node_id = int(command.target)
                node = self.db.get_node(node_id)
                if node:
                    # Simple tag suggestion based on content analysis
                    suggestions = self._suggest_tags_for_content(node.content)
                    return {
                        'success': True,
                        'action': 'suggest_tags',
                        'node_id': node_id,
                        'suggestions': suggestions,
                        'message': f"Suggested tags for node {node_id}: {', '.join(suggestions)}"
                    }
                else:
                    return {
                        'success': False,
                        'action': 'suggest_tags',
                        'message': f"Node {node_id} not found"
                    }
            
            else:
                return {
                    'success': False,
                    'action': 'unknown',
                    'message': f"Unknown action: {command.action}"
                }
        
        except Exception as e:
            logging.error(f"Error executing command {command}: {e}")
            return {
                'success': False,
                'action': command.action,
                'error': str(e),
                'message': f"Error executing {command.action}: {e}"
            }
    
    def _suggest_tags_for_content(self, content: str) -> List[str]:
        """Simple tag suggestion based on content analysis"""
        suggestions = []
        content_lower = content.lower()
        
        # Common topic keywords
        topics = {
            'technical': ['code', 'programming', 'algorithm', 'function', 'class', 'api', 'database'],
            'creative': ['idea', 'concept', 'design', 'art', 'creative', 'inspiration'],
            'learning': ['learn', 'study', 'education', 'tutorial', 'guide', 'knowledge'],
            'project': ['project', 'task', 'goal', 'milestone', 'deadline'],
            'personal': ['personal', 'life', 'family', 'friend', 'relationship'],
            'work': ['work', 'job', 'career', 'business', 'professional']
        }
        
        for category, keywords in topics.items():
            if any(keyword in content_lower for keyword in keywords):
                suggestions.append(category)
        
        # Add content length based tags
        if len(content) < 50:
            suggestions.append('note')
        elif len(content) < 200:
            suggestions.append('summary')
        else:
            suggestions.append('detailed')
        
        return suggestions[:5]  # Limit to 5 suggestions
    
    def process_prompt(self, prompt: str) -> Dict[str, Any]:
        """Main method to process natural language prompt"""
        command = self.parse_prompt(prompt)
        
        if command:
            return self.execute_command(command)
        else:
            return {
                'success': False,
                'action': 'parse_error',
                'message': f"Could not parse prompt: {prompt}",
                'suggestions': [
                    "Try: 'create node with content \"your text here\"'",
                    "Try: 'freeze node 1'",
                    "Try: 'search for \"keyword\"'",
                    "Try: 'show node 1'",
                    "Try: 'list all nodes'"
                ]
            } 