"""
Chat API
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.chat import ChatMessageCreate, ChatMessageResponse, ConversationCreate, ConversationResponse
from app.schemas.common import SuccessResponse
from app.services.chat_service import ChatService
from app.models.user import User
from app.api.deps import get_current_user

router = APIRouter(prefix="/chat", tags=["Chat"])


@router.get("/conversations", response_model=SuccessResponse)
def list_conversations(
        skip: int = 0,
        limit: int = 100,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """List Conversations"""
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
    """Get Conversation with Messages"""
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


@router.post("/conversations", response_model=SuccessResponse)
def create_conversation(
        conv_data: ConversationCreate,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """Create Conversation"""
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
    """Send Chat Message"""
    try:
        response = ChatService.process_message(db, current_user.id, msg_data)
        return SuccessResponse(data=response)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/conversations/{conversation_id}", response_model=SuccessResponse)
def delete_conversation(
        conversation_id: str,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """Delete Conversation"""
    conversation = ChatService.get_conversation_by_id(db, conversation_id)
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")

    if conversation.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    ChatService.delete_conversation(db, conversation_id)
    return SuccessResponse(message="Conversation deleted successfully")
