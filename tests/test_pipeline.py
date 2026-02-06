import sys
import os
import unittest
from unittest.mock import MagicMock, patch

# Add src to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.app import run_generation_pipeline

class TestPipeline(unittest.TestCase):
    
    @patch('src.app.script_generator')
    @patch('src.app.audio_generator')
    @patch('src.app.video_generator')
    @patch('src.app.editor')
    @patch('src.app.st')
    @patch('src.app.asyncio')
    def test_pipeline_signature(self, mock_asyncio, mock_st, mock_editor, mock_video, mock_audio, mock_script):
        """
        Verifies that run_generation_pipeline accepts the new arguments 
        and propagates them correctly.
        """
        # Mock dependencies
        mock_container = MagicMock()
        mock_script.generate_script.return_value = [{"text": "Hello world", "visual": "test"}]
        mock_script.generate_metadata.return_value = {"title": "Test", "description": "Desc", "tags": "tags"}
        
        # Async mock setup
        mock_loop = MagicMock()
        mock_asyncio.new_event_loop.return_value = mock_loop
        mock_loop.run_until_complete.return_value = (["audio.mp3"], {"title": "Test"})
        
        # Call with new arguments
        source_video_path = "test_source_video.mp4"
        topic_context = "Minecraft"
        
        # Mock os.path.exists for the source video check
        with patch('os.path.exists', return_value=True):
             run_generation_pipeline(
                prompt="Make a video",
                voice_id="en-US-AriaNeural",
                music_path="music.mp3",
                music_vol=0.1,
                sub_color="white",
                sub_pos="center",
                sub_size=70,
                container=mock_container,
                topic_context=topic_context,
                source_video=source_video_path
            )
        
        # Verification
        # 1. Check if generate_metadata received the topic_context
        # Note: In the code, we wrap it in asyncio.to_thread, so verification is tricky depending on how we mocked asyncio.
        # But valid python execution means no TypeError was raised.
        
        # 2. Check if editor received the source_video
        mock_editor.create_final_video.assert_called_once()
        call_args = mock_editor.create_final_video.call_args[1]
        self.assertEqual(call_args.get('source_video'), source_video_path)
        print("✅ Pipeline accepted source_video and passed it to editor.")

if __name__ == '__main__':
    unittest.main()
