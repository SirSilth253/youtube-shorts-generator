from moviepy.editor import VideoFileClip, AudioFileClip, TextClip, CompositeVideoClip, concatenate_videoclips, ColorClip, CompositeAudioClip
from moviepy.config import change_settings
import os
import PIL.Image

if not hasattr(PIL.Image, 'ANTIALIAS'):
    PIL.Image.ANTIALIAS = PIL.Image.LANCZOS

# Configure ImageMagick Path explicitly for Windows
change_settings({"IMAGEMAGICK_BINARY": r"C:\Program Files\ImageMagick-7.1.2-Q16-HDRI\magick.exe"})

def create_final_video(script_data, audio_paths, video_paths, output_file, music_path=None, music_volume=0.1, subtitle_color='white', subtitle_position='center', subtitle_fontsize=70, source_video=None):
    """
    Combines audio, video, and subtitles into the final Short.
    Supports 'source_video' for remixes (uses one continuous video background).
    """
    clips = []
    
    # Load background music if provided
    bg_music = None
    if music_path and os.path.exists(music_path):
        try:
            bg_music = AudioFileClip(music_path).volumex(music_volume)
        except Exception as e:
            print(f"Error loading music: {e}")

    # Prepare Source Video if Remix Mode
    source_clip_obj = None
    source_cursor = 0
    if source_video and os.path.exists(source_video):
        try:
            source_clip_obj = VideoFileClip(source_video)
            # Remove audio from source to avoid clash (Remix usually replaces audio)
            source_clip_obj = source_clip_obj.without_audio()
        except Exception as e:
            print(f"Error loading source video: {e}")

    for i, audio_path in enumerate(audio_paths):
        # Load Audio
        audio_clip = AudioFileClip(audio_path)
        duration = audio_clip.duration
        
        video_clip = None

        # Logic: Source Video vs Pexels Clips
        if source_clip_obj:
            # SPLICING SOURCE VIDEO
            # Calculate segment
            start = source_cursor
            end = source_cursor + duration
            
            # Loop if we run out of source footage
            if start >= source_clip_obj.duration:
                start = start % source_clip_obj.duration
                end = start + duration
            
            # Subclip
            if end > source_clip_obj.duration:
                # Create a looped version of source for this segment if needed
                # Simplest approach: just loop the whole source object effectively for this clip
                # We will just take what we can and loop it if really needed, or loop the source obj itself
                
                # Robust: Loop the whole source clip enough times to cover the need
                needed_duration = end
                loops = int(needed_duration / source_clip_obj.duration) + 1
                temp_big_clip = concatenate_videoclips([source_clip_obj] * loops)
                video_clip = temp_big_clip.subclip(start, end)
            else:
                video_clip = source_clip_obj.subclip(start, end)
                
            source_cursor += duration
            
            # Crops for Vertical
            if video_clip.w > video_clip.h:
                # Landscape to Vertical Crop: Center crop
                target_ratio = 9/16
                new_width = video_clip.h * target_ratio
                video_clip = video_clip.crop(x1=video_clip.w/2 - new_width/2, width=new_width, height=video_clip.h)
                video_clip = video_clip.resize(height=1920)
            elif video_clip.h < 1920:
                 video_clip = video_clip.resize(height=1920)
                 # Force crop 1080
                 video_clip = video_clip.crop(x1=video_clip.w/2 - 540, y1=0, width=1080, height=1920)

        elif i < len(video_paths):
             # ORIGINAL PEXELS LOGIC
             video_path = video_paths[i]
             if video_path and os.path.exists(video_path):
                video_clip = VideoFileClip(video_path)
                
                if video_clip.duration < duration:
                    video_clip = video_clip.loop(duration=duration)
                else:
                    video_clip = video_clip.subclip(0, duration)
                    
                if video_clip.h < 1920:
                     video_clip = video_clip.resize(height=1920)
                
                video_clip = video_clip.crop(x1=video_clip.w/2 - 540, y1=0, width=1080, height=1920)
             else:
                video_clip = ColorClip(size=(1080, 1920), color=(0,0,0)).set_duration(duration)
        else:
             # Fallback
             video_clip = ColorClip(size=(1080, 1920), color=(0,0,0)).set_duration(duration)

        # Set Audio
        video_clip = video_clip.set_audio(audio_clip)
        
        # Add Subtitles (Text)
        text_content = script_data[i]['text']
        
        # Calculate text position (top/center/bottom)
        pos = subtitle_position
        if pos == 'top':
            pos = ('center', 200)
        elif pos == 'bottom':
            pos = ('center', 1600)
        else:
            pos = 'center'

        try:
             # TextClip might fail if ImageMagick not configured nicely, wrap in try/except 
             txt_clip = (TextClip(text_content, fontsize=subtitle_fontsize, color=subtitle_color, font='Arial-Bold', method='caption', size=(900, None))
                        .set_position(pos)
                        .set_duration(duration))
             final_clip = CompositeVideoClip([video_clip, txt_clip])
        except Exception as e:
             print(f"TextClip error: {e}")
             final_clip = video_clip
        
        clips.append(final_clip)
        
    # Concatenate all clips
    final_video = concatenate_videoclips(clips)
    
    # Add Background Music if available
    if bg_music:
        # Loop music if shorter than video
        if bg_music.duration < final_video.duration:
            bg_music = bg_music.loop(duration=final_video.duration)
        else:
            bg_music = bg_music.subclip(0, final_video.duration)
            
        # Composite Audio: Voice + Music
        final_audio = CompositeAudioClip([final_video.audio, bg_music])
        final_video = final_video.set_audio(final_audio)

    # Write Output
    final_video.write_videofile(output_file, fps=24, codec='libx264', audio_codec='aac')
    return output_file
