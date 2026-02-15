#!/usr/bin/env python3
"""
Test script for real-time recognition components
"""

import sys
import cv2
import numpy as np

def test_imports():
    """Test all required imports"""
    print("🧪 Testing imports...")
    
    try:
        import mediapipe as mp
        print("✅ MediaPipe imported successfully")
    except ImportError as e:
        print(f"❌ MediaPipe import failed: {e}")
        return False
    
    try:
        from realtime_recognizer import (
            HandDetector,
            FramePreprocessor,
            FrameBuffer,
            RealtimeRecognizer
        )
        print("✅ RealtimeRecognizer module imported successfully")
    except ImportError as e:
        print(f"❌ RealtimeRecognizer import failed: {e}")
        return False
    
    try:
        from utils import RealtimeFrameProcessor
        print("✅ RealtimeFrameProcessor imported successfully")
    except ImportError as e:
        print(f"❌ RealtimeFrameProcessor import failed: {e}")
        return False
    
    try:
        from models import (
            RealtimeSessionConfig,
            HandDetectionResult,
            RealtimeRecognitionResult,
            RealtimeStatsResponse
        )
        print("✅ Real-time models imported successfully")
    except ImportError as e:
        print(f"❌ Real-time models import failed: {e}")
        return False
    
    return True

def test_hand_detector():
    """Test hand detection"""
    print("\n🧪 Testing hand detector...")
    
    try:
        from realtime_recognizer import HandDetector
        
        # Create detector
        detector = HandDetector(confidence=0.7)
        print("✅ HandDetector created")
        
        # Create test frame (blank image with simple hand-like shape)
        frame = np.ones((480, 640, 3), dtype=np.uint8) * 255
        
        # Detect hands
        result = detector.detect(frame)
        print(f"✅ Hand detection completed: {result['hands_detected']}")
        
        return True
    except Exception as e:
        print(f"❌ Hand detector test failed: {e}")
        return False

def test_frame_buffer():
    """Test frame buffering"""
    print("\n🧪 Testing frame buffer...")
    
    try:
        from realtime_recognizer import FrameBuffer
        
        # Create buffer
        buffer = FrameBuffer(duration=2.5, fps=30)
        print("✅ FrameBuffer created")
        
        # Add test frames
        for i in range(10):
            frame = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
            buffer.add_frame(frame)
        
        print(f"✅ Added 10 frames, buffer size: {len(buffer)}")
        
        # Test best frames selection
        best = buffer.get_best_frames(num_frames=5)
        print(f"✅ Selected {len(best)} best frames")
        
        return True
    except Exception as e:
        print(f"❌ Frame buffer test failed: {e}")
        return False

def test_frame_preprocessor():
    """Test frame preprocessing"""
    print("\n🧪 Testing frame preprocessor...")
    
    try:
        from realtime_recognizer import FramePreprocessor
        
        # Create test frame
        frame = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
        
        # Test quality scoring
        quality = FramePreprocessor.calculate_quality_score(frame)
        print(f"✅ Quality score calculated: {quality:.1f}/100")
        
        # Test contrast enhancement
        enhanced = FramePreprocessor.enhance_contrast(frame)
        print(f"✅ Contrast enhanced: {enhanced.shape}")
        
        # Test cropping
        bboxes = [(100, 100, 200, 200)]
        cropped = FramePreprocessor.crop_to_signing_area(frame, bboxes)
        print(f"✅ Frame cropped: {cropped.shape}")
        
        return True
    except Exception as e:
        print(f"❌ Frame preprocessor test failed: {e}")
        return False

def test_config():
    """Test configuration loading"""
    print("\n🧪 Testing configuration...")
    
    try:
        from config import Settings
        
        settings = Settings()
        
        # Check real-time settings
        assert hasattr(settings, 'buffer_duration')
        assert hasattr(settings, 'api_call_interval')
        assert hasattr(settings, 'hand_detection_confidence')
        
        print(f"✅ Configuration loaded:")
        print(f"   - Buffer duration: {settings.buffer_duration}s")
        print(f"   - API interval: {settings.api_call_interval}s")
        print(f"   - Hand confidence: {settings.hand_detection_confidence}")
        print(f"   - Hand detection: {settings.enable_hand_detection}")
        print(f"   - Preprocessing: {settings.enable_frame_preprocessing}")
        
        return True
    except Exception as e:
        print(f"❌ Configuration test failed: {e}")
        return False

def test_models():
    """Test data models"""
    print("\n🧪 Testing data models...")
    
    try:
        from models import (
            RealtimeSessionConfig,
            HandDetectionResult,
            RealtimeRecognitionResult
        )
        
        # Test session config
        config = RealtimeSessionConfig(
            buffer_duration=2.5,
            api_interval=0.75
        )
        print(f"✅ RealtimeSessionConfig created: {config.buffer_duration}s buffer")
        
        # Test hand detection result
        hand_result = HandDetectionResult(
            hands_detected=True,
            num_hands=2,
            confidence=0.85
        )
        print(f"✅ HandDetectionResult created: {hand_result.num_hands} hands")
        
        # Test recognition result
        recog_result = RealtimeRecognitionResult(
            text="hello",
            confidence=85.0,
            buffer_frames=75
        )
        print(f"✅ RealtimeRecognitionResult created: '{recog_result.text}'")
        
        return True
    except Exception as e:
        print(f"❌ Data models test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("=" * 60)
    print("Real-Time Recognition Component Tests")
    print("=" * 60)
    
    tests = [
        ("Imports", test_imports),
        ("Hand Detector", test_hand_detector),
        ("Frame Buffer", test_frame_buffer),
        ("Frame Preprocessor", test_frame_preprocessor),
        ("Configuration", test_config),
        ("Data Models", test_models)
    ]
    
    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"\n❌ Test '{name}' crashed: {e}")
            results.append((name, False))
    
    # Summary
    print("\n" + "=" * 60)
    print("Test Summary")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {name}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed!")
        return 0
    else:
        print(f"\n⚠️  {total - passed} test(s) failed")
        return 1

if __name__ == "__main__":
    sys.exit(main())
