import cv2
import base64
import time
import json
import requests
import numpy as np
import logging
from typing import Dict, Any, List, Optional

class SignLanguageRecognizer:
    def __init__(self, api_key: str, model_type: str = "gemini"):
        self.api_key = api_key
        self.model_type = model_type.lower()
        self.context_buffer = []
        self.logger = logging.getLogger(__name__)

        self.system_prompt = """You are an expert sign language interpreter AI. Analyze images and videos to identify sign language gestures.

Your task is to:
1. Identify the sign language being used (ASL, BSL, etc.)
2. Recognize specific signs, gestures, or finger-spelling
3. Translate the signs into text
4. Provide a confidence score (0-100)
5. Add helpful notes about what you observed

CRITICAL: You MUST respond ONLY with valid JSON in this exact format:
{
  "text": "the translated text from the sign language",
  "confidence": 85,
  "sign_type": "ASL/BSL/fingerspelling/gesture/unknown",
  "notes": "brief description of what signs were observed"
}

Do NOT include any explanatory text before or after the JSON.
Do NOT use markdown code blocks.
Return ONLY the raw JSON object.

If you cannot identify any sign language, return:
{
  "text": "",
  "confidence": 0,
  "sign_type": "unknown",
  "notes": "No clear sign language detected in the image"
}
"""

        self.video_prompt = """Analyze this video for sign language gestures. Look at the entire sequence of movements.

Your task is to:
1. Watch the full video and identify all sign language gestures
2. Recognize the sequence of signs being performed
3. Translate the complete message or phrase
4. Consider context and flow between signs
5. Provide an overall confidence score

CRITICAL: You MUST respond ONLY with valid JSON in this exact format:
{
  "text": "the complete translated message from the video",
  "confidence": 85,
  "sign_type": "ASL/BSL/fingerspelling/phrase/unknown",
  "notes": "description of the signs observed and any relevant context",
  "signs_detected": ["sign1", "sign2", "sign3"]
}

Do NOT include any explanatory text before or after the JSON.
Do NOT use markdown code blocks.
Return ONLY the raw JSON object.

If you cannot identify any sign language, return:
{
  "text": "",
  "confidence": 0,
  "sign_type": "unknown",
  "notes": "No clear sign language detected in the video",
  "signs_detected": []
}
"""

    # ---------------------------
    # Encoding Utilities
    # ---------------------------
    def encode_frame(self, frame, quality=85) -> str:
        height, width = frame.shape[:2]
        max_dim = 1024
        if max(height, width) > max_dim:
            scale = max_dim / max(height, width)
            frame = cv2.resize(frame, None, fx=scale, fy=scale)

        _, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, quality])
        return base64.b64encode(buffer).decode('utf-8')

    def encode_video(self, path):
        with open(path, 'rb') as f:
            return base64.b64encode(f.read()).decode('utf-8')

    # ---------------------------
    # Retry Logic
    # ---------------------------
    def _post_with_retry(self, url, headers, payload, timeout, max_retries=4):
        last_err = None
        for attempt in range(max_retries):
            try:
                res = requests.post(url, headers=headers, json=payload, timeout=timeout)
                
                # Handle rate limiting specifically
                if res.status_code == 429:
                    self.logger.warning(f"Rate limit hit, attempt {attempt + 1}/{max_retries}")
                    if attempt < max_retries - 1:
                        # Exponential backoff with longer delays for rate limits
                        delay = min(60, 5 * (2 ** attempt))  # Cap at 60 seconds
                        self.logger.info(f"Waiting {delay} seconds before retry...")
                        time.sleep(delay)
                        continue
                    else:
                        return {"error": "Rate limit exceeded. Please try again later.", "status_code": 429}
                
                # Handle other server errors
                if res.status_code in (500, 502, 503, 504):
                    res.raise_for_status()
                
                return res
                
            except requests.exceptions.RequestException as e:
                last_err = e
                self.logger.error(f"Request failed on attempt {attempt + 1}: {e}")
                if attempt < max_retries - 1:
                    delay = 1.0 * (2 ** attempt)
                    time.sleep(delay)
                else:
                    break
            except Exception as e:
                last_err = e
                break
        
        if last_err:
            raise last_err
        return {"error": "Max retries exceeded"}

    # ---------------------------
    # Gemini Native Video
    # ---------------------------
    def recognize_video_native(self, video_path: str) -> Dict[str, Any]:
        start_time = time.time()
        self.logger.info(f"Starting native video recognition for: {video_path}")
        
        url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash-exp:generateContent"
        headers = {"Content-Type": "application/json"}

        try:
            encoded = self.encode_video(video_path)
            payload = {
                "contents": [{
                    "parts": [
                        {"text": self.system_prompt + "\n\n" + self.video_prompt},
                        {"inline_data": {"mime_type": "video/mp4", "data": encoded}}
                    ]
                }],
                "generationConfig": {"temperature": 0.2, "maxOutputTokens": 1000}
            }

            resp = self._post_with_retry(
                url=f"{url}?key={self.api_key}", headers=headers, payload=payload, timeout=60
            )
            
            # Handle rate limiting response
            if isinstance(resp, dict) and "error" in resp:
                processing_time = time.time() - start_time
                resp["processing_time"] = processing_time
                self.logger.error(f"API request failed: {resp['error']}")
                return resp
            
            data = resp.json()

            text = (
                data.get('candidates', [{}])[0]
                    .get('content', {})
                    .get('parts', [{}])[0]
                    .get('text', "")
            )
            
            result = self._parse_response(text)
            processing_time = time.time() - start_time
            result["processing_time"] = processing_time
            
            self.logger.info(f"Video recognition completed in {processing_time:.2f}s")
            return result
            
        except Exception as e:
            processing_time = time.time() - start_time
            self.logger.error(f"Video recognition failed after {processing_time:.2f}s: {e}")
            return {"error": str(e), "processing_time": processing_time}

    # ---------------------------
    # Gemini Image Recognition
    # ---------------------------
    def recognize_with_gemini(self, frame_b64):
        url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash-exp:generateContent"
        headers = {"Content-Type": "application/json"}
        payload = {
            "contents": [{
                "parts": [
                    {"text": self.system_prompt},
                    {"inline_data": {"mime_type": "image/jpeg", "data": frame_b64}}
                ]
            }],
            "generationConfig": {"temperature": 0.2, "maxOutputTokens": 500}
        }

        try:
            res = self._post_with_retry(
                url=f"{url}?key={self.api_key}", headers=headers, payload=payload, timeout=15
            )
            
            # Handle rate limiting response
            if isinstance(res, dict) and "error" in res:
                self.logger.error(f"Gemini API request failed: {res['error']}")
                return res
            
            data = res.json()
            text = (
                data.get('candidates', [{}])[0]
                    .get('content', {})
                    .get('parts', [{}])[0]
                    .get('text', "")
            )
            return self._parse_response(text)
        except Exception as e:
            return {"error": str(e)}

    # ---------------------------
    # Main Entry for Single Frame
    # ---------------------------
    def recognize_sign(self, frame):
        """Recognize sign language from a single frame using Gemini"""
        base64_frame = self.encode_frame(frame)
        return self.recognize_with_gemini(base64_frame)

    # ---------------------------
    # Video Frame Fallback
    # ---------------------------
    def process_video_frames(self, path, frame_interval=15, max_frames=30):
        cap = cv2.VideoCapture(path)
        results = []
        idx = 0
        proc = 0

        while cap.isOpened() and proc < max_frames:
            ret, frame = cap.read()
            if not ret:
                break

            if idx % frame_interval == 0:
                result = self.recognize_sign(frame)
                result["frame_number"] = idx
                results.append(result)
                proc += 1

            idx += 1

        cap.release()
        return results

    # ---------------------------
    # Parsing JSON from Model
    # ---------------------------
    def _parse_response(self, txt):
        try:
            if "```json" in txt:
                txt = txt.split("```json")[1].split("```")[0].strip()
            elif "```" in txt:
                txt = txt.split("```")[1].split("```")[0].strip()

            return json.loads(txt)
        except:
            return {"text": txt, "confidence": 50, "notes": "Raw text returned"}
