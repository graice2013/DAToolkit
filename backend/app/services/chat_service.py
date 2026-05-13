"""
智能对话服务模块（Chat Service）

本模块提供了智能对话相关的业务逻辑，包括：
    - 对话管理（创建、查询、删除对话）
    - 消息管理（添加消息、查询消息历史）
    - 意图识别（基于关键词的简单意图分类器）
    - 响应生成（根据意图生成对应的回复内容和操作建议）

依赖：
    - SQLAlchemy ORM 用于数据库操作
    - app.models.chat.ChatConversation 对话数据模型
    - app.models.chat.ChatMessage 消息数据模型
    - app.schemas.chat 对话相关的 Pydantic 模式
"""

from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from app.models.chat import ChatConversation, ChatMessage
from app.schemas.chat import ChatMessageCreate, ConversationCreate
from datetime import datetime
import re


class IntentClassifier:
    """
    意图分类器

    基于关键词匹配的简单意图识别器，用于理解用户输入的分析需求。
    支持识别以下意图类型：
        - trend: 趋势分析
        - comparison: 对比分析
        - distribution: 分布分析
        - overview: 数据概览
        - greeting: 问候语
    """

    # 意图类型与关键词的映射表
    INTENT_KEYWORDS = {
        "trend": ["趋势", "trend", "变化", "增长", "减少", "分析"],
        "comparison": ["对比", "比较", "comparison", "差异"],
        "distribution": ["分布", "distribution", "统计"],
        "overview": ["概览", "overview", "summary"],
        "greeting": ["你好", "hello", "hi", "嗨"]
    }

    @staticmethod
    def classify(text: str) -> Dict[str, Any]:
        """
        对用户输入文本进行意图分类。

        遍历预定义的关键词映射表，匹配用户文本中包含的关键词，
        返回识别到的意图类型和置信度。

        Args:
            text: 用户输入的文本消息。

        Returns:
            意图分类结果字典，包含：
                - intent (str): 识别到的意图类型，默认为 "unknown"。
                - confidence (float): 置信度分数，匹配到关键词为 0.75，否则为 0.5。

        Raises:
            无显式异常。
        """
        intent = "unknown"        # 默认意图为未知
        confidence = 0.5          # 默认置信度
        text_lower = text.lower()  # 转为小写以支持不区分大小写匹配

        # 遍历所有意图类型，查找匹配的关键词
        for intent_type, keywords in IntentClassifier.INTENT_KEYWORDS.items():
            for keyword in keywords:
                if keyword in text_lower:
                    intent = intent_type     # 匹配到关键词，更新意图类型
                    confidence = 0.75        # 提升置信度
                    break  # 匹配到第一个关键词即停止

        return {"intent": intent, "confidence": confidence}


class ChatService:
    """
    对话服务类

    提供对话全生命周期管理的静态方法集合，包括对话的创建、查询、删除，
    以及消息的收发和智能响应生成。
    """

    @staticmethod
    def get_conversation_by_id(db: Session, conversation_id: str) -> Optional[ChatConversation]:
        """
        根据对话ID查询对话。

        Args:
            db: SQLAlchemy 数据库会话。
            conversation_id: 对话唯一标识符（UUID字符串）。

        Returns:
            找到的对话对象，若不存在则返回 None。

        Raises:
            无显式异常，数据库错误由 SQLAlchemy 抛出。
        """
        return db.query(ChatConversation).filter(ChatConversation.id == conversation_id).first()

    @staticmethod
    def get_conversations_by_user(db: Session, user_id: str, skip: int = 0, limit: int = 100) -> List[ChatConversation]:
        """
        查询指定用户的对话列表。

        按更新时间倒序排列（最近更新的对话排在前面），支持分页。

        Args:
            db: SQLAlchemy 数据库会话。
            user_id: 用户唯一标识符。
            skip: 跳过的记录数（用于分页偏移），默认为 0。
            limit: 返回的最大记录数，默认为 100。

        Returns:
            该用户的对话列表，按更新时间倒序排列。

        Raises:
            无显式异常，数据库错误由 SQLAlchemy 抛出。
        """
        return db.query(ChatConversation).filter(ChatConversation.user_id == user_id).order_by(
            ChatConversation.updated_at.desc()  # 按更新时间倒序
        ).offset(skip).limit(limit).all()

    @staticmethod
    def create_conversation(db: Session, conv_data: ConversationCreate, user_id: str) -> ChatConversation:
        """
        创建新对话。

        将对话数据写入数据库，并关联到指定用户和项目。

        Args:
            db: SQLAlchemy 数据库会话。
            conv_data: 对话创建数据（Pydantic 模式），包含
                       project_id、title 等字段。
            user_id: 对话所属的用户ID。

        Returns:
            新创建的对话对象（已包含数据库生成的 id 和时间戳）。

        Raises:
            无显式异常，数据库错误由 SQLAlchemy 抛出。
        """
        context = getattr(conv_data, 'context', None) or {}  # 获取上下文信息，默认为空字典
        conv = ChatConversation(
            project_id=conv_data.project_id,
            user_id=user_id,
            title=conv_data.title,
            context=context  # 存储对话上下文（如当前选中的数据集等）
        )
        db.add(conv)
        db.commit()
        db.refresh(conv)
        return conv

    @staticmethod
    def add_message(db: Session, conversation_id: str, role: str, content: str, msg_metadata: dict = None) -> ChatMessage:
        """
        向对话中添加一条消息。

        Args:
            db: SQLAlchemy 数据库会话。
            conversation_id: 所属对话的唯一标识符。
            role: 消息角色，通常为 "user"（用户）或 "assistant"（助手）。
            content: 消息文本内容。
            msg_metadata: 消息元数据字典（可选），用于存储附加信息
                          如关联的分析结果、操作建议等。

        Returns:
            新创建的消息对象。

        Raises:
            无显式异常，数据库错误由 SQLAlchemy 抛出。
        """
        message = ChatMessage(
            conversation_id=conversation_id,
            role=role,
            content=content,
            msg_metadata=msg_metadata or {}  # 默认为空字典
        )
        db.add(message)
        db.commit()
        db.refresh(message)
        return message

    @staticmethod
    def get_messages(db: Session, conversation_id: str, skip: int = 0, limit: int = 100) -> List[ChatMessage]:
        """
        查询对话的消息列表。

        按创建时间正序排列（最早的消息排在前面），支持分页。

        Args:
            db: SQLAlchemy 数据库会话。
            conversation_id: 对话唯一标识符。
            skip: 跳过的记录数（用于分页偏移），默认为 0。
            limit: 返回的最大记录数，默认为 100。

        Returns:
            该对话的消息列表，按创建时间正序排列。

        Raises:
            无显式异常，数据库错误由 SQLAlchemy 抛出。
        """
        return db.query(ChatMessage).filter(ChatMessage.conversation_id == conversation_id).order_by(
            ChatMessage.created_at  # 按创建时间正序
        ).offset(skip).limit(limit).all()

    @staticmethod
    def process_message(db: Session, user_id: str, msg_data: ChatMessageCreate) -> Dict[str, Any]:
        """
        处理用户消息的完整流程。

        这是对话服务的核心方法，执行以下步骤：
        1. 确定或创建对话（若未指定 conversation_id 则自动创建新对话）
        2. 保存用户消息到数据库
        3. 使用意图分类器分析用户意图
        4. 根据意图生成回复内容
        5. 保存助手回复到数据库
        6. 返回回复结果

        Args:
            db: SQLAlchemy 数据库会话。
            user_id: 当前用户的唯一标识符。
            msg_data: 用户消息数据（Pydantic 模式），包含
                      conversation_id（可选）、content、project_id 等字段。

        Returns:
            处理结果字典，包含：
                - conversation_id: 对话ID
                - message_id: 消息ID（当前为空字符串）
                - content: 助手回复内容
                - actions: 操作建议列表
                - data_references: 数据引用列表

        Raises:
            ValueError: 当指定的对话不存在或不属于当前用户时抛出。
        """
        conversation_id = msg_data.conversation_id

        # 若未指定对话ID，则自动创建新对话
        if not conversation_id:
            conv_data = ConversationCreate(
                project_id=msg_data.project_id,
                title=msg_data.content[:50] if msg_data.content else "新对话"  # 取消息前50字符作为标题
            )
            conversation = ChatService.create_conversation(db, conv_data, user_id)
            conversation_id = conversation.id
        else:
            # 验证对话存在且属于当前用户
            conversation = ChatService.get_conversation_by_id(db, conversation_id)
            if not conversation or conversation.user_id != user_id:
                raise ValueError("Conversation not found")

        # 保存用户消息
        ChatService.add_message(db, conversation_id, "user", msg_data.content)

        # 识别用户意图并生成回复
        intent_result = IntentClassifier.classify(msg_data.content)  # 意图分类
        response_data = ChatService._generate_response(msg_data.content, intent_result)  # 生成回复

        # 保存助手回复（附带元数据）
        ChatService.add_message(db, conversation_id, "assistant", response_data["content"], response_data.get("metadata", {}))

        return {
            "conversation_id": conversation_id,
            "message_id": "",
            "content": response_data["content"],
            "actions": response_data.get("actions", []),  # 操作建议（如"创建趋势图"按钮）
            "data_references": response_data.get("data_references", [])  # 数据引用
        }

    @staticmethod
    def _generate_response(content: str, intent_result: Dict[str, Any]) -> Dict[str, Any]:
        """
        根据用户意图生成回复内容。

        内部方法，根据意图分类结果返回预定义的回复模板。
        支持的意图类型及其回复：
            - greeting: 欢迎消息，列出平台功能
            - overview: 数据概览引导
            - trend: 趋势分析引导
            - comparison: 对比分析引导
            - unknown/其他: 通用引导回复

        Args:
            content: 用户原始输入文本。
            intent_result: 意图分类结果字典，包含 intent 和 confidence。

        Returns:
            回复数据字典，包含：
                - content (str): 回复文本内容（支持 HTML 格式）
                - actions (list): 操作建议列表，每个元素包含 label 和 action

        Raises:
            无显式异常。
        """
        intent = intent_result.get("intent", "unknown")

        # 预定义的意图-回复映射表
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

        # 根据意图返回对应的回复模板
        if intent in responses:
            return responses[intent]

        # 未知意图的通用回复
        return {
            "content": f"我理解你想做「{content}」分析。上传数据文件后我会帮你处理！",
            "actions": [{"label": "开始分析", "action": "start_analysis"}]
        }

    @staticmethod
    def delete_conversation(db: Session, conversation_id: str) -> bool:
        """
        删除对话。

        物理删除对话记录（关联的消息也会被级联删除）。

        Args:
            db: SQLAlchemy 数据库会话。
            conversation_id: 要删除的对话唯一标识符。

        Returns:
            删除成功返回 True，对话不存在返回 False。

        Raises:
            无显式异常，数据库错误由 SQLAlchemy 抛出。
        """
        conv = ChatService.get_conversation_by_id(db, conversation_id)
        if conv:
            db.delete(conv)
            db.commit()
            return True
        return False
