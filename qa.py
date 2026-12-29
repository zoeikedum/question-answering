import streamlit as st
from google import genai

MODEL = "gemini-3.5-flash-lite"

st.set_page_config(page_title="Question and Answer")
st.title("Question and Answer")


def ask_gemini(contents):
    try:
        client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
        response = client.models.generate_content(model=MODEL, contents=contents)
        return response.text or "No answer was returned. Please try again."
    except Exception as error:
        st.error(f"Something went wrong: {error}")
        st.stop()


question = st.text_input("Ask a question")
if st.button("Get answer") and question.strip():
    with st.spinner("Thinking..."):
        st.write(ask_gemini(question))
