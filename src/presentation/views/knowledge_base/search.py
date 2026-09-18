"""Search documentation tab component"""

import streamlit as st

from src.domain.documentation import DocumentationLoader
from src.presentation.base_component import ContainerProtocol, StreamlitComponent


class SearchTab(StreamlitComponent):
    """Component for searching documentation"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)

    def render(self) -> None:
        """Execute the render operation."""
        st.markdown("#### Search Documentation")

        @st.cache_resource
        def get_documentation_loader():
            """Initialize documentation loader (cached)"""
            return DocumentationLoader()

        loader = get_documentation_loader()
        documents = loader.list_documents()

        if not documents:
            st.info("No documentation available to search.")
        else:
            search_query = st.text_input(
                "🔍 Enter search term:", placeholder="e.g., RBAC, governance, role")

            if search_query:
                search_query_lower = search_query.lower()
                matching_docs = []

                for doc in documents:
                    if (
                        search_query_lower in doc.name.lower() or
                        search_query_lower in doc.content.lower()):
                        count = doc.content.lower().count(search_query_lower)
                        matching_docs.append((doc, count))

                matching_docs.sort(key=lambda x: x[1], reverse=True)

                if matching_docs:
                    st.success(f"Found {len(matching_docs)} document(s) matching '{search_query}'")
                    st.divider()

                    for doc, count in matching_docs:
                        with st.expander(f"📄 {doc.name} ({count} occurrences)"):
                            st.markdown(f"**File:** `{doc.path}`")
                            st.markdown(f"**Last Modified:** {doc.modified}")

                            content_preview = doc.content[:500]
                            st.markdown("**Preview:**")
                            st.markdown(
                                content_preview + "..." if len(
                                    doc.content) > 500 else content_preview)

                            if st.button(f"View full document: {doc.name}", key=f"btn_{doc.name}"):
                                st.session_state.selected_doc = doc.name
                                st.rerun()
                else:
                    st.warning(f"No documents found containing '{search_query}'")
            else:
                st.info("Enter a search term to find relevant documentation")
