"""
聊天服务修复脚本

本脚本用于生成完整的聊天服务模块 (chat_service.py)，包含意图分类和对话管理功能。
主要功能：
1. 定义 IntentClassifier 类 - 用于识别用户消息中的意图类型
2. 定义 ChatService 类 - 提供对话的创建、查询、删除和消息处理等功能

使用方法：
    直接运行此脚本，将在 backend/app/services/ 目录下生成 chat_service.py 文件
"""

import os

# 切换到项目后端目录，确保文件写入正确的位置
os.chdir('e:/dev/trae_projects/DAToolkit/backend')

# 聊天服务模块的完整代码内容
chat_service = '''"""
聊天服务模块 (Chat Service)

本模块提供智能对话系统的核心功能，包括：
- 意图识别：分析用户输入，识别其意图类型（趋势分析、对比分析等）
- 对话管理：创建、查询、删除对话会话
- 消息处理：存储用户消息，生成智能回复

主要类：
    IntentClassifier: 意图分类器，基于关键词匹配识别用户意图
    ChatService: 聊天服务类，提供对话和消息的完整生命周期管理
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
    
    通过关键词匹配的方式识别用户消息中的意图类型。
    支持中英双语关键词，可识别趋势分析、对比分析、分布统计、概览和问候等意图。
    
    属性:
        INTENT_KEYWORDS (dict): 意图类型与关键词列表的映射字典
    """

    # 定义意图类型与对应的关键词列表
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
        对输入文本进行意图分类
        
        参数:
            text (str): 用户输入的文本内容
            
        返回值:
            Dict[str, Any]: 包含意图类型和置信度的字典
                - intent (str): 识别出的意图类型，如 "trend", "greeting" 等
                - confidence (float): 置信度分数，范围 0.0-1.0
                
        示例:
            >>> IntentClassifier.classify("分析一下销售趋势")
            {'intent': 'trend', 'confidence': 0.75}
        """
        intent = "unknown"  # 默认意图为未知
        confidence = 0.5     # 默认置信度为 0.5
        text_lower = text.lower()  # 转换为小写以支持不区分大小写的匹配

        # 遍历所有意图类型及其关键词列表
        for intent_type, keywords in IntentClassifier.INTENT_KEYWORDS.items():
            for keyword in keywords:
                # 检查关键词是否出现在文本中
                if keyword in text_lower:
                    intent = intent_type
                    confidence = 0.75  # 匹配成功时设置置信度为 0.75
                    break  # 找到匹配后跳出内层循环

        return {"intent": intent, "confidence": confidence}


class ChatService:
    """
    聊天服务类
    
    提供对话和消息的完整管理功能，包括创建、查询、删除对话，
    以及处理用户消息、生成智能回复等功能。
    
    所有方法均为静态方法，无需实例化即可调用。
    """

    @staticmethod
    def get_conversation_by_id(db: Session, conversation_id: str) -> Optional[ChatConversation]:
        """
        根据ID获取单个对话会话
        
        参数:
            db (Session): 数据库会话对象
            conversation_id (str): 对话的唯一标识符
            
        返回值:
            Optional[ChatConversation]: 对话对象，如果不存在则返回 None
        """
        return db.query(ChatConversation).filter(ChatConversation.id == conversation_id).first()

    @staticmethod
    def get_conversations_by_user(db: Session, user_id: str, skip: int = 0, limit: int = 100) -> List[ChatConversation]:
        """
        获取指定用户的所有对话会话列表
        
        参数:
            db (Session): 数据库会话对象
            user_id (str): 用户的唯一标识符
            skip (int, optional): 跳过的记录数，用于分页，默认为 0
            limit (int, optional): 返回的最大记录数，默认为 100
            
        返回值:
            List[ChatConversation]: 对话对象列表，按更新时间降序排列
        """
        return db.query(ChatConversation).filter(ChatConversation.user_id == user_id).order_by(
            ChatConversation.updated_at.desc()  # 按更新时间降序排列
        ).offset(skip).limit(limit).all()

    @staticmethod
    def create_conversation(db: Session, conv_data: ConversationCreate, user_id: str) -> ChatConversation:
        """
        创建新的对话会话
        
        参数:
            db (Session): 数据库会话对象
            conv_data (ConversationCreate): 对话创建数据，包含项目ID、标题等信息
            user_id (str): 创建对话的用户ID
            
        返回值:
            ChatConversation: 新创建的对话对象
        """
        # 获取上下文信息，如果没有则使用空字典
        context = getattr(conv_data, 'context', None) or {}
        # 创建对话对象
        conv = ChatConversation(
            project_id=conv_data.project_id,
            user_id=user_id,
            title=conv_data.title,
            context=context
        )
        # 保存到数据库
        db.add(conv)
        db.commit()
        db.refresh(conv)  # 刷新以获取数据库生成的字段（如ID、时间戳）
        return conv

    @staticmethod
    def add_message(db: Session, conversation_id: str, role: str, content: str, msg_metadata: dict = None) -> ChatMessage:
        """
        向指定对话添加消息
        
        参数:
            db (Session): 数据库会话对象
            conversation_id (str): 对话的唯一标识符
            role (str): 消息发送者角色，如 "user"（用户）或 "assistant"（助手）
            content (str): 消息内容
            msg_metadata (dict, optional): 消息的元数据，默认为空字典
            
        返回值:
            ChatMessage: 新创建的消息对象
        """
        message = ChatMessage(
            conversation_id=conversation_id,
            role=role,
            content=content,
            msg_metadata=msg_metadata or {}  # 如果没有提供元数据，使用空字典
        )
        db.add(message)
        db.commit()
        db.refresh(message)
        return message

    @staticmethod
    def get_messages(db: Session, conversation_id: str, skip: int = 0, limit: int = 100) -> List[ChatMessage]:
        """
        获取指定对话的所有消息列表
        
        参数:
            db (Session): 数据库会话对象
            conversation_id (str): 对话的唯一标识符
            skip (int, optional): 跳过的记录数，用于分页，默认为 0
            limit (int, optional): 返回的最大记录数，默认为 100
            
        返回值:
            List[ChatMessage]: 消息对象列表，按创建时间升序排列
        """
        return db.query(ChatMessage).filter(ChatMessage.conversation_id == conversation_id).order_by(
            ChatMessage.created_at  # 按创建时间升序排列
        ).offset(skip).limit(limit).all()

    @staticmethod
    def process_message(db: Session, user_id: str, msg_data: ChatMessageCreate) -> Dict[str, Any]:
        """
        处理用户发送的消息
        
        这是核心的消息处理方法，流程包括：
        1. 如果没有指定对话ID，则创建新对话
        2. 验证用户是否有权限访问该对话
        3. 保存用户消息到数据库
        4. 识别用户意图
        5. 生成智能回复
        6. 保存助手回复到数据库
        
        参数:
            db (Session): 数据库会话对象
            user_id (str): 发送消息的用户的唯一标识符
            msg_data (ChatMessageCreate): 消息创建数据，包含内容、对话ID等信息
            
        返回值:
            Dict[str, Any]: 包含处理结果的字典
                - conversation_id (str): 对话ID
                - message_id (str): 消息ID（当前为空字符串）
                - content (str): 助手回复内容
                - actions (list): 可执行的操作列表
                - data_references (list): 数据引用列表
                
        异常:
            ValueError: 当对话不存在或用户无权访问时抛出
        """
        conversation_id = msg_data.conversation_id
        
        # 如果没有提供对话ID，则创建新对话
        if not conversation_id:
            # 使用消息内容的前50个字符作为对话标题
            conv_data = ConversationCreate(
                project_id=msg_data.project_id,
                title=msg_data.content[:50] if msg_data.content else "新对话"
            )
            conversation = ChatService.create_conversation(db, conv_data, user_id)
            conversation_id = conversation.id
        else:
            # 验证对话存在且用户有权限访问
            conversation = ChatService.get_conversation_by_id(db, conversation_id)
            if not conversation or conversation.user_id != user_id:
                raise ValueError("Conversation not found")

        # 保存用户消息到数据库
        ChatService.add_message(db, conversation_id, "user", msg_data.content)
        
        # 识别用户意图
        intent_result = IntentClassifier.classify(msg_data.content)
        
        # 根据意图生成回复
        response_data = ChatService._generate_response(msg_data.content, intent_result)
        
        # 保存助手回复到数据库
        ChatService.add_message(db, conversation_id, "assistant", response_data["content"], response_data.get("metadata", {}))

        # 返回处理结果
        return {
            "conversation_id": conversation_id,
            "message_id": "",
            "content": response_data["content"],
            "actions": response_data.get("actions", []),
            "data_references": response_data.get("data_references", [])
        }

    @staticmethod
    def _generate_response(content: str, intent_result: Dict[str, Any]) -> Dict[str, Any]:
        """
        根据用户意图生成智能回复
        
        这是一个内部方法，根据识别出的意图类型返回相应的回复内容和建议操作。
        
        参数:
            content (str): 用户的原始输入内容
            intent_result (Dict[str, Any]): 意图分类结果，包含 intent 和 confidence
            
        返回值:
            Dict[str, Any]: 回复数据字典
                - content (str): 回复的文本内容（支持HTML格式）
                - actions (list, optional): 建议的操作按钮列表
                - metadata (dict, optional): 额外的元数据
                - data_references (list, optional): 数据引用列表
        """
        # 从意图结果中获取意图类型，默认为 unknown
        intent = intent_result.get("intent", "unknown")

        # 定义不同意图类型的回复模板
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

        # 如果意图类型有预定义的回复，则返回对应回复
        if intent in responses:
            return responses[intent]

        # 对于未知意图，返回通用回复
        return {
            "content": f"我理解你想做「{content}」分析。上传数据文件后我会帮你处理！",
            "actions": [{"label": "开始分析", "action": "start_analysis"}]
        }

    @staticmethod
    def delete_conversation(db: Session, conversation_id: str) -> bool:
        """
        删除指定的对话会话
        
        删除对话时会级联删除该对话下的所有消息。
        
        参数:
            db (Session): 数据库会话对象
            conversation_id (str): 要删除的对话的唯一标识符
            
        返回值:
            bool: 删除成功返回 True，对话不存在返回 False
        """
        conv = ChatService.get_conversation_by_id(db, conversation_id)
        if conv:
            db.delete(conv)  # 删除对话对象（级联删除关联的消息）
            db.commit()
            return True
        return False
'''

# 将聊天服务代码写入文件
with open('app/services/chat_service.py', 'w', encoding='utf-8') as f:
    f.write(chat_service)

# 输出完成提示
print('app/services/chat_service.py fixed!')
