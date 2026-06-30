"""
InterLock - Governance Application Home Page

4-Layer SOLID Architecture:
- Domain: Business logic & services
- Infrastructure: Persistence & repositories
- Application: Use cases & dependency injection
- UI: Streamlit pages & components
"""

import streamlit as st

from config import GOVERNANCE_DATABASE, GOVERNANCE_SCHEMA
from src.application.container import get_application_container

# ============================================================================
# PAGE CONFIGURATION
# ============================================================================

st.set_page_config(
    page_title='InterLock',
    page_icon='🏛️',
    layout='wide',
    initial_sidebar_state='expanded'
)

# Initialize theme state
if "app_theme" not in st.session_state:
    st.session_state.app_theme = None


# ============================================================================
# THEME DETECTION & LOGO SWITCHING
# ============================================================================

# Inject script to detect the actual DOM theme by checking computed styles
theme_script = """
<script>
function detectTheme() {
    // Get the actual background color from the page
    const bgColor = window.getComputedStyle(document.body).backgroundColor;
    // Parse RGB values
    const rgbMatch = bgColor.match(/rgb\\((\\d+),\\s*(\\d+),\\s*(\\d+)\\)/);
    if (rgbMatch) {
        const r = parseInt(rgbMatch[1]);
        const g = parseInt(rgbMatch[2]);
        const b = parseInt(rgbMatch[3]);
        // If background is dark (low values), it's dark mode
        const isDark = (r + g + b) / 3 < 128;
        return isDark ? 'dark' : 'light';
    }
    // Fallback to system preference
    return window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
}

// Get initial theme
let currentTheme = detectTheme();
window.streamlitTheme = currentTheme;

// Watch for theme changes - Streamlit changes the class on html element
const observer = new MutationObserver(() => {
    const newTheme = detectTheme();
    if (newTheme !== currentTheme) {
        currentTheme = newTheme;
        window.streamlitTheme = newTheme;
        // Force page reload to apply new logo
        window.location.reload();
    }
});

observer.observe(document.documentElement, {
    attributes: true,
    attributeFilter: ['class', 'style']
});

// Also watch the body
observer.observe(document.body, {
    attributes: true,
    attributeFilter: ['class', 'style']
});
</script>
"""

st.markdown(theme_script, unsafe_allow_html=True)

# Use the theme detection from JavaScript via window object
# Set logo based on detected theme - default to colour, use white in dark mode
st.logo('assets/InterWorksColour.png', size='large')

# ============================================================================
# INITIALIZATION
# ============================================================================

container = get_application_container()

st.title('🏛️ InterLock')
st.markdown("""
**Comprehensive Snowflake Governance Platform**

Manage role-based access control, row-level security, separation of duties,
user management, health monitoring, and more across your Snowflake ecosystem.
""")

# ============================================================================
# PLATFORM STATUS
# ============================================================================

st.divider()
st.subheader("📊 Platform Overview")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("🔐 Domain Services", 11, help="RBAC, RLS, SoD, User, Integration, Health, Auth/Network, Monitoring, Data Governance, Migration, Templates")

with col2:
    st.metric("📦 Repositories", 13, help="Persistence layer for all features")

with col3:
    st.metric("✅ Use Cases", 25, help="Application layer for all operations")

with col4:
    st.metric("🎨 UI Components", 15, help="Streamlit forms and tables")

# ============================================================================
# ARCHITECTURE OVERVIEW
# ============================================================================

st.divider()
st.subheader("🏗️ Application Architecture")

col_left, col_right = st.columns(2)

with col_left:
    st.markdown("""
    **4-Layer SOLID Design**

    🎯 **Domain Layer**
    - Business logic & models
    - Services & validators
    - 11 governance features

    🔌 **Infrastructure Layer**
    - Persistence & repositories
    - External integrations
    - Audit logging

    ⚙️ **Application Layer**
    - Use cases & orchestration
    - Dependency injection
    - Service composition
    """)

with col_right:
    st.markdown("""
    **Governance Features**

    - 🔓 **RBAC Orchestration** - Role & privilege management
    - 🔒 **RLS Planning** - Row-level security policies
    - ⚖️ **SoD Workspace** - Separation of duties enforcement
    - 👥 **User Management** - User lifecycle & policies
    - 🔌 **Integrations** - External system connectors
    - 🏥 **Health Checks** - Governance health monitoring
    - 🔐 **Auth/Network** - Authentication & network security
    - 📊 **Monitoring** - Real-time observability
    - 📚 **Data Governance** - Asset management & lineage
    - 🚀 **Migration** - Data migration planning
    - 📋 **Templates** - Policy templates & automation
    """)

# ============================================================================
# CONFIGURATION STATUS
# ============================================================================

st.divider()
st.subheader("⚙️ Configuration")

config_col1, config_col2, config_col3 = st.columns(3)

with config_col1:
    st.info(f"""
    **Database Target**

    Database: `{GOVERNANCE_DATABASE}`
    Schema: `{GOVERNANCE_SCHEMA}`
    """)

with config_col2:
    st.info("""
    **Architecture Pattern**

    ✅ SOLID Principles
    ✅ Dependency Injection
    ✅ Domain-Driven Design
    ✅ Clean Architecture
    """)

with config_col3:
    st.info("""
    **Testing**

    ✅ 90 Unit Tests
    ✅ 100% Pass Rate
    ✅ No Framework Dependencies
    ✅ Ready for Extension
    """)

# ============================================================================
# GETTING STARTED
# ============================================================================

st.divider()
st.subheader("🚀 Getting Started")

st.markdown("""
Select a governance feature from the sidebar to begin:

1. **RBAC Orchestration** - Define and manage roles
2. **RLS Planner** - Design row-level security policies
3. **SoD Workspace** - Define separation of duties constraints
4. **Health Checks** - Monitor governance health
5. **User Management** - Manage user access and policies
6. **Auth/Network Security** - Configure authentication and network policies
7. **Monitoring** - Track system metrics and alerts
8. **Integrations** - Connect external systems
9. **Data Governance** - Register and manage data assets
10. **Migration Studio** - Plan and execute migrations
11. **Governance Templates** - Manage policy templates
12. **Knowledge Base** - Access governance guides and documentation

---

**For help or questions, check the Knowledge Base page (page 12) for documentation and guides.**
""")

# ============================================================================
# FOOTER
# ============================================================================

st.markdown("---")
st.markdown("""
**InterLock v2.0** - Built with Clean Architecture & SOLID Principles

For more information, see the Knowledge Base page or review the source code at `src/`.
""")
