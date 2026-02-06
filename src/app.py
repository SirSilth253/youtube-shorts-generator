import streamlit as st
import asyncio
import os
import sys
import time
import subprocess
import json

# Ensure root (youtube-shorts-generator) is in path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.generators import script_generator, audio_generator, video_generator, youtube_downloader, browser_utils, upload_manager, editor
import src.config as config
import moviepy.editor as mpy

st.set_page_config(page_title="AI Shorts Generator", layout="wide")

st.title("🎬 AI YouTube Shorts Generator")

# Sidebar Configuration
with st.sidebar:
    st.header("⚙️ Settings")
    
    # API Keys
    with st.expander("API Keys", expanded=True):
        # Gemini Key
        gemini_key = st.text_input("Gemini API Key", value=os.getenv("GEMINI_API_KEY", ""), type="password")
        if gemini_key:
            os.environ["GEMINI_API_KEY"] = gemini_key
            
        # YouTube API Key (Optional since V28) 
        yt_key = st.text_input("YouTube API Key (Optional)", value=os.getenv("YOUTUBE_API_KEY", ""), 
                             type="password", help="Only needed if you disable 'No-Key Auto-Scan'")
        if yt_key:
            os.environ["YOUTUBE_API_KEY"] = yt_key

    # YouTube Upload Auth
    with st.expander("YouTube Upload", expanded=True):
        if os.path.exists("token.pickle"):
            st.success("✅ YouTube Connected")
            if st.button("Disconnect"):
                try:
                    os.remove("token.pickle")
                    st.rerun()
                except: pass
        else:
            st.warning("🔴 Disconnected")
            if st.button("Connect Account"):
                if not os.path.exists("client_secret.json"):
                    st.error("Missing 'client_secret.json'. Please put it in the app folder.")
                else:
                    try:
                        upload_manager.authenticate_youtube()
                        st.success("Connected!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Auth Failed: {e}")

    # Voice Settings
    st.subheader("🎤 Voice Settings")
    voice_options = {
        "Guy (US Male)": "en-US-GuyNeural",
        "Jenny (US Female)": "en-US-JennyNeural",
        "Aria (US Female)": "en-US-AriaNeural",
        "Brian (UK Male)": "en-GB-BrianNeural"
    }
    selected_voice = st.selectbox("Select Voice", list(voice_options.keys()))
    voice_id = voice_options[selected_voice]
    
    st.divider()
    
    # API Status
    api_status = {
        "Gemini": "✅" if config.GEMINI_API_KEY else "❌",
        "OpenAI": "✅" if config.OPENAI_API_KEY else "❌",
        "Pexels": "✅" if config.PEXELS_API_KEY else "❌",
    }
    st.write("**API Status:**")
    for k, v in api_status.items():
        st.write(f"- {k}: {v}")
    
    st.divider()
    
    # 2. Voice Selection
    # This section was replaced by "Voice Settings" above.
    # voice_options = {
    #     "Male (US)": "en-US-GuyNeural",
    #     "Female (US)": "en-US-AriaNeural",
    #     "Male (UK)": "en-GB-RyanNeural",
    #     "Female (UK)": "en-GB-SoniaNeural",
    #     "Male (Professional)": "en-US-ChristopherNeural"
    # }
    # selected_voice_name = st.selectbox("Choose Voice", list(voice_options.keys()))
    # selected_voice_id = voice_options[selected_voice_name]

    # st.divider()

    # 3. Background Music
    st.subheader("🎵 Background Music")
    music_source = st.radio("Source", ["None", "Library", "Upload"], horizontal=True)
    
    music_path = None
    if music_source == "Library":
        music_files = [f for f in os.listdir('assets/music') if f.endswith(('.mp3', '.wav'))] if os.path.exists('assets/music') else []
        if music_files:
            selected_music = st.selectbox("Select Track", music_files)
            music_path = os.path.join('assets/music', selected_music)
            st.audio(music_path)
        else:
            st.info("No music found in assets/music")
            
    elif music_source == "Upload":
        uploaded_music = st.file_uploader("Upload MP3", type=["mp3", "wav"])
        if uploaded_music:
            # Save uploaded file
            os.makedirs("temp", exist_ok=True)
            music_path = os.path.join("temp", uploaded_music.name)
            with open(music_path, "wb") as f:
                f.write(uploaded_music.getbuffer())
    
    music_vol = 0.1
    if music_path:
        music_vol = st.slider("Music Volume", 0.0, 0.5, 0.1, 0.01)

    st.divider()

    # 4. Style Options
    st.subheader("🎨 Visual Style")
    with st.expander("Subtitle Settings"):
        sub_pos = st.selectbox("Position", ["center", "bottom", "top"], index=0)
        sub_color = st.color_picker("Color", "#FFFFFF")
        sub_size = st.slider("Font Size", 30, 120, 70, 5)

# Helper Function for Generation Workflow
def run_generation_pipeline(prompt, voice_id, music_path, music_vol, sub_color, sub_pos, sub_size, container, topic_context="", source_video=None):
    """
    Executes the full video generation pipeline and updates the provided UI container.
    """
    with container:
        status_text = st.empty()
        progress_bar = st.progress(0)
        
        try:
            # 1. Generate Script (Semantic or Standard)
            status_text.text("📝 Generating Script...")
            
            script_data = []
            if source_video and os.path.exists(source_video):
                status_text.text("🧠 Semantic Remixing: Listening to source audio...")
                try:
                    # Extract Audio for Analysis
                    temp_audio_path = os.path.join("temp", f"remix_analysis_{int(time.time())}.mp3")
                    os.makedirs("temp", exist_ok=True)
                    
                    clip = mpy.VideoFileClip(source_video)
                    if clip.audio:
                         clip.audio.write_audiofile(temp_audio_path, logger=None)
                         script_data = script_generator.generate_script_from_audio(temp_audio_path, topic_context)
                         clip.close()
                         # Cleanup audio after analysis to save space? Keep checks simple for now
                    else:
                         st.warning("Source video has no audio. Falling back to topic-based generation.")
                         script_data = script_generator.generate_script(prompt)
                         
                except Exception as e:
                    st.error(f"Semantic Remix Error: {e}")
                    script_data = script_generator.generate_script(prompt)
            else:
                script_data = script_generator.generate_script(prompt)

            with st.expander("View Script"):
                st.json(script_data)
            progress_bar.progress(25)
            
            # 2. Generate Audio & Metadata (Parallel)
            status_text.text("🗣️ Generating Voice & Metadata...")
            
            # Fix for Streamlit thread loop issue
            try:
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                
                audio_task = audio_generator.generate_full_audio(script_data, voice=voice_id)
                
                # Pass topic context if available (from Remix), else use prompt as topic
                meta_topic = topic_context if topic_context else prompt[:50]
                metadata_task = asyncio.to_thread(script_generator.generate_metadata, script_data, topic=meta_topic)
                
                audio_paths, metadata = loop.run_until_complete(asyncio.gather(audio_task, metadata_task))
            finally:
                loop.close()

            progress_bar.progress(50)
            
            # 3. Fetch Visuals
            status_text.text("🎥 Gathering Visuals...")
            video_paths = []
            
            if source_video and os.path.exists(source_video):
                st.info("Using Source Video for visuals.")
                # We will pass the single source video to the editor
                # The editor needs to know to split/loop this single video for all scenes
                video_paths = [source_video] 
            else:
                video_paths = video_generator.fetch_videos(script_data)
            
            progress_bar.progress(75)
            
            # Validation Check
            if not audio_paths or (not video_paths and not source_video):
                st.error("Failed to generate audio or video segments. Please check logs.")
                return

            # 4. Edit Video
            status_text.text("✂️ Editing Final Video...")
            
            # Sanitize title for filename
            sanitized_title = "".join(c for c in metadata.get("title", f"video_{topic_context[:10]}") if c.isalnum() or c in (' ', '_', '-')).strip().replace(' ', '_')
            timestamp = int(time.time())
            filename = f"{sanitized_title}_{timestamp}.mp4"
            
            # Ensure gallery directory exists
            gallery_dir = os.path.join(os.getcwd(), "gallery")
            os.makedirs(gallery_dir, exist_ok=True)
            output_file = os.path.join(gallery_dir, filename)
            
            editor.create_final_video(
                script_data, 
                audio_paths, 
                video_paths, 
                output_file,
                music_path=music_path,
                music_volume=music_vol,
                subtitle_color=sub_color,
                subtitle_position=sub_pos,
                subtitle_fontsize=sub_size,
                source_video=source_video
            )
            
            # Save Metadata JSON
            json_filename = filename.replace('.mp4', '.json')
            json_path = os.path.join(gallery_dir, json_filename)
            with open(json_path, 'w', encoding='utf-8') as f:
                json.dump(metadata, f, indent=4)

            progress_bar.progress(100)
            
            status_text.text("✨ Generation Complete!")
            
            # Layout: Video on Left, Metadata on Right
            c1, c2 = st.columns([1, 1])
            with c1:
                st.video(output_file)
                st.success(f"Saved to {filename}")
            
            with c2:
                st.subheader("📝 Metadata")
                # Use key with timestamp to force refresh when new video generated
                st.text_input("Title", value=metadata.get("title", ""), key=f"title_{timestamp}")
                st.text_area("Description", value=metadata.get("description", ""), height=150, key=f"desc_{timestamp}")
                st.text_area("Tags", value=metadata.get("tags", ""), height=100, key=f"tags_{timestamp}")
            
            # Post-generation actions
            c3, c4 = st.columns([1, 1])
            with c3:
                if st.button("📂 Open File Location", key=f"open_folder_{timestamp}"):
                    subprocess.Popen(f'explorer /select,"{os.path.abspath(output_file)}"')
            with c4:
                st.info("Video saved in 'gallery' folder.")

        except Exception as e:
            st.error(f"An error occurred: {e}")
            st.exception(e)

# Centered Tabs CSS - Enforcing Flexbox on the Tab List
st.markdown("""
<style>
    div[data-baseweb="tab-list"] {
        display: flex;
        justify-content: center;
        width: 100%;
    }
    .stTabs {
        display: flex;
        justify-content: center;
        flex-direction: column;
        align-items: center;
    }
    .stTabs > div {
        width: 100%;
    }
</style>
""", unsafe_allow_html=True)

# Main Input Tabs (REVERTED TO V22 STRUCTURE)
tab1, tab2, tab3 = st.tabs(["✨ Create", "📂 Gallery", "🔥 Trend Agent"])

# --- TAB 1: CREATE ---
with tab1:
    topic = st.text_input("Enter a topic for your Short:", "Amazing facts about Space")

    if st.button("Generate Video", key="gen_video_btn"):
        if not topic:
            st.error("Please enter a topic.")
        else:
            run_generation_pipeline(
                topic, voice_id, music_path, music_vol, 
                sub_color, sub_pos, sub_size, st.container()
            )

# --- TAB 2: GALLERY ---
with tab2:
    st.header("📂 Video Gallery")
    gallery_dir = os.path.join(os.getcwd(), "gallery")
    os.makedirs(gallery_dir, exist_ok=True)
    
    files = [f for f in os.listdir(gallery_dir) if f.endswith('.mp4')]
    files.sort(key=lambda x: os.path.getmtime(os.path.join(gallery_dir, x)), reverse=True)
    
    if st.button("🔄 Refresh Gallery"): st.rerun()
    
    if not files:
        st.write("No videos generated yet.")
    else:
        for f in files:
            file_path = os.path.join(gallery_dir, f)
            json_path = file_path.replace('.mp4', '.json')
            
            # Load metadata
            meta = {}
            if os.path.exists(json_path):
                try:
                    with open(json_path, 'r', encoding='utf-8') as jf:
                        meta = json.load(jf)
                except: pass
            
            with st.container():
                col1, col2 = st.columns([1, 1.5])
                with col1:
                    st.video(file_path)
                with col2:
                    # Editable Metadata
                    cur_title = st.text_input("Title", value=meta.get("title", f), key=f"t_{f}")
                    cur_tags = st.text_input("Tags", value=meta.get("tags", ""), key=f"tg_{f}")
                    cur_desc = st.text_area("Description", value=meta.get("description", ""), height=100, key=f"d_{f}")
                    
                    c_btn1, c_btn2, c_btn3 = st.columns(3)
                    with c_btn1:
                         if st.button("📂 Locate", key=f"loc_{f}"):
                             subprocess.Popen(f'explorer /select,"{os.path.abspath(file_path)}"')
                    with c_btn2:
                        if st.button(f"🗑️ Delete", key=f"del_{f}"):
                            os.remove(file_path)
                            if os.path.exists(json_path): os.remove(json_path)
                            st.rerun()
                    with c_btn3:
                        # Upload Button (Only if Connected)
                        if os.path.exists("token.pickle"):
                            if st.button(f"� Upload", key=f"up_{f}"):
                                 with st.spinner("Uploading to YouTube..."):
                                     updated_meta = {"title": cur_title, "description": cur_desc, "tags": cur_tags}
                                     # Auth & Upload
                                     youtube_service = upload_manager.authenticate_youtube()
                                     if youtube_service:
                                         resp = upload_manager.upload_video(youtube_service, file_path, updated_meta, privacy_status="private")
                                         if resp:
                                             st.success(f"Uploaded! ID: {resp.get('id')}")
                                         else:
                                             st.error("Upload Failed.")
                        else:
                            st.caption("Connect YouTube to Upload")
                st.divider()

# --- TAB 3: TREND AGENT ---
with tab3:
    st.header("🔥 Trend Agent")
    st.info("The Agent analyzes top 10 virals and stats to create the perfect remix.")
    
    from src.generators import trend_finder
    from src.config import YOUTUBE_API_KEY
    
    # Optional: User Key Input
    use_no_key = st.checkbox("🔓 Use No-Key Auto-Scan (Recommended)", value=True, help="Scrapes live data directly from YouTube without an API Key.")
    
    yt_key = ""
    if not use_no_key:
        yt_key = st.text_input("YouTube Data API Key", value=YOUTUBE_API_KEY if YOUTUBE_API_KEY else "", type="password")
    
    trend_query = st.text_input("Trend Topic (Optional)", placeholder="e.g. Minecraft, AI, Facts")
    
    # Initialize session state for trends
    if "trends_results" not in st.session_state:
        st.session_state.trends_results = []
    
    if st.button("Scan Trends"):
        if not use_no_key and not yt_key:
            st.error("Please provide a YouTube API Key or select No-Key Scan.")
        else:
            with st.spinner("🕵️ Agent is analyzing YouTube Trends..."):
                st.session_state.trends_results = []
                
                if use_no_key:
                    # Use new Scraper with Query Support
                    results = browser_utils.scrape_trending_shorts_data(query=trend_query, limit=10)
                    st.session_state.trends_results = results
                else:
                    # Use Legacy API
                    results = trend_finder.get_trending_shorts(yt_key, max_results=10, topic_query=trend_query)
                    st.session_state.trends_results = results
                
            if not st.session_state.trends_results:
                st.warning("No trends found.")

    # Display Results from Session State
    if st.session_state.trends_results:
        st.subheader(f"Top {len(st.session_state.trends_results)} Trending Shorts")
        
        for idx, t in enumerate(st.session_state.trends_results):
            with st.container():
                c1, c2 = st.columns([1, 4])
                with c1:
                    st.image(t['thumbnail'])
                    st.caption(f"👀 {t.get('views', 'N/A')} views")
                    st.caption(f"👍 {t.get('likes', 'N/A')} likes")
                with c2:
                    st.write(f"**{t['title']}**")
                    st.caption(f"Channel: {t['channel']}")
                    
                    with st.expander("✨ Remix This"):
                        use_browser = st.checkbox("🤖 Use Browser Automation", value=True, key=f"remix_browser_{idx}")
                        
                        if st.button(f"🚀 Execute Remix", key=f"remix_exec_{idx}"):
                             # Inline Remix Logic (Improved V25 logic)
                             st.toast(f"Remixing '{t['title']}'...")
                             
                             res_con = st.container()
                             
                             # 1. Download
                             from src.generators import youtube_downloader
                             source_video_path = None
                             with st.spinner("📥 Downloading Viral Source..."):
                                 source_video_path = youtube_downloader.download_youtube_video(
                                     f"https://www.youtube.com/shorts/{t['id']}", 
                                     use_browser_automation=use_browser
                                 )
                            
                             # 2. Run Pipeline
                             remix_prompt = f"Create a viral short script about: '{t['title']}'. Keep strictly to this topic. Make it engaging."
                             
                             run_generation_pipeline(
                                 remix_prompt, voice_id, music_path, music_vol, 
                                 sub_color, sub_pos, sub_size, res_con, 
                                 topic_context=t['title'], 
                                 source_video=source_video_path
                             )
            st.divider()
