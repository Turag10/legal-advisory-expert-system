"""
Cyber-Legal Luminous Sapphire & Electric Cyan HUD Theme for Streamlit.
Bright, high-contrast futuristic legal-tech palette inspired by the glowing Scales of Justice motif.
"""

import streamlit as st


def inject_custom_css() -> None:
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@500;700;800&family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;600&display=swap');

        /* Root & App Background - Bright Sky-Blue & Azure Gradient */
        .stApp {
            background: radial-gradient(circle at 50% 8%, #0EA5E9 0%, #1D4ED8 42%, #17346B 100%);
            color: #F8FAFC;
            font-family: 'Inter', sans-serif;
        }

        /* Subtle Bright HUD Grid Overlay */
        .stApp::before {
            content: "";
            position: fixed;
            inset: 0;
            background-image:
                linear-gradient(rgba(103, 232, 249, 0.06) 1px, transparent 1px),
                linear-gradient(90deg, rgba(103, 232, 249, 0.06) 1px, transparent 1px);
            background-size: 40px 40px;
            pointer-events: none;
            z-index: 0;
        }

        /* Fix Streamlit Top Header Bar (Sky-Blue matching main site, keep 3-dot menu intact) */
        header[data-testid="stHeader"],
        .stAppHeader {
            background: linear-gradient(90deg, rgba(14, 116, 194, 0.94), rgba(29, 78, 168, 0.94)) !important;
            backdrop-filter: blur(10px);
            border-bottom: 1px solid rgba(125, 211, 252, 0.5) !important;
        }
        header[data-testid="stHeader"] > div,
        .stAppHeader > div,
        [data-testid="stToolbar"] {
            background: transparent !important;
        }
        header[data-testid="stHeader"] [data-testid="stToolbar"] button,
        header[data-testid="stHeader"] [data-testid="stToolbar"] svg {
            color: #E0F2FE !important;
            fill: #E0F2FE !important;
        }
        [data-testid="stAppDeployButton"] {
            display: none !important;
        }
        [data-testid="stDecoration"] {
            background: linear-gradient(90deg, #38BDF8, #67E8F9, #BAE6FD) !important;
        }
        .block-container {
            padding-top: 3.2rem !important;
        }

        /* Popovers (Profile quick-edit & 3-dot menu) & Dialogs - Sky-Blue */
        div[data-baseweb="popover"] > div,
        [data-testid="stPopoverBody"],
        div[role="dialog"] {
            background: linear-gradient(160deg, #0E5A9E 0%, #173B7A 100%) !important;
            color: #F0F9FF !important;
            border: 1px solid rgba(125, 211, 252, 0.65) !important;
        }
        div[data-baseweb="popover"] *,
        div[role="dialog"] * {
            color: #F0F9FF !important;
        }

        /* Popover Profile Button & Secondary/Download Buttons (Always Bluish, Never White) */
        [data-testid="stPopover"] button,
        button[data-testid="stBaseButton-secondary"],
        [data-testid="stDownloadButton"] button {
            background: linear-gradient(135deg, #0E5A9E 0%, #0284C7 100%) !important;
            background-color: #0E5A9E !important;
            color: #FFFFFF !important;
            border: 1px solid rgba(125, 211, 252, 0.75) !important;
            border-radius: 999px !important;
            font-family: 'Inter', sans-serif !important;
            font-size: 0.84rem !important;
            font-weight: 600 !important;
            padding: 0.42rem 1rem !important;
            box-shadow: 0 0 16px rgba(14, 165, 233, 0.35) !important;
        }
        [data-testid="stPopover"] button:hover,
        button[data-testid="stBaseButton-secondary"]:hover,
        [data-testid="stDownloadButton"] button:hover {
            background: linear-gradient(135deg, #0284C7 0%, #0EA5E9 100%) !important;
            border-color: #BAE6FD !important;
            box-shadow: 0 0 22px rgba(103, 232, 249, 0.65) !important;
        }
        [data-testid="stPopover"] button *,
        button[data-testid="stBaseButton-secondary"] *,
        [data-testid="stDownloadButton"] button * {
            color: #FFFFFF !important;
            fill: #FFFFFF !important;
        }

        /* Sidebar Styling */
        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, #10234A 0%, #17346B 100%);
            border-right: 1px solid rgba(103, 232, 249, 0.38);
        }

        section[data-testid="stSidebar"] .stRadio > label {
            color: #67E8F9 !important;
            font-family: 'Orbitron', sans-serif;
            font-size: 0.78rem;
            letter-spacing: 0.08em;
            text-transform: uppercase;
        }

        /* Headings */
        h1, h2, h3 {
            font-family: 'Orbitron', sans-serif !important;
            letter-spacing: 0.04em;
            color: #FFFFFF !important;
        }

        h1 {
            text-shadow: 0 0 20px rgba(103, 232, 249, 0.55);
        }

        /* Bright Frosted Glassmorphic Neon Cards */
        .cyber-card {
            background: linear-gradient(145deg, rgba(28, 60, 120, 0.78), rgba(18, 41, 86, 0.88));
            border: 1px solid rgba(103, 232, 249, 0.45);
            border-radius: 14px;
            padding: 1.25rem 1.4rem;
            margin-bottom: 1rem;
            box-shadow: 0 6px 28px rgba(14, 165, 233, 0.18), inset 0 0 14px rgba(103, 232, 249, 0.08);
            transition: border-color 0.25s ease, box-shadow 0.25s ease;
        }
        .cyber-card:hover {
            border-color: rgba(165, 243, 252, 0.85);
            box-shadow: 0 8px 32px rgba(56, 189, 248, 0.3);
        }

        .cyber-card-title {
            font-family: 'Orbitron', sans-serif;
            font-size: 0.94rem;
            color: #67E8F9;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            margin-bottom: 0.45rem;
        }

        /* Metric HUD Boxes */
        .hud-metric {
            background: linear-gradient(160deg, rgba(30, 68, 134, 0.85), rgba(19, 44, 92, 0.92));
            border: 1px solid rgba(103, 232, 249, 0.5);
            border-radius: 12px;
            padding: 1rem;
            text-align: center;
            box-shadow: 0 4px 22px rgba(56, 189, 248, 0.22);
        }
        .hud-metric-value {
            font-family: 'Orbitron', sans-serif;
            font-size: 1.9rem;
            font-weight: 700;
            color: #67E8F9;
            text-shadow: 0 0 16px rgba(103, 232, 249, 0.75);
        }
        .hud-metric-label {
            font-size: 0.78rem;
            color: #E0F2FE;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            margin-top: 0.25rem;
        }

        /* Predicate / FOL Monospace Pill */
        .logic-pill {
            display: inline-block;
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.82rem;
            background: rgba(56, 189, 248, 0.22);
            color: #E0F2FE;
            border: 1px solid rgba(103, 232, 249, 0.6);
            border-radius: 8px;
            padding: 0.28rem 0.65rem;
            margin: 0.2rem 0.25rem 0.2rem 0;
        }

        .logic-pill-inferred {
            background: rgba(52, 211, 153, 0.24);
            color: #A7F3D0;
            border-color: rgba(52, 211, 153, 0.65);
        }

        .logic-pill-exception {
            background: rgba(251, 113, 133, 0.24);
            color: #FECDD3;
            border-color: rgba(251, 113, 133, 0.65);
        }

        /* Educational Disclaimer Banner */
        .disclaimer-banner {
            background: linear-gradient(90deg, rgba(56, 189, 248, 0.22), rgba(103, 232, 249, 0.1));
            border-left: 4px solid #67E8F9;
            border-radius: 8px;
            padding: 0.8rem 1.05rem;
            font-size: 0.86rem;
            color: #F0F9FF;
            margin-bottom: 1.2rem;
        }

        /* Buttons (Primary, Secondary, Form Submit like Save User Profile - Always Bluish) */
        .stButton > button,
        [data-testid="stFormSubmitButton"] button,
        button[data-testid="stBaseButton-secondaryFormSubmit"],
        button[data-testid="stBaseButton-primaryFormSubmit"] {
            background: linear-gradient(135deg, #0E5A9E 0%, #0284C7 100%) !important;
            background-color: #0E5A9E !important;
            color: #FFFFFF !important;
            font-weight: 700 !important;
            border: 1px solid rgba(125, 211, 252, 0.75) !important;
            border-radius: 10px !important;
            font-family: 'Orbitron', sans-serif;
            font-size: 0.8rem;
            letter-spacing: 0.05em;
            padding: 0.55rem 1.2rem;
            box-shadow: 0 0 18px rgba(14, 165, 233, 0.4) !important;
            transition: all 0.2s ease;
        }
        .stButton > button:hover,
        [data-testid="stFormSubmitButton"] button:hover,
        button[data-testid="stBaseButton-secondaryFormSubmit"]:hover,
        button[data-testid="stBaseButton-primaryFormSubmit"]:hover {
            background: linear-gradient(135deg, #0284C7 0%, #0EA5E9 100%) !important;
            box-shadow: 0 0 26px rgba(103, 232, 249, 0.75) !important;
            transform: translateY(-1px);
            border-color: #FFFFFF !important;
            color: #FFFFFF !important;
        }
        .stButton > button *,
        [data-testid="stFormSubmitButton"] button * {
            color: #FFFFFF !important;
        }

        /* Tabs */
        .stTabs [data-baseweb="tab-list"] {
            gap: 8px;
        }
        .stTabs [data-baseweb="tab"] {
            background: rgba(23, 52, 107, 0.8);
            border: 1px solid rgba(103, 232, 249, 0.35);
            border-radius: 8px;
            color: #BAE6FD;
            font-family: 'Orbitron', sans-serif;
            font-size: 0.75rem;
        }
        .stTabs [aria-selected="true"] {
            background: rgba(34, 211, 238, 0.28) !important;
            border-color: #67E8F9 !important;
            color: #FFFFFF !important;
        }

        /* Dataframes, Expanders, Multiselect Tags & Alerts (Bluish in Light Mode) */
        div[data-testid="stExpander"] {
            background: rgba(14, 90, 158, 0.55) !important;
            border: 1px solid rgba(125, 211, 252, 0.55) !important;
            border-radius: 10px;
        }
        div[data-testid="stExpander"] summary,
        div[data-testid="stExpander"] summary p {
            color: #F0F9FF !important;
        }

        span[data-baseweb="tag"] {
            background-color: #0284C7 !important;
            border: 1px solid #7DD3FC !important;
            color: #FFFFFF !important;
        }

        [data-testid="stDataFrame"],
        [data-testid="stTable"] {
            background: rgba(14, 90, 158, 0.45) !important;
            border: 1px solid rgba(125, 211, 252, 0.45) !important;
            border-radius: 10px !important;
        }

        [data-testid="stAlert"] {
            background-color: rgba(14, 90, 158, 0.65) !important;
            border: 1px solid rgba(125, 211, 252, 0.55) !important;
            color: #F0F9FF !important;
        }
        [data-testid="stAlert"] p {
            color: #F0F9FF !important;
        }

        /* Form Container & All Input Labels (High-Visibility Bright Cyan/White) */
        [data-testid="stForm"] {
            background: linear-gradient(145deg, rgba(24, 52, 108, 0.72), rgba(16, 36, 78, 0.85));
            border: 1px solid rgba(103, 232, 249, 0.45) !important;
            border-radius: 14px !important;
            padding: 1.25rem !important;
        }

        [data-testid="stWidgetLabel"] p,
        [data-testid="stWidgetLabel"] label,
        [data-testid="stCheckbox"] label p,
        [data-testid="stRadio"] label p {
            color: #E0F2FE !important;
            font-weight: 500 !important;
        }

        /* Text Inputs, TextAreas, Number Inputs, Selectboxes, Multiselects - Sky-Blue */
        div[data-baseweb="input"] > div,
        div[data-baseweb="textarea"] > div,
        div[data-baseweb="select"] > div {
            background-color: rgba(14, 90, 158, 0.78) !important;
            border: 1px solid rgba(125, 211, 252, 0.65) !important;
            border-radius: 10px !important;
            color: #FFFFFF !important;
        }

        div[data-baseweb="input"] input,
        div[data-baseweb="textarea"] textarea,
        div[data-baseweb="select"] span,
        div[data-baseweb="select"] input {
            color: #FFFFFF !important;
            -webkit-text-fill-color: #FFFFFF !important;
        }

        div[data-baseweb="input"] input::placeholder,
        div[data-baseweb="textarea"] textarea::placeholder {
            color: #93C5FD !important;
            -webkit-text-fill-color: #93C5FD !important;
        }

        div[data-baseweb="input"] > div:focus-within,
        div[data-baseweb="textarea"] > div:focus-within,
        div[data-baseweb="select"] > div:focus-within {
            border-color: #67E8F9 !important;
            box-shadow: 0 0 14px rgba(103, 232, 249, 0.45) !important;
        }

        /* Dropdown Menus & Select Icons */
        div[data-baseweb="select"] svg {
            fill: #67E8F9 !important;
        }
        ul[role="listbox"],
        div[data-baseweb="menu"] {
            background-color: #0E5A9E !important;
            border: 1px solid rgba(125, 211, 252, 0.65) !important;
        }
        ul[role="listbox"] li,
        div[data-baseweb="menu"] li {
            color: #E0F2FE !important;
        }
        ul[role="listbox"] li:hover,
        div[data-baseweb="menu"] li:hover {
            background-color: rgba(34, 211, 238, 0.25) !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_hero_hud(title: str, subtitle: str = "") -> None:
    """Render the bright glowing Scales of Justice + Orbital AI HUD banner."""
    subtitle_html = (
        f'<p style="margin:0.45rem 0 0 0; color:#E0F2FE; font-size:0.96rem;">{subtitle}</p>'
        if subtitle
        else ""
    )
    st.markdown(
        f"""
        <div style="
            background: radial-gradient(circle at 50% 50%, rgba(34, 211, 238, 0.26) 0%, rgba(20, 46, 98, 0.92) 74%);
            border: 1px solid rgba(103, 232, 249, 0.55);
            border-radius: 18px;
            padding: 1.6rem 2rem;
            margin-bottom: 1.4rem;
            display: flex;
            align-items: center;
            gap: 1.8rem;
            box-shadow: 0 8px 36px rgba(34, 211, 238, 0.24);
        ">
            <div style="flex-shrink:0;">
                <svg width="110" height="110" viewBox="0 0 120 120" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <defs>
                        <filter id="glow" x="-30%" y="-30%" width="160%" height="160%">
                            <feGaussianBlur stdDeviation="2.5" result="blur"/>
                            <feMerge>
                                <feMergeNode in="blur"/>
                                <feMergeNode in="SourceGraphic"/>
                            </feMerge>
                        </filter>
                    </defs>
                    <!-- Orbital Rings -->
                    <circle cx="60" cy="60" r="54" stroke="#67E8F9" stroke-opacity="0.5" stroke-width="1.4" stroke-dasharray="6 4"/>
                    <circle cx="60" cy="60" r="44" stroke="#A5F3FC" stroke-opacity="0.75" stroke-width="1.6" stroke-dasharray="18 6 4 6"/>
                    <!-- Orbital Nodes -->
                    <circle cx="14" cy="60" r="7" fill="#142B5C" stroke="#67E8F9" stroke-width="1.6" filter="url(#glow)"/>
                    <text x="14" y="63" text-anchor="middle" fill="#FFFFFF" font-size="6.5" font-family="Orbitron, sans-serif" font-weight="bold">AI</text>
                    <circle cx="106" cy="60" r="7" fill="#142B5C" stroke="#67E8F9" stroke-width="1.6" filter="url(#glow)"/>
                    <circle cx="60" cy="10" r="5" fill="#142B5C" stroke="#A5F3FC" stroke-width="1.4"/>
                    <circle cx="60" cy="110" r="5" fill="#142B5C" stroke="#A5F3FC" stroke-width="1.4"/>
                    <!-- Glowing Scales of Justice -->
                    <g filter="url(#glow)" stroke="#FFFFFF" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round">
                        <line x1="60" y1="30" x2="60" y2="82"/>
                        <line x1="42" y1="82" x2="78" y2="82"/>
                        <line x1="34" y1="40" x2="86" y2="40"/>
                        <!-- Left Pan -->
                        <line x1="34" y1="40" x2="25" y2="62"/>
                        <line x1="34" y1="40" x2="43" y2="62"/>
                        <path d="M24 62 Q34 71 44 62 Z" fill="#67E8F9" fill-opacity="0.95"/>
                        <!-- Right Pan -->
                        <line x1="86" y1="40" x2="77" y2="62"/>
                        <line x1="86" y1="40" x2="95" y2="62"/>
                        <path d="M76 62 Q86 71 96 62 Z" fill="#67E8F9" fill-opacity="0.95"/>
                    </g>
                </svg>
            </div>
            <div>
                <h1 style="margin:0; font-size:1.78rem; line-height:1.2; color:#FFFFFF;">{title}</h1>
                {subtitle_html}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_disclaimer() -> None:
    st.markdown(
        """
        <div class="disclaimer-banner">
            <strong>Educational Legal Information System:</strong> This AI Expert System demonstrates
            Knowledge Representation, Predicate Logic, and Rule-Based Reasoning using Bangladesh's
            <em>Consumer Rights Protection Act, 2009 (CRPA)</em>. It is for educational purposes only and
            does not constitute formal legal advice or replace a qualified advocate.
        </div>
        """,
        unsafe_allow_html=True,
    )
