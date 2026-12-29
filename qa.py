

import io
import zipfile
from xml.etree import ElementTree
 
import streamlit as st
from google import genai
from google.genai import types
 
MODEL = "gemini-3.5-flash-lite"
 
st.set_page_config(page_title="Nova AI", page_icon="✨", layout="centered")
 
st.markdown(
    """
    <style>
    .stApp {background: radial-gradient(circle at top, #2a1b4d 0%, #0f1020 55%);}
    [data-testid="stHeader"] {background: transparent;}
    [data-testid="stSidebar"] {background: #0b0c18; border-right: 1px solid #2d2f4a;}
    .block-container {max-width: 800px; padding-top: 3rem;}
    .brand {font-size: 1.6rem; font-weight: 800;}
    .glow {background: linear-gradient(90deg, #a78bfa, #2dd4bf);
           -webkit-background-clip: text; -webkit-text-fill-color: transparent;}
    .hero {text-align: center; padding: 40px 0 28px;}
    .hero h1 {font-size: 2.6rem;}
    .hero p {color: #a9abc6;}
    .stButton button, .stDownloadButton button {width: 100%; border-radius: 14px;
        border: 1px solid #3a3c5e; transition: 0.2s;}
    .stButton button:hover {border-color: #a78bfa; transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(167,139,250,.25);}
    [data-testid="stChatMessage"] {background: rgba(255,255,255,.05);
        border: 1px solid rgba(255,255,255,.08); border-radius: 18px; padding: 14px;}
    </style>
    """,
    unsafe_allow_html=True,
)
 
AVATARS = {"user": "🧑", "assistant": "✨"}
STYLES = {
    "Balanced": "Answer clearly and helpfully.",
    "Simple": "Explain like I am a beginner, using short sentences and an example.",
    "Detailed": "Give a thorough, well organised answer with headings and examples.",
}
 
state = st.session_state
if "chats" not in state:
    state.chats = [[]]
    state.current = 0
 
 
def read_docx(data):
    ns = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    with zipfile.ZipFile(io.BytesIO(data)) as docx:
        root = ElementTree.fromstring(docx.read("word/document.xml"))
    return "\n".join(
        "".join(t.text or "" for t in p.iter(f"{ns}t")) for p in root.iter(f"{ns}p")
    )
 
 
def new_chat():
    if state.chats[state.current]:
        state.chats.append([])
        state.current = len(state.chats) - 1
 
 
with st.sidebar:
    st.markdown("<div class='brand'>✨ <span class='glow'>Nova AI</span></div>", unsafe_allow_html=True)
    st.button("＋ New chat", on_click=new_chat, type="primary")
    style = st.selectbox("Answer style", list(STYLES))
 
    st.subheader("History")
    for i, chat in enumerate(state.chats):
        title = chat[0]["text"][:30] if chat else "New chat"
        label = f"▸ {title}" if i == state.current else title
        if st.button(label, key=f"chat{i}"):
            state.current = i
            st.rerun()
 
    st.divider()
    st.subheader("Sources")
    files = st.file_uploader(
        "Upload files", type=["pdf", "docx", "txt", "md", "csv"], accept_multiple_files=True
    )
    notes = st.text_area("Or paste notes", placeholder="Paste notes here...")
 
messages = state.chats[state.current]
 
 
def build_request(history):
    parts = []
    for file in files or []:
        data = file.getvalue()
        if file.name.lower().endswith(".pdf"):
            parts.append(types.Part.from_bytes(data=data, mime_type="application/pdf"))
        else:
            if file.name.lower().endswith(".docx"):
                text = read_docx(data)
            else:
                text = data.decode("utf-8", errors="ignore")
            parts.append(types.Part.from_text(text=f"File {file.name}:\n{text}"))
    if notes.strip():
        parts.append(types.Part.from_text(text=f"Notes:\n{notes}"))
    talk = "\n".join(f"{m['role']}: {m['text']}" for m in history)
    parts.append(types.Part.from_text(text=f"Conversation so far:\n{talk}\nassistant:"))
    return parts
 
 
suggestion = None
if not messages:
    st.markdown(
        "<div class='hero'><h1><span class='glow'>Hi, I'm Nova ✨</span></h1>"
        "<p>Your AI assistant. Ask me anything, or add a file and ask about it.</p></div>",
        unsafe_allow_html=True,
    )
    prompts = {
        "💡 Explain something": "Explain how the internet works.",
        "✍️ Help me write": "Help me write a polite email to my lecturer. Ask me what it is about.",
        "🧠 Quiz me": "Give me 3 general knowledge quiz questions.",
        "📅 Plan my study": "Help me make a study plan. Ask what I am studying.",
    }
    columns = st.columns(2)
    for i, (label, prompt) in enumerate(prompts.items()):
        if columns[i % 2].button(label):
            suggestion = prompt
 
for message in messages:
    with st.chat_message(message["role"], avatar=AVATARS[message["role"]]):
        st.markdown(message["text"])
 
question = st.chat_input("Message Nova...") or suggestion
 
 
def stream_answer(history):
    client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
    stream = client.models.generate_content_stream(
        model=MODEL,
        contents=build_request(history),
        config=types.GenerateContentConfig(
            system_instruction="You are Nova, a friendly AI assistant. " + STYLES[style]
        ),
    )
    for chunk in stream:
        if chunk.text:
            yield chunk.text
 
 
if question:
    messages.append({"role": "user", "text": question})
    with st.chat_message("user", avatar=AVATARS["user"]):
        st.markdown(question)
    with st.chat_message("assistant", avatar=AVATARS["assistant"]):
        try:
            answer = st.write_stream(stream_answer(messages))
            messages.append(
                {"role": "assistant", "text": answer or "No answer was returned. Please try again."}
            )
            st.rerun()
        except Exception as error:
            messages.pop()
            st.error(f"Something went wrong: {error}")
 
if messages:
    export = "\n\n".join(f"**{m['role']}:** {m['text']}" for m in messages)
    st.sidebar.download_button("Download this chat", export, file_name="chat.md")
