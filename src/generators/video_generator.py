import requests
import os
import random
from ..config import PEXELS_API_KEY

def get_video_url(query, orientation="portrait", size="medium", duration_min=4):
    """
    Searches Pexels for a video matching the query.
    """
    if not PEXELS_API_KEY:
        print("Warning: No PEXELS_API_KEY found. using mock/placeholder.")
        return None

    headers = {
        "Authorization": PEXELS_API_KEY
    }
    
    url = f"https://api.pexels.com/videos/search?query={query}&orientation={orientation}&per_page=5"
    
    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        data = response.json()
        
        if not data.get('videos'):
            print(f"No videos found for: {query}")
            return None
            
        # Pick a random video from top 5 to vary content
        video = random.choice(data['videos'])
        
        # Find best quality/size
        video_files = video['video_files']
        # Prefer HD quality
        best_file = max(video_files, key=lambda x: x['width'] if x['width'] else 0)
        
        return best_file['link']
        
    except Exception as e:
        print(f"Error searching Pexels: {e}")
        return None

def download_video(url, output_path):
    if not url:
        return False
        
    try:
        response = requests.get(url, stream=True)
        response.raise_for_status()
        
        with open(output_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        return True
    except Exception as e:
        print(f"Error downloading video: {e}")
        return False

def fetch_videos(script_data, output_dir="temp_videos"):
    """
    Downloads videos for each scene in the script.
    Returns list of video file paths.
    """
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    video_paths = []
    
    for i, scene in enumerate(script_data):
        query = scene.get('visual', 'abstract background')
        url = get_video_url(query)
        
        filename = f"{output_dir}/scene_{i}.mp4"
        
        if url and download_video(url, filename):
            video_paths.append(filename)
        else:
            print(f"Failed to get video for '{query}', using placeholder logic if implemented.")
            # In a real app, generate a color solid or Use a default fallback video
            print(f"Warning: No video for scene {i}. Using placeholder.")
            # Ensure we return a string, not None, to prevent editor crash.
            # Ideally we'd have a 'assets/placeholder.mp4'
            video_paths.append("assets/placeholder.mp4") 
            
    return video_paths

if __name__ == "__main__":
    # Test
    # Needs valid Key
    pass
