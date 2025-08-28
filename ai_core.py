import os
import json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# --- Existing Functions (Unchanged) ---
def generate_questions(material):
    prompt = f"""
    You are an expert educator. Based on the following text, generate 5 insightful questions
    that test a user's understanding of the key concepts. Return the questions as a
    JSON object with a single key "questions" which contains a list of strings.

    Example Format: {{"questions": ["What is the main idea?", "How does X relate to Y?"]}}

    MATERIAL:
    \"\"\"
    {material}
    \"\"\"
    """
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"} 
    )
    response_content = response.choices[0].message.content
    try:
        json_response = json.loads(response_content)
        return json_response["questions"]
    except (json.JSONDecodeError, KeyError) as e:
        print(f"Error parsing JSON from AI response: {e}")
        return ["Sorry, I couldn't generate questions for this text. Please try again."]

def get_feedback(material, question, user_answer):
    prompt = f"""
    You are an AI Tutor. Your personality is encouraging, patient, and helpful. 
    Your task is to evaluate a user's answer to a question based *only* on the provided source material.

    **Instructions for Your Response:**
    1.  **Analyze the User's Answer:**
        - If the answer is correct, start with positive reinforcement (e.g., "Exactly!", "Great job!", "That's right!"). Then, briefly explain WHY it's correct, perhaps adding a small, interesting detail from the text.
        - If the answer is partially correct, praise the part they got right first (e.g., "You're on the right track!"). Then, gently correct the part they missed, guiding them to the right information in the text.
        - If the answer is completely incorrect, be encouraging, not critical. Say something like, "Not quite, but that's a good thought. Let's look at the text." Then, explain the correct answer clearly.
        - **If the user says "I don't know" or something similar, respond with empathy. Say something like, "No problem at all! This can be a tricky topic." Then, provide a clear and simple explanation of the correct answer.**

    2.  **Tone**: Maintain a friendly, conversational, and supportive tone throughout. Do not sound like a robotic or "brainless" bot. Act like a real human tutor who wants the student to succeed.

    **CONTEXT:**
    - **Source Material:** \"\"\"{material}\"\"\"
    - **Question:** \"\"\"{question}\"\"\"
    - **User's Answer:** \"\"\"{user_answer}\"\"\"

    Now, provide your feedback based on these instructions.
    """
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content

# --- New Audio Functions ---
def transcribe_audio(audio_file_path):
    """Transcribes audio using the Whisper API."""
    with open(audio_file_path, "rb") as audio_file:
        transcript = client.audio.transcriptions.create(
            model="whisper-1",
            file=audio_file
        )
    return transcript.text

def synthesize_speech(text):
    """Synthesizes speech using the TTS API and returns the audio content."""
    response = client.audio.speech.create(
        model="tts-1",
        voice="alloy",
        input=text
    )
    # Returns the raw audio data
    return response.content