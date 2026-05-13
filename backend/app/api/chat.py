"""
智能对话 API（Chat API）

本模块提供智能对话相关的 REST 接口，支持会话管理和消息收发。
用户可以创建对话会话、发送消息并获取 AI 回复，以及管理历史会话。
所有接口均以 /chat 为路由前缀，且需要用户认证。

接口列表：
- GET    /chat/conversations              - 获取当前用户的会话列表
- GET    /chat/conversations/{id}         - 获取指定会话详情及其消息记录
- POST   /chat/conversations              - 创建新会话
- POST   /chat/messages                   - 发送消息并获取 AI 回复
- DELETE /chat/conversations/{id}         - 删除指定会话
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.chat import ChatMessageCreate, ChatMessageResponse, ConversationCreate, ConversationResponse
from app.schemas.common import SuccessResponse
from app.services.chat_service import ChatService
from app.models.user import User
from app.api.deps import get_current_user

# 创建对话路由器，所有路由以 /chat 为前缀，标签为 "Chat"
router = APIRouter(prefix="/chat", tags=["Chat"])


@router.get("/conversations", response_model=SuccessResponse)
def list_conversations(
        skip: int = 0,
        limit: int = 100,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """
    获取当前用户的会话列表

    HTTP 方法: GET
    路径: /chat/conversations
    查询参数:
        - skip: int  - 分页偏移量，默认 0
        - limit: int - 每页最大数量，默认 100
    返回值:
        - SuccessResponse 包含 data（items: 会话列表, total: 总数）
    依赖:
        - 需要有效的访问令牌
    """
    # 查询当前用户的所有会话，支持分页
    conversations = ChatService.get_conversations_by_user(db, current_user.id, skip, limit)
    return SuccessResponse(
        data={
            "items": [ConversationResponse.model_validate(c).model_dump() for c in conversations],
            "total": len(conversations)
        }
    )


@router.get("/conversations/{conversation_id}", response_model=SuccessResponse)
def get_conversation(
        conversation_id: str,
        skip: int = 0,
        limit: int = 100,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """
    获取指定会话详情及其消息记录

    HTTP 方法: GET
    路径: /chat/conversations/{conversation_id}
    路径参数:
        - conversation_id: str - 会话ID
    查询参数:
        - skip: int  - 消息分页偏移量，默认 0
        - limit: int - 消息每页最大数量，默认 100
    返回值:
        - SuccessResponse 包含 data（conversation: 会话详情, messages: 消息列表）
            - 每条消息包含 role（角色）、content（内容）、created_at（创建时间）
    异常:
        - 404: 会话不存在
        - 403: 无权访问该会话
    依赖:
        - 需要有效的访问令牌
    """
    # 根据ID查询会话
    conversation = ChatService.get_conversation_by_id(db, conversation_id)
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")

    # 验证当前用户是否为会话所有者
    if conversation.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    # 获取该会话的消息记录
    messages = ChatService.get_messages(db, conversation_id, skip, limit)

    return SuccessResponse(data={
        "conversation": ConversationResponse.model_validate(conversation).model_dump(),
        "messages": [
            {
                "role": m.role,           # 消息角色（user/assistant/system）
                "content": m.content,     # 消息内容
                "created_at": m.created_at  # 消息创建时间
            }
            for m in messages
        ]
    })


@router.post("/conversations", response_model=SuccessResponse)
def create_conversation(
        conv_data: ConversationCreate,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """
    创建新会话

    HTTP 方法: POST
    路径: /chat/conversations
    请求体参数（ConversationCreate）:
        - title: str       - 会话标题（可选）
        - project_id: str  - 关联项目ID（可选）
    返回值:
        - SuccessResponse 包含 message 和 data（会话详情 ConversationResponse）
    依赖:
        - 需要有效的访问令牌
    """
    # 创建会话并关联到当前用户
    conversation = ChatService.create_conversation(db, conv_data, current_user.id)
    return SuccessResponse(
        message="Conversation created successfully",
        data=ConversationResponse.model_validate(conversation).model_dump()
    )


@router.post("/messages", response_model=SuccessResponse)
def send_message(
        msg_data: ChatMessageCreate,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """
    发送消息并获取 AI 回复

    HTTP 方法: POST
    路径: /chat/messages
    请求体参数（ChatMessageCreate）:
        - conversation_id: str - 会话ID（必填）
        - content: str        - 消息内容（必填）
    返回值:
        - SuccessResponse 包含 data（AI 回复信息）
    异常:
        - 400: 请求参数错误（如会话不存在等）
    说明:
        - 消息发送后，系统会自动调用 ChatService 处理消息并生成 AI 回复
    依赖:
        - 需要有效的访问令牌
    """
    try:
        # 处理用户消息并生成 AI 回复
        response = ChatService.process_message(db, current_user.id, msg_data)
        return SuccessResponse(data=response)
    except ValueError as e:
        # 捕获业务逻辑错误（如无效的会话ID等）
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/conversations/{conversation_id}", response_model=SuccessResponse)
def delete_conversation(
        conversation_id: str,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """
    删除指定会话

    HTTP 方法: DELETE
    路径: /chat/conversations/{conversation_id}
    路径参数:
        - conversation_id: str - 会话ID
    返回值:
        - SuccessResponse 包含 message
    异常:
        - 404: 会话不存在
        - 403: 无权删除该会话
    依赖:
        - 需要有效的访问令牌
    """
    # 查询会话并验证权限
    conversation = ChatService.get_conversation_by_id(db, conversation_id)
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")

    if conversation.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    # 删除会话及其所有关联消息
    ChatService.delete_conversation(db, conversation_id)
    return SuccessResponse(message="Conversation deleted successfully")
