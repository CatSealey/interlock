"""Domain entities for tag-based masking and policy review."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, Optional


class ReviewState(Enum):
    """Enumeration of possible states for a policy review."""
    DRAFT = "DRAFT"
    PENDING_REVIEW = "PENDING_REVIEW"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    ACTIVE = "ACTIVE"


@dataclass(frozen=True)
class TagBinding:
    """Represents a binding of a tag to a specific asset for governance purposes."""
    binding_id: str
    tag_key: str
    tag_value: str
    policy_id: str
    asset_name: str
    created_by: str = ""
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        """Convert the TagBinding instance to a dictionary representation."""
        return self.__dict__.copy()


@dataclass
class PolicyReview:
    """Represents a review of a policy within the governance framework."""
    review_id: str
    policy_id: str
    policy_type: str
    submitted_by: str
    state: str = ReviewState.PENDING_REVIEW.value
    sql_text: str = ""
    reviewer: Optional[str] = None
    comment: Optional[str] = None
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def transition(self, target: ReviewState, actor: str, comment: Optional[str] = None) -> None:
        """Transition the review to a new state, enforcing business rules."""
        allowed = {
            ReviewState.DRAFT.value: {ReviewState.PENDING_REVIEW.value},
            ReviewState.PENDING_REVIEW.value: {
                ReviewState.APPROVED.value, ReviewState.REJECTED.value},
            ReviewState.APPROVED.value: {ReviewState.ACTIVE.value},
        }
        if target.value not in allowed.get(self.state, set()):
            raise ValueError(f"Cannot transition review from {self.state} to {target.value}")
        if target in {ReviewState.APPROVED, ReviewState.REJECTED} and actor == self.submitted_by:
            raise ValueError("Review submitters cannot approve or reject their own requests")
        self.state = target.value
        self.reviewer = actor
        self.comment = comment
        self.updated_at = datetime.now(timezone.utc).isoformat()

    def to_dict(self) -> Dict[str, Any]:
        """Convert the PolicyReview instance to a dictionary representation."""
        return self.__dict__.copy()
