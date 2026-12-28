"""Shared visual theme and page heading for the Streamlit app."""

from html import escape

import streamlit as st


THEME_CSS = """
<style>
:root {
  --ink: #17213d;
  --muted: #64708b;
  --primary: #5146e5;
  --cyan: #12b8c5;
  --surface: rgba(255, 255, 255, 0.94);
  --line: #e4e9f3;
}

[data-testid="stAppViewContainer"] {
  background:
    radial-gradient(ellipse at 82% 0%, rgba(84, 105, 255, .09), transparent 32%),
    linear-gradient(150deg, #f8faff 0%, #f1f5fc 100%);
  color: var(--ink);
}
[data-testid="stHeader"] { background: transparent; }
[data-testid="stMain"] .block-container {
  max-width: 1480px;
  padding: 2rem 2.4rem 3.5rem;
}
[data-testid="stSidebar"] {
  background: linear-gradient(165deg, #101a39 0%, #172554 58%, #123d61 100%);
}
[data-testid="stSidebar"] * { color: #e6edff; }
[data-testid="stSidebarNavLink"] {
  border-radius: 10px;
  margin: .15rem .55rem;
  transition: background .2s ease, transform .2s ease;
}
[data-testid="stSidebarNavLink"]:hover {
  background: rgba(255,255,255,.12);
  transform: translateX(2px);
}
[data-testid="stSidebarNavLink"][aria-current="page"] {
  background: linear-gradient(95deg, rgba(102, 91, 255, .44), rgba(18, 184, 197, .2));
  box-shadow: inset 3px 0 #72e0df;
}

.app-hero {
  position: relative;
  overflow: hidden;
  margin: .25rem 0 1.7rem;
  padding: 1.8rem 2.1rem;
  border: 1px solid rgba(255,255,255,.18);
  border-radius: 22px;
  color: #fff;
  background: linear-gradient(112deg, #111b40 0%, #37349b 55%, #087f91 100%);
  box-shadow: 0 16px 38px rgba(31, 45, 107, .18);
}
.app-hero:after {
  content: "";
  position: absolute;
  width: 250px;
  height: 250px;
  right: -60px;
  top: -145px;
  border: 1px solid rgba(255,255,255,.2);
  border-radius: 50%;
  box-shadow: 0 0 0 28px rgba(255,255,255,.035), 0 0 0 58px rgba(255,255,255,.025);
}
.app-hero-kicker {
  display: block;
  margin-bottom: .45rem;
  color: #a7f3ed;
  font-size: .73rem;
  font-weight: 800;
  letter-spacing: .14em;
  text-transform: uppercase;
}
.app-hero h1 {
  position: relative;
  z-index: 1;
  margin: 0;
  color: #fff;
  font-size: clamp(1.8rem, 3vw, 2.5rem);
  font-weight: 780;
  letter-spacing: -.035em;
}
.app-hero p {
  position: relative;
  z-index: 1;
  max-width: 760px;
  margin: .55rem 0 0;
  color: #e0e9ff;
  font-size: 1rem;
}

h2, h3 { color: var(--ink); letter-spacing: -.02em; }
[data-testid="stMetric"] {
  min-height: 108px;
  padding: .8rem .85rem;
  border: 1px solid var(--line);
  border-radius: 16px;
  background: var(--surface);
  box-shadow: 0 7px 20px rgba(35, 51, 91, .055);
}
[data-testid="stMetricLabel"],
[data-testid="stMetricLabel"] p {
  color: var(--muted);
  font-size: .82rem;
  font-weight: 650;
  line-height: 1.25;
  white-space: normal;
  overflow-wrap: anywhere;
}
[data-testid="stMetricValue"],
[data-testid="stMetricValue"] div {
  color: #27346b;
  font-size: 1.8rem;
  font-weight: 760;
  line-height: 1.08;
}
[data-testid="stMetricDelta"] { font-weight: 650; }

[data-testid="stVerticalBlockBorderWrapper"] {
  border-color: var(--line);
  border-radius: 17px;
  background: rgba(255,255,255,.72);
  box-shadow: 0 7px 22px rgba(35, 51, 91, .045);
}
[data-testid="stDataFrame"], [data-testid="stTable"] {
  overflow: hidden;
  border: 1px solid var(--line);
  border-radius: 14px;
  background: #fff;
}
[data-testid="stTextInput"] input,
[data-testid="stTextArea"] textarea,
[data-testid="stSelectbox"] [data-baseweb="select"] > div {
  border-color: #dce3f0;
  border-radius: 10px;
  background: rgba(255,255,255,.94);
}
[data-testid="stTextInput"] input:focus,
[data-testid="stTextArea"] textarea:focus {
  border-color: var(--primary);
  box-shadow: 0 0 0 2px rgba(81,70,229,.13);
}
[data-testid="stSlider"] [role="slider"] { background: var(--primary); }
[data-testid="stProgressBar"] > div > div {
  background: linear-gradient(90deg, #5146e5, #12b8c5);
}
div.stButton > button, [data-testid="stDownloadButton"] button {
  min-height: 2.7rem;
  border-radius: 10px;
  font-weight: 680;
  transition: transform .18s ease, box-shadow .18s ease;
}
div.stButton > button:hover, [data-testid="stDownloadButton"] button:hover {
  transform: translateY(-1px);
  box-shadow: 0 7px 18px rgba(81,70,229,.16);
}
div.stButton > button[kind="primary"],
[data-testid="stBaseButton-primary"] {
  border: 0;
  color: white;
  background: linear-gradient(100deg, #5146e5, #168fae);
}
[data-testid="stAlert"] { border-radius: 12px; }
[data-testid="stExpander"] {
  border-color: var(--line);
  border-radius: 13px;
  background: rgba(255,255,255,.76);
}
[data-testid="stTabs"] [role="tab"] { font-weight: 650; }
@media (max-width: 760px) {
  [data-testid="stMain"] .block-container { padding: 1.1rem 1rem 2rem; }
  .app-hero { padding: 1.4rem 1.25rem; border-radius: 17px; }
}
</style>
"""


def render_page_header(title: str, subtitle: str, section: str) -> None:
    st.markdown(THEME_CSS, unsafe_allow_html=True)
    st.markdown(
        f"""
        <section class="app-hero">
          <span class="app-hero-kicker">{escape(section)}</span>
          <h1>{escape(title)}</h1>
          <p>{escape(subtitle)}</p>
        </section>
        """,
        unsafe_allow_html=True,
    )
