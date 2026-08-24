"""Best practices library component"""

import pandas as pd
import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent


class BestPracticesTab(StreamlitComponent):
    """Component for governance documentation & best practices library"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)

    def render(self) -> None:
        """Execute the render operation."""
        st.markdown("#### 📚 Governance Documentation & Best Practices Library")

        st.markdown("#### Searchable Documentation Library")

        search_docs = st.text_input(
            "Search documentation:", placeholder="e.g., " \
            "'role hierarchy', 'RLS predicate'...", key="search_docs")

        col1, col2 = st.columns(2)

        with col1:
            doc_type = st.multiselect("Filter by type:",
                                     ["RBAC Patterns", "RLS Examples", "SoD Matrices",
                                      "Pitfalls & Solutions", "FAQ", "Glossary"],
                                     default=["RBAC Patterns"])

        with col2:
            doc_sector = st.multiselect("Filter by sector:",
                                       ["All Industries", "Healthcare", "Finance",
                                        "Manufacturing", "Government"],
                                       default=["All Industries"])

        # Display active filters
        st.caption(
            f"Search: {search_docs or '(all)'} | Types: {', '.join(doc_type)} | "
            f"Sectors: {', '.join(doc_sector)}"
        )

        st.markdown("---")

        docs_library = pd.DataFrame({
            "Title": [
                "Role Hierarchy Design Patterns",
                "RLS Policy Examples by Industry",
                "SoD Conflict Matrices",
                "Common Pitfalls & Solutions",
                "FAQ: Access Control Questions",
                "Glossary of Governance Terms",
                "Least Privilege Implementation Guide",
                "Privilege Escalation Prevention"
            ],
            "Type": [
                "RBAC Patterns",
                "RLS Examples",
                "SoD Matrices",
                "Pitfalls & Solutions",
                "FAQ",
                "Glossary",
                "RBAC Patterns",
                "Pitfalls & Solutions"
            ],
            "Sector": [
                "All Industries",
                "All Industries",
                "Multi-sector",
                "All Industries",
                "All Industries",
                "All Industries",
                "All Industries",
                "All Industries"
            ],
            "Last Updated": [
                "2026-06-15",
                "2026-06-10",
                "2026-05-20",
                "2026-04-30",
                "2026-03-01",
                "2026-02-15",
                "2026-01-20",
                "2025-12-30"
            ],
            "Views": [245, 189, 156, 342, 567, 234, 178, 145],
            "Version": ["1.2", "1.3", "1.1", "2.0", "1.5", "1.0", "1.1", "1.0"]
        })

        st.dataframe(docs_library, width="stretch")

        st.markdown("---")

        selected_doc = st.selectbox("Select document to view:", docs_library["Title"])

        if selected_doc == "Role Hierarchy Design Patterns":
            st.markdown("""
#### Role Hierarchy Design Patterns

**Pattern 1: Pyramid Pattern (Recommended)**
```
         SYSADMIN (root)
          /      \\
    ACCOUNT_ADMIN  DATABASE_OWNER
        /              \\
    SCHEMA_OWNER    DATA_ENGINEER
       /                 \\
    APP_ADMIN         DATA_ANALYST
       /
    APP_PROD
```

**Pattern 2: Flat Pattern**
```
              SYSADMIN (root)
    /    /    |    \\    \\    \\
  ADMIN ENGINEER ANALYST READER APP CUSTOM
```

**Pattern 3: Hybrid Pattern** (Combined approach)

**Best Practices**
- ✅ Maximum 4 levels deep
- ✅ Clear parent-child relationships
- ✅ No circular dependencies
- ✅ Document business purpose
- ✅ Quarterly review for cleanup
            """)

        col1, col2 = st.columns(2)

        with col1:
            if st.button(f"👁️ View Full Document: {selected_doc}"):
                st.info("Full document with detailed examples, diagrams, and best practices")

        with col2:
            if st.button(f"📥 Download {selected_doc} (PDF)"):
                st.success(f"✅ {selected_doc}.pdf ready for download")
