import os
import asyncio
import edge_tts
import speech_recognition as sr
import whisper
import torch
import numpy as np

class VoiceManager:
    """Handles Text-to-Speech and Speech-to-Text capabilities with local Whisper."""
    
    def __init__(self, config_manager):
        self.config = config_manager
        self.recognizer = sr.Recognizer()
        # Initialize Whisper model locally
        # Use 'base' or 'tiny' for speed on standard hardware
        print("Loading local Whisper model...")
        self.model = whisper.load_model("base")
        print("Whisper model loaded.")
        
    def speak(self, text: str):
        """Convert text to speech."""
        voice_config = self.config.get("voice", {})
        if not voice_config.get("enabled", False):
            return
            
        provider = voice_config.get("tts_provider", "edge-tts")
        voice_name = voice_config.get("tts_voice", "en-US-AriaNeural")
        
        if provider == "edge-tts":
            try:
                communicate = edge_tts.Communicate(text, voice_name)
                temp_file = os.path.join(os.getcwd(), "temp_audio.mp3")
                asyncio.run(communicate.save(temp_file))
                # On Windows, use 'start' to play with default app
                os.system(f"start /min {temp_file}")
            except Exception as e:
                print(f"TTS Error: {e}")

    def listen(self) -> str:
        """Listen for voice input and return text using local Whisper."""
        with sr.Microphone() as source:
            print("Listening (Local Whisper)...")
            self.recognizer.adjust_for_ambient_noise(source)
            audio = self.recognizer.listen(source, timeout=10)
            
        try:
            # Convert audio data to the format Whisper expects (numpy array)
            # Whisper expects 16kHz mono audio
            wav_data = audio.get_raw_data(convert_rate=16000, convert_width=2)
            audio_np = np.frombuffer(wav_data, dtype=np.int16).astype(np.float32) / 32768.0
            
            # Transcribe using local model
            result = self.model.transcribe(audio_np, fp16=torch.cuda.is_available())
            text = result.get("text", "").strip()
            
            print(f"Heard (Whisper): {text}")
            return text
        except Exception as e:
            print(f"STT Error: {e}")
            return ""
