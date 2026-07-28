import streamlit as st

def inject_custom_theme(logo_path_large: str):
    """
    Compiles and injects custom CSS theme variables based on the active logo.
    Targets all native Streamlit UI elements for a fully unified interface.
    """
    if "White" in logo_path_large:
        colors = {
            "primary": "#1f77b4",
            "bg": "#061829",
            "sidebar_bg": "#0d304d",
            "text": "#c9d1d9",
            "input_bg": "#0d304d",
            "border": "#1e3d59",
            "card_bg": "#0b223a"
        }
    else:
        colors = {
            "primary": "#2792a1",
            "bg": "#ffffff",
            "sidebar_bg": "#f0f2f6",
            "text": "#0d304d",
            "input_bg": "#ffffff",
            "border": "#d1d5db",
            "card_bg": "#e3f4f6"
        }

    css_payload = f"""
    <style>
    /* ========================================================================
       1. CORE GLOBAL ENGINE VARIABLE OVERRIDES
       ======================================================================== */
    :root {{
        --primary-color: {colors['primary']} !important;
        --background-color: {colors['bg']} !important;
        --secondary-background-color: {colors['sidebar_bg']} !important;
        --text-color: {colors['text']} !important;
        --st-primary-color: {colors['primary']} !important;
        --active-color: {colors['primary']} !important;
        --thumb-color: {colors['primary']} !important;
    }}

    /* Global canvas frames */
    div[data-testid="stAppViewContainer"],
    div[data-testid="stApp"],
    header[data-testid="stHeader"] {{
        background-color: {colors['bg']} !important;
    }}

    /* Reduce top gap on pages */
    .block-container {{
        padding-top: 1rem;
    }}
    
    div[data-testid="stSidebar"] {{
        background-color: {colors['sidebar_bg']} !important;
        border-right: 1px solid {colors['border']}33 !important;
    }}

    /* Global Typography Force */
    h1, h2, h3, h4, h5, h6, p, span, label, li, small,
    div[data-testid="stMarkdownContainer"] p {{
        color: {colors['text']} !important;
    }}

    /* ========================================================================
       2. FORMS, INPUTS & COMPONENT CONTAINERS
       ======================================================================== */
    /* Input Boxes, Text areas, and Number Pickers */
    div[data-baseweb="input"] input,
    .stTextArea textarea,
    .stTextInput input,
    .stNumberInput input {{
        background-color: {colors['input_bg']} !important;
        color: {colors['text']} !important;
        border: 1px solid {colors['border']} !important;
    }}

    /* Select Dropdowns and Multi-Select Lists */
    div[data-baseweb="select"] > div {{
        background-color: {colors['input_bg']} !important;
        color: {colors['text']} !important;
        border: 1px solid {colors['border']} !important;
    }}
    
    /* Dropdown popover list items */
    div[role="listbox"] li {{
        background-color: {colors['input_bg']} !important;
        color: {colors['text']} !important;
    }}
    div[role="listbox"] li:hover {{
        background-color: {colors['primary']}22 !important;
    }}

    /* Checkboxes and Radio buttons */
    div[data-testid="stCheckbox"] label span,
    div[data-testid="stRadio"] label span {{
        color: {colors['text']} !important;
    }}

    /* ========================================================================
       3. INTERACTIVE LAYOUT COMPONENTS
       ======================================================================== */
    /* Dynamic Tabs Layout */
    button[data-baseweb="tab"] {{
        color: {colors['text']}aa !important;
        background-color: transparent !important;
    }}
    button[data-baseweb="tab"][aria-selected="true"] {{
        color: {colors['primary']} !important;
        border-bottom-color: {colors['primary']} !important;
    }}

    /* Expanders & Containers (st.expander) */
    div[data-testid="stExpander"] {{
        background-color: {colors['card_bg']} !important;
        border: 1px solid {colors['border']} !important;
        border-radius: 6px !important;
    }}
    div[data-testid="stExpander"] details summary {{
        color: {colors['text']} !important;
    }}

    /* Standard Buttons */
    .stButton > button {{
        background-color: {colors['card_bg']} !important;
        color: {colors['text']} !important;
        border: 1px solid {colors['border']} !important;
        transition: all 0.2s ease;
    }}
    .stButton > button:hover {{
        border-color: {colors['primary']} !important;
        color: {colors['primary']} !important;
    }}

    /* Target the base-web selection highlight container bar underneath tab headers */
    div[role="tablist"] div[role="presentation"] {{
        background-color: {colors['primary']} !important;
    }}
    
    /* Active vs Unselected tab states */
    button[data-baseweb="tab"] {{
        color: {colors['text']}88 !important;
    }}
    button[data-baseweb="tab"][aria-selected="true"] {{
        color: {colors['primary']} !important;
        border-bottom-color: {colors['primary']} !important;
    }}

    /* Target browser primitive elements to force native rendering safety */
    input[type="radio"], input[type="checkbox"] {{
        accent-color: {colors['primary']} !important;
    }}

    /* Ensure unselected radio frame elements use your theme border */
    div[role="radio"] > div:first-child {{
        border-color: {colors['border']} !important;
        background-color: {colors['input_bg']} !important;
    }}

    /* Circular radio selection indicator */
    [class*="st-c2"] {{
        background-color: {colors['primary']} !important;
        border-color: {colors['primary']} !important;
    }}

    /* Sliders and Range Inputs */
    [class*="st-emotion-cache-11xx4re"] {{
        background-color: {colors['primary']} !important;
    }}

    /* ========================================================================
       5. ACCENTS, SLIDERS & BUTTONS (The Split Track Solution)
       ======================================================================== */

    [class*="st-emotion-cache-ezks3vl1"] {{
        background-color: {colors['primary']} !important;
    }}

    [class*="st-emotion-cache-1r4qj8v"] {{
        background-image: {colors['primary']} !important;
    }}

    div[class*="st-cp st-cr st-cs st-cq st-l6 st-jt st-ce st-ju st-jv st-l5"] {{
        background-image: linear-gradient(to right, rgb(255, 140, 0) 0%, rgb(255, 140, 0) 20%, rgba(151, 166, 195, 0.25) 20%, rgba(151, 166, 195, 0.25) 100%) !important;
    }}

    div[data-baseweb="slider"] {{
        --primary: rgb(255, 140, 0) !important;
        --primaryColor: rgb(255, 140, 0) !important;
    }}

    [class*="st-emotion-cache-jigjfz"] {{
        color: {colors['primary']} !important;
    }}

    /* Select boxes, Dropdowns, Selection lists */
    div[data-baseweb="select"] > div,
    div[data-baseweb="input"] input,
    .stTextArea textarea, .stTextInput input {{
        background-color: {colors['input_bg']} !important;
        color: {colors['text']} !important;
        border: 1px solid {colors['border']} !important;
    }}
    
    /* Dropdown popup menus */
    div[role="listbox"] li {{
        color: {colors['text']} !important;
    }}
    div[role="listbox"] li[aria-selected="true"], div[role="listbox"] li:hover {{
        color: {colors['primary']} !important;
    }}

    /* ========================================================================
       4. METRICS & DATA DISPLAYS
       ======================================================================== */
    /* Metric Blocks (st.metric) */
    div[data-testid="stMetricValue"] {{
        color: {colors['text']} !important;
        font-weight: 700 !important;
    }}
    div[data-testid="stMetricLabel"] {{
        color: {colors['text']}bb !important;
    }}

    /* Dataframes and Tables Data wrappers */
    div[data-testid="stDataFrameGridContainer"] {{
        border: 1px solid {colors['border']} !important;
    }}
    
    /* Navigation Link Items in the Sidebar */
    [data-testid="stSidebarNavLink"] {{
        background-color: transparent !important;
    }}
    [data-testid="stSidebarNavLink"][aria-current="page"] {{
        background-color: {colors['primary']}1a !important;
    }}
    [data-testid="stSidebarNavLink"] span {{
        color: {colors['text']} !important;
    }}
    [data-testid="stSidebarNavLink"][aria-current="page"] span {{
        color: {colors['primary']} !important;
        font-weight: 600 !important;
    }}

    /* ========================================================================
       5. ALERTS & CALLOUT BLOCKS
       ======================================================================== */
    div[data-testid="stAlertContainer"] {{
        background-color: {colors['card_bg']} !important;
    }}

    </style>
    """

    st.markdown(css_payload, unsafe_allow_html=True)
    return colors