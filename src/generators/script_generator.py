import os
import json
import google.generativeai as genai
from openai import OpenAI
from ..config import GEMINI_API_KEY, OPENAI_API_KEY, SCRIPT_PROVIDER

def generate_script(topic):
    """
    Generates a video script for a YouTube Short based on the given topic.
    Returns a list of dicts: [{'text': '...', 'visual': '...'}]
    """
    
    system_prompt = """
    You are a professional YouTube Shorts scriptwriter. 
    Create a compelling, fast-paced script for a 30-60 second video.
    
    The output MUST be a JSON list of objects, where each object represents a scene.
    Each object must have:
    - "text": The narration text (keep it punchy and short).
    - "visual": A search query for stock footage (3-5 keywords max). IMPORTANT: You MUST include the specific Niche/Topic keyword in evey single visual query (e.g. "Minecraft steve", "Minecraft parkour", NOT just "man running").
    
    Example output:
    [
        {"text": "Did you know honey never spoils?", "visual": "honey jar spoon golden food"},
        {"text": "Archeologists found edible honey in ancient Egyptian tombs.", "visual": "ancient egypt pyramid tomb interior"}
    ]
    """
    
    user_prompt = f"Topic/Request: {topic}"
    
    if SCRIPT_PROVIDER == 'google' or SCRIPT_PROVIDER == 'gemini':
        if not GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY not found in .env")
            
        genai.configure(api_key=GEMINI_API_KEY)
        model = genai.GenerativeModel('gemini-flash-lite-latest')
        response = model.generate_content(system_prompt + "\n\n" + user_prompt)
        # Clean up code blocks if present
        text = response.text.replace("```json", "").replace("```", "").strip()
        return json.loads(text)
        
    elif SCRIPT_PROVIDER == 'openai':
        if not OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY not found in .env")
            
        client = OpenAI(api_key=OPENAI_API_KEY)
        response = client.chat.completions.create(
            model="gpt-4-turbo-preview",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            response_format={"type": "json_object"}
        )
        data = json.loads(response.choices[0].message.content)
        # Handle cases where the model wraps it in a key like "scenes"
        if isinstance(data, dict):
            return data.get("scenes", data.get("script", list(data.values())[0]))
        return data
        
    else:
        return [
            {"text": f"Welcome to a short video about {topic}.", "visual": "cinematic intro abstract"},
            {"text": "This is a placeholder script because no valid API key was found.", "visual": "coding computer matrix code"},
            {"text": "Please configure your .env file to generate real scripts.", "visual": "error glitch screen"}
        ]

def generate_script_from_audio(audio_path, topic_context=""):
    """
    Generates a script by analyzing the audio of a source video (Semantic Remixing).
    Uses Gemini 1.5 Flash (Multimodal).
    """
    if not GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY required for Semantic Remixing")
    
    genai.configure(api_key=GEMINI_API_KEY)
    
    # 1. Upload Audio to Gemini
    print(f"Uploading audio for analysis: {audio_path}")
    try:
        # We need the file API
        audio_file = genai.upload_file(path=audio_path)
    except Exception as e:
        print(f"Upload failed: {e}")
        # Fallback to text prompt if upload fails
        return generate_script(topic_context)
    
    # 2. Generate Content
    system_prompt = """
    You are a Viral Content Remixer. 
    Your task is to LISTEN to the provided audio file (which is a viral video) and create a NEW, IMPROVED script based on it.
    
    GOAL:
    - Keep the core value/jokes/facts of the original.
    - REWRITE it to be punchier, 20% faster, and more engaging.
    - Create a JSON list of scenes (text + visual search terms).
    
    OUTPUT FORMAT:
    [
        {"text": "Refined narration...", "visual": "specific visual search query"},
        ...
    ]
    """
    
    model = genai.GenerativeModel('gemini-1.5-flash')
    
    try:
        response = model.generate_content([system_prompt, audio_file])
        
        # Clean up code blocks
        text = response.text.replace("```json", "").replace("```", "").strip()
        data = json.loads(text)
        return data
        
    except Exception as e:
        print(f"Semantic Analysis failed: {e}")
        # Fallback
        return generate_script(topic_context)

def generate_metadata(script_data, topic=""):
    """
    Generates YouTube Title, Description, and Tags based on the script and topic.
    """
    script_text = " ".join([item['text'] for item in script_data])
    
    prompt = f"""
    You are a YouTube Metadata Expert.
    Your goal is to write the actual Title, Description, and Tags for this specific video script.
    
    Script Content: "{script_text}"
    
    INSTRUCTIONS:
    1. TITLE: Must be specific to the video topic. (e.g. "5 Minecraft Secrets" is better than "OMG VIRAL"). Must be under 60 chars.
    2. DESCRIPTION: Summarize the ACTUAL content of the video. Mention specific keywords found in the script.
    3. TAGS: 15 tags that describe the specific niche and topic (e.g. #Minecraft, #Gaming) mixed with 2-3 viral tags (#shorts).
    
    Return ONLY a JSON object with this format:
    {{
        "title": "Specific Topic Title",
        "description": "Description of the actual video content...",
        "tags": "tag1, tag2, tag3, #shorts, ..."
    }}
    """
    
    try:
        # Ensure GEMINI_API_KEY is configured if using Gemini for metadata
        if not GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY not found in .env for metadata generation")
        genai.configure(api_key=GEMINI_API_KEY)

        model = genai.GenerativeModel('gemini-flash-lite-latest')
        response = model.generate_content(prompt)
        text = response.text.strip()
        
        # Clean markdown
        if text.startswith("```json"):
            text = text[7:-3]
        elif text.startswith("```"):
            text = text[3:-3]
            
        return json.loads(text)
    except Exception as e:
        print(f"Error generating metadata: {e}")
        return {
            "title": "Generated Short",
            "description": "Auto-generated by AI Shorts Generator",
            "tags": "#shorts, #ai"
        }

if __name__ == "__main__":
    # Test run
    try:
        script = generate_script("Facts about Cats")
        print(json.dumps(script, indent=2))
    except Exception as e:
        print(f"Error: {e}")
