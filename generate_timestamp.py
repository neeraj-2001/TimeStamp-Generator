import google.generativeai as genai
import os



API_KEY = os.environ.get("GEMINI_API_KEY")
if not API_KEY:
    raise RuntimeError("GEMINI_API_KEY environment variable not set")

genai.configure(api_key=API_KEY)

model = genai.GenerativeModel(
    model_name="gemini-2.0-flash",
    generation_config={
        "temperature": 0.8,
        "top_p": 0.9,
        "max_output_tokens": 2048,
    },
)



def evaluate_timestamps(captions):
    transcript_text = "\n".join(captions)

    prompt = f"""
You are given a YouTube transcript with timestamps.

Extract ONLY important moments.

Format:
00:00 Intro
02:10 Concept
05:30 Example

Transcript:
{transcript_text}
"""

    response = model.generate_content(prompt)
    return response.text.strip()
