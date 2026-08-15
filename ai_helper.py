import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def improve_resume(name, education, experience, skills, projects):

    prompt = f"""
You are an expert HR Resume Writer.

Create an ATS-friendly professional resume.

Candidate Name:
{name}

Education:
{education}

Experience:
{experience}

Skills:
{skills}

Projects:
{projects}

Write:
1. Professional Summary
2. Experience in Bullet Points
3. Skills Section
4. Projects Section

Return only resume content.
"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )
    
    return response.choices[0].message.content