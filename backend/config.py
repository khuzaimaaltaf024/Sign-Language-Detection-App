"""
Configuration management for Sign Language Recognition API
"""

from pydantic_settings import BaseSettings
from typing import List
import os

class Settings(BaseSettings):
    """Application settings"""
    
    # API Configuration
    api_key: str = os.getenv("API_KEY", "")
    model_type: str = os.getenv("MODEL_TYPE", "gemini")
    
    # ElevenLabs TTS Configuration
    elevenlabs_api_key: str = os.getenv("ELEVENLABS_API_KEY", "")
    elevenlabs_voice_id: str = os.getenv("ELEVENLABS_VOICE_ID", "21m00Tcm4TlvDq8ikWAM")  # Default voice
    tts_enabled: bool = os.getenv("TTS_ENABLED", "true").lower() == "true"
    
    # Server Configuration
    host: str = os.getenv("HOST", "0.0.0.0")
    port: int = int(os.getenv("PORT", "8000"))
    debug: bool = os.getenv("DEBUG", "False").lower() == "true"
    
    # Logging
    log_level: str = os.getenv("LOG_LEVEL", "INFO")
    
    # File Processing
    max_file_size: int = int(os.getenv("MAX_FILE_SIZE", "50000000"))  # 50MB
    supported_image_formats: List[str] = ["image/jpeg", "image/png", "image/jpg"]
    supported_video_formats: List[str] = ["video/mp4", "video/avi", "video/mov"]
    
    @property
    def supported_formats(self) -> List[str]:
        return self.supported_image_formats + self.supported_video_formats
    
    # Recognition Settings
    frame_interval: int = int(os.getenv("FRAME_INTERVAL", "15"))
    max_frames: int = int(os.getenv("MAX_FRAMES", "30"))
    confidence_threshold: int = int(os.getenv("CONFIDENCE_THRESHOLD", "70"))
    
    # Real-time Recognition Settings
    buffer_duration: float = float(os.getenv("BUFFER_DURATION", "2.5"))
    api_call_interval: float = float(os.getenv("API_CALL_INTERVAL", "0.75"))
    hand_detection_confidence: float = float(os.getenv("HAND_DETECTION_CONFIDENCE", "0.7"))
    enable_hand_detection: bool = os.getenv("ENABLE_HAND_DETECTION", "true").lower() == "true"
    enable_frame_preprocessing: bool = os.getenv("ENABLE_FRAME_PREPROCESSING", "true").lower() == "true"
    realtime_fps: int = int(os.getenv("REALTIME_FPS", "30"))
    
    # Database (for future use)
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./sign_language.db")
    
    # Redis (for caching, future use)
    redis_url: str = os.getenv("REDIS_URL", "redis://localhost:6379")
    
    # Security
    secret_key: str = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
    
    class Config:
        env_file = ".env"
        case_sensitive = False
