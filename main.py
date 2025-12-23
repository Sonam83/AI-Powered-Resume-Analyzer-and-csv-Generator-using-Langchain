import streamlit as st
import zipfile
import tempfile
import os
import pandas as pd
from typing import TypedDict, List

from dotenv import load_dotenv
from pypdf import PdfReader
from docx import Document

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import JsonOutputParser

# --------------------------------------------------
# ENV SETUP
# --------------------------------------------------
load_dotenv()

os.environ["GOOGLE_API_KEY"]=os.getenv("gem")

# --------------------------------------------------
# STREAMLIT CONFIG
# --------------------------------------------------
st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="📄",
    layout="wide"
)

st.title("📄 AI-Powered Resume Analyzer & CSV Generator")
st.caption("LangChain + Gemini | Structured Resume Extraction")

# --------------------------------------------------
# TYPEDDICT SCHEMA (Python-side validation)
# --------------------------------------------------
class ResumeSchema(TypedDict, total=False):
    name: str
    email: str
    phone: str
    skills: List[str]
    experience_summary: str
    education_summary: str
    linkedin: str
    github: str
    file_name: str

# --------------------------------------------------
# OUTPUT PARSER (JSON – supported)
# --------------------------------------------------
parser = JsonOutputParser()

# --------------------------------------------------
# PROMPT TEMPLATE (STRICT JSON)
# --------------------------------------------------
prompt = PromptTemplate(
    template="""
You are an expert HR resume parser.

Convert the following resume text into a STRICT JSON object.

Rules:
- Output ONLY valid JSON (no markdown, no explanation)
- Use EXACTLY these keys:
  name, email, phone, skills, experience_summary, education_summary, linkedin, github
- skills MUST be a list of strings
- If any value is missing, return "" or []
- Do NOT add extra keys

Resume Text:
----------------
{resume_text}
----------------
""",
    input_variables=["resume_text"]
)

# --------------------------------------------------
# LLM INITIALIZATION
# --------------------------------------------------
llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash"
)

# --------------------------------------------------
# FILE READERS
# --------------------------------------------------
def read_pdf(file_path: str) -> str:
    reader = PdfReader(file_path)
    return "\n".join(page.extract_text() or "" for page in reader.pages)

def read_docx(file_path: str) -> str:
    doc = Document(file_path)
    return "\n".join(p.text for p in doc.paragraphs)

# --------------------------------------------------
# CORE EXTRACTION LOGIC
# --------------------------------------------------
def extract_structured_resume(resume_text: str) -> ResumeSchema:
    chain = prompt | llm | parser
    raw_output = chain.invoke({"resume_text": resume_text})

    # TypedDict-safe normalization
    structured: ResumeSchema = {
        "name": raw_output.get("name", ""),
        "email": raw_output.get("email", ""),
        "phone": raw_output.get("phone", ""),
        "skills": raw_output.get("skills", []),
        "experience_summary": raw_output.get("experience_summary", ""),
        "education_summary": raw_output.get("education_summary", ""),
        "linkedin": raw_output.get("linkedin", ""),
        "github": raw_output.get("github", "")
    }

    return structured

# --------------------------------------------------
# ZIP UPLOAD
# --------------------------------------------------
uploaded_zip = st.file_uploader(
    "📤 Upload ZIP file containing resumes (PDF / DOCX)",
    type=["zip"]
)

if uploaded_zip:
    with tempfile.TemporaryDirectory() as temp_dir:
        zip_path = os.path.join(temp_dir, "resumes.zip")
        with open(zip_path, "wb") as f:
            f.write(uploaded_zip.read())

        extract_dir = os.path.join(temp_dir, "extracted")
        with zipfile.ZipFile(zip_path, "r") as zip_ref:
            zip_ref.extractall(extract_dir)

        results: List[ResumeSchema] = []

        st.info("🔍 Processing resumes and extracting structured data...")

        for file_name in os.listdir(extract_dir):
            file_path = os.path.join(extract_dir, file_name)

            try:
                if file_name.lower().endswith(".pdf"):
                    text = read_pdf(file_path)
                elif file_name.lower().endswith(".docx"):
                    text = read_docx(file_path)
                else:
                    continue

                structured_resume = extract_structured_resume(text)
                structured_resume["file_name"] = file_name

                results.append(structured_resume)

            except Exception as e:
                st.error(f"❌ Failed to process {file_name}: {e}")

        # --------------------------------------------------
        # CSV OUTPUT
        # --------------------------------------------------
        if results:
            df = pd.DataFrame(results)

            st.success("✅ Resumes successfully converted to structured format")
            st.subheader("📊 Structured Resume Data")
            st.dataframe(df, use_container_width=True)

            csv = df.to_csv(index=False).encode("utf-8")

            st.download_button(
                label="⬇️ Download CSV",
                data=csv,
                file_name="structured_resume_data.csv",
                mime="text/csv"
            )
        else:
            st.warning("⚠️ No valid resumes found in the ZIP file")
