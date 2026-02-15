/**
 * Custom hook for video recording and sign language recognition
 */

import { useState, useRef, useCallback } from 'react';
import { CameraView } from 'expo-camera';
import { signLanguageAPI, TranslationResponse } from '@/lib/signLanguageAPI';

export interface RecordingState {
  isRecording: boolean;
  isProcessing: boolean;
  duration: number;
  error: string | null;
}

export interface TranslationResult {
  text: string;
  confidence: number;
  language: string;
  processingTime: string;
  videoMetadata?: {
    duration: number;
    fps: number;
    frameCount: number;
    fileSize: number;
  };
}

export const useVideoRecording = () => {
  const [recordingState, setRecordingState] = useState<RecordingState>({
    isRecording: false,
    isProcessing: false,
    duration: 0,
    error: null,
  });

  const [translationResult, setTranslationResult] = useState<TranslationResult | null>(null);
  const [isBackendConnected, setIsBackendConnected] = useState<boolean>(false);

  const cameraRef = useRef<CameraView>(null);
  const recordingRef = useRef<any>(null);
  const durationIntervalRef = useRef<number | null>(null);
  const recordingStartTimeRef = useRef<number>(0);

  /**
   * Check backend connection status
   */
  const checkBackendConnection = useCallback(async () => {
    try {
      await signLanguageAPI.checkHealth();
      setIsBackendConnected(true);
      return true;
    } catch (error) {
      console.error('Backend connection failed:', error);
      setIsBackendConnected(false);
      return false;
    }
  }, []);

  /**
   * Start video recording
   */
  const startRecording = useCallback(async () => {
    console.log('startRecording called, cameraRef:', !!cameraRef.current);

    if (!cameraRef.current) {
      setRecordingState(prev => ({ ...prev, error: 'Camera not available' }));
      return false;
    }

    try {
      console.log('Setting isRecording to true');

      // Record start time
      recordingStartTimeRef.current = Date.now();

      setRecordingState(prev => ({
        ...prev,
        isRecording: true,
        duration: 0,
        error: null,
      }));

      // Start duration counter
      durationIntervalRef.current = setInterval(() => {
        setRecordingState(prev => ({
          ...prev,
          duration: prev.duration + 1,
        }));
      }, 1000);

      // Start camera recording - store the promise (it resolves when recording stops)
      console.log('Starting camera recordAsync...');
      recordingRef.current = cameraRef.current.recordAsync();
      console.log('recordAsync started, promise stored');

      return true;
    } catch (error) {
      console.error('Failed to start recording:', error);
      setRecordingState(prev => ({
        ...prev,
        isRecording: false,
        error: 'Failed to start recording',
      }));
      return false;
    }
  }, []);

  /**
   * Stop video recording and process with backend
   */
  const stopRecording = useCallback(async (signLanguage: string = 'asl') => {
    console.log('stopRecording called');
    console.log('cameraRef.current:', !!cameraRef.current);
    console.log('recordingRef.current:', !!recordingRef.current);

    if (!cameraRef.current || !recordingRef.current) {
      console.log('Missing camera or recording ref');
      setRecordingState(prev => ({
        ...prev,
        error: 'No active recording',
      }));
      return null;
    }

    try {
      console.log('Stopping recording...');

      // Check if enough time has passed (need at least 1.5 seconds)
      const MIN_RECORDING_MS = 1500;
      const currentTime = Date.now();
      const startTime = recordingStartTimeRef.current;
      const elapsedTime = currentTime - startTime;

      console.log('Recording times:', {
        startTime,
        currentTime,
        elapsedTime,
        minRequired: MIN_RECORDING_MS
      });

      if (elapsedTime < MIN_RECORDING_MS) {
        const waitTime = MIN_RECORDING_MS - elapsedTime;
        console.log(`⏳ Recording too short (${elapsedTime}ms). Waiting ${waitTime}ms more...`);
        await new Promise(resolve => setTimeout(resolve, waitTime));
        console.log('✅ Wait complete, now stopping...');
      } else {
        console.log(`✅ Recording long enough (${elapsedTime}ms), stopping now...`);
      }

      // Clear duration interval
      if (durationIntervalRef.current) {
        clearInterval(durationIntervalRef.current);
        durationIntervalRef.current = null;
      }

      setRecordingState(prev => ({
        ...prev,
        isRecording: false,
        isProcessing: true,
      }));

      // Stop camera recording - this triggers the recordAsync promise to resolve
      console.log('Calling camera.stopRecording()...');
      cameraRef.current.stopRecording();

      // Give camera time to finalize the video file
      console.log('Waiting for camera to finalize video...');
      await new Promise(resolve => setTimeout(resolve, 300));

      // Wait for the recording promise to resolve and get the video data
      console.log('Awaiting recording promise...');
      const videoResult = await recordingRef.current;
      const videoUri = videoResult?.uri;

      console.log('Video recorded:', videoUri);

      if (!videoUri) {
        throw new Error('No video recorded');
      }

      // Process video with backend API
      const response: TranslationResponse = await signLanguageAPI.translateVideo(
        videoUri,
        signLanguage
      );

      if (response.success) {
        const result: TranslationResult = {
          text: response.translation.text,
          confidence: response.translation.confidence,
          language: response.translation.sign_language,
          processingTime: response.translation.processing_time,
          videoMetadata: {
            duration: response.video_metadata.duration,
            fps: response.video_metadata.fps,
            frameCount: response.video_metadata.frame_count,
            fileSize: response.video_metadata.file_size,
          },
        };

        setTranslationResult(result);
        setRecordingState(prev => ({
          ...prev,
          isProcessing: false,
          error: null,
        }));

        // Clear the recording ref for next recording
        recordingRef.current = null;

        return result;
      } else {
        throw new Error(response.error || 'Translation failed');
      }
    } catch (error) {
      console.error('Failed to process recording:', error);
      setRecordingState(prev => ({
        ...prev,
        isProcessing: false,
        error: error instanceof Error ? error.message : 'Processing failed',
      }));
      recordingRef.current = null;
      return null;
    }
  }, []);

  /**
   * Cancel current recording
   */
  const cancelRecording = useCallback(() => {
    if (cameraRef.current && recordingState.isRecording) {
      cameraRef.current.stopRecording();
    }

    if (durationIntervalRef.current) {
      clearInterval(durationIntervalRef.current);
      durationIntervalRef.current = null;
    }

    setRecordingState({
      isRecording: false,
      isProcessing: false,
      duration: 0,
      error: null,
    });
  }, [recordingState.isRecording]);

  /**
   * Clear translation result
   */
  const clearTranslation = useCallback(() => {
    setTranslationResult(null);
   , []);
      
  /**
   * Clear error state
   */
  const clearError = useCallback(() => {
    setRecordingState(prev => ({ ...prev, error: null }));
   , []);

  /**
   * Get formatted duration string
   */
  const getFormattedDuration = useCallback(() => {
    const minutes = Math.floor(recordingState.duration / 60);
    const seconds = recordingState.duration % 60;
    return `${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`;
  }, [recordingState.duration]);

  /**
   * Check if recording is possible
   */
  const canRecord = useCallback(() => {
    return !recordingState.isRecording && !recordingState.isProcessing && isBackendConnected;
   , [recordingState.isRecording, recordingState.isProcessing, isBackendConnected]);

  return {
    // State
    recordingState,
    translationResult,
    isBackendConnected,

    // Actions
    startRecording,
    stopRecording,
    cancelRecording,
    clearTranslation,
    clearError,
    checkBackendConnection,

    // Helpers
    getFormattedDuration,
    canRecord,

    // Refs
    cameraRef,
  };
};
