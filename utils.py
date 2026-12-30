import os

from dotenv import load_dotenv
import streamlit as st
from pypdf import PdfReader


# Load .env keys once when this module starts.
load_dotenv()


# Get a secret key from the environment or Streamlit secrets.
def get_key(name):
    value = os.getenv(name)
    if value:
        return value.strip()
    try:
        value = st.secrets[name]
    except Exception:
        value = None
    if not value:
        raise Exception(f"A required API key is missing. Open your .env file, add {name}, and restart the app.")
    return str(value).strip()


# Read a PDF from memory and return a safe amount of resume text.
def read_resume(uploaded_file):
    try:
        # Check the extension again because the uploader is not the only safety boundary.
        file_name = getattr(uploaded_file, "name", "")
        if not file_name.lower().endswith(".pdf"):
            raise Exception("That file is not a PDF. Please upload your resume as a .pdf file.")

        reader = PdfReader(uploaded_file)
        if reader.is_encrypted:
            raise Exception("I couldn't open this PDF. It may be damaged or password-protected. Please try another file.")

        # Join every page with a blank line and strip the surrounding whitespace.
        text = "\n\n".join((page.extract_text() or "") for page in reader.pages).strip()
        if len(text) < 100:
            raise Exception("I couldn't find any text in this PDF. It may be a scanned picture. Please upload a PDF where you can select and copy the text.")
        return text[:6000]
    except Exception as error:
        # Preserve the known friendly PDF errors and translate every open failure to E5.
        message = str(error)
        if message in {
            "That file is not a PDF. Please upload your resume as a .pdf file.",
            "I couldn't open this PDF. It may be damaged or password-protected. Please try another file.",
            "I couldn't find any text in this PDF. It may be a scanned picture. Please upload a PDF where you can select and copy the text.",
        }:
            raise
        raise Exception("I couldn't open this PDF. It may be damaged or password-protected. Please try another file.")


# Remove line breaks and extra spaces, then limit text to a maximum length.
def clean_one_line(text, max_length):
    clean = " ".join(str(text).split())
    return clean[:max_length]
