
import io
import zipfile
from xml.etree import ElementTree
 
import streamlit as st
from google import genai
from google.genai import types
 
MODEL = "gemini-3.5-flash-lite"
 
st.set_page_config(page_title="StudyMate", page_icon="💬", layout="centered")
 
st.markdown(
    """
    <style>
    .block-container {max-width: 760px; padding-top: 3rem;}
    .stButton button, .stDownloadButton button {border-radius: 12px; width: 100%;}
    .hero {border: 1px solid rgba(128,128,128,.3); border-radius: 18px;
           padding: 28px; margin-bottom: 16px; text-align: center;}
    </style>
    """,
    unsafe_allow_html=True,
)
 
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
    st.header("💬 StudyMate")
    st.button("+ New chat", on_click=new_chat, type="primary")
 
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
        "<div class='hero'><h2>What can I help you with?</h2>"
        "<p>Ask anything, or add files in the sidebar and ask about them.</p></div>",
        unsafe_allow_html=True,
    )
    prompts = {
        "Summarize my notes": "Summarize my notes in simple points.",
        "Explain a concept": "Ask me which concept I want explained, then explain it simply.",
        "Quiz me": "Ask me 3 quiz questions on my notes, or ask me for a topic.",
        "Study plan": "Help me make a study plan. Ask what I am studying.",
    }
    columns = st.columns(2)
    for i, (label, prompt) in enumerate(prompts.items()):
        if columns[i % 2].button(label):
            suggestion = prompt
 
for message in messages:
    with st.chat_message(message["role"]):
        st.markdown(message["text"])
 
question = st.chat_input("Ask a question...") or suggestion
 
if question:
    messages.append({"role": "user", "text": question})
    with st.chat_message("user"):
        st.markdown(question)
    with st.chat_message("assistant"):
        try:
            with st.spinner("Thinking..."):
                client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
                answer = client.models.generate_content(
                    model=MODEL, contents=build_request(messages)
                ).text or "No answer was returned. Please try again."
            messages.append({"role": "assistant", "text": answer})
            st.rerun()
        except Exception as error:
            messages.pop()
            st.error(f"Something went wrong: {error}")
 
if messages:
    export = "\n\n".join(f"**{m['role']}:** {m['text']}" for m in messages)
    st.sidebar.download_button("Download this chat", export, file_name="chat.md")
