from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
import uuid
from typing import Optional

from app.database.connection import get_db
from app.database.models import Feedback

router = APIRouter(prefix='', tags=['Feedback'])

class FeedbackRequest(BaseModel):
    query_id: str
    rating: int
    comment: Optional[str] = None

@router.post("/feedback")
async def submit_feedback(request: FeedbackRequest, session: AsyncSession = Depends(get_db)):
    if not 1 <= request.rating <= 5:
        raise HTTPException(status_code=400, detail="Rating must be between 1 and 5")
        
    feedback = Feedback(
        feedback_id=uuid.uuid4(),
        query_id=uuid.UUID(request.query_id),
        rating=request.rating,
        comment=request.comment
    )
    session.add(feedback)
    await session.commit()
    return {"status": "success"}
