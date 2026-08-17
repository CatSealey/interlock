"""Staged RBAC mutation requests remain pending until an approval integration exists."""

from src.domain.rbac.mutation_service import MutationService, StagedMutation


class MutationRepositoryStub:
    def __init__(self) -> None:
        self.requests: list[StagedMutation] = []

    def save(self, entity: StagedMutation) -> StagedMutation:
        self.requests.append(entity)
        return entity

    def find_all(self) -> list[StagedMutation]:
        return self.requests


def test_stages_provider_delta_without_executing_it():
    repository = MutationRepositoryStub()
    result = MutationService(repository).stage(
        role_name="DATA__ENGINEER",
        object_type="SCHEMA",
        object_name="ANALYTICS.RAW",
        grants_to_add=["INSERT"],
        grants_to_revoke=["USAGE"],
    )

    assert result.success
    assert result.value is not None
    assert result.value.status == "PENDING_APPROVAL"
    assert repository.requests == [result.value]
