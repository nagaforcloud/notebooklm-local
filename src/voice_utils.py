import os
import subprocess
import tempfile
import threading
import time
from config import MODELS_DIR, ROOT_DIR

# Voice model paths
WHISPER_MODEL_PATH = os.path.join(MODELS_DIR, "whisper-tiny.en.bin")
PIPER_MODEL_PATH = os.path.join(MODELS_DIR, "piper-us-lessac-low.onnx")
PIPER_MODEL_CONFIG_PATH = os.path.join(MODELS_DIR, "piper-us-lessac-low.onnx.json")

class VoiceProcessor:
    def __init__(self):
        """Initialize voice processor with models."""
        self.whisper_model = None
        self.piper_model = None
        self._load_models()
    
    def _load_models(self):
        """Load voice models if available."""
        try:
            # Try to load Whisper model using model name instead of path
            try:
                from whispercpp import Whisper
                self.whisper_model = Whisper.from_pretrained('tiny.en')
                print("Whisper model loaded successfully")
            except:
                # Try with path
                if os.path.exists(WHISPER_MODEL_PATH):
                    from whispercpp import Whisper
                    self.whisper_model = Whisper.from_pretrained('tiny.en')
                    print("Whisper model loaded successfully")
                else:
                    print("Whisper model not found at:", WHISPER_MODEL_PATH)
        except Exception as e:
            print(f"Error loading Whisper model: {e}")
            self.whisper_model = None
        
        try:
            # Try to load Piper model
            if os.path.exists(PIPER_MODEL_PATH) and os.path.exists(PIPER_MODEL_CONFIG_PATH):
                from piper import PiperVoice
                self.piper_model = PiperVoice.load(PIPER_MODEL_PATH)
                print("Piper model loaded successfully")
            else:
                print("Piper model not found")
        except Exception as e:
            print(f"Error loading Piper model: {e}")
            self.piper_model = None
    
    def record_audio(self, duration=10):
        """
        Record audio for a specified duration using system tools.
        Returns path to recorded audio file or None if failed.
        """
        try:
            # Create temporary file for recording
            temp_audio_file = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
            temp_audio_file.close()
            
            # Try to record using macOS built-in tools
            try:
                # Use sox to record audio (if available)
                result = subprocess.run([
                    "sox", "-d", "-b", "16", "-c", "1", "-r", "16000", 
                    temp_audio_file.name, "trim", "0", str(duration)
                ], capture_output=True, text=True, timeout=duration + 5)
                
                if result.returncode == 0 and os.path.exists(temp_audio_file.name):
                    return temp_audio_file.name
            except:
                pass
            
            # Fallback: Try to use arecord if available (Linux)
            try:
                result = subprocess.run([
                    "arecord", "-f", "cd", "-t", "wav", "-d", str(duration),
                    temp_audio_file.name
                ], capture_output=True, text=True, timeout=duration + 5)
                
                if result.returncode == 0 and os.path.exists(temp_audio_file.name):
                    return temp_audio_file.name
            except:
                pass
            
            # If no recording tools available, clean up and return None
            if os.path.exists(temp_audio_file.name):
                os.unlink(temp_audio_file.name)
            return None
            
        except Exception as e:
            print(f"Error recording audio: {e}")
            return None
    
    def transcribe_audio(self, audio_file_path):
        """
        Transcribe audio file using Whisper model or system tools.
        Returns transcribed text or None if failed.
        """
        if self.whisper_model:
            try:
                # Transcribe using Whisper
                result = self.whisper_model.transcribe(audio_file_path)
                return result.get("text", "").strip()
            except Exception as e:
                print(f"Error transcribing audio with Whisper: {e}")
        
        # Fallback to system speech recognition
        return self._transcribe_with_system_tools(audio_file_path)
    
    def _transcribe_with_system_tools(self, audio_file_path):
        """
        Fallback transcription using system tools.
        """
        try:
            import speech_recognition as sr
            
            # Use SpeechRecognition library
            recognizer = sr.Recognizer()
            with sr.AudioFile(audio_file_path) as source:
                audio = recognizer.record(source)
            
            # Try multiple recognition engines
            try:
                return recognizer.recognize_google(audio)
            except:
                pass
            
            try:
                return recognizer.recognize_sphinx(audio)
            except:
                pass
                
        except Exception as e:
            print(f"Error with system speech recognition: {e}")
        
        return None
    
    def synthesize_speech(self, text, output_file=None):
        """
        Synthesize speech from text using Piper model or system tools.
        Returns path to audio file or None if failed.
        """
        if self.piper_model:
            try:
                # Create temporary file if none provided
                if output_file is None:
                    temp_audio_file = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
                    output_file = temp_audio_file.name
                    temp_audio_file.close()
                
                # Synthesize using Piper
                self.piper_model.synthesize(text, output_file)
                return output_file
                
            except Exception as e:
                print(f"Error synthesizing speech with Piper: {e}")
        
        # Fallback to system TTS
        return self._synthesize_with_system_tools(text, output_file)
    
    def _synthesize_with_system_tools(self, text, output_file=None):
        """
        Fallback speech synthesis using system tools.
        """
        try:
            # Use macOS 'say' command
            if os.path.exists("/usr/bin/say"):
                if output_file is None:
                    temp_audio_file = tempfile.NamedTemporaryFile(suffix=".aiff", delete=False)
                    output_file = temp_audio_file.name
                    temp_audio_file.close()
                
                # Synthesize to file
                subprocess.run(["say", "-o", output_file, text], check=True)
                return output_file
            
            # Fallback to pyttsx3
            import pyttsx3
            engine = pyttsx3.init()
            
            if output_file:
                # Save to file
                engine.save_to_file(text, output_file)
                engine.runAndWait()
                return output_file
            else:
                # Play directly
                engine.say(text)
                engine.runAndWait()
                return "played"
                
        except Exception as e:
            print(f"Error with system TTS: {e}")
            return None
    
    def play_audio(self, audio_file_path):
        """
        Play audio file using system player.
        """
        try:
            # Use afplay on macOS
            if os.path.exists("/usr/bin/afplay"):
                subprocess.run(["afplay", audio_file_path], check=True)
                return True
            
            # Use aplay on Linux
            if os.path.exists("/usr/bin/aplay"):
                subprocess.run(["aplay", audio_file_path], check=True)
                return True
                
            print("No system audio player found")
            return False
        except Exception as e:
            print(f"Error playing audio: {e}")
            return False

# Global instance
voice_processor = VoiceProcessor()