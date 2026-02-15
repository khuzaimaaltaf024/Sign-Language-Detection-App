"""
Utility functions for Sign Language Recognition API
"""

import logging
import cv2
import numpy as np
from PIL import Image
import io
from fastapi import HTTPException, UploadFile
from typing import List
import tempfile
import os

def setup_logging(log_level: str = "INFO"):
    """Setup logging configuration"""
    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler('sign_language_api.log')
        ]
    )

def validate_file_type(file: UploadFile, allowed_types: List[str]):
    """Validate uploaded file type"""
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type. Allowed types: {', '.join(allowed_types)}"
        )

def validate_file_size(file: UploadFile, max_size: int):
    """Validate file size"""
    if file.size and file.size > max_size:
        raise HTTPException(
            status_code=400,
            detail=f"File too large. Maximum size: {max_size / (1024*1024):.1f}MB"
        )

async def process_image_upload(file: UploadFile) -> np.ndarray:
    """Process uploaded image file and convert to OpenCV format"""
    try:
        # Read file content
        content = await file.read()
        
        # Convert to PIL Image
        image = Image.open(io.BytesIO(content))
        
        # Convert to RGB if necessary
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # Convert to numpy array
        image_array = np.array(image)
        
        # Convert RGB to BGR for OpenCV
        image_bgr = cv2.cvtColor(image_array, cv2.COLOR_RGB2BGR)
        
        return image_bgr
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error processing image: {str(e)}")

def resize_image(image: np.ndarray, max_dimension: int = 1024) -> np.ndarray:
    """Resize image while maintaining aspect ratio"""
    height, width = image.shape[:2]
    
    if max(height, width) <= max_dimension:
        return image
    
    # Calculate scaling factor
    scale = max_dimension / max(height, width)
    new_width = int(width * scale)
    new_height = int(height * scale)
    
    # Resize image
    resized = cv2.resize(image, (new_width, new_height), interpolation=cv2.INTER_AREA)
    
    return resized

def extract_video_frames(video_path: str, frame_interval: int = 15, max_frames: int = 30) -> List[np.ndarray]:
    """Extract frames from video file"""
    frames = []
    cap = cv2.VideoCapture(video_path)
    
    try:
        frame_count = 0
        extracted_count = 0
        
        while cap.isOpened() and extracted_count < max_frames:
            ret, frame = cap.read()
            if not ret:
                break
            
            if frame_count % frame_interval == 0:
                frames.append(frame)
                extracted_count += 1
            
            frame_count += 1
    
    finally:
        cap.release()
    
    return frames

def create_temp_file(content: bytes, suffix: str = ".tmp") -> str:
    """Create temporary file with content"""
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp_file:
        temp_file.write(content)
        return temp_file.name

def cleanup_temp_file(file_path: str):
    """Safely remove temporary file"""
    try:
        if os.path.exists(file_path):
            os.unlink(file_path)
    except Exception as e:
        logging.warning(f"Failed to cleanup temp file {file_path}: {e}")

def format_confidence(confidence: float) -> str:
    """Format confidence score for display"""
    return f"{confidence:.1f}%"

def sanitize_text(text: str) -> str:
    """Sanitize text output"""
    if not text:
        return ""
    
    # Remove extra whitespace
    text = " ".join(text.split())
    
    # Remove special characters that might cause issues
    text = text.replace('\n', ' ').replace('\r', ' ').replace('\t', ' ')
    
    return text.strip()

def calculate_processing_time(start_time: float, end_time: float) -> float:
    """Calculate processing time in seconds"""
    return round(end_time - start_time, 3)

class VideoProcessor:
    """Helper class for video processing operations"""
    
    @staticmethod
    def get_video_info(video_path: str) -> dict:
        """Get video information"""
        cap = cv2.VideoCapture(video_path)
        
        try:
            fps = cap.get(cv2.CAP_PROP_FPS)
            frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            duration = frame_count / fps if fps > 0 else 0
            
            return {
                "fps": fps,
                "frame_count": frame_count,
                "width": width,
                "height": height,
                "duration": duration
            }
        
        finally:
            cap.release()
    
    @staticmethod
    def extract_key_frames(video_path: str, num_frames: int = 5) -> List[np.ndarray]:
        """Extract key frames evenly distributed throughout the video"""
        cap = cv2.VideoCapture(video_path)
        frames = []
        
        try:
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            
            if total_frames <= num_frames:
                # Extract all frames if video is short
                frame_indices = list(range(total_frames))
            else:
                # Extract evenly distributed frames
                step = total_frames // num_frames
                frame_indices = [i * step for i in range(num_frames)]
            
            for frame_idx in frame_indices:
                cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
                ret, frame = cap.read()
                if ret:
                    frames.append(frame)
        
        finally:
            cap.release()
        
        return frames

class ImageProcessor:
    """Helper class for image processing operations"""
    
    @staticmethod
    def enhance_image(image: np.ndarray) -> np.ndarray:
        """Enhance image quality for better recognition"""
        # Convert to LAB color space
        lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
        
        # Apply CLAHE to L channel
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        lab[:, :, 0] = clahe.apply(lab[:, :, 0])
        
        # Convert back to BGR
        enhanced = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)
        
        return enhanced
    
    @staticmethod
    def detect_hands(image: np.ndarray) -> List[tuple]:
        """Detect hand regions in image (basic implementation)"""
        # This is a placeholder for hand detection
        # In production, you might want to use MediaPipe or similar
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Simple contour-based detection (very basic)
        _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        hand_regions = []
        for contour in contours:
            area = cv2.contourArea(contour)
            if area > 1000:  # Filter small contours
                x, y, w, h = cv2.boundingRect(contour)
                hand_regions.append((x, y, w, h))
        
        return hand_regions

class RealtimeFrameProcessor:
    """Helper class for real-time frame processing"""
    
    @staticmethod
    def crop_to_signing_area(frame: np.ndarray, bounding_boxes: List[tuple]) -> np.ndarray:
        """Crop frame to area containing hands with padding"""
        if not bounding_boxes:
            return frame
        
        h, w, _ = frame.shape
        
        # Find combined bounding box for all hands
        x_min = min(bbox[0] for bbox in bounding_boxes)
        y_min = min(bbox[1] for bbox in bounding_boxes)
        x_max = max(bbox[0] + bbox[2] for bbox in bounding_boxes)
        y_max = max(bbox[1] + bbox[3] for bbox in bounding_boxes)
        
        # Add extra padding for context (50 pixels)
        padding = 50
        x_min = max(0, x_min - padding)
        y_min = max(0, y_min - padding)
        x_max = min(w, x_max + padding)
        y_max = min(h, y_max + padding)
        
        # Crop
        cropped = frame[y_min:y_max, x_min:x_max]
        
        return cropped if cropped.size > 0 else frame
    
    @staticmethod
    def enhance_contrast(frame: np.ndarray) -> np.ndarray:
        """Enhance frame contrast using CLAHE for better recognition"""
        # Convert to LAB color space
        lab = cv2.cvtColor(frame, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)
        
        # Apply CLAHE to L channel
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        l = clahe.apply(l)
        
        # Merge channels
        enhanced = cv2.merge([l, a, b])
        
        # Convert back to BGR
        enhanced = cv2.cvtColor(enhanced, cv2.COLOR_LAB2BGR)
        
        return enhanced
    
    @staticmethod
    def calculate_frame_quality(frame: np.ndarray) -> float:
        """
        Calculate frame quality score (0-100)
        Based on sharpness and brightness
        """
        # Convert to grayscale
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Calculate sharpness using Laplacian variance
        laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
        sharpness_score = min(100, laplacian_var / 10)
        
        # Calculate brightness
        brightness = np.mean(gray)
        # Optimal brightness is around 127
        brightness_score = 100 - abs(brightness - 127) / 1.27
        
        # Combined score (70% sharpness, 30% brightness)
        quality = (sharpness_score * 0.7 + brightness_score * 0.3)
        
        return quality
    
    @staticmethod
    def resize_for_api(frame: np.ndarray, max_dimension: int = 1024) -> np.ndarray:
        """Resize frame for API while maintaining aspect ratio"""
        height, width = frame.shape[:2]
        
        if max(height, width) <= max_dimension:
            return frame
        
        # Calculate scaling factor
        scale = max_dimension / max(height, width)
        new_width = int(width * scale)
        new_height = int(height * scale)
        
        # Resize
        resized = cv2.resize(frame, (new_width, new_height), interpolation=cv2.INTER_AREA)
        
        return resized
    
    @staticmethod
    def preprocess_frame(frame: np.ndarray, bounding_boxes: List[tuple] = None) -> np.ndarray:
        """Apply all preprocessing steps to frame"""
        # Crop to signing area if bounding boxes provided
        if bounding_boxes:
            frame = RealtimeFrameProcessor.crop_to_signing_area(frame, bounding_boxes)
        
        # Enhance contrast
        frame = RealtimeFrameProcessor.enhance_contrast(frame)
        
        # Resize for API
        frame = RealtimeFrameProcessor.resize_for_api(frame)
        
        return frame

