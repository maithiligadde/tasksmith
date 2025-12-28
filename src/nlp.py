"""
TASKSMITH Advanced Natural Language Processing

Comprehensive NLP system that understands ANY user input and maps it to TASKSMITH operations.
Understanding has NO restrictions - safety guardrails are applied only at execution.
"""

import re
from typing import Dict, List, Optional, Tuple, Any
from datetime import datetime, timedelta, timezone
from dataclasses import dataclass
from enum import Enum
from difflib import SequenceMatcher


class Intent(Enum):
    """Recognized user intents."""
    CREATE_BLUEPRINT = "create_blueprint"
    CREATE_WORKPIECE = "create_workpiece"
    COMPLETE_WORKPIECE = "complete_workpiece"
    STATUS_REQUEST = "status_request"
    SUGGESTION_REQUEST = "suggestion_request"
    ANALYTICS_REQUEST = "analytics_request"
    HELP_REQUEST = "help_request"
    QUENCH_COMMAND = "quench_command"
    LIST_BLUEPRINTS = "list_blueprints"
    LIST_WORKPIECES = "list_workpieces"
    DELETE_ITEM = "delete_item"
    UPDATE_ITEM = "update_item"
    GENERAL_CONVERSATION = "general_conversation"
    UNKNOWN = "unknown"


@dataclass
class Entity:
    """Extracted entity from user input."""
    type: str  # 'title', 'deadline', 'priority', 'effort', 'target_id'
    value: Any
    confidence: float


@dataclass
class ParsedInput:
    """Structured representation of parsed user input."""
    raw_text: str
    intent: Intent
    confidence: float
    entities: List[Entity]
    context: Dict[str, Any]
    
    def get_entity(self, entity_type: str) -> Optional[Any]:
        """Get first entity of given type."""
        for entity in self.entities:
            if entity.type == entity_type:
                return entity.value
        return None


class TasksmithNLP:
    """
    Advanced Natural Language Processor for TASKSMITH.
    
    Understands natural language with NO restrictions on input.
    Maps understanding to TASKSMITH operations intelligently.
    """
    
    def __init__(self):
        """Initialize NLP with synonym mappings and patterns."""
        self._init_synonyms()
        self._init_patterns()
        self.conversation_history = []
    
    def _init_synonyms(self):
        """Initialize synonym mappings for flexible understanding."""
        
        # Action synonyms
        self.create_synonyms = {
            'create', 'make', 'add', 'new', 'start', 'begin', 'build',
            'setup', 'set up', 'establish', 'init', 'initialize', 'initiate',
            'generate', 'produce', 'spawn', 'craft', 'construct'
        }
        
        self.complete_synonyms = {
            'complete', 'finish', 'done', 'finished', 'completed',
            'close', 'end', 'finalize', 'wrap up', 'conclude',
            'accomplish', 'achieve', 'fulfill', 'mark as done',
            'mark complete', 'check off', 'tick off'
        }
        
        self.delete_synonyms = {
            'delete', 'remove', 'erase', 'clear', 'destroy',
            'eliminate', 'purge', 'discard', 'trash', 'cancel',
            'drop', 'kill', 'nuke', 'wipe', 'get rid of'
        }
        
        self.update_synonyms = {
            'update', 'change', 'modify', 'edit', 'revise',
            'alter', 'adjust', 'amend', 'correct', 'fix',
            'refine', 'improve', 'enhance', 'tweak'
        }
        
        self.list_synonyms = {
            'list', 'show', 'display', 'view', 'see',
            'get', 'fetch', 'retrieve', 'find', 'search',
            'what are', 'tell me', 'give me'
        }
        
        # Entity synonyms
        self.blueprint_synonyms = {
            'blueprint', 'goal', 'objective', 'target', 'aim',
            'project', 'plan', 'initiative', 'mission', 'vision',
            'aspiration', 'ambition', 'intention', 'purpose'
        }
        
        self.workpiece_synonyms = {
            'workpiece', 'task', 'item', 'todo', 'to-do', 'to do',
            'action', 'activity', 'job', 'assignment', 'chore',
            'work', 'step', 'subtask', 'sub-task', 'piece of work'
        }
        
        self.status_synonyms = {
            'status', 'progress', 'state', 'situation', 'condition',
            'overview', 'summary', 'update', 'report', 'snapshot',
            'how am i doing', 'how\'s it going', 'where am i',
            'what\'s happening', 'what\'s going on'
        }
        
        self.suggestion_synonyms = {
            'suggest', 'recommend', 'advise', 'propose', 'idea',
            'what should i', 'what to do', 'next', 'guidance',
            'help me decide', 'what\'s next', 'priorities'
        }
        
        self.analytics_synonyms = {
            'analytics', 'metrics', 'performance', 'stats', 'statistics',
            'data', 'analysis', 'gauges', 'measurements', 'numbers',
            'how well', 'effectiveness', 'efficiency'
        }
        
        self.quench_synonyms = {
            'quench', 'stop', 'halt', 'pause', 'freeze',
            'override', 'emergency stop', 'cancel all', 'stop all',
            'abort', 'suspend', 'cease', 'shutdown', 'kill all'
        }
        
        # Priority words
        self.high_priority_words = {
            'urgent', 'critical', 'important', 'high priority', 'asap',
            'immediately', 'now', 'crucial', 'vital', 'essential',
            'emergency', 'priority', 'top priority'
        }
        
        self.low_priority_words = {
            'low priority', 'later', 'someday', 'eventually', 'minor',
            'optional', 'nice to have', 'if time', 'when possible'
        }
    
    def _init_patterns(self):
        """Initialize regex patterns for entity extraction."""
        
        # Deadline patterns
        self.deadline_patterns = [
            (r'\b(today)\b', 0),
            (r'\b(tomorrow)\b', 1),
            (r'\b(in|within)\s+(\d+)\s+(day|days)\b', None),  # Extract number
            (r'\b(in|within)\s+(\d+)\s+(week|weeks)\b', None),  # Extract number
            (r'\b(in|within)\s+(\d+)\s+(month|months)\b', None),  # Extract number
            (r'\b(next week)\b', 7),
            (r'\b(next month)\b', 30),
            (r'\b(end of (the )?week)\b', None),  # Calculate
            (r'\b(end of (the )?month)\b', None),  # Calculate
            (r'\b(\d{4}-\d{2}-\d{2})\b', None),  # ISO date
            (r'\b(\d{1,2}/\d{1,2}/\d{2,4})\b', None),  # US date
        ]
        
        # Effort patterns
        self.effort_patterns = [
            r'(\d+(?:\.\d+)?)\s*(hour|hours|hr|hrs|h)\b',
            r'(\d+(?:\.\d+)?)\s*(minute|minutes|min|mins|m)\b',
            r'(quick|fast|short)',  # Low effort indicators
            r'(long|extensive|major|large)',  # High effort indicators
        ]
        
        # Priority patterns
        self.priority_patterns = [
            r'\b(high|urgent|critical|important|asap)\s*(priority)?\b',
            r'\b(low|minor|optional)\s*(priority)?\b',
            r'\b(medium|moderate|normal)\s*(priority)?\b',
        ]
    
    def parse(self, user_input: str, context: Optional[Dict[str, Any]] = None) -> ParsedInput:
        """
        Parse user input with FULL understanding - no restrictions.
        
        Args:
            user_input: Raw user input text
            context: Optional context from previous interactions
            
        Returns:
            ParsedInput with intent, entities, and confidence
        """
        if context is None:
            context = {}
        
        # Normalize input
        normalized = user_input.lower().strip()
        
        # Store in conversation history
        self.conversation_history.append(normalized)
        
        # Classify intent (try all methods)
        intent, intent_confidence = self._classify_intent(normalized, context)
        
        # Extract entities
        entities = self._extract_entities(user_input, normalized, intent, context)
        
        # Build parsed result
        parsed = ParsedInput(
            raw_text=user_input,
            intent=intent,
            confidence=intent_confidence,
            entities=entities,
            context=context
        )
        
        return parsed
    
    def _classify_intent(self, normalized: str, context: Dict[str, Any]) -> Tuple[Intent, float]:
        """
        Classify user intent with confidence score.
        Uses multiple strategies and returns best match.
        """
        scores = {}
        
        # Strategy 1: Quench detection (highest priority)
        quench_score = self._score_synonyms(normalized, self.quench_synonyms)
        if quench_score > 0.3:
            return (Intent.QUENCH_COMMAND, quench_score)
        
        # Strategy 2: Action + Entity combinations
        create_score = self._score_synonyms(normalized, self.create_synonyms)
        complete_score = self._score_synonyms(normalized, self.complete_synonyms)
        delete_score = self._score_synonyms(normalized, self.delete_synonyms)
        update_score = self._score_synonyms(normalized, self.update_synonyms)
        list_score = self._score_synonyms(normalized, self.list_synonyms)
        
        blueprint_score = self._score_synonyms(normalized, self.blueprint_synonyms)
        workpiece_score = self._score_synonyms(normalized, self.workpiece_synonyms)
        
        # Combine action + entity scores
        if create_score > 0:
            if blueprint_score > workpiece_score:
                scores[Intent.CREATE_BLUEPRINT] = create_score * (1 + blueprint_score)
            else:
                scores[Intent.CREATE_WORKPIECE] = create_score * (1 + workpiece_score)
        
        if complete_score > 0:
            scores[Intent.COMPLETE_WORKPIECE] = complete_score * (1 + workpiece_score)
        
        if delete_score > 0:
            if blueprint_score > workpiece_score:
                scores[Intent.DELETE_ITEM] = delete_score * (1 + blueprint_score)
            else:
                scores[Intent.DELETE_ITEM] = delete_score * (1 + workpiece_score)
        
        if update_score > 0:
            scores[Intent.UPDATE_ITEM] = update_score
        
        if list_score > 0:
            if blueprint_score > workpiece_score:
                scores[Intent.LIST_BLUEPRINTS] = list_score * (1 + blueprint_score)
            else:
                scores[Intent.LIST_WORKPIECES] = list_score * (1 + workpiece_score)
        
        # Strategy 3: Status/analytics/suggestions
        status_score = self._score_synonyms(normalized, self.status_synonyms)
        if status_score > 0.2:
            scores[Intent.STATUS_REQUEST] = status_score
        
        suggestion_score = self._score_synonyms(normalized, self.suggestion_synonyms)
        if suggestion_score > 0.2:
            scores[Intent.SUGGESTION_REQUEST] = suggestion_score
        
        analytics_score = self._score_synonyms(normalized, self.analytics_synonyms)
        if analytics_score > 0.2:
            scores[Intent.ANALYTICS_REQUEST] = analytics_score
        
        # Strategy 4: Help detection
        if any(word in normalized for word in ['help', 'how to', 'what can', 'commands', 'guide']):
            scores[Intent.HELP_REQUEST] = 0.9
        
        # Strategy 5: Greetings and conversation
        if any(word in normalized for word in ['hello', 'hi', 'hey', 'good morning', 'good afternoon', 'thanks', 'thank you']):
            scores[Intent.GENERAL_CONVERSATION] = 0.8
        
        # Return best scoring intent
        if scores:
            best_intent = max(scores.items(), key=lambda x: x[1])
            return best_intent
        
        # Default: Try to infer from context or mark as unknown
        return (Intent.UNKNOWN, 0.1)
    
    def _fuzzy_match(self, word: str, target: str, threshold: float = 0.8) -> float:
        """
        Calculate fuzzy match score between two words using SequenceMatcher.
        Returns similarity score (0-1).
        Handles typos like 'crate' → 'create', 'blueprnt' → 'blueprint'
        """
        return SequenceMatcher(None, word.lower(), target.lower()).ratio()
    
    def _score_synonyms(self, text: str, synonym_set: set) -> float:
        """
        Score how well text matches a synonym set with fuzzy matching for typos.
        Returns value between 0 and 1.
        """
        words = set(text.split())
        
        # Exact matches
        exact_matches = len(words & synonym_set)
        
        # Partial matches (substring matching for multi-word synonyms)
        partial_matches = sum(1 for syn in synonym_set if syn in text)
        
        # Fuzzy matches for typos (e.g., 'crate' → 'create', 'blueprnt' → 'blueprint')
        fuzzy_matches = 0
        for word in words:
            for synonym in synonym_set:
                if self._fuzzy_match(word, synonym) >= 0.8:
                    fuzzy_matches += 1
                    break
        
        # Calculate score
        if exact_matches > 0:
            return min(1.0, 0.3 * exact_matches + 0.2 * partial_matches + 0.1 * fuzzy_matches)
        elif partial_matches > 0:
            return min(0.8, 0.15 * partial_matches + 0.1 * fuzzy_matches)
        elif fuzzy_matches > 0:
            return min(0.7, 0.2 * fuzzy_matches)
        
        return 0.0
    
    def _extract_entities(self, raw_text: str, normalized: str, 
                         intent: Intent, context: Dict[str, Any]) -> List[Entity]:
        """Extract entities from text based on intent."""
        entities = []
        
        # Extract title (for create operations)
        if intent in [Intent.CREATE_BLUEPRINT, Intent.CREATE_WORKPIECE]:
            title = self._extract_title(raw_text, intent)
            if title:
                entities.append(Entity('title', title, 0.9))
        
        # Extract deadline
        deadline = self._extract_deadline(normalized)
        if deadline:
            entities.append(Entity('deadline', deadline, 0.8))
        
        # Extract effort
        effort = self._extract_effort(normalized)
        if effort:
            entities.append(Entity('effort', effort, 0.7))
        
        # Extract priority
        priority = self._extract_priority(normalized)
        if priority:
            entities.append(Entity('priority', priority, 0.8))
        
        # Extract target (for complete/update/delete operations)
        if intent in [Intent.COMPLETE_WORKPIECE, Intent.UPDATE_ITEM, Intent.DELETE_ITEM]:
            target = self._extract_target(raw_text, normalized)
            if target:
                entities.append(Entity('target', target, 0.7))
        
        return entities
    
    def _extract_title(self, raw_text: str, intent: Intent) -> Optional[str]:
        """Extract title from text intelligently."""
        # Common patterns for title extraction
        patterns = [
            r'(?:for|called|named|about|regarding)\s+["\']?([^"\']+)["\']?',
            r'(?:create|make|add|new|start|build)\s+(?:a\s+)?(?:blueprint|workpiece|task|goal|project)\s+(?:for|about|called|named)\s+(.+)',
            r'(?:create|make|add|new|start|build)\s+(?:a\s+)?(?:blueprint|workpiece|task|goal|project)\s+(.+)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, raw_text, re.IGNORECASE)
            if match:
                title = match.group(1).strip()
                # Clean up title
                title = re.sub(r'\s+(with|that|which|having|due|by|before|after).*$', '', title, flags=re.IGNORECASE)
                title = title.rstrip('.,!?;:')
                if title:
                    return ' '.join(word.capitalize() for word in title.split())
        
        # Fallback: Try to extract noun phrases
        # Simple heuristic: take words after action verbs
        words = raw_text.split()
        for i, word in enumerate(words):
            if word.lower() in self.create_synonyms:
                # Get remaining words
                remaining = ' '.join(words[i+1:])
                # Remove stop words at beginning
                remaining = re.sub(r'^(a|an|the|some|my|our|for|about|to)\s+', '', remaining, flags=re.IGNORECASE)
                if remaining:
                    return ' '.join(word.capitalize() for word in remaining.split()[:8])  # Limit length
        
        return None
    
    def _extract_deadline(self, normalized: str) -> Optional[datetime]:
        """Extract deadline from text."""
        current_time = datetime.now(timezone.utc)
        
        # Try each pattern
        for pattern, default_days in self.deadline_patterns:
            match = re.search(pattern, normalized, re.IGNORECASE)
            if match:
                if default_days is not None:
                    # Fixed offset
                    return current_time + timedelta(days=default_days)
                elif 'day' in pattern:
                    # Extract number of days
                    num = int(match.group(2))
                    return current_time + timedelta(days=num)
                elif 'week' in pattern:
                    # Extract number of weeks
                    num = int(match.group(2))
                    return current_time + timedelta(weeks=num)
                elif 'month' in pattern:
                    # Extract number of months (approximate)
                    num = int(match.group(2))
                    return current_time + timedelta(days=num * 30)
                elif 'end of' in pattern and 'week' in pattern:
                    # End of current week (Sunday)
                    days_until_sunday = (6 - current_time.weekday()) % 7
                    return current_time + timedelta(days=days_until_sunday)
                elif 'end of' in pattern and 'month' in pattern:
                    # End of current month
                    next_month = current_time.replace(day=28) + timedelta(days=4)
                    return next_month - timedelta(days=next_month.day)
        
        # Default: 1 week from now if no deadline specified
        return None
    
    def _extract_effort(self, normalized: str) -> Optional[float]:
        """Extract effort estimate in hours."""
        for pattern in self.effort_patterns:
            match = re.search(pattern, normalized, re.IGNORECASE)
            if match:
                if match.group(0) in ['quick', 'fast', 'short']:
                    return 1.0
                elif match.group(0) in ['long', 'extensive', 'major', 'large']:
                    return 8.0
                else:
                    # Extract number
                    num = float(match.group(1))
                    if 'minute' in match.group(0) or 'min' in match.group(0):
                        return num / 60.0  # Convert minutes to hours
                    return num
        
        return None
    
    def _extract_priority(self, normalized: str) -> Optional[str]:
        """Extract priority level."""
        if any(word in normalized for word in self.high_priority_words):
            return 'HIGH'
        elif any(word in normalized for word in self.low_priority_words):
            return 'LOW'
        elif any(word in normalized for word in ['medium', 'moderate', 'normal']):
            return 'MEDIUM'
        
        return None
    
    def _extract_target(self, raw_text: str, normalized: str) -> Optional[str]:
        """Extract target item identifier (title/ID fragment)."""
        # Look for quoted strings
        quoted = re.findall(r'["\']([^"\']+)["\']', raw_text)
        if quoted:
            return quoted[0]
        
        # Look for words after action verbs
        action_words = self.complete_synonyms | self.delete_synonyms | self.update_synonyms
        words = normalized.split()
        for i, word in enumerate(words):
            if word in action_words and i + 1 < len(words):
                # Get remaining words (skip articles)
                remaining = ' '.join(words[i+1:])
                remaining = re.sub(r'^(the|a|an|my|this|that)\s+', '', remaining)
                if remaining:
                    return remaining
        
        return None
    
    def get_conversation_summary(self, last_n: int = 5) -> str:
        """Get summary of recent conversation."""
        recent = self.conversation_history[-last_n:]
        return ' | '.join(recent)
