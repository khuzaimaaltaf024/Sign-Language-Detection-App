"""
Text-to-Speech Service using ElevenLabs API
Converts recognized sign language text to speech audio
"""

import requests
import logging
import tempfile
import os
from typing import Optional, Dict, Any
import time
from io import BytesIO

class ElevenLabsTTSService:
    """ElevenLabs Text-to-Speech service"""
    
    def __init__(self, api_key: str, voice_id: str = "21m00Tcm4TlvDq8ikWAM"):
        self.api_key = api_key
        self.voice_id = voice_id
        self.base_url = "https://api.elevenlabs.io/v1"
        self.logger = logging.getLogger(__name__)
        
        # Voice settings for natural speech
        self.voice_settings = {
            "stability": 0.75,
            "similarity_boost": 0.75,
            "style": 0.0,
            "use_speaker_boost": True
        }
    
    def text_to_speech(self, text: str, voice_id: Optional[str] = None) -> Dict[str, Any]:
        """Convert text to speech and return audio data"""
        if not self.api_key:
            return {"error": "ElevenLabs API key not configured"}
        
        if not text or not text.strip():
            return {"error": "No text provided for TTS"}
        
        start_time = time.time()
        voice_id = voice_id or self.voice_id
        
        url = f"{self.base_url}/text-to-speech/{voice_id}"
        
        headers = {
            "Accept": "audio/mpeg",
            "Content-Type": "application/json",
            "xi-api-key": self.api_key
        }
        
        payload = {
            "text": text.strip(),
            "model_id": "eleven_turbo_v2_5",
            "voice_settings": self.voice_settings
        }
        
        try:
            self.logger.info(f"Converting text to speech: '{text[:50]}...'")
            
            response = requests.post(url, json=payload, headers=headers, timeout=30)
            
            if response.status_code == 200:
                processing_time = time.time() - start_time
                
                # Create temporary file for audio
                temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".mp3")
                temp_file.write(response.content)
                temp_file.close()
                
                self.logger.info(f"TTS completed in {processing_time:.2f}s, audio saved to {temp_file.name}")
                
                return {
                    "success": True,
                    "audio_file": temp_file.name,
                    "audio_data": response.content,
                    "processing_time": processing_time,
                    "text": text,
                    "voice_id": voice_id,
                    "audio_format": "mp3",
                    "content_length": len(response.content)
                }
            else:
                error_msg = f"ElevenLabs API error: {response.status_code}"
                if response.text:
                    try:
                        error_data = response.json()
                        error_msg += f" - {error_data.get('detail', response.text)}"
                    except:
                        error_msg += f" - {response.text}"
                
                self.logger.error(error_msg)
                return {"error": error_msg, "status_code": response.status_code}
                
        except requests.exceptions.Timeout:
            return {"error": "TTS request timed out"}
        except requests.exceptions.RequestException as e:
            return {"error": f"TTS request failed: {str(e)}"}
        except Exception as e:
            return {"error": f"TTS processing failed: {str(e)}"}
    
    def get_available_voices(self) -> Dict[str, Any]:
        """Get list of available voices"""
        if not self.api_key:
            return {"error": "ElevenLabs API key not configured"}
        
        url = f"{self.base_url}/voices"
        headers = {"xi-api-key": self.api_key}
        
        try:
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                voices_data = response.json()
                voices = []
                
                for voice in voices_data.get("voices", []):
                    voices.append({
                        "voice_id": voice.get("voice_id"),
                        "name": voice.get("name"),
                        "category": voice.get("category"),
                        "description": voice.get("description", ""),
                        "preview_url": voice.get("preview_url"),
                        "available_for_tiers": voice.get("available_for_tiers", [])
                    })
                
                return {"success": True, "voices": voices}
            else:
                return {"error": f"Failed to fetch voices: {response.status_code}"}
                
        except Exception as e:
            return {"error": f"Failed to fetch voices: {str(e)}"}
    
    def get_voice_info(self, voice_id: Optional[str] = None) -> Dict[str, Any]:
        """Get information about a specific voice"""
        if not self.api_key:
            return {"error": "ElevenLabs API key not configured"}
        
        voice_id = voice_id or self.voice_id
        url = f"{self.base_url}/voices/{voice_id}"
        headers = {"xi-api-key": self.api_key}
        
        try:
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                return {"success": True, "voice": response.json()}
            else:
                return {"error": f"Voice not found: {response.status_code}"}
                
        except Exception as e:
            return {"error": f"Failed to get voice info: {str(e)}"}
    
    def cleanup_temp_file(self, file_path: str):
        """Clean up temporary audio file"""
        try:
            if os.path.exists(file_path):
                os.unlink(file_path)
                self.logger.debug(f"Cleaned up temp file: {file_path}")
        except Exception as e:
            self.logger.warning(f"Failed to cleanup temp file {file_path}: {e}")

class MockTTSService:
    """Mock TTS service for testing without API calls"""
    
    def __init__(self, api_key: str = "", voice_id: str = "mock"):
        self.api_key = api_key
        self.voice_id = voice_id
        self.logger = logging.getLogger(__name__)
    
    def text_to_speech(self, text: str, voice_id: Optional[str] = None) -> Dict[str, Any]:
        """Mock TTS conversion"""
        if not text or not text.strip():
            return {"error": "No text provided for TTS"}
        
        # Simulate processing time
        processing_time = len(text) * 0.05  # ~50ms per character
        time.sleep(min(processing_time, 2.0))  # Cap at 2 seconds
        
        # Create mock audio data (empty MP3-like bytes)
        mock_audio_data = b'\xff\xfb\x90\x00' + b'\x00' * 1024  # Mock MP3 header + data
        
        # Create temporary file
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".mp3")
        temp_file.write(mock_audio_data)
        temp_file.close()
        
        self.logger.info(f"Mock TTS: '{text}' -> {len(mock_audio_data)} bytes")
        
        return {
            "success": True,
            "audio_file": temp_file.name,
            "audio_data": mock_audio_data,
            "processing_time": processing_time,
            "text": text,
            "voice_id": voice_id or self.voice_id,
            "audio_format": "mp3",
            "content_length": len(mock_audio_data),
            "mock": True
        }
    
    def get_available_voices(self) -> Dict[str, Any]:
        """Mock voice list"""
        return {
            "success": True,
            "voices": [
                {
                    "voice_id": "mock_voice_1",
                    "name": "Mock Voice 1",
                    "category": "premade",
                    "description": "A mock voice for testing",
                    "preview_url": None,
                    "available_for_tiers": ["free", "starter", "creator"]
                },
                {
                    "voice_id": "mock_voice_2", 
                    "name": "Mock Voice 2",
                    "category": "premade",
                    "description": "Another mock voice for testing",
                    "preview_url": None,
                    "available_for_tiers": ["free", "starter", "creator"]
                }
            ]
        }
    
    def get_voice_info(self, voice_id: Optional[str] = None) -> Dict[str, Any]:
        """Mock voice info"""
        return {
            "success": True,
            "voice": {
                "voice_id": voice_id or self.voice_id,
                "name": "Mock Voice",
                "category": "premade",
                "description": "A mock voice for testing purposes",
                "preview_url": None,
                "available_for_tiers": ["free", "starter", "creator"],
                "settings": {
                    "stability": 0.75,
                    "similarity_boost": 0.75
                }
            }
        }
    
    def cleanup_temp_file(self, file_path: str):
        """Clean up temporary file"""
        try:
            if os.path.exists(file_path):
                os.unlink(file_path)
        except:
            pass
