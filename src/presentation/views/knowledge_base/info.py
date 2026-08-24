"""Documentation information tab component"""

import streamlit as st

from src.domain.documentation import DocumentationLoader
from src.presentation.base_component import ContainerProtocol, StreamlitComponent


class InfoTab(StreamlitComponent):
    """Component for documentation information"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)

    def render(self) -> None:
        """Execute the render operation."""
        st.markdown("#### Documentation Information")

        @st.cache_resource
        def get_documentation_loader():
            """Initialize documentation loader (cached)"""
            return DocumentationLoader()

        loader = get_documentation_loader()
        documents = loader.list_documents()

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Total Documents", len(documents))

        with col2:
            total_size = sum(doc.size for doc in documents)
            st.metric("Total Size", f"{total_size / 1024:.1f} KB")

        with col3:
            if documents:
                most_recent = max(documents, key=lambda x: x.modified)
                st.metric("Most Recent", most_recent.modified)

        st.divider()
        st.markdown("#### Available Documents")

        if documents:
            doc_data = []
            for doc in documents:
                doc_data.append({
                    '📄 Document': doc.name,
                    '📊 Size (KB)': f"{doc.size / 1024:.1f}",
                    '🕒 Modified': doc.modified
                })

            st.dataframe(doc_data, width='stretch', hide_index=True)
        else:
            st.info("No documentation files found")

        st.divider()
        st.markdown("#### Documentation Structure")
        st.markdown("""
        **Documentation Organization:**

        ```
        src/domain/documentation/
        ├── guides/                     ← Feature guides
        │   ├── rbac_governance_guide.md
        │   ├── rls_governance_guide_healthcare.md
        │   ├── sod_guide_healthcare.md
        │   └── role_register_guide_healthcare.md
        ├── compliance/                 ← Compliance & security
        │   ├── security_and_risk_assurance_statement.pdf
        │   └── security_and_risk_assurance_statement.html
        └── policies/                   ← Policy documentation
        ```

        **Features:**
        - 📖 **Browse**: View all available documentation organized by category
        - 🔍 **Search**: Find documentation by keyword across all documents
        - ℹ️ **Info**: View statistics and complete document list
        """)
