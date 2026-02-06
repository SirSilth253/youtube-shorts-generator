import time
import os
from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.edge.options import Options as EdgeOptions
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.edge.service import Service as EdgeService
from webdriver_manager.chrome import ChromeDriverManager
from webdriver_manager.microsoft import EdgeChromiumDriverManager
from selenium.webdriver.common.by import By

def scrape_trending_shorts_data(query=None, limit=10):
    """
    Scrapes YouTube Shorts.
    - If query is provided: Searches for that topic (sorted by View Count).
    - If no query: Scrapes the Official Trending Shorts Feed.
    """
    driver = None
    results = []
    
    try:
        # Launch Setup
        options = EdgeOptions()
        options.add_argument("--headless=new")
        options.add_argument("--mute-audio")
        options.add_argument("--disable-gpu")
        options.add_experimental_option('excludeSwitches', ['enable-logging'])
        
        try:
            driver = webdriver.Edge(service=EdgeService(EdgeChromiumDriverManager().install()), options=options)
        except:
            options = ChromeOptions()
            options.add_argument("--headless=new")
            options.add_argument("--mute-audio")
            driver = webdriver.Chrome(service=ChromeService(ChromeDriverManager().install()), options=options)
            
        print(f"Scraping YouTube... Query='{query}'")
        
        target_url = ""
        if query and query.strip():
             # User Topic Search: "{query} #shorts", Filter by View Count
             import urllib.parse
             safe_query = urllib.parse.quote(f"{query} #shorts")
             target_url = f"https://www.youtube.com/results?search_query={safe_query}&sp=CAMSAhAB" # Sort: View Count
        else:
             # Default (No Topic): Search generic "#shorts" sorted by View Count
             # This ensures we get "True" viral results of "anything" rather than the curated/mixed Trending Feed.
             target_url = "https://www.youtube.com/results?search_query=%23shorts&sp=CAMSAhAB"
             
        driver.get(target_url)
        time.sleep(3)
        
        # Accept Cookies if needed
        try:
            buttons = driver.find_elements(By.TAG_NAME, "button")
            for btn in buttons:
                if "Accept" in btn.text or "Reject" in btn.text:
                    btn.click()
                    break
        except: pass

        # Scroll for more results
        for _ in range(3):
            driver.execute_script("window.scrollTo(0, document.documentElement.scrollHeight);")
            time.sleep(1.5)
            
        # Extract Data
        # Strategy: Look for video renderers.
        # In Trending Feed: they are ytd-rich-grid-slim-media or ytd-video-renderer
        # In Search Results: they are ytd-video-renderer
        
        # We collect ALL potential candidates
        candidates = []
        candidates.extend(driver.find_elements(By.TAG_NAME, "ytd-video-renderer"))
        candidates.extend(driver.find_elements(By.TAG_NAME, "ytd-rich-grid-slim-media"))
        candidates.extend(driver.find_elements(By.TAG_NAME, "ytd-reel-item-renderer"))
        
        count = 0
        seen_ids = set()
        
        for el in candidates:
            if count >= limit: break
            try:
                # Try to find ID
                href = ""
                try:
                    link_el = el.find_element(By.TAG_NAME, "a")
                    href = link_el.get_attribute("href")
                except: continue
                
                vid_id = None
                if "/shorts/" in href:
                    vid_id = href.split("/shorts/")[1].split("&")[0]
                elif "/watch?v=" in href:
                    # Check if it's a short (sometimes search returns normal videos)
                    # We can't strict check duration easily without parsing timestamp.
                    # But if user searched #shorts, it's likely a short.
                    vid_id = href.split("v=")[1].split("&")[0]
                
                if not vid_id or vid_id in seen_ids: continue
                
                # Title
                title = ""
                try:
                    title = link_el.get_attribute("title")
                    if not title:
                         title_el = el.find_element(By.ID, "video-title")
                         title = title_el.text
                except: continue
                
                if not title: continue

                # Thumbnail
                thumb_url = f"https://i.ytimg.com/vi/{vid_id}/hqdefault.jpg"
                
                # Views
                views = "Viral"
                try:
                    # Search result metadata
                    meta_lines = el.find_elements(By.XPATH, ".//span[contains(@class,'ytd-video-meta-block')]")
                    for m in meta_lines:
                        if "views" in m.text:
                            views = m.text
                            break
                    if views == "Viral":
                         # Try aria-label
                         aria = link_el.get_attribute("aria-label")
                         if aria and "views" in aria:
                             # Extract "X views" from aria
                             import re
                             match = re.search(r'([0-9.,KMB]+ views)', aria)
                             if match: views = match.group(1)
                except: pass

                # Channel Name
                channel = "YouTube Scraper"
                try:
                    # 1. Try generic channel name element
                    channel_el = el.find_element(By.TAG_NAME, "ytd-channel-name")
                    channel = channel_el.text
                    if not channel:
                        # 2. Try searching deeper
                        sub_el = channel_el.find_element(By.XPATH, ".//a")
                        channel = sub_el.text
                except:
                    # 3. Fallback: Parse Title/Aria Label often works
                    try:
                         aria = link_el.get_attribute("aria-label")
                         # Aria format: "Title by Channel Name X seconds ago..."
                         if " by " in aria:
                             parts = aria.split(" by ")
                             if len(parts) > 1:
                                 # Take the part after " by " and stop before time/views
                                 # It's heuristic but often works
                                 rest = parts[1] 
                                 # Split by commonly following words (digits + views, or 'ago')
                                 # Simple approximation
                                 channel = rest.split(" ")[0] # Very risky.
                                 # Better: don't rely on split, just leave it as fallback.
                                 # Or try finding the dedicated tooltip
                                 pass
                    except: pass
                
                # Refined Channel extraction for Search Results (ytd-video-renderer)
                if channel == "YouTube Scraper" or not channel:
                     try:
                         # In search results, channel is often in #channel-info > #channel-name
                         meta = el.find_element(By.ID, "channel-info")
                         channel = meta.text.split("\n")[0]
                     except: pass

                results.append({
                    'id': vid_id,
                    'title': title,
                    'views': views,
                    'thumbnail': thumb_url,
                    'channel': channel
                })
                seen_ids.add(vid_id)
                count += 1
            except Exception as e:
                pass
                
    except Exception as e:
        print(f"Scraping Error: {e}")
    finally:
        if driver: driver.quit()
        
    return results

def get_youtube_cookies(url):
    """
    Launches a headless browser, navigates to the URL, and extracts cookies.
    Returns a cookiejar compatible with yt-dlp or a list of cookies.
    """
    driver = None
    cookies_list = []
    
    try:
        # Try Edge first (common on Windows)
        options = EdgeOptions()
        options.add_argument("--headless=new")
        options.add_argument("--mute-audio")
        options.add_argument("--disable-gpu")
        
        # Suppress DevTools logs
        options.add_experimental_option('excludeSwitches', ['enable-logging'])
        
        try:
            print("Launching Edge Driver...")
            driver = webdriver.Edge(service=EdgeService(EdgeChromiumDriverManager().install()), options=options)
        except Exception as e:
            print(f"Edge launch failed: {e}. Trying Chrome...")
            # Fallback to Chrome
            options = ChromeOptions()
            options.add_argument("--headless=new")
            options.add_argument("--mute-audio")
            
            driver = webdriver.Chrome(service=ChromeService(ChromeDriverManager().install()), options=options)
            
        print(f"Navigating to {url}...")
        driver.get(url)
        
        # Wait a bit for page to settle and cookies to set
        time.sleep(5)
        
        # Check for consent popup (simple check)
        try:
            buttons = driver.find_elements("tag name", "button")
            for btn in buttons:
                if "Accept" in btn.text or "Reject" in btn.text:
                    btn.click()
                    time.sleep(1)
                    break 
        except:
            pass
            
        cookies_list = driver.get_cookies()
        print(f"Extracted {len(cookies_list)} cookies.")
        
    except Exception as e:
        print(f"Browser Automation Error: {e}")
    finally:
        if driver:
            driver.quit()
            
    return cookies_list

def format_cookies_for_ytdlp(requests_cookies):
    """
    Helper to convert selenium cookies if needed, 
    but yt-dlp usually takes a cookie jar or we can just pass the user agent and let it handle it 
    if we use the 'cookies_from_browser' option in yt-dlp directly.
    
    However, using Selenium to GET cookies and then passing them is complex because yt-dlp
    expects a Netscape format file or similar.
    
    The BEST way to use 'browser automation' with yt-dlp is to use the built-in
    --cookies-from-browser flag, but if that fails (which it did), we might need
    to manually fetch the URL via Selenium and pass the direct video link? 
    No, direct link expires.
    
    Let's stick to using Selenium to generate a cookies.txt file.
    """
    pass

def save_cookies_to_netscape(cookies, filename="cookies.txt"):
    """
    Saves selenium cookies to a Netscape format file for yt-dlp.
    """
    with open(filename, 'w') as f:
        f.write("# Netscape HTTP Cookie File\n")
        f.write("# This file is generated by ShortsGenerator\n\n")
        
        for cookie in cookies:
            domain = cookie.get('domain', '')
            flag = 'TRUE' if domain.startswith('.') else 'FALSE'
            path = cookie.get('path', '/')
            secure = 'TRUE' if cookie.get('secure') else 'FALSE'
            expiration = str(int(cookie.get('expiry', time.time() + 3600)))
            name = cookie.get('name', '')
            value = cookie.get('value', '')
            
            f.write(f"{domain}\t{flag}\t{path}\t{secure}\t{expiration}\t{name}\t{value}\n")
            
    return os.path.abspath(filename)
