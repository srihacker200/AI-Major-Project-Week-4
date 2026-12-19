from pydantic import BaseModel, EmailStr, Field


class Credentials(BaseModel):
    email: EmailStr
    password: str = Field(min_length=12, max_length=128)


class ConversationCreate(BaseModel):
    title: str = Field(default="New conversation", min_length=1, max_length=200)
    document_ids: list[str] = Field(default_factory=list, max_length=20)


class ChatRequest(BaseModel):
    conversation_id: str
    question: str = Field(min_length=1, max_length=8000)
