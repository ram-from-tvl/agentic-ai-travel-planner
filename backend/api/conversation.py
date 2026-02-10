"""
Conversation and Session Management.
Handles conversation history, session state, and memory.
"""

import uuid
from datetime import datetime, timedelta
from typing import Optional
from collections import OrderedDict
import threading

from .schemas import (
    Message, MessageRole, Conversation, ConversationStatus,
    ConversationSummary, AgentType
)
from .config import settings


class ConversationManager:
    """
    Manages conversations and their history.
    Thread-safe implementation with automatic cleanup.
    """
    
    def __init__(self, max_conversations: int = 1000):
        self._conversations: OrderedDict[str, Conversation] = OrderedDict()
        self._lock = threading.RLock()
        self._max_conversations = max_conversations
    
    def create_conversation(self, metadata: Optional[dict] = None) -> Conversation:
        """Create a new conversation."""
        with self._lock:
            conversation_id = f"conv_{uuid.uuid4().hex[:12]}"
            now = datetime.utcnow()
            
            conversation = Conversation(
                id=conversation_id,
                status=ConversationStatus.ACTIVE,
                created_at=now,
                updated_at=now,
                messages=[],
                metadata=metadata or {}
            )
            
            # Add to conversations
            self._conversations[conversation_id] = conversation
            
            # Cleanup old conversations if over limit
            self._cleanup_if_needed()
            
            return conversation
    
    def get_conversation(self, conversation_id: str) -> Optional[Conversation]:
        """Get a conversation by ID."""
        with self._lock:
            conversation = self._conversations.get(conversation_id)
            if conversation:
                # Check if expired
                if self._is_expired(conversation):
                    conversation.status = ConversationStatus.EXPIRED
            return conversation
    
    def add_message(
        self,
        conversation_id: str,
        role: MessageRole,
        content: str,
        agent: Optional[AgentType] = None,
        metadata: Optional[dict] = None
    ) -> Message:
        """Add a message to a conversation."""
        with self._lock:
            conversation = self._conversations.get(conversation_id)
            if not conversation:
                raise ValueError(f"Conversation {conversation_id} not found")
            
            message_id = f"msg_{uuid.uuid4().hex[:12]}"
            message = Message(
                id=message_id,
                role=role,
                content=content,
                timestamp=datetime.utcnow(),
                agent=agent,
                metadata=metadata
            )
            
            conversation.messages.append(message)
            conversation.updated_at = datetime.utcnow()
            
            # Trim history if too long
            if len(conversation.messages) > settings.MAX_CONVERSATION_HISTORY:
                # Keep system messages and trim from the middle
                conversation.messages = (
                    conversation.messages[:2] +  # Keep first messages
                    conversation.messages[-(settings.MAX_CONVERSATION_HISTORY - 2):]  # Keep recent
                )
            
            # Move to end (most recently used)
            self._conversations.move_to_end(conversation_id)
            
            return message
    
    def get_messages_for_llm(self, conversation_id: str) -> list[dict]:
        """Get messages formatted for LLM context."""
        with self._lock:
            conversation = self._conversations.get(conversation_id)
            if not conversation:
                return []
            
            return [
                {"role": msg.role.value, "content": msg.content}
                for msg in conversation.messages
            ]
    
    def list_conversations(
        self,
        page: int = 1,
        page_size: int = 20,
        status: Optional[ConversationStatus] = None
    ) -> tuple[list[ConversationSummary], int]:
        """List conversations with pagination."""
        with self._lock:
            conversations = list(self._conversations.values())
            
            # Filter by status if specified
            if status:
                conversations = [c for c in conversations if c.status == status]
            
            # Sort by updated_at descending
            conversations.sort(key=lambda c: c.updated_at, reverse=True)
            
            total = len(conversations)
            
            # Paginate
            start = (page - 1) * page_size
            end = start + page_size
            paginated = conversations[start:end]
            
            # Convert to summaries
            summaries = []
            for conv in paginated:
                last_preview = None
                if conv.messages:
                    last_msg = conv.messages[-1]
                    last_preview = last_msg.content[:100] + "..." if len(last_msg.content) > 100 else last_msg.content
                
                summaries.append(ConversationSummary(
                    id=conv.id,
                    status=conv.status,
                    created_at=conv.created_at,
                    updated_at=conv.updated_at,
                    message_count=len(conv.messages),
                    last_message_preview=last_preview
                ))
            
            return summaries, total
    
    def delete_conversation(self, conversation_id: str) -> bool:
        """Delete a conversation."""
        with self._lock:
            if conversation_id in self._conversations:
                del self._conversations[conversation_id]
                return True
            return False
    
    def complete_conversation(self, conversation_id: str) -> bool:
        """Mark a conversation as completed."""
        with self._lock:
            conversation = self._conversations.get(conversation_id)
            if conversation:
                conversation.status = ConversationStatus.COMPLETED
                return True
            return False
    
    def _is_expired(self, conversation: Conversation) -> bool:
        """Check if a conversation has expired."""
        timeout = timedelta(minutes=settings.SESSION_TIMEOUT_MINUTES)
        return datetime.utcnow() - conversation.updated_at > timeout
    
    def _cleanup_if_needed(self):
        """Remove oldest conversations if over limit."""
        while len(self._conversations) > self._max_conversations:
            # Remove oldest (first item in OrderedDict)
            self._conversations.popitem(last=False)
    
    def cleanup_expired(self) -> int:
        """Clean up expired conversations. Returns count of cleaned."""
        with self._lock:
            expired_ids = [
                cid for cid, conv in self._conversations.items()
                if self._is_expired(conv)
            ]
            for cid in expired_ids:
                del self._conversations[cid]
            return len(expired_ids)


# Global conversation manager instance
conversation_manager = ConversationManager()
