"""
Real-time Sign Language Recognition Module
Handles camera-based real-time recognition with threading, buffering, and hand detection
"""

import cv2
import numpy as np
import mediapipe as mp
import threading
import queue
import time
import logging
from typing import Dict, Any, List, Optional, Callable
from collections import deque
from datetime import datetime
import tempfile
import os


class HandDetector:
    """Detect hands in frames using MediaPipe"""
    
    def __init__(self, confidence: float = 0.7, max_hands: int = 2):
        self.confidence = confidence
        self.max_hands = max_hands
        self.logger = logging.getLogger(__name__)
        
        # Initialize MediaPipe Hands
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=max_hands,
            min_detection_confidence=confidence,
            min_tracking_confidence=confidence
        )
        
    def detect(self, frame: np.ndarray) -> Dict[str, Any]:
        """
        Detect hands in frame
        
        Returns:
            {
                'hands_detected': bool,
                'num_hands': int,
                'hand_landmarks': list,
                'bounding_boxes': list of (x, y, w, h)
            }
        """
        # Convert BGR to RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Process frame
        results = self.hands.process(rgb_frame)
        
        hand_data = {
            'hands_detected': False,
            'num_hands': 0,
            'hand_landmarks': [],
            'bounding_boxes': []
        }
        
        if results.multi_hand_landmarks:
            hand_data['hands_detected'] = True
            hand_data['num_hands'] = len(results.multi_hand_landmarks)
            
            h, w, _ = frame.shape
            
            for hand_landmarks in results.multi_hand_landmarks:
                # Store landmarks
                hand_data['hand_landmarks'].append(hand_landmarks)
                
                # Calculate bounding box
                x_coords = [lm.x for lm in hand_landmarks.landmark]
                y_coords = [lm.y for lm in hand_landmarks.landmark]
                
                x_min, x_max = min(x_coords), max(x_coords)
                y_min, y_max = min(y_coords), max(y_coords)
                
                # Add padding (20%)
                padding = 0.2
                x_range = x_max - x_min
                y_range = y_max - y_min
                
                x_min = max(0, x_min - x_range * padding)
                x_max = min(1, x_max + x_range * padding)
                y_min = max(0, y_min - y_range * padding)
                y_max = min(1, y_max + y_range * padding)
                
                # Convert to pixel coordinates
                bbox = (
                    int(x_min * w),
                    int(y_min * h),
                    int((x_max - x_min) * w),
                    int((y_max - y_min) * h)
                )
                hand_data['bounding_boxes'].append(bbox)
        
        return hand_data
    
    def __del__(self):
        """Cleanup MediaPipe resources"""
        if hasattr(self, 'hands'):
            self.hands.close()


class FramePreprocessor:
    """Preprocess frames for better recognition"""
    
    @staticmethod
    def crop_to_signing_area(frame: np.ndarray, bounding_boxes: List[tuple]) -> np.ndarray:
        """Crop frame to area containing hands"""
        if not bounding_boxes:
            return frame
        
        h, w, _ = frame.shape
        
        # Find combined bounding box for all hands
        x_min = min(bbox[0] for bbox in bounding_boxes)
        y_min = min(bbox[1] for bbox in bounding_boxes)
        x_max = max(bbox[0] + bbox[2] for bbox in bounding_boxes)
        y_max = max(bbox[1] + bbox[3] for bbox in bounding_boxes)
        
        # Add extra padding for context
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
        """Enhance frame contrast using CLAHE"""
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
    def calculate_quality_score(frame: np.ndarray) -> float:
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
        
        # Combined score
        quality = (sharpness_score * 0.7 + brightness_score * 0.3)
        
        return quality
    
    @staticmethod
    def preprocess_frame(frame: np.ndarray, bounding_boxes: List[tuple] = None) -> np.ndarray:
        """Apply all preprocessing steps"""
        # Crop to signing area if bounding boxes provided
        if bounding_boxes:
            frame = FramePreprocessor.crop_to_signing_area(frame, bounding_boxes)
        
        # Enhance contrast
        frame = FramePreprocessor.enhance_contrast(frame)
        
        return frame


class FrameBuffer:
    """Buffer frames for 2-3 seconds before processing"""
    
    def __init__(self, duration: float = 2.5, fps: int = 30):
        self.duration = duration
        self.fps = fps
        self.max_frames = int(duration * fps)
        self.buffer = deque(maxlen=self.max_frames)
        self.timestamps = deque(maxlen=self.max_frames)
        self.logger = logging.getLogger(__name__)
        
    def add_frame(self, frame: np.ndarray, timestamp: float = None):
        """Add frame to buffer"""
        if timestamp is None:
            timestamp = time.time()
        
        self.buffer.append(frame.copy())
        self.timestamps.append(timestamp)
    
    def is_full(self) -> bool:
        """Check if buffer has enough frames"""
        return len(self.buffer) >= self.max_frames * 0.8  # 80% full
    
    def get_frames(self) -> List[np.ndarray]:
        """Get all frames from buffer"""
        return list(self.buffer)
    
    def get_best_frames(self, num_frames: int = 10) -> List[np.ndarray]:
        """Get best quality frames from buffer"""
        if len(self.buffer) <= num_frames:
            return list(self.buffer)
        
        # Calculate quality scores
        frames_with_scores = []
        for frame in self.buffer:
            score = FramePreprocessor.calculate_quality_score(frame)
            frames_with_scores.append((frame, score))
        
        # Sort by score and get top frames
        frames_with_scores.sort(key=lambda x: x[1], reverse=True)
        best_frames = [f[0] for f in frames_with_scores[:num_frames]]
        
        return best_frames
    
    def create_video_clip(self, output_path: str = None) -> str:
        """Create a video file from buffered frames"""
        if not self.buffer:
            raise ValueError("Buffer is empty")
        
        if output_path is None:
            # Create temporary file
            temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.mp4')
            output_path = temp_file.name
            temp_file.close()
        
        # Get frame dimensions
        h, w, _ = self.buffer[0].shape
        
        # Create video writer
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(output_path, fourcc, self.fps, (w, h))
        
        # Write frames
        for frame in self.buffer:
            out.write(frame)
        
        out.release()
        
        self.logger.info(f"Created video clip: {output_path} ({len(self.buffer)} frames)")
        return output_path
    
    def clear(self):
        """Clear buffer"""
        self.buffer.clear()
        self.timestamps.clear()
    
    def __len__(self):
        return len(self.buffer)


class RealtimeRecognizer:
    """
    Real-time sign language recognizer with threading and buffering
    """
    
    def __init__(
        self,
        recognizer,
        buffer_duration: float = 2.5,
        api_interval: float = 0.75,
        hand_confidence: float = 0.7,
        enable_hand_detection: bool = True,
        enable_preprocessing: bool = True,
        callback: Callable = None
    ):
        """
        Args:
            recognizer: SignLanguageRecognizer instance
            buffer_duration: Seconds to buffer before processing
            api_interval: Minimum seconds between API calls
            hand_confidence: Hand detection confidence threshold
            enable_hand_detection: Enable hand detection
            enable_preprocessing: Enable frame preprocessing
            callback: Function to call with results
        """
        self.recognizer = recognizer
        self.buffer_duration = buffer_duration
        self.api_interval = api_interval
        self.callback = callback
        self.logger = logging.getLogger(__name__)
        
        # Components
        self.hand_detector = HandDetector(hand_confidence) if enable_hand_detection else None
        self.frame_buffer = FrameBuffer(buffer_duration)
        self.enable_preprocessing = enable_preprocessing
        
        # Threading
        self.frame_queue = queue.Queue(maxsize=100)
        self.result_queue = queue.Queue()
        self.processing_thread = None
        self.running = False
        
        # State
        self.last_api_call = 0
        self.hands_detected_count = 0
        self.total_frames = 0
        self.latest_result = None
        
    def start(self):
        """Start real-time recognition"""
        if self.running:
            self.logger.warning("Already running")
            return
        
        self.running = True
        self.processing_thread = threading.Thread(target=self._processing_loop, daemon=True)
        self.processing_thread.start()
        self.logger.info("Real-time recognition started")
    
    def stop(self):
        """Stop real-time recognition"""
        self.running = False
        if self.processing_thread:
            self.processing_thread.join(timeout=2)
        self.logger.info("Real-time recognition stopped")
    
    def add_frame(self, frame: np.ndarray):
        """Add frame for processing (call this from camera loop)"""
        if not self.running:
            self.logger.warning("Not running, call start() first")
            return
        
        try:
            self.frame_queue.put(frame, block=False)
        except queue.Full:
            self.logger.warning("Frame queue full, dropping frame")
    
    def get_latest_result(self) -> Optional[Dict[str, Any]]:
        """Get latest recognition result"""
        return self.latest_result
    
    def _processing_loop(self):
        """Background processing loop (runs in separate thread)"""
        self.logger.info("Processing loop started")
        
        while self.running:
            try:
                # Get frame from queue (with timeout)
                try:
                    frame = self.frame_queue.get(timeout=0.1)
                except queue.Empty:
                    continue
                
                self.total_frames += 1
                
                # Detect hands
                hands_data = None
                if self.hand_detector:
                    hands_data = self.hand_detector.detect(frame)
                    
                    if hands_data['hands_detected']:
                        self.hands_detected_count += 1
                    else:
                        # No hands detected, skip this frame
                        continue
                
                # Preprocess frame
                processed_frame = frame
                if self.enable_preprocessing and hands_data and hands_data['bounding_boxes']:
                    processed_frame = FramePreprocessor.preprocess_frame(
                        frame, 
                        hands_data['bounding_boxes']
                    )
                
                # Add to buffer
                self.frame_buffer.add_frame(processed_frame)
                
                # Check if we should process buffer
                current_time = time.time()
                time_since_last_call = current_time - self.last_api_call
                
                if self.frame_buffer.is_full() and time_since_last_call >= self.api_interval:
                    # Process buffer in background
                    self._process_buffer()
                    self.last_api_call = current_time
                
            except Exception as e:
                self.logger.error(f"Error in processing loop: {e}", exc_info=True)
        
        self.logger.info("Processing loop stopped")
    
    def _process_buffer(self):
        """Process buffered frames (called from processing thread)"""
        try:
            self.logger.info(f"Processing buffer with {len(self.frame_buffer)} frames")
            
            # Create video clip from buffer
            video_path = self.frame_buffer.create_video_clip()
            
            # Recognize using native video processing
            result = self.recognizer.recognize_video_native(video_path)
            
            # Clean up temp file
            try:
                os.unlink(video_path)
            except:
                pass
            
            # Add metadata
            result['buffer_frames'] = len(self.frame_buffer)
            result['hands_detected_ratio'] = self.hands_detected_count / max(1, self.total_frames)
            result['timestamp'] = datetime.utcnow().isoformat()
            
            # Store result
            self.latest_result = result
            
            # Call callback if provided
            if self.callback:
                try:
                    self.callback(result)
                except Exception as e:
                    self.logger.error(f"Error in callback: {e}")
            
            # Put result in queue
            try:
                self.result_queue.put(result, block=False)
            except queue.Full:
                # Remove oldest result
                try:
                    self.result_queue.get_nowait()
                    self.result_queue.put(result, block=False)
                except:
                    pass
            
            # Clear buffer for next clip
            self.frame_buffer.clear()
            
            self.logger.info(f"Recognition result: {result.get('text', 'N/A')} (confidence: {result.get('confidence', 0)})")
            
        except Exception as e:
            self.logger.error(f"Error processing buffer: {e}", exc_info=True)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get recognition statistics"""
        return {
            'running': self.running,
            'total_frames': self.total_frames,
            'hands_detected_count': self.hands_detected_count,
            'buffer_size': len(self.frame_buffer),
            'queue_size': self.frame_queue.qsize(),
            'hands_detected_ratio': self.hands_detected_count / max(1, self.total_frames)
        }
