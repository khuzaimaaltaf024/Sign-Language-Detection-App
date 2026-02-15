"""
Pydantic models for Sign Language Recognition API
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum

class ModelType(str, Enum):
    """Supported AI model"""
    GEMINI = "gemini"

class RecognitionRequest(BaseModel):
    """Base request model for recognition"""
    model_type: Optional[ModelType] = ModelType.GEMINI
    confidence_threshold: Optional[int] = Field(default=70, ge=0, le=100)

class VideoRecognitionRequest(RecognitionRequest):
    """Request model for video recognition"""
    method: Optional[str] = Field(default="native", description="Processing method: 'native' or 'frames'")
    frame_interval: Optional[int] = Field(default=15, ge=1, le=60)
    max_frames: Optional[int] = Field(default=30, ge=1, le=100)

class RecognitionResponse(BaseModel):
    """Response model for recognition results"""
    success: bool
    text: str = ""
    confidence: float = 0.0
    timestamp: datetime
    processing_time: Optional[float] = 0.0
    metadata: Optional[Dict[str, Any]] = {}
    error: Optional[str] = None

class BatchRecognitionResponse(BaseModel):
    """Response model for batch recognition"""
    success: bool
    results: List[Dict[str, Any]]
    total_files: int
    successful_files: int
    timestamp: datetime
    error: Optional[str] = None

class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    timestamp: datetime
    version: str
    uptime: Optional[float] = None

class PhraseLibraryItem(BaseModel):
    """Phrase library item"""
    id: Optional[str] = None
    text: str
    category: str = "general"
    confidence: float = 0.0
    usage_count: int = 0
    created_at: Optional[datetime] = None
    last_used: Optional[datetime] = None

class PhraseSearchRequest(BaseModel):
    """Request for phrase search"""
    query: str
    category: Optional[str] = None
    limit: int = Field(default=10, ge=1, le=100)

class ConfigUpdateRequest(BaseModel):
    """Configuration update request"""
    model_type: Optional[ModelType] = None
    confidence_threshold: Optional[int] = Field(None, ge=0, le=100)
    frame_interval: Optional[int] = Field(None, ge=1, le=60)
    max_frames: Optional[int] = Field(None, ge=1, le=100)

class WebSocketMessage(BaseModel):
    """WebSocket message format"""
    type: str  # "recognition_request", "recognition_response", "error"
    data: Dict[str, Any]
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class RealTimeRecognitionResponse(BaseModel):
    """Real-time recognition response"""
    text: str
    confidence: float
    timestamp: datetime
    frame_id: Optional[str] = None

class TTSRequest(BaseModel):
    """Text-to-Speech request"""
    text: str = Field(..., min_length=1, max_length=5000, description="Text to convert to speech")
    voice_id: Optional[str] = Field(None, description="ElevenLabs voice ID")
    return_audio_data: bool = Field(default=False, description="Return base64 encoded audio data")

class TTSResponse(BaseModel):
    """Text-to-Speech response"""
    success: bool
    text: str = ""
    audio_url: Optional[str] = None
    audio_data: Optional[str] = None  # Base64 encoded audio
    processing_time: float = 0.0
    voice_id: str = ""
    audio_format: str = "mp3"
    content_length: int = 0
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    error: Optional[str] = None

class VoiceInfo(BaseModel):
    """Voice information"""
    voice_id: str
    name: str
    category: str
    description: str = ""
    preview_url: Optional[str] = None
    available_for_tiers: List[str] = []

class VoicesResponse(BaseModel):
    """Available voices response"""
    success: bool
    voices: List[VoiceInfo] = []
    error: Optional[str] = None

class SignToSpeechRequest(BaseModel):
    """Complete Sign-to-Speech pipeline request"""
    voice_id: Optional[str] = Field(None, description="ElevenLabs voice ID")
    return_audio_data: bool = Field(default=False, description="Return base64 encoded audio data")
    confidence_threshold: int = Field(default=70, ge=0, le=100, description="Minimum confidence for TTS")

class SignToSpeechResponse(BaseModel):
    """Complete Sign-to-Speech pipeline response"""
    success: bool
    recognition_result: RecognitionResponse
    tts_result: Optional[TTSResponse] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    total_processing_time: float = 0.0
    error: Optional[str] = None

class RealtimeSessionConfig(BaseModel):
    """Configuration for real-time recognition session"""
    buffer_duration: float = Field(default=2.5, ge=1.0, le=5.0, description="Buffer duration in seconds")
    api_interval: float = Field(default=0.75, ge=0.5, le=2.0, description="Minimum seconds between API calls")
    hand_confidence: float = Field(default=0.7, ge=0.5, le=1.0, description="Hand detection confidence threshold")
    enable_hand_detection: bool = Field(default=True, description="Enable hand detection")
    enable_preprocessing: bool = Field(default=True, description="Enable frame preprocessing")
    fps: int = Field(default=30, ge=15, le=60, description="Frames per second")

class HandDetectionResult(BaseModel):
    """Hand detection result"""
    hands_detected: bool
    num_hands: int
    confidence: float = 0.0
    bounding_boxes: List[List[int]] = []  # List of [x, y, w, h]

class RealtimeRecognitionResult(BaseModel):
    """Real-time recognition result with metadata"""
    text: str = ""
    confidence: float = 0.0
    sign_type: str = "unknown"
    notes: str = ""
    buffer_frames: int = 0
    hands_detected_ratio: float = 0.0
    processing_time: float = 0.0
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    error: Optional[str] = None

class RealtimeStatsResponse(BaseModel):
    """Real-time recognition statistics"""
    running: bool
    total_frames: int
    hands_detected_count: int
    buffer_size: int
    queue_size: int
    hands_detected_ratio: float
    latest_result: Optional[RealtimeRecognitionResult] = None

