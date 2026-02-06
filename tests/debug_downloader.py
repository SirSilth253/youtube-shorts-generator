import sys
import os

# Add src to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.generators.youtube_downloader import download_youtube_video

if __name__ == "__main__":
    # Valid test URL (Tech/Coding short usually available globally)
    test_url = "https://www.youtube.com/shorts/SqjT8JtFq60" 
    
    print(f"Attempting to download: {test_url}")
    path = download_youtube_video(test_url, "debug_download.mp4")
    
    if path:
        print(f"SUCCESS: Downloaded to {path}")
    else:
        print("FAILURE: Download returned None")
