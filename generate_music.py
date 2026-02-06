import numpy as np
from scipy.io.wavfile import write
import os

def generate_ambient_drone(filename, duration=60, sample_rate=44100):
    t = np.linspace(0, duration, int(sample_rate * duration), endpoint=False)
    
    # Generate a nice chord (C Major ish with detuning for 'ambient' feel)
    frequencies = [261.63, 329.63, 392.00, 523.25] # C4, E4, G4, C5
    
    audio = np.zeros_like(t)
    for f in frequencies:
        # Add slight modulation
        mod = np.sin(2 * np.pi * 0.1 * t) * 0.5 
        wave = np.sin(2 * np.pi * (f + mod) * t)
        audio += wave
    
    # Normalize
    audio = audio / np.max(np.abs(audio))
    
    # Apply fade in/out
    fade_duration = 2 # seconds
    fade_samples = int(fade_duration * sample_rate)
    fade_in = np.linspace(0, 1, fade_samples)
    fade_out = np.linspace(1, 0, fade_samples)
    
    audio[:fade_samples] *= fade_in
    audio[-fade_samples:] *= fade_out
    
    # Convert to 16-bit PCM
    audio_int16 = (audio * 32767).astype(np.int16)
    
    wav_path = filename.replace('.mp3', '.wav')
    write(wav_path, sample_rate, audio_int16)
    
    # Convert to mp3 using ffmpeg (via moviepy or system)
    # Actually, let's just keep it as WAV or try to use pydub if available? 
    # To keep it simple and dependency-light for this script, we'll try basic system command or just use the WAV. 
    # MoviePy accepts WAV nicely.
    print(f"Generated {wav_path}")

if __name__ == "__main__":
    os.makedirs("assets/music", exist_ok=True)
    generate_ambient_drone("assets/music/ambient_demo.mp3") # It will save as .wav actually with my logic
