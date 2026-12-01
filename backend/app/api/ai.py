import json

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.responses import StreamingResponse

from app.common.response import Response
from app.database import get_db
from app.dependencies.auth import get_current_user
from app.models.user import User
from app.schemas.ai import ChatMessage, ChatRequest
from app.services import ai_service, agent_service

router = APIRouter(prefix="/ai",tags=["AI相关的api"])


@router.post("/chat")
async def chat(data: ChatRequest,db:AsyncSession=Depends(get_db),current_user: User = Depends(get_current_user)):
    content = await agent_service.run_agent(db,current_user,data)
    return (Response.success(data=ChatMessage(role="assistant",content=content)))

@router.post("/chat/stream")
async def chat_stream(data: ChatRequest,db:AsyncSession=Depends(get_db),current_user: User = Depends(get_current_user)):

    async def event_gen():
        async for event in agent_service.stream_agent(db,current_user,data):
            yield f"data:{json.dumps(event,ensure_ascii=False)}\n\n"

    return StreamingResponse(event_gen(), media_type="text/event-stream",#告诉浏览器这是sse流
                             headers={"Cache-Control": "no-cache", "Connection": "keep-alive",
                                      "X-Accel-Buffering": "no", #Ngin避免整段文本吐出去
                                      })
