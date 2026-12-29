<# Nova AI

A chatbot that answers questions and can use your own files as context.

**Live demo:** https://question-answering-h6cxjyv8wp2o9ru4ksatuy.streamlit.app/

## Features

- Chat interface that remembers the conversation
- Accepts PDF, DOCX, TXT, MD and CSV files, or pasted notes
- Three answer styles: Balanced, Simple and Detailed
- Chat history for the current session
- Option to download a chat

## How it works

The app sends your question, the conversation and any files or notes to Google's Gemini model through its API, then displays the answer as it arrives. Gemini is a pretrained model, so no training was done for this project.

## Built with

- Python
- Streamlit
- Google Gemini API

## Limitations

Answers can be wrong, so check important information. Chat history is lost when the page is refreshed. Do not upload sensitive files.

## Author

Ikedum Zoe C.

🐍 **Python** · 🎈 **Streamlit** · 🧠 **Google Gemini** (pretrained model, used through its API)
