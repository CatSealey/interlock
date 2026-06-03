from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from utils.governance_repository import GovernanceRepository
from utils.governance_service import GovernanceServiceBundle, build_governance_services
from utils.snowflake_client import SessionContext, get_session_context


@dataclass(frozen=True)
class ApplicationContainer:
    session_context: SessionContext
    repository: GovernanceRepository
    services: GovernanceServiceBundle


def build_application_container(session_context: SessionContext) -> ApplicationContainer:
    session = session_context.session if session_context.available else None
    repository = GovernanceRepository.with_streamlit_state(session=session)
    docs_root = Path(__file__).resolve().parent.parent / 'Documentation'
    services = build_governance_services(repository, docs_root)
    return ApplicationContainer(
        session_context=session_context,
        repository=repository,
        services=services,
    )


def get_application_container() -> ApplicationContainer:
    import streamlit as st

    cache_key = 'govsphere_application_container'
    identity_key = 'govsphere_application_identity'
    session_context = get_session_context()
    session_identity = id(session_context.session) if session_context.available else 'prototype'
    cached = st.session_state.get(cache_key)
    cached_identity = st.session_state.get(identity_key)

    if cached is not None and cached_identity == session_identity:
        return cached

    container = build_application_container(session_context)
    st.session_state[cache_key] = container
    st.session_state[identity_key] = session_identity
    return container
