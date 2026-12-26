"""The plans of Describe what you want: what one administrator asked for, and each element of it.

A plan holds no secret and no record of the application, and only its
administrator reads it.
"""
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import Column, ForeignKey, Integer, String, Text
from sqlmodel import Field, SQLModel

# An application that imports the plan models in its Alembic environment gets the revision table with them.
from veloiq_framework.personalization_console.personalization_revision_models import PersonalizationRevision  # noqa: F401


def _utcnow() -> datetime:
    """Return the current UTC time (column default)."""
    return datetime.now(timezone.utc)


# spec: describe-a-personalization-in-the-personalization-console :: Unfinished plans are kept
class PersonalizationPlan(SQLModel, table=True):
    """One sentence and the state of its plan: proposed, accepted, finished, kept or rolled_back."""
    __tablename__ = "veloiq_personalization_plan"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_name: str = Field(sa_column=Column(String(150), nullable=False, index=True))
    sentence: str = Field(sa_column=Column(Text, nullable=False))
    model_name: Optional[str] = Field(default=None, sa_column=Column(String(150)))
    module_name: Optional[str] = Field(default=None, sa_column=Column(String(150)))
    state: str = Field(default="proposed", sa_column=Column(String(20), nullable=False))
    #: JSON list of element types the sentence needs that cannot be drafted.
    missing_types_json: str = Field(default="[]", sa_column=Column(Text, nullable=False))
    #: Why no element fits, in the words of the language model.
    nothing_fits_reason: str = Field(default="", sa_column=Column(Text, nullable=False))
    #: True once the administrator edited or removed an item.
    was_changed: bool = False
    created_at: datetime = Field(default_factory=_utcnow)


class PersonalizationPlanItem(SQLModel, table=True):
    """One element of a plan: proposed, drafted, saved or removed."""
    __tablename__ = "veloiq_personalization_plan_item"

    id: Optional[int] = Field(default=None, primary_key=True)
    plan_id: int = Field(sa_column=Column(
        Integer, ForeignKey("veloiq_personalization_plan.id", ondelete="CASCADE"), nullable=False, index=True))
    item_key: str = Field(sa_column=Column(String(60), nullable=False))
    element_type_key: str = Field(sa_column=Column(String(150), nullable=False))
    title: str = Field(sa_column=Column(Text, nullable=False))
    instruction: str = Field(sa_column=Column(Text, nullable=False))
    #: JSON list of the item keys this item needs.
    needs_json: str = Field(default="[]", sa_column=Column(Text, nullable=False))
    state: str = Field(default="proposed", sa_column=Column(String(20), nullable=False))
    #: JSON list of what the item names that does not exist; it is not drafted while there is any.
    problems_json: str = Field(default="[]", sa_column=Column(Text, nullable=False))
    draft_content_json: Optional[str] = Field(default=None, sa_column=Column(Text))
    saved_element_key: Optional[str] = Field(default=None, sa_column=Column(String(255)))
    #: Hash of the element as saved, to detect later changes.
    saved_fingerprint: Optional[str] = Field(default=None, sa_column=Column(String(64)))
    #: Order in which the items were saved; roll back deletes in reverse.
    saved_order: Optional[int] = None
