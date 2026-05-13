"""
AI 对话 API 模块 (v1)

提供智能对话相关的 REST 接口：
- 获取会话列表
- 获取会话详情及消息
- 创建会话
- 发送消息
- 删除会话
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.chat import ChatMessageCreate, ChatMessageResponse, ConversationCreate, ConversationResponse
from app.schemas.common import SuccessResponse
from app.services.chat_service import ChatService
from app.models.user import User
from app.api.deps import get_current_user

router = APIRouter()


@router.get("/conversations", response_model=SuccessResponse, summary="获取会话列表")
def list_conversations(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取当前用户的会话列表
    
    - **skip**: 分页偏移量，默认 0
    - **limit**: 每页最大数量，默认 100
    """
    conversations = ChatService.get_conversations_by_user(db, current_user.id, skip, limit)
    return SuccessResponse(
        data={
            "items": [ConversationResponse.model_validate(c).model_dump() for c in conversations],
            "total": len(conversations)
        }
    )


@router.get("/conversations/{conversation_id}", response_model=SuccessResponse, summary="获取会话详情")
def get_conversation(
    conversation_id: str,
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取指定会话详情及其消息记录
    
    - **conversation_id**: 会话ID
    - **skip**: 消息分页偏移量，默认 0
    - **limit**: 消息每页最大数量，默认 100
    """
    conversation = ChatService.get_conversation_by_id(db, conversation_id)
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")

    if conversation.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    messages = ChatService.get_messages(db, conversation_id, skip, limit)

    return SuccessResponse(data={
        "conversation": ConversationResponse.model_validate(conversation).model_dump(),
        "messages": [
            {
                "role": m.role,
                "content": m.content,
                "created_at": m.created_at
            }
            for m in messages
        ]
    })


@router.post("/conversations", response_model=SuccessResponse, summary="创建会话")
def create_conversation(
    conv_data: ConversationCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    创建新会话
    
    - **title**: 会话标题（可选）
    - **project_id**: 关联项目ID（可选）
    """
    conversation = ChatService.create_conversation(db, conv_data, current_user.id)
    return SuccessResponse(
        message="Conversation created successfully",
        data=ConversationResponse.model_validate(conversation).model_dump()
    )


@router.post("/messages", response_model=SuccessResponse, summary="发送消息")
def send_message(
    msg_data: ChatMessageCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    发送消息并获取 AI 回复
    
    - **conversation_id**: 会话ID（必填）
    - **content**: 消息内容（必填）
    """
    try:
        response = ChatService.process_message(db, current_user.id, msg_data)
        return SuccessResponse(data=response)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/conversations/{conversation_id}", response_model=SuccessResponse, summary="删除会话")
def delete_conversation(
    conversation_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    删除指定会话
    
    - **conversation_id**: 会话ID
    """
    conversation = ChatService.get_conversation_by_id(db, conversation_id)
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")

    if conversation.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    ChatService.delete_conversation(db, conversation_id)
    return SuccessResponse(message="Conversation deleted successfully")
