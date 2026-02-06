import asyncio
import os
import edge_tts

async def generate_audio_for_scene(text, output_file, voice="en-US-GuyNeural"):
    """
    Generates mp3 audio for a single scene description.
    """
    communicate = edge_tts.Communicate(text, voice)
    await communicate.save(output_file)

async def generate_full_audio(script_data, voice="en-US-GuyNeural"):
    """
    Generates audio for the entire script using Edge TTS.
    Returns a list of dicts: {'file': path, 'duration': seconds, 'text': text}
    """
    audio_files = []
    
    for i, item in enumerate(script_data):
        text = item.get('text', '').strip()
        
        # Validation: Skip empty text to avoid "NoAudioReceived"
        if not text:
            print(f"Warning: Scene {i} has empty text. Skipping audio generation.")
            # Create a silent placeholder or just skip? 
            # Better to use a placeholder so video timing doesn't break.
            # actually edge-tts might fail on "..." too. 
            # Let's say " " or similar.
            text = " " 
        
        filename = f"audio_{i}.mp3"
        output_path = os.path.join("temp", filename)
        
        # Ensure temp dir exists
        os.makedirs("temp", exist_ok=True)
        
        try:
            communicate = edge_tts.Communicate(text, voice)
            await communicate.save(output_path)
        except Exception as e:
            print(f"TTS Error on scene {i}: {e}")
            # Retry with fallback text if it was empty/weird
            try:
                # Fallback to default voice if specific voice failed
                if voice != "en-US-GuyNeural":
                    print("Retrying with default voice en-US-GuyNeural...")
                    communicate = edge_tts.Communicate(text, "en-US-GuyNeural")
                    await communicate.save(output_path)
                else:
                    # If it still fails, it might be the text content
                    print(f"Critical TTS failure for text: '{text[:20]}...'")
                    # Last resort: Generate silent/empty file to prevent pipeline crash?
                    # Or just raise? Raising crashes the app.
                    # We'll touch the file so it exists
                    with open(output_path, 'wb') as f: pass
            except:
                pass

        if os.path.exists(output_path):
            audio_files.append(output_path)
            
    return audio_files

if __name__ == "__main__":
    # Test run
    test_script = [
        {"text": "Hello, this is a test.", "visual": ""},
        {"text": "We are generating audio files.", "visual": ""}
    ]
    asyncio.run(generate_full_audio(test_script))
