import asyncio
import os
import sys

# Ensure src can be imported
sys.path.append(os.path.join(os.getcwd(), 'src'))

from src.generators import script_generator, audio_generator, video_generator, editor

async def run_test():
    print("Starting Test Run...")
    
    topic = "The speed of light"
    print(f"Topic: {topic}")

    # 1. Script
    print("\n[1/4] Generating Script...")
    try:
        script = script_generator.generate_script(topic)
        print(f"Script generated with {len(script)} scenes.")
    except Exception as e:
        print(f"Script generation failed: {e}")
        return

    # 2. Audio
    print("\n[2/4] Generating Audio...")
    try:
        audio_paths = await audio_generator.generate_full_audio(script)
        print(f"Audio generated: {len(audio_paths)} files.")
    except Exception as e:
        print(f"Audio generation failed: {e}")
        return

    # 3. Video
    print("\n[3/4] Fetching Videos...")
    try:
        video_paths = video_generator.fetch_videos(script)
        print(f"Videos fetched: {len(video_paths)} files.")
        if any(v is None for v in video_paths):
            print("Note: Some videos failed to download (likely missing API key). placeholders will be used.")
    except Exception as e:
        print(f"Video fetching failed: {e}")
        return

    # 4. Editor
    print("\n[4/4] Editing Video...")
    try:
        output = editor.create_final_video(script, audio_paths, video_paths, "test_output.mp4")
        print(f"Video created successfully: {output}")
    except Exception as e:
        print(f"Editor failed: {e}")
        # Common error hint
        if "convert" in str(e) or "ImageMagick" in str(e):
            print("ImageMagick error detected. Please install ImageMagick for captions to work.")

if __name__ == "__main__":
    asyncio.run(run_test())
