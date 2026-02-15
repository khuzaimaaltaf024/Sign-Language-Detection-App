import streamlit as st
import cv2
import numpy as np
from PIL import Image
import tempfile
import time
from datetime import datetime
import os
from pathlib import Path

from recognizer import SignLanguageRecognizer
from realtime_recognizer import RealtimeRecognizer, HandDetector, FramePreprocessor
from config import Settings

# Page config
st.set_page_config(page_title="Real-Time SLT", page_icon="🤟", layout="wide")

def load_api_key_from_env():
    """Load API key from .env file"""
    env_path = Path(__file__).parent / '.env'
    if env_path.exists():
        with open(env_path, 'r') as f:
            for line in f:
                if line.startswith('API_KEY='):
                    return line.split('=', 1)[1].strip().strip('"').strip("'")
    return ""

def save_api_key_to_env(api_key):
    """Save API key to .env file"""
    env_path = Path(__file__).parent / '.env'
    
    # Read existing .env content
    existing_lines = []
    if env_path.exists():
        with open(env_path, 'r') as f:
            existing_lines = f.readlines()
    
    # Update or add API_KEY
    key_found = False
    for i, line in enumerate(existing_lines):
        if line.startswith('API_KEY='):
            existing_lines[i] = f'API_KEY={api_key}\n'
            key_found = True
            break
    
    if not key_found:
        existing_lines.append(f'API_KEY={api_key}\n')
    
    # Write back to .env
    with open(env_path, 'w') as f:
        f.writelines(existing_lines)

def main():
    st.title("🤟 Real-Time Sign Language Recognition")
    st.write("Camera-based real-time translation using Gemini AI")

    # Initialize session state for API key
    if 'saved_api_key' not in st.session_state:
        st.session_state.saved_api_key = load_api_key_from_env()

    # Sidebar configuration
    st.sidebar.header("⚙️ Configuration")
    
    # API Key input with saved value
    api_key = st.sidebar.text_input(
        "Gemini API Key", 
        value=st.session_state.saved_api_key,
        type="password",
        help="Your API key will be saved automatically"
    )
    
    # Save button
    if api_key and api_key != st.session_state.saved_api_key:
        if st.sidebar.button("💾 Save API Key"):
            save_api_key_to_env(api_key)
            st.session_state.saved_api_key = api_key
            st.sidebar.success("✅ API Key saved!")
    
    # Show if API key is loaded
    if st.session_state.saved_api_key:
        st.sidebar.info("🔑 API Key loaded from saved settings")
    
    # Real-time settings
    st.sidebar.subheader("Real-Time Settings")
    buffer_duration = st.sidebar.slider("Buffer Duration (seconds)", 1.0, 5.0, 2.5, 0.5)
    api_interval = st.sidebar.slider("API Call Interval (seconds)", 0.5, 2.0, 0.75, 0.25)
    hand_confidence = st.sidebar.slider("Hand Detection Confidence", 0.5, 1.0, 0.7, 0.05)
    enable_hand_detection = st.sidebar.checkbox("Enable Hand Detection", value=True)
    enable_preprocessing = st.sidebar.checkbox("Enable Frame Preprocessing", value=True)
    show_debug = st.sidebar.checkbox("Show Debug Info", value=False)

    if not api_key:
        st.warning("⚠️ Enter your Gemini API key to continue")
        st.info("Get your API key from [Google AI Studio](https://makersuite.google.com/)")
        return

    # Initialize recognizer
    if 'recognizer' not in st.session_state:
        st.session_state.recognizer = SignLanguageRecognizer(api_key, "gemini")
    
    # Initialize hand detector for preview
    if 'hand_detector' not in st.session_state and enable_hand_detection:
        st.session_state.hand_detector = HandDetector(hand_confidence)

    # Create tabs
    tab1, tab2, tab3, tab4 = st.tabs(["📹 Real-Time Camera", "🎥 Video Upload", "📸 Image Upload", "📊 Stats"])

    # ---------------------------
    # REAL-TIME CAMERA TAB
    # ---------------------------
    with tab1:
        st.header("Real-Time Camera Recognition")
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.subheader("Camera Feed")
            camera_placeholder = st.empty()
            
            # Camera controls
            col_a, col_b, col_c = st.columns(3)
            with col_a:
                start_camera = st.button("▶️ Start Camera", key="start_cam")
            with col_b:
                stop_camera = st.button("⏹️ Stop Camera", key="stop_cam")
            with col_c:
                capture_frame = st.button("📸 Capture Frame", key="capture")
            
            # Camera input
            camera_input = st.camera_input("Or use camera snapshot", key="cam_snapshot")
        
        with col2:
            st.subheader("Recognition Results")
            result_placeholder = st.empty()
            confidence_placeholder = st.empty()
            metadata_placeholder = st.empty()
            
            if show_debug:
                st.subheader("Debug Info")
                debug_placeholder = st.empty()
        
        # Process camera snapshot
        if camera_input:
            with st.spinner("Processing..."):
                image = Image.open(camera_input)
                frame = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
                
                # Detect hands
                if enable_hand_detection and 'hand_detector' in st.session_state:
                    hands_data = st.session_state.hand_detector.detect(frame)
                    
                    if hands_data['hands_detected']:
                        st.success(f"✋ {hands_data['num_hands']} hand(s) detected")
                        
                        # Draw bounding boxes
                        for bbox in hands_data['bounding_boxes']:
                            x, y, w, h = bbox
                            cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                        
                        # Preprocess if enabled
                        if enable_preprocessing:
                            frame = FramePreprocessor.preprocess_frame(frame, hands_data['bounding_boxes'])
                    else:
                        st.warning("⚠️ No hands detected")
                
                # Recognize
                result = st.session_state.recognizer.recognize_sign(frame)
                
                # Display results
                if 'error' not in result:
                    result_placeholder.success(f"**Translation:** {result.get('text', 'N/A')}")
                    confidence_placeholder.metric("Confidence", f"{result.get('confidence', 0):.1f}%")
                    metadata_placeholder.json({
                        "Sign Type": result.get('sign_type', 'unknown'),
                        "Notes": result.get('notes', '')
                    })
                else:
                    result_placeholder.error(f"Error: {result['error']}")

    # ---------------------------
    # VIDEO UPLOAD TAB
    # ---------------------------
    with tab2:
        st.header("Video Upload Recognition")
        
        video = st.file_uploader("Upload Video", type=["mp4", "avi", "mov"])
        method = st.radio("Processing Method", ["Native Video (Recommended)", "Frame Sampling"])
        
        if video and st.button("🎬 Analyze Video"):
            with st.spinner("Processing video..."):
                # Save uploaded video
                temp = tempfile.NamedTemporaryFile(delete=False, suffix='.mp4')
                temp.write(video.read())
                path = temp.name
                temp.close()
                
                # Process based on method
                if method == "Native Video (Recommended)":
                    result = st.session_state.recognizer.recognize_video_native(path)
                    
                    if 'error' not in result:
                        st.success("✅ Video processed successfully!")
                        
                        col1, col2 = st.columns(2)
                        with col1:
                            st.metric("Translation", result.get('text', 'N/A'))
                            st.metric("Confidence", f"{result.get('confidence', 0):.1f}%")
                        with col2:
                            st.metric("Sign Type", result.get('sign_type', 'unknown'))
                            st.metric("Processing Time", f"{result.get('processing_time', 0):.2f}s")
                        
                        st.info(f"**Notes:** {result.get('notes', '')}")
                        
                        if 'signs_detected' in result:
                            st.write("**Signs Detected:**", ", ".join(result['signs_detected']))
                    else:
                        st.error(f"❌ Error: {result['error']}")
                else:
                    # Frame sampling method
                    results = st.session_state.recognizer.process_video_frames(path)
                    
                    st.success(f"✅ Processed {len(results)} frames")
                    
                    # Show results
                    for i, res in enumerate(results):
                        with st.expander(f"Frame {res.get('frame_number', i)}"):
                            if 'error' not in res:
                                st.write(f"**Text:** {res.get('text', 'N/A')}")
                                st.write(f"**Confidence:** {res.get('confidence', 0):.1f}%")
                                st.write(f"**Notes:** {res.get('notes', '')}")
                            else:
                                st.error(f"Error: {res['error']}")

    # ---------------------------
    # IMAGE UPLOAD TAB
    # ---------------------------
    with tab3:
        st.header("Image Upload Recognition")
        
        img = st.file_uploader("Upload Image", type=["jpg", "png", "jpeg"])
        
        if img and st.button("🔍 Analyze Image"):
            with st.spinner("Processing image..."):
                image = Image.open(img)
                frame = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
                
                # Show original image
                col1, col2 = st.columns(2)
                
                with col1:
                    st.subheader("Original Image")
                    st.image(image, use_container_width=True)
                
                # Detect hands and preprocess
                processed_frame = frame
                if enable_hand_detection and 'hand_detector' in st.session_state:
                    hands_data = st.session_state.hand_detector.detect(frame)
                    
                    if hands_data['hands_detected']:
                        st.success(f"✋ {hands_data['num_hands']} hand(s) detected")
                        
                        # Draw bounding boxes
                        display_frame = frame.copy()
                        for bbox in hands_data['bounding_boxes']:
                            x, y, w, h = bbox
                            cv2.rectangle(display_frame, (x, y), (x+w, y+h), (0, 255, 0), 3)
                        
                        with col2:
                            st.subheader("Hand Detection")
                            st.image(cv2.cvtColor(display_frame, cv2.COLOR_BGR2RGB), use_container_width=True)
                        
                        # Preprocess
                        if enable_preprocessing:
                            processed_frame = FramePreprocessor.preprocess_frame(frame, hands_data['bounding_boxes'])
                
                # Recognize
                result = st.session_state.recognizer.recognize_sign(processed_frame)
                
                # Display results
                st.subheader("Recognition Results")
                if 'error' not in result:
                    col_a, col_b, col_c = st.columns(3)
                    with col_a:
                        st.metric("Translation", result.get('text', 'N/A'))
                    with col_b:
                        st.metric("Confidence", f"{result.get('confidence', 0):.1f}%")
                    with col_c:
                        st.metric("Sign Type", result.get('sign_type', 'unknown'))
                    
                    st.info(f"**Notes:** {result.get('notes', '')}")
                else:
                    st.error(f"❌ Error: {result['error']}")

    # ---------------------------
    # STATS TAB
    # ---------------------------
    with tab4:
        st.header("📊 System Statistics")
        
        st.subheader("Configuration")
        config_data = {
            "Buffer Duration": f"{buffer_duration}s",
            "API Call Interval": f"{api_interval}s",
            "Hand Detection": "Enabled" if enable_hand_detection else "Disabled",
            "Hand Confidence": f"{hand_confidence:.2f}",
            "Frame Preprocessing": "Enabled" if enable_preprocessing else "Disabled"
        }
        
        col1, col2 = st.columns(2)
        with col1:
            for key, value in list(config_data.items())[:3]:
                st.metric(key, value)
        with col2:
            for key, value in list(config_data.items())[3:]:
                st.metric(key, value)
        
        st.subheader("Performance Tips")
        st.info("""
        **Optimization Recommendations:**
        - 🎯 Keep buffer duration between 2-3 seconds for best accuracy
        - ⏱️ Set API interval to 0.75-1 second to balance speed and cost
        - ✋ Enable hand detection to reduce false positives
        - 🖼️ Enable preprocessing for better recognition in poor lighting
        - 📹 Use native video processing for complete sentences
        """)
        
        st.subheader("About Real-Time Recognition")
        st.markdown("""
        This system uses:
        - **Threading**: API calls run in background without blocking UI
        - **Frame Buffering**: Collects 2-3 seconds of video before processing
        - **Hand Detection**: MediaPipe to detect when hands are present
        - **Smart Throttling**: Limits API calls to save costs
        - **Preprocessing**: Crops and enhances frames for better accuracy
        - **Native Video API**: Gemini processes entire clips for context
        """)

if __name__ == "__main__":
    main()
