"""
Short-term Memory — Conversation buffer for ReAct loop
"""

from typing import List, Optional
from langchain_core.messages import BaseMessage
from langchain.memory import ConversationBufferMemory


class ShortTermMemory:
    """Wrapper around LangChain's ConversationBufferMemory"""
    
    def __init__(self, max_messages: int = 50):
        self.memory = ConversationBufferMemory(
            memory_key="chat_history",
            return_messages=True,
            max_len=max_messages,
        )
    
    def add_message(self, message: BaseMessage):
        """Add a message to memory"""
        self.memory.chat_memory.add_message(message)
    
    def add_user_message(self, content: str):
        from langchain_core.messages import HumanMessage
        self.add_message(HumanMessage(content=content))
    
    def add_ai_message(self, content: str):
        from langchain_core.messages import AIMessage
        self.add_message(AIMessage(content=content))
    
    def get_messages(self) -> List[BaseMessage]:
        return self.memory.chat_memory.messages
    
    def clear(self):
        self.memory.clear()
    
    def __len__(self) -> int:
        return len(self.memory.chat_memory.messages)