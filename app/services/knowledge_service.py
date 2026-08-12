"""CRUD operations for KnowledgeEntry model."""
from sqlalchemy.orm import Session

from app.models.models import KnowledgeEntry
from app.schemas.schemas import KnowledgeEntryCreate


def create_entry(db: Session, entry_in: KnowledgeEntryCreate) -> KnowledgeEntry:
    db_entry = KnowledgeEntry(**entry_in.model_dump())
    db.add(db_entry)
    db.commit()
    db.refresh(db_entry)
    return db_entry


def list_entries(
    db: Session, category: str | None = None, skip: int = 0, limit: int = 50
) -> list[KnowledgeEntry]:
    q = db.query(KnowledgeEntry)
    if category:
        q = q.filter(KnowledgeEntry.category == category)
    return q.offset(skip).limit(limit).all()
