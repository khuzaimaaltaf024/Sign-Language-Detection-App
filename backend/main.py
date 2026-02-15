"""
FastAPI Backend for Sign Language Recognition
Production-ready API server for mobile app integration
"""

from fastapi import FastAPI, File, UploadFile, HTTPException, Depends, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
import cv2
import numpy as np
import tempfile
import os
import logging
import asyncio
from datetime import datetime
import uuid
import json
import base64
import time

from recognizer import SignLanguageRecognizer
from config import Settings
from models import (
    RecognitionRequest, 
    RecognitionResponse, 
    VideoRecognitionRequest,
    BatchRecognitionResponse,
    HealthResponse,
    PhraseLibraryItem,
    TTSRequest,
    TTSResponse,
    VoicesResponse,
    SignToSpeechRequest,
    SignToSpeechResponse
)
from phrase_library import PhraseLibrary
from utils import setup_logging, validate_file_type, process_image_upload
from rate_limiter import rate_limiter, quota_manager
from tts_service import ElevenLabsTTSService, MockTTSService

# Initialize FastAPI app
app = FastAPI(
    title="Sign Language Recognition API",
    description="Production-ready backend for sign language to text translation",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Setup CORS for mobile app
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure this for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
settings = Settings()
setup_logging(settings.log_level)
logger = logging.getLogger(__name__)

# Global instances
recognizer_instance = None
phrase_library = PhraseLibrary()
tts_service = None

def get_recognizer() -> SignLanguageRecognizer:
    """Dependency to get recognizer instance"""
    global recognizer_instance
    if recognizer_instance is None:
        if not settings.api_key:
            raise HTTPException(status_code=500, detail="API key not configured")
        recognizer_instance = SignLanguageRecognizer(
            api_key=settings.api_key,
            model_type=settings.model_type
        )
    return recognizer_instance

def get_tts_service():
    """Dependency to get TTS service instance"""
    global tts_service
    if tts_service is None:
        if settings.elevenlabs_api_key and settings.tts_enabled:
            tts_service = ElevenLabsTTSService(
                api_key=settings.elevenlabs_api_key,
                voice_id=settings.elevenlabs_voice_id
            )
            logger.info("ElevenLabs TTS service initialized")
        else:
            tts_service = MockTTSService()
            logger.info("Mock TTS service initialized (no API key or TTS disabled)")
    return tts_service

@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    logger.info("Starting Sign Language Recognition API...")
    try:
        # Initialize phrase library
        await phrase_library.load_phrases()
        logger.info("Phrase library loaded successfully")
    except Exception as e:
        logger.error(f"Error during startup: {e}")

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("Shutting down Sign Language Recognition API...")

# Health check endpoint
@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    return HealthResponse(
        status="healthy",
        timestamp=datetime.utcnow(),
        version="1.0.0"
    )

# Main recognition endpoints
@app.post("/recognize/image", response_model=RecognitionResponse)
async def recognize_image(
    file: UploadFile = File(...),
    recognizer: SignLanguageRecognizer = Depends(get_recognizer)
):
    """Recognize sign language from uploaded image"""
    try:
        logger.info(f"📸 Received image recognition request: {file.filename}")
        
        # Check rate limits
        if not rate_limiter.can_make_request():
            wait_time = rate_limiter.get_wait_time()
            raise HTTPException(
                status_code=429, 
                detail=f"Rate limit exceeded. Please wait {wait_time:.1f} seconds before trying again."
            )
        
        # Check quota limits
        if quota_manager.is_quota_exceeded():
            raise HTTPException(
                status_code=429,
                detail="Daily/Monthly quota exceeded. Please try again later."
            )
        
        # Validate file
        validate_file_type(file, ["image/jpeg", "image/png", "image/jpg"])
        logger.info("✅ File validation passed")
        
        # Process image
        image_array = await process_image_upload(file)
        logger.info(f"📊 Image processed: shape={image_array.shape}")
        
        # Record API call
        rate_limiter.record_request()
        quota_manager.record_api_call(settings.model_type)
        
        # Perform recognition
        logger.info("🔍 Starting sign recognition...")
        result = recognizer.recognize_sign(image_array)
        logger.info(f"📦 Recognition result: text=\"{result.get('text', '')}\" confidence={result.get('confidence', 0)}%")
        
        # Add to phrase library if confidence is high
        if result.get("confidence", 0) > 80 and result.get("text"):
            await phrase_library.add_phrase(result["text"], "image_recognition")
        
        response = RecognitionResponse(
            success=True,
            text=result.get("text", ""),
            confidence=result.get("confidence", 0),
            timestamp=datetime.utcnow(),
            processing_time=result.get("processing_time", 0),
            metadata=result
        )
        logger.info(f"✨ Sending response: {response.text} ({response.confidence}%)")
        return response
        
    except Exception as e:
        logger.error(f"Error in image recognition: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/recognize/video", response_model=RecognitionResponse)
async def recognize_video(
    file: UploadFile = File(...),
    method: str = "native",
    recognizer: SignLanguageRecognizer = Depends(get_recognizer)
):
    """Recognize sign language from uploaded video"""
    try:
        # Validate file
        validate_file_type(file, ["video/mp4", "video/avi", "video/mov"])
        
        # Save temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp4") as temp_file:
            content = await file.read()
            temp_file.write(content)
            temp_path = temp_file.name
        
        try:
            # Perform recognition based on method
            if method == "native" and recognizer.model_type == "gemini":
                result = recognizer.recognize_video_native(temp_path)
            else:
                result = recognizer.process_video_frames(temp_path)
            
            # Clean up temp file
            os.unlink(temp_path)
            
            # Handle batch results from frame processing
            if isinstance(result, list):
                # Aggregate results from multiple frames
                texts = [r.get("text", "") for r in result if r.get("text")]
                confidences = [r.get("confidence", 0) for r in result if r.get("confidence")]
                
                final_text = " ".join(texts) if texts else ""
                avg_confidence = sum(confidences) / len(confidences) if confidences else 0
                
                return RecognitionResponse(
                    success=True,
                    text=final_text,
                    confidence=avg_confidence,
                    timestamp=datetime.utcnow(),
                    processing_time=0,
                    metadata={"frame_results": result, "method": "frame_sampling"}
                )
            else:
                # Single result from native video processing
                return RecognitionResponse(
                    success=True,
                    text=result.get("text", ""),
                    confidence=result.get("confidence", 0),
                    timestamp=datetime.utcnow(),
                    processing_time=result.get("processing_time", 0),
                    metadata=result
                )
                
        except Exception as e:
            # Clean up temp file on error
            if os.path.exists(temp_path):
                os.unlink(temp_path)
            raise e
            
    except Exception as e:
        logger.error(f"Error in video recognition: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/recognize/batch", response_model=BatchRecognitionResponse)
async def recognize_batch(
    files: List[UploadFile] = File(...),
    background_tasks: BackgroundTasks = BackgroundTasks(),
    recognizer: SignLanguageRecognizer = Depends(get_recognizer)
):
    """Process multiple files in batch"""
    try:
        if len(files) > 10:  # Limit batch size
            raise HTTPException(status_code=400, detail="Maximum 10 files per batch")
        
        results = []
        for i, file in enumerate(files):
            try:
                if file.content_type.startswith("image/"):
                    image_array = await process_image_upload(file)
                    result = recognizer.recognize_sign(image_array)
                else:
                    # Handle video files
                    with tempfile.NamedTemporaryFile(delete=False, suffix=".mp4") as temp_file:
                        content = await file.read()
                        temp_file.write(content)
                        temp_path = temp_file.name
                    
                    result = recognizer.recognize_video_native(temp_path)
                    os.unlink(temp_path)
                
                results.append({
                    "file_index": i,
                    "filename": file.filename,
                    "result": result,
                    "success": True
                })
                
            except Exception as e:
                results.append({
                    "file_index": i,
                    "filename": file.filename,
                    "error": str(e),
                    "success": False
                })
        
        return BatchRecognitionResponse(
            success=True,
            results=results,
            total_files=len(files),
            successful_files=len([r for r in results if r["success"]]),
            timestamp=datetime.utcnow()
        )
        
    except Exception as e:
        logger.error(f"Error in batch recognition: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Phrase library endpoints
@app.get("/phrases", response_model=List[PhraseLibraryItem])
async def get_phrases(limit: int = 50, category: Optional[str] = None):
    """Get phrases from the phrase library"""
    return await phrase_library.get_phrases(limit=limit, category=category)

@app.post("/phrases")
async def add_phrase(phrase: PhraseLibraryItem):
    """Add a phrase to the library"""
    await phrase_library.add_phrase(phrase.text, phrase.category, phrase.confidence)
    return {"success": True, "message": "Phrase added successfully"}

@app.get("/phrases/suggestions")
async def get_phrase_suggestions(context: str = ""):
    """Get contextual phrase suggestions"""
    return await phrase_library.get_suggestions(context)

# Text-to-Speech endpoints
@app.post("/tts", response_model=TTSResponse)
async def text_to_speech(
    request: TTSRequest,
    tts_service = Depends(get_tts_service)
):
    """Convert text to speech using ElevenLabs"""
    try:
        result = tts_service.text_to_speech(
            text=request.text,
            voice_id=request.voice_id
        )
        
        if "error" in result:
            return TTSResponse(
                success=False,
                text=request.text,
                error=result["error"]
            )
        
        # Prepare response
        response_data = {
            "success": True,
            "text": result["text"],
            "processing_time": result["processing_time"],
            "voice_id": result["voice_id"],
            "audio_format": result["audio_format"],
            "content_length": result["content_length"]
        }
        
        # Add audio data if requested
        if request.return_audio_data:
            audio_b64 = base64.b64encode(result["audio_data"]).decode('utf-8')
            response_data["audio_data"] = audio_b64
        else:
            # Create temporary URL for audio file
            response_data["audio_url"] = f"/audio/{os.path.basename(result['audio_file'])}"
        
        return TTSResponse(**response_data)
        
    except Exception as e:
        logger.error(f"TTS error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/audio/{filename}")
async def get_audio_file(filename: str):
    """Serve audio files"""
    file_path = f"/tmp/{filename}"
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Audio file not found")
    
    def iterfile():
        with open(file_path, mode="rb") as file_like:
            yield from file_like
    
    return StreamingResponse(
        iterfile(),
        media_type="audio/mpeg",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )

@app.get("/tts/voices", response_model=VoicesResponse)
async def get_available_voices(tts_service = Depends(get_tts_service)):
    """Get available ElevenLabs voices"""
    try:
        result = tts_service.get_available_voices()
        
        if "error" in result:
            return VoicesResponse(
                success=False,
                error=result["error"]
            )
        
        return VoicesResponse(
            success=True,
            voices=result["voices"]
        )
        
    except Exception as e:
        logger.error(f"Error fetching voices: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Complete Sign-to-Speech pipeline endpoints
@app.post("/sign-to-speech/image", response_model=SignToSpeechResponse)
async def sign_to_speech_image(
    file: UploadFile = File(...),
    voice_id: Optional[str] = None,
    return_audio_data: bool = False,
    confidence_threshold: int = 70,
    recognizer: SignLanguageRecognizer = Depends(get_recognizer),
    tts_service = Depends(get_tts_service)
):
    """Complete pipeline: Image → Sign Recognition → Text → Speech"""
    start_time = time.time()
    
    try:
        # Step 1: Sign Recognition
        validate_file_type(file, ["image/jpeg", "image/png", "image/jpg"])
        image_array = await process_image_upload(file)
        
        recognition_result = recognizer.recognize_sign(image_array)
        
        recognition_response = RecognitionResponse(
            success=True,
            text=recognition_result.get("text", ""),
            confidence=recognition_result.get("confidence", 0),
            timestamp=datetime.utcnow(),
            processing_time=recognition_result.get("processing_time", 0),
            metadata=recognition_result
        )
        
        # Step 2: Text-to-Speech (if confidence is high enough)
        tts_result = None
        if (recognition_response.text and 
            recognition_response.confidence >= confidence_threshold):
            
            tts_response = tts_service.text_to_speech(
                text=recognition_response.text,
                voice_id=voice_id
            )
            
            if "error" not in tts_response:
                tts_data = {
                    "success": True,
                    "text": tts_response["text"],
                    "processing_time": tts_response["processing_time"],
                    "voice_id": tts_response["voice_id"],
                    "audio_format": tts_response["audio_format"],
                    "content_length": tts_response["content_length"]
                }
                
                if return_audio_data:
                    audio_b64 = base64.b64encode(tts_response["audio_data"]).decode('utf-8')
                    tts_data["audio_data"] = audio_b64
                else:
                    tts_data["audio_url"] = f"/audio/{os.path.basename(tts_response['audio_file'])}"
                
                tts_result = TTSResponse(**tts_data)
            else:
                tts_result = TTSResponse(
                    success=False,
                    text=recognition_response.text,
                    error=tts_response["error"]
                )
        
        total_time = time.time() - start_time
        
        return SignToSpeechResponse(
            success=True,
            recognition_result=recognition_response,
            tts_result=tts_result,
            total_processing_time=total_time
        )
        
    except Exception as e:
        logger.error(f"Sign-to-speech pipeline error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/sign-to-speech/video", response_model=SignToSpeechResponse)
async def sign_to_speech_video(
    file: UploadFile = File(...),
    method: str = "native",
    voice_id: Optional[str] = None,
    return_audio_data: bool = False,
    confidence_threshold: int = 70,
    recognizer: SignLanguageRecognizer = Depends(get_recognizer),
    tts_service = Depends(get_tts_service)
):
    """Complete pipeline: Video → Sign Recognition → Text → Speech"""
    start_time = time.time()
    
    try:
        # Step 1: Video Sign Recognition
        validate_file_type(file, ["video/mp4", "video/avi", "video/mov"])
        
        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp4") as temp_file:
            content = await file.read()
            temp_file.write(content)
            temp_path = temp_file.name
        
        try:
            if method == "native" and recognizer.model_type == "gemini":
                recognition_result = recognizer.recognize_video_native(temp_path)
            else:
                recognition_result = recognizer.process_video_frames(temp_path)
            
            os.unlink(temp_path)
            
            # Handle batch results from frame processing
            if isinstance(recognition_result, list):
                texts = [r.get("text", "") for r in recognition_result if r.get("text")]
                confidences = [r.get("confidence", 0) for r in recognition_result if r.get("confidence")]
                
                final_text = " ".join(texts) if texts else ""
                avg_confidence = sum(confidences) / len(confidences) if confidences else 0
                
                recognition_response = RecognitionResponse(
                    success=True,
                    text=final_text,
                    confidence=avg_confidence,
                    timestamp=datetime.utcnow(),
                    processing_time=0,
                    metadata={"frame_results": recognition_result, "method": "frame_sampling"}
                )
            else:
                recognition_response = RecognitionResponse(
                    success=True,
                    text=recognition_result.get("text", ""),
                    confidence=recognition_result.get("confidence", 0),
                    timestamp=datetime.utcnow(),
                    processing_time=recognition_result.get("processing_time", 0),
                    metadata=recognition_result
                )
            
        except Exception as e:
            if os.path.exists(temp_path):
                os.unlink(temp_path)
            raise e
        
        # Step 2: Text-to-Speech (if confidence is high enough)
        tts_result = None
        if (recognition_response.text and 
            recognition_response.confidence >= confidence_threshold):
            
            tts_response = tts_service.text_to_speech(
                text=recognition_response.text,
                voice_id=voice_id
            )
            
            if "error" not in tts_response:
                tts_data = {
                    "success": True,
                    "text": tts_response["text"],
                    "processing_time": tts_response["processing_time"],
                    "voice_id": tts_response["voice_id"],
                    "audio_format": tts_response["audio_format"],
                    "content_length": tts_response["content_length"]
                }
                
                if return_audio_data:
                    audio_b64 = base64.b64encode(tts_response["audio_data"]).decode('utf-8')
                    tts_data["audio_data"] = audio_b64
                else:
                    tts_data["audio_url"] = f"/audio/{os.path.basename(tts_response['audio_file'])}"
                
                tts_result = TTSResponse(**tts_data)
            else:
                tts_result = TTSResponse(
                    success=False,
                    text=recognition_response.text,
                    error=tts_response["error"]
                )
        
        total_time = time.time() - start_time
        
        return SignToSpeechResponse(
            success=True,
            recognition_result=recognition_response,
            tts_result=tts_result,
            total_processing_time=total_time
        )
        
    except Exception as e:
        logger.error(f"Video sign-to-speech pipeline error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Real-time streaming endpoint using Gemini Multimodal Live API
# Configuration endpoints
@app.get("/config")
async def get_config():
    """Get current configuration"""
    return {
        "model_type": settings.model_type,
        "max_file_size": settings.max_file_size,
        "supported_formats": settings.supported_formats
    }

@app.get("/usage")
async def get_usage_stats():
    """Get API usage statistics"""
    stats = quota_manager.get_usage_stats()
    return {
        "usage_stats": stats,
        "rate_limit_status": {
            "can_make_request": rate_limiter.can_make_request(),
            "wait_time": rate_limiter.get_wait_time()
        },
        "quota_exceeded": quota_manager.is_quota_exceeded()
    }

@app.post("/config/model")
async def update_model(model_type: str):
    """Update the AI model type"""
    global recognizer_instance
    if model_type != "gemini":
        raise HTTPException(status_code=400, detail="Only 'gemini' model is supported")
    
    settings.model_type = model_type
    recognizer_instance = None  # Force recreation with new model
    return {"success": True, "model_type": model_type}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
        log_level=settings.log_level.lower()
    )
