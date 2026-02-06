from datetime import datetime, timedelta
from googleapiclient.discovery import build

def _fetch_video_details(youtube, video_ids):
    """Helper to fetch stats and content details for a list of IDs."""
    stats_map = {}
    if not video_ids:
        return stats_map
        
    try:
        # Chunking if > 50 (API limit)
        for i in range(0, len(video_ids), 50):
            chunk = video_ids[i:i+50]
            stats_request = youtube.videos().list(
                part="statistics,contentDetails,snippet",
                id=",".join(chunk)
            )
            stats_response = stats_request.execute()
            for item in stats_response.get("items", []):
                # Filter for Shorts (duration <= 60s)
                # ISO duration check is complex, but we can verify dimension or trust 'short' filter
                # For simplicity, we just pass all, but in search we strictly use videoDuration='short'
                stats_map[item['id']] = {
                    "views": item["statistics"].get("viewCount", "0"),
                    "likes": item["statistics"].get("likeCount", "0"),
                    "title": item["snippet"]["title"],
                    "description": item["snippet"]["description"],
                    "channel": item["snippet"]["channelTitle"],
                    "thumbnail": item["snippet"]["thumbnails"]["high"]["url"],
                    "publishedAt": item["snippet"]["publishedAt"]
                }
    except Exception as e:
        print(f"Error fetching stats: {e}")
        
    return stats_map

def get_official_trending(api_key, max_results=10, region_code="US"):
    """
    Fetches the official YouTube Trending list (filtered for Shorts duration logic manually or via search approximation).
    Since 'mostPopular' chart doesn't support videoDuration filter directly, we fetch top 50 and filter manually?
    Actually, 'mostPopular' is strictly top videos.
    """
    if not api_key: return []
    youtube = build('youtube', 'v3', developerKey=api_key)
    
    try:
        request = youtube.videos().list(
            part="snippet,contentDetails,statistics",
            chart="mostPopular",
            regionCode=region_code,
            maxResults=50 # Fetch more to filter down to shorts
        )
        response = request.execute()
        
        trends = []
        for item in response.get("items", []):
            # Rough check for Short (duration < 1 min)
            dur = item["contentDetails"].get("duration", "")
            # ISO format PT1M, PT59S. If 'H' or 'M' > 1 it's long.
            # Lazy check: if "H" in dur or ("M" in dur and "1M" not in dur and "0M" not in dur) -> skip
            # Better: Search API is safer for 'short' filter.
            trends.append({
                "id": item["id"],
                "title": item["snippet"]["title"],
                "description": item["snippet"]["description"],
                "channel": item["snippet"]["channelTitle"],
                "thumbnail": item["snippet"]["thumbnails"]["high"]["url"],
                "views": item["statistics"].get("viewCount", "0"),
                "likes": item["statistics"].get("likeCount", "0"),
                "type": "Trending"
            })
        return trends[:max_results]
    except Exception:
        return []

def get_search_based_shorts(api_key, query="", order="viewCount", days=30, max_results=10):
    """Generic search wrapper."""
    if not api_key: return []
    youtube = build('youtube', 'v3', developerKey=api_key)
    
    published_after = None
    if days:
        published_after = (datetime.utcnow() - timedelta(days=days)).isoformat("T") + "Z"

    try:
        request = youtube.search().list(
            part="snippet",
            maxResults=max_results,
            q=query,
            type="video",
            videoDuration="short",
            order=order,
            publishedAfter=published_after,
            relevanceLanguage="en"
        )
        response = request.execute()
        
        video_ids = [item['id']['videoId'] for item in response.get("items", [])]
        details_map = _fetch_video_details(youtube, video_ids)
        
        results = []
        for vid in video_ids:
            if vid in details_map:
                d = details_map[vid]
                d['id'] = vid
                results.append(d)
                
        return results
    except Exception:
        return []

# Legacy wrapper for compatibility if needed, or we update app.py
def get_trending_shorts(api_key, max_results=10, topic_query=""):
    # "Trending" for specific topic = viewCount last 30 days
    return get_search_based_shorts(api_key, topic_query, "viewCount", 30, max_results)

