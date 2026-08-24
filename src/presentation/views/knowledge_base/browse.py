"""Browse documentation tab component"""

import streamlit as st

from src.domain.documentation import DocumentationLoader
from src.presentation.base_component import ContainerProtocol, StreamlitComponent


class BrowseTab(StreamlitComponent):
    """Component for browsing documentation"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)

    def render(self) -> None:
        """Execute the render operation."""
        st.markdown("#### Browse Documentation")

        @st.cache_resource
        def get_documentation_loader():
            """Initialize documentation loader (cached)"""
            return DocumentationLoader()

        loader = get_documentation_loader()
        documents = loader.list_documents()

        if not documents:
            st.info("📭 No documentation files found in Documentation folder.")
            st.markdown("""
            To add documentation:
            1. Create markdown files (.md) in the `Documentation/` folder
            2. Files will appear here automatically
            """)
        else:
            col1, col2, col3 = st.columns([2, 1, 1])

            with col1:
                st.markdown("**Document**")
            with col2:
                st.markdown("**Size**")
            with col3:
                st.markdown("**Modified**")

            st.divider()

            document_names = [doc.name for doc in documents]
            selected_name = st.selectbox('Select a document:', document_names, key='doc_select')

            selected_doc = next((doc for doc in documents if doc.name == selected_name), None)

            if selected_doc:
                st.markdown("---")
                st.markdown(f"**File:** `{selected_doc.path}`")
                st.markdown(f"**Last Modified:** {selected_doc.modified}")
                st.markdown(f"**Size:** {selected_doc.size:,} bytes")

                st.markdown("---")
                st.markdown(selected_doc.content)
