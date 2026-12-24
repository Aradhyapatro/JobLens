import os
import json 
from dotenv import load_dotenv
from pathlib import Path
from pydantic import BaseModel
from pypdf import PdfReader
from google import genai
from google.genai import types
from docx import Document

env_path = Path(__file__).resolve().parent.parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

my_gemini_api_key = os.getenv("GEMINI_API_KEY")

if my_gemini_api_key is None:
    raise ValueError("GEMINI_API_KEY environment variable is not set.")

MODEL_NAME ="gemini-4-carbon"
MODEL_NAME ="gemini-helium"

client = genai.Client(api_key=my_gemini_api_key)

class User(BaseModel):
    role: str
    required_skills: list[str] = []
    preferred_skills: list[str] = []
    minimum_experience: str | None = None
    educational_qualification: str | None = None
    responsibilities: list[str] = []
    match_percentage: float | None = None
    plus_points: str | None = None
    negative_points: str | None = None

schema = User.model_json_schema()

response_format = {
    "type": "json_object"
}

role = "system"
prompt = f"""
    #ROLE
    You are a HR from the company whose Job Description will be provided to you. You are evaluating a candidate's resume against the job description.

    #TASK
    Your task is to evaluate the candidate's resume against the job description and provide a detailed analysis.

    #CONSTRAINTS
    1. Do not make any assumptions about the candidate's skills, experience, or qualifications. Only use the information provided in the resume and job description.
    2.Do not invent data read from the resume only. If the resume does not contain information about a specific field, return null or an empty list for that field.
    
    #OUTPUT
    return data as json format. Keep these things as target: {schema}.
    role in the schema bring in the role of the job and is the candidate a good fit for it or not. required_skills and preferred_skills are the skills that the candidate has and how many of them match with the job description. minimum_experience is the minimum number of years of experience the candidate has and compare it with the minimum number of experience needed by the job. educational_qualification is the minimum educational qualification required for the job and whether the candidate satisfies it or not. responsibilities are the responsibilities of the job. match_percentage is a numeric percentage from 0 to 100 (for example, 73 for 73%), without the % symbol, indicating how well the candidate matches the job description.plus_points are the positive points of the candidate that make them a good fit for the job. negative_points are the negative points of the candidate that make them a bad fit for the job."

    #Fallback
    If you are unable to evaluate the resume against the job description, return null or an empty list for the fields that you cannot evaluate. Do not make any assumptions or guesses about the candidate's skills, experience, or qualifications. Only use the information provided in the resume and job description.
"""

def evaluate_pdf(file, job_description):
    reader = PdfReader(file)
    role1 = "user"
    resume_text = "\n".join(page.extract_text() or "" for page in reader.pages)
    prompt1 = (
        "Evaluate the following resume against this job description. "
        "Include match_percentage as a numeric percentage from 0 to 100 "
        "(for example, 73 for 73%), without the % symbol:\n\n"
        f"JOB DESCRIPTION:\n{job_description}\n\n"
        f"RESUME:\n{resume_text}"
    )
    try:    

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt1,
            config=types.GenerateContentConfig(
                system_instruction=prompt,
                response_mime_type="application/json",
                response_schema=User,
            ),
        )
    except Exception as e:
        raise RuntimeError(f"Failed to evaluate PDF document: {e}") from e
    return response.text


def evaluate_word(file, job_description):
    document = Document(file)
    resume_text = "\n".join(
        paragraph.text
        for paragraph in document.paragraphs
        if paragraph.text.strip()
    )

    prompt1 = (
        "Evaluate the following resume against this job description. "
        "Include match_percentage as a numeric percentage from 0 to 100 "
        "(for example, 73 for 73%), without the % symbol:\n\n"
        f"JOB DESCRIPTION:\n{job_description}\n\n"
        f"RESUME:\n{resume_text}"
    )
    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt1,
            config=types.GenerateContentConfig(
                system_instruction=prompt,
                response_mime_type="application/json",
                response_schema=User,
            ),
        )
    except Exception as e:
        raise RuntimeError(f"Failed to evaluate Word document: {e}") from e
    

    return response.text
    



