"""Knowledge base routes."""
from typing import List, Optional
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.v1.deps import get_current_user
from app.db.database import get_db
from app.models.models import User
from app.schemas.schemas import KnowledgeEntryCreate, KnowledgeEntryRead
from app.services.knowledge_service import create_entry, list_entries

router = APIRouter(prefix="/knowledge", tags=["knowledge"])


@router.get("/", response_model=List[KnowledgeEntryRead])
def list_knowledge(
    category: Optional[str] = None,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """List knowledge base entries, optionally filtered by category."""
    return list_entries(db, category=category, skip=skip, limit=limit)


@router.post("/", response_model=KnowledgeEntryRead, status_code=201)
def add_knowledge(
    entry_in: KnowledgeEntryCreate,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """Add a new entry to the knowledge base."""
    return create_entry(db, entry_in)
