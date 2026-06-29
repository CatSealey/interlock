"""
Knowledge Base - Refactored using 4-layer SOLID architecture

Features:
- Browse governance documentation
- Search documentation
- Filter by category (Guides, Compliance, Policies)
"""

import streamlit as st

from src.domain.documentation import DocumentationLoader

# ============================================================================
# PAGE CONFIGURATION
# ============================================================================

st.title("📚 Knowledge Base")
st.markdown("""
Browse governance documentation, policies, and best practices for the GovSphere platform.
""")

# ============================================================================
# INITIALIZATION
# ============================================================================

@st.cache_resource
def get_documentation_loader():
    """Initialize documentation loader (cached)"""
    return DocumentationLoader()

# ============================================================================
# TABS
# ============================================================================

tab_browse, tab_search, tab_info = st.tabs([
    "📖 Browse Documentation",
    "🔍 Search",
    "ℹ️ Information"
])

# ============================================================================
# TAB 1: BROWSE DOCUMENTATION
# ============================================================================

with tab_browse:
    st.subheader("Browse Documentation")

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
        # Display document list with metadata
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

# ============================================================================
# TAB 2: SEARCH DOCUMENTATION
# ============================================================================

with tab_search:
    st.subheader("Search Documentation")

    loader = get_documentation_loader()
    documents = loader.list_documents()

    if not documents:
        st.info("No documentation available to search.")
    else:
        search_query = st.text_input("🔍 Enter search term:", placeholder="e.g., RBAC, governance, role")

        if search_query:
            search_query_lower = search_query.lower()
            matching_docs = []

            for doc in documents:
                if search_query_lower in doc.name.lower() or search_query_lower in doc.content.lower():
                    # Count occurrences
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

                        # Highlight search results
                        content_preview = doc.content[:500]
                        st.markdown("**Preview:**")
                        st.markdown(content_preview + "..." if len(doc.content) > 500 else content_preview)

                        if st.button(f"View full document: {doc.name}", key=f"btn_{doc.name}"):
                            st.session_state.selected_doc = doc.name
                            st.rerun()
            else:
                st.warning(f"No documents found containing '{search_query}'")
        else:
            st.info("Enter a search term to find relevant documentation")

# ============================================================================
# TAB 3: DOCUMENTATION INFO
# ============================================================================

with tab_info:
    st.subheader("Documentation Information")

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
    st.subheader("Available Documents")

    if documents:
        # Display as table
        doc_data = []
        for doc in documents:
            doc_data.append({
                '📄 Document': doc.name,
                '📊 Size (KB)': f"{doc.size / 1024:.1f}",
                '🕒 Modified': doc.modified
            })

        st.dataframe(doc_data, use_container_width=True, hide_index=True)
    else:
        st.info("No documentation files found")

    st.divider()
    st.subheader("Documentation Structure")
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

# ============================================================================
# FOOTER
# ============================================================================

st.markdown("---")
st.markdown("""
**Knowledge Base - Built with SOLID Architecture**

This page provides centralized access to all governance documentation and best practices.

For more information, check the Documentation folder in the project root.
""")
