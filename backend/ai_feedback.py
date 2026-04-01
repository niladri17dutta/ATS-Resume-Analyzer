import os
import json
from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables from a .env file if it exists
load_dotenv()

# Ensure the OpenAI API key is fetched
API_KEY = os.environ.get("OPENAI_API_KEY")

# Initialize the OpenAI client natively
client = OpenAI(api_key=API_KEY) if API_KEY else None

def get_resume_feedback(resume_text: str, job_description: str) -> list[str]:
    """
    Sends the resume and job description to OpenAI's API and requests
    3 to 5 actionable bullet points on how to improve the resume for this specific job.

    Returns:
        list[str]: A list of suggestion strings. Returns an error string inside a list
                   if the API key is missing or the API call fails.
    """
    if not client:
        return ["AI Insight unavailable: OPENAI_API_KEY is not set in your .env file."]

    prompt = f"""
    You are an expert technical recruiter and Applicant Tracking System (ATS) expert.
    I am providing you with a candidate's resume and a target job description.

    JOB DESCRIPTION:
    {job_description[:3000]} # Truncated to avoid token limits

    CANDIDATE'S RESUME:
    {resume_text[:4000]} # Truncated to avoid token limits

    Analyze the resume against the job description. Find gaps where the candidate is missing key skills requested in the job, or where their phrasing could be stronger based on the job requirements.

    Provide exactly 3 to 5 highly specific, actionable suggestions on how the candidate can improve their resume for THIS SPECIFIC job. 
    Format your response as a valid JSON list of strings. 
    Do not use markdown blocks outside the JSON itself. Just return the raw JSON array.
    Example format:
    [
        "Your summary is too generic. Rewrite it to explicitly mention your 5 years in Python and REST APIs as requested in the JD.",
        "You listed 'React' as a skill, but you didn't mention any projects using it. Add a bullet point under your last job detailing a React project."
    ]
    """

    try:
        # Use gpt-4o-mini as it is wicked fast, incredibly cheap, and perfect for this.
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You output only raw, valid JSON arrays."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            response_format={ "type": "json_object" } # Safe fallback although array is requested
        )
        
        # Safely extract text from the OpenAI response
        text_response = response.choices[0].message.content.strip()

        # Clean up any potential markdown formatting wrapping the array
        if text_response.startswith("```json"):
            text_response = text_response[7:]
        if text_response.startswith("```"):
            text_response = text_response[3:]
        if text_response.endswith("```"):
            text_response = text_response[:-3]

        text_response = text_response.strip()

        # Some newer models inject an object wrapping the array when using json_object mode
        # E.g. {"suggestions": ["tip 1", "tip 2"]}
        parsed_json = json.loads(text_response)
        
        if isinstance(parsed_json, dict):
            # Extract the first available list within the dictionary
            for key, val in parsed_json.items():
                if isinstance(val, list):
                    return [str(v) for v in val]
            return ["OpenAI provided feedback, but the format could not be parsed."]
        elif isinstance(parsed_json, list):
            return [str(s) for s in parsed_json]
        else:
            return ["OpenAI provided feedback in an unexpected structure."]

    except Exception as e:
        print(f"[ai_feedback] Error connecting to OpenAI: {e}")
        return [f"OpenAI Error: {str(e)}"]
