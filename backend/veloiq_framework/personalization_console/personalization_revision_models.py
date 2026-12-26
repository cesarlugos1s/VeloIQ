"""The revisions of personalizations: what each element was, who changed it and when. No secret is kept."""
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import Column, String, Text
from sqlmodel import Field, SQLModel


def _utcnow() -> datetime:
    """Return the current UTC time (column default)."""
    return datetime.now(timezone.utc)


# spec: PersonalizationRevision :: Entity definition
class PersonalizationRevision(SQLModel, table=True):
    """One state of a Personalization Element: existing, created, changed, deleted or restored."""
    __tablename__ = "veloiq_personalization_revision"

    id: Optional[int] = Field(default=None, primary_key=True)
    element_type_key: str = Field(sa_column=Column(String(150), nullable=False, index=True))
    #: The key that names the element in every environment, not a database identifier.
    element_key: str = Field(sa_column=Column(String(500), nullable=False, index=True))
    element_name: str = Field(default="", sa_column=Column(Text, nullable=False))
    operation: str = Field(sa_column=Column(String(20), nullable=False))
    #: JSON of the element after the operation; for a deletion, the element as it was.
    definition_json: str = Field(sa_column=Column(Text, nullable=False))
    #: JSON list of the models the element names.
    model_names_json: str = Field(default="[]", sa_column=Column(Text, nullable=False))
    #: JSON list of "model.field" the element named that existed when the revision was kept.
    field_names_json: str = Field(default="[]", sa_column=Column(Text, nullable=False))
    user_name: str = Field(default="", sa_column=Column(String(150), nullable=False))
    is_drafted_by_language_model: bool = False
    created_at: datetime = Field(default_factory=_utcnow)
