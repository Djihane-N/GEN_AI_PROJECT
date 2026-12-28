import streamlit as st

CSS = """<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@600;800&family=Figtree:wght@400;600&display=swap');
html, body, .stApp, .stApp p, .stApp label, .stApp button, .stApp textarea {font-family:'Figtree',sans-serif}
.stApp h1,.stApp h2,.stApp h3,.brand,.hero b {font-family:'Bricolage Grotesque',sans-serif;letter-spacing:-.01em}
.block-container {max-width:860px;padding-top:3.5rem}
[data-testid="stSidebar"] {background:#35333D}
[data-testid="stSidebar"] :is(p,label,span,summary) {color:#F8F5F4}
[data-testid="stSidebar"] button {justify-content:flex-start;border:0;background:transparent;border-radius:10px}
[data-testid="stSidebar"] button[kind="primary"] {background:#835D6A}
[data-testid="stSidebar"] button[kind="primary"] :is(p,span) {color:#fff;font-weight:600}
[data-testid="stSidebar"] button:hover:not([kind="primary"]) {background:#4A4753}
.brand {font-size:1.6rem;font-weight:800;color:#fff;margin-bottom:.5rem}
/* signature: the page header is a ruled exercise-book sheet with a margin line */
.hero {background:repeating-linear-gradient(#fff 0 31px,#E9E1E2 31px 32px);
  border:1px solid #E9E1E2;border-radius:6px 20px 20px 6px;padding:0 24px 0 62px;
  position:relative;margin-bottom:1.2rem;line-height:32px}
.hero:before {content:"";position:absolute;left:42px;top:0;bottom:0;width:2px;background:#C99A83}
.hero b {display:block;font-size:1.8rem;line-height:64px}
.hero span {display:block;padding-bottom:16px}
[class*="st-key-msg_"] [data-testid="stChatMessage"] {background:#fff;border:1px solid #E9E1E2;border-radius:4px 18px 18px 18px}
[class*="st-key-msg_user"] [data-testid="stChatMessage"] {background:#E8D5DA;border-radius:18px 4px 18px 18px;margin-left:12%}
.stApp [data-testid="stMetric"] {background:#fff;border:1px solid #E9E1E2;border-radius:14px;padding:14px 16px}
.st-key-card {background:#fff;border:1px solid #E9E1E2;border-radius:18px;padding:22px}
.stMain button {border-radius:10px}
.st-key-card [role="radiogroup"] label {width:100%;border:1px solid #E9E1E2;border-radius:12px;padding:12px;margin-bottom:6px}
.st-key-card [role="radiogroup"] label:has(input:checked) {background:#E8D5DA;border-color:#835D6A}
@media (max-width:640px) {.hero{padding-left:54px} [class*="st-key-msg_user"] [data-testid="stChatMessage"]{margin-left:0}}
.stApp, [data-testid="stHeader"] {background:#F8F5F4}
[data-testid="stCaptionContainer"] p {color:#77717A}
[data-testid="stSidebar"] :is([data-testid="stCaptionContainer"] p,[data-testid="stSliderThumbValue"]) {color:#E8D5DA}
[data-testid^="stChatMessageAvatar"] {background:#835D6A;color:#fff}
[data-testid="stExpander"] details, [data-testid="stChatInput"] > div {border-color:#E9E1E2}
[data-testid="stAlertContainer"] {background:#fff;color:#35333D;border:1px solid #E9E1E2;border-left:4px solid #C99A83}
[data-testid="stAlertContainer"] :is(p,span) {color:#35333D}
[data-testid="stAlertContainer"]:has([data-testid="stAlertContentSuccess"]) {border-left-color:#35333D}
[data-testid="stAlertContainer"]:has([data-testid="stAlertContentError"]) {background:#E8D5DA;border-left-color:#835D6A}
button:focus-visible {outline:2px solid #C99A83;outline-offset:2px}
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {opacity:1}
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {color:#E8D5DA}
</style>"""


def apply_style():
    st.markdown(CSS, unsafe_allow_html=True)


def hero(title, text):
    # only fixed strings from our code are passed here (no user input)
    st.markdown(f'<div class="hero"><b>{title}</b><span>{text}</span></div>', unsafe_allow_html=True)
