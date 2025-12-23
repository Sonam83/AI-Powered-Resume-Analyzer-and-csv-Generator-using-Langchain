# AI-Powered-Resume-Analyzer-and-csv-Generator-using-Langchain

# Overview

Recruiters and HR teams often receive resumes in bulk, usually as ZIP files containing PDFs or DOCX documents with varying formats and layouts.
Manually reviewing and extracting candidate details from these resumes is time-consuming, repetitive, and error-prone.

This project automates the process using LLMs and structured output pipelines, converting unstructured resume text into clean, structured, analytics-ready data.

# Key Features

📂 Upload a ZIP file containing multiple resumes

📄 Supports PDF and DOCX resume formats

🧠 Uses Google Gemini (LLM) via LangChain for intelligent extraction

🧾 Converts unstructured resume text into strict JSON output

📊 Enforces structure using Python TypedDict + JSON parsing

⬇️ Aggregates results into a downloadable CSV file

🖥️ Interactive and user-friendly Streamlit interface

# Problem Statement

HR teams struggle to efficiently analyze large volumes of resumes

Resume formats vary widely (fonts, layouts, file types)

Manual extraction of skills, experience, and links is inconsistent

Lack of structured data limits filtering, ranking, and analytics

# Solution Approach

This system builds an LLM-powered resume processing pipeline that:

Reads resumes from a ZIP file

Extracts raw text from PDF and DOCX documents

Uses a carefully designed prompt to guide the LLM

Converts unstructured text into strict JSON output

Validates and normalizes data using TypedDict

Aggregates all results into a CSV for easy analysis

# Tech Stack

Python

Streamlit – UI & interaction

LangChain (Core & Community) – LLM orchestration

Google Gemini (ChatGoogleGenerativeAI) – Resume understanding

Pandas – Data aggregation & CSV generation

pypdf / python-docx – Resume parsing
