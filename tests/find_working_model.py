import google.generativeai as genai
import os
import time
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    print("No API Key found")
    exit()

genai.configure(api_key=api_key)

candidates = [
    "gemini-2.0-flash-lite",
    "gemini-flash-lite-latest",
    "gemini-2.0-flash-lite-001",
    "gemini-1.5-flash-001", 
    "gemini-1.5-flash",
    "gemini-1.5-pro",
    "gemini-pro"
]

print("Testing models for connectivity and quota...")

for model_name in candidates:
    print(f"\nTrying: {model_name}")
    try:
        model = genai.GenerativeModel(model_name)
        response = model.generate_content("Say 'OK'")
        print(f"SUCCESS with {model_name}!")
        print(f"Response: {response.text}")
        print(f"### RECOMMENDED MODEL: {model_name} ###")
        break
    except Exception as e:
        print(f"FAILED {model_name}: {e}")
        time.sleep(1) # Be nice to the API
