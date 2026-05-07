import os

os.chdir('e:/dev/trae_projects/DAToolkit/backend')

chat_service = '''"""
Chat Service
"""

from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from app.models.chat import ChatConversation, ChatMessage
from app.schemas.chat import ChatMessageCreate, ConversationCreate
from datetime import datetime
import re


class IntentClassifier:
    """Simple Intent Classifier"""

    INTENT_KEYWORDS = {
        "trend": ["趋势", "trend", "变化", "增长", "减少", "分析"],
        "comparison": ["对比", "比较", "comparison", "差异"],
        "distribution": ["分布", "distribution", "统计"],
        "overview": ["概览", "overview", "summary"],
        "greeting": ["你好", "hello", "hi", "嗨"]
    }

    @staticmethod
    def classify(text: str) -> Dict[str, Any]:
        intent = "unknown"
        confidence = 0.5
        text_lower = text.lower()

        for intent_type, keywords in IntentClassifier.INTENT_KEYWORDS.items():
            for keyword in keywords:
                if keyword in text_lower:
                    intent = intent_type
                    confidence = 0.75
                    break

        return {"intent": intent, "confidence": confidence}


class ChatService:
    """Chat Service"""

    @staticmethod
    def get_conversation_by_id(db: Session, conversation_id: str) -> Optional[ChatConversation]:
        return db.query(ChatConversation).filter(ChatConversation.id == conversation_id).first()

    @staticmethod
    def get_conversations_by_user(db: Session, user_id: str, skip: int = 0, limit: int = 100) -> List[ChatConversation]:
        return db.query(ChatConversation).filter(ChatConversation.user_id == user_id).order_by(
            ChatConversation.updated_at.desc()
        ).offset(skip).limit(limit).all()

    @staticmethod
    def create_conversation(db: Session, conv_data: ConversationCreate, user_id: str) -> ChatConversation:
        context = getattr(conv_data, 'context', None) or {}
        conv = ChatConversation(
            project_id=conv_data.project_id,
            user_id=user_id,
            title=conv_data.title,
            context=context
        )
        db.add(conv)
        db.commit()
        db.refresh(conv)
        return conv

    @staticmethod
    def add_message(db: Session, conversation_id: str, role: str, content: str, msg_metadata: dict = None) -> ChatMessage:
        message = ChatMessage(
            conversation_id=conversation_id,
            role=role,
            content=content,
            msg_metadata=msg_metadata or {}
        )
        db.add(message)
        db.commit()
        db.refresh(message)
        return message

    @staticmethod
    def get_messages(db: Session, conversation_id: str, skip: int = 0, limit: int = 100) -> List[ChatMessage]:
        return db.query(ChatMessage).filter(ChatMessage.conversation_id == conversation_id).order_by(
            ChatMessage.created_at
        ).offset(skip).limit(limit).all()

    @staticmethod
    def process_message(db: Session, user_id: str, msg_data: ChatMessageCreate) -> Dict[str, Any]:
        conversation_id = msg_data.conversation_id
        if not conversation_id:
            conv_data = ConversationCreate(
                project_id=msg_data.project_id,
                title=msg_data.content[:50] if msg_data.content else "新对话"
            )
            conversation = ChatService.create_conversation(db, conv_data, user_id)
            conversation_id = conversation.id
        else:
            conversation = ChatService.get_conversation_by_id(db, conversation_id)
            if not conversation or conversation.user_id != user_id:
                raise ValueError("Conversation not found")

        ChatService.add_message(db, conversation_id, "user", msg_data.content)
        intent_result = IntentClassifier.classify(msg_data.content)
        response_data = ChatService._generate_response(msg_data.content, intent_result)
        ChatService.add_message(db, conversation_id, "assistant", response_data["content"], response_data.get("metadata", {}))

        return {
            "conversation_id": conversation_id,
            "message_id": "",
            "content": response_data["content"],
            "actions": response_data.get("actions", []),
            "data_references": response_data.get("data_references", [])
        }

    @staticmethod
    def _generate_response(content: str, intent_result: Dict[str, Any]) -> Dict[str, Any]:
        intent = intent_result.get("intent", "unknown")

        responses = {
            "greeting": {
                "content": "你好！我是DataMind智能数据分析助手。<br><br>我可以帮你：<br>• 分析数据<br>• 创建图表<br>• 生成报告<br><br>请上传数据或直接告诉我你的需求！",
                "actions": [
                    {"label": "开始分析", "action": "start_analysis"}
                ]
            },
            "overview": {
                "content": "好的！我来帮你查看数据概览。上传数据后我会自动分析关键信息。",
                "actions": []
            },
            "trend": {
                "content": "我来帮你分析趋势！让我看看数据随时间的变化...",
                "actions": [{"label": "创建趋势图", "action": "create_chart"}]
            },
            "comparison": {
                "content": "对比分析是很好的方法！我可以帮你比较不同维度的数据。",
                "actions": []
            }
        }

        if intent in responses:
            return responses[intent]

        return {
            "content": f"我理解你想做「{content}」分析。上传数据文件后我会帮你处理！",
            "actions": [{"label": "开始分析", "action": "start_analysis"}]
        }

    @staticmethod
    def delete_conversation(db: Session, conversation_id: str) -> bool:
        conv = ChatService.get_conversation_by_id(db, conversation_id)
        if conv:
            db.delete(conv)
            db.commit()
            return True
        return False
'''

with open('app/services/chat_service.py', 'w', encoding='utf-8') as f:
    f.write(chat_service)

print('app/services/chat_service.py fixed!')