import os
import yt_dlp

def download_youtube_video(url, output_path="temp_source.mp4", use_browser_automation=False):
    """
    Downloads a YouTube video to the specified output path.
    Returns the path if successful, None otherwise.
    """
    print(f"Downloading source video from: {url}")
    
    # Absolute path for safety
    output_path = os.path.abspath(output_path)
    
    ydl_opts = {
        # Preferred format: best mp4 available directly (no merge), fall back to best available (might warn on merge)
        'format': 'best[ext=mp4]/best', 
        'outtmpl': output_path,
        'quiet': False, 
        'no_warnings': False,
        'verbose': True,
        'ignoreerrors': True,
        'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
    }
    
    cookie_file = None
    if use_browser_automation:
        print("🚀 Starting Browser Automation to bypass restrictions...")
        from src.generators import browser_utils
        cookies = browser_utils.get_youtube_cookies(url)
        if cookies:
            cookie_file = browser_utils.save_cookies_to_netscape(cookies, "temp_cookies.txt")
            ydl_opts['cookiefile'] = cookie_file
            print(f"🍪 Cookies loaded from browser into {cookie_file}")
    
    # Remove existing file if present to avoid conflicts
    if os.path.exists(output_path):
        try:
            os.remove(output_path)
        except Exception as e:
            print(f"Warning: Could not remove existing file: {e}")

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
            
        # Clean up cookie file
        if cookie_file and os.path.exists(cookie_file):
            try:
                os.remove(cookie_file)
            except:
                pass
            
        if os.path.exists(output_path):
            return output_path
        else:
            print("Download finished but file not found.")
            return None
    except Exception as e:
        print(f"Error downloading YouTube video: {e}")
        return None
