import requests

def generate_meeting_summary(transcript):

    url = "http://localhost:11434/api/generate"

    prompt = f"""
    You are an AI Meeting Assistant.

    Analyze the following meeting transcript and provide:

    1. Meeting Summary
    2. Key Discussion Points
    3. Important Decisions
    4. Action Items and Tasks

    Keep the response clear and professional.

    Meeting Transcript:
    {transcript}
    """

    data = {
        "model": "qwen3:4b",
        "prompt": prompt,
        "stream": False
    }

    response = requests.post(url, json=data, timeout=300)
    response.raise_for_status()

    return response.json()["response"]
def chat_with_meeting(transcript, question):

    url = "http://localhost:11434/api/generate"

    prompt = f"""
    You are an intelligent AI Meeting Assistant.

    Answer the user's question using ONLY the meeting transcript.

    Rules:
    - Give accurate and clear answers.
    - Do not invent information.
    - If the answer is not available in the transcript,
      clearly say: "This information was not discussed in the meeting."
    - Keep answers concise and professional.

    Meeting Transcript:
    {transcript}

    User Question:
    {question}

    Answer:
    """

    data = {
        "model": "qwen3:4b",
        "prompt": prompt,
        "stream": False
    }

    response = requests.post(url, json=data, timeout=300)
    response.raise_for_status()

    return response.json()["response"]