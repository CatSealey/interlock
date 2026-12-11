"""Application services for DDM bindings and policy review lifecycle."""

from typing import List
from uuid import uuid4

from src.domain.core.contracts import AuditLogger, Result
from .contracts import PolicyReviewRepository, TagBindingRepository
from .models import PolicyReview, ReviewState, TagBinding


class SecurityGovernanceService:
    """Service layer for managing tag bindings and policy reviews."""
    def __init__(
            self, tag_repository: TagBindingRepository,
            review_repository: PolicyReviewRepository, audit_logger: AuditLogger) -> None:
        """Initialize the component."""
        self.tag_repository = tag_repository
        self.review_repository = review_repository
        self.audit_logger = audit_logger

    def taxonomy(self) -> dict[str, list[str]]:
        """Execute the taxonomy operation."""
        return {
            "GOV.CONFIDENTIALITY": [
                "PUBLIC", "INTERNAL", "CONFIDENTIAL", "RESTRICTED"
                ],
            "GOV.PII_TYPE": ["EMAIL", "PHONE", "SSN", "FINANCIAL"]}

    def bind_tag(
            self, tag_key: str, tag_value: str, policy_id: str,
            asset_name: str, created_by: str = "") -> Result[TagBinding]:
        """Bind a tag to an asset, enforcing taxonomy constraints."""
        if tag_key not in self.taxonomy() or tag_value not in self.taxonomy()[tag_key]:
            return Result.fail([f"Unsupported tag value: {tag_key}={tag_value}"])
        binding = TagBinding(str(uuid4()), tag_key, tag_value, policy_id, asset_name, created_by)
        self.tag_repository.save(binding)
        self.audit_logger.log_success(action="bind_tag", resource=binding.binding_id)
        return Result.ok(binding)

    def list_bindings(self) -> Result[List[TagBinding]]:
        """List all tag bindings in the system."""
        return Result.ok(self.tag_repository.find_all())

    def remove_binding(
            self, asset_name: str, confirmed: bool, second_confirmation: bool) -> Result[None]:
        """Remove tag bindings for an asset, requiring two explicit confirmations."""
        if not confirmed or not second_confirmation:
            return Result.fail(["Tag removal requires two explicit confirmations"])
        bindings = [
            binding for binding in self.tag_repository.find_all()
            if binding.asset_name == asset_name]
        if not bindings:
            return Result.fail([f"No tag binding found for {asset_name}"])
        for binding in bindings:
            self.tag_repository.delete(binding.binding_id)
        self.audit_logger.log(
            action="tag_removal", resource=asset_name, severity="HIGH", confirmation_count=2)
        return Result.ok(None)

    def submit_review(
            self, policy_id: str, policy_type: str, submitted_by: str, sql_text: str = ""
            ) -> Result[PolicyReview]:
        """Submit a new policy review request."""
        review = PolicyReview(
            str(uuid4()), policy_id, policy_type, submitted_by,
            ReviewState.PENDING_REVIEW.value, sql_text)
        self.review_repository.save(review)
        return Result.ok(review)

    def list_reviews(self, pending_only: bool = False) -> Result[List[PolicyReview]]:
        """List all policy reviews, optionally filtering for pending reviews only."""
        reviews = self.review_repository.find_all()
        return Result.ok(
            [r for r in reviews if not pending_only or r.state == ReviewState.PENDING_REVIEW.value])

    def decide_review(
            self, review_id: str, approved: bool, actor: str, comment: str = ""
            ) -> Result[PolicyReview]:
        """Decide a policy review, approving or rejecting it."""
        review = self.review_repository.find_by_id(review_id)
        if review is None:
            return Result.fail([f"Review {review_id} not found"])
        try:
            review.transition(
                ReviewState.APPROVED if approved else ReviewState.REJECTED, actor, comment)
        except ValueError as error:
            return Result.fail([str(error)])
        self.review_repository.save(review)
        return Result.ok(review)
