/**
 * HTTP-based real-time sign language recognition hook
 * Uses optimized polling to /recognize/image endpoint for reliable results
 */

import { useState, useRef, useCallback, useEffect } from 'react';
import { CameraView } from 'expo-camera';
import { signLanguageAPI } from '@/lib/signLanguageAPI';

export interface RealtimeState {
    isActive: boolean;
    isProcessing: boolean;
    error: string | null;
    frameCount: number;
}

export interface TranslationResult {
    text: string;
    confidence: number;
    language: string;
    timestamp: number;
}

export const useHttpRealtimeRecognition = () => {
    const [realtimeState, setRealtimeState] = useState<RealtimeState>({
        isActive: false,
        isProcessing: false,
        error: null,
        frameCount: 0,
    });

    const [latestTranslation, setLatestTranslation] = useState<TranslationResult | null>(null);
    const [translationHistory, setTranslationHistory] = useState<TranslationResult[]>([]);
    const [isBackendConnected, setIsBackendConnected] = useState<boolean>(false);

    // Refs to avoid closure issues
    const cameraRef = useRef<CameraView>(null);
    const captureIntervalRef = useRef<ReturnType<typeof setInterval> | null>(null);
    const isActiveRef = useRef<boolean>(false);
    const isProcessingRef = useRef<boolean>(false);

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
     * Capture frame and send to HTTP endpoint
     */
    const captureAndRecognize = useCallback(async (signLanguage: string) => {
        // Guard: Don't process if already processing or not active
        if (!isActiveRef.current || isProcessingRef.current || !cameraRef.current) {
            return;
        }

        try {
            isProcessingRef.current = true;
            setRealtimeState(prev => ({ ...prev, isProcessing: true }));

            // Capture photo
            const photo = await cameraRef.current.takePictureAsync({
                quality: 0.7,
                base64: false,
                skipProcessing: true,
            });

            // Check again after async operation
            if (!isActiveRef.current || !photo?.uri) {
                isProcessingRef.current = false;
                setRealtimeState(prev => ({ ...prev, isProcessing: false }));
                return;
            }

            // Create FormData for file upload
            const formData = new FormData();
            formData.append('file', {
                uri: photo.uri,
                type: 'image/jpeg',
                name: 'frame.jpg',
            } as any);

            // Send to backend
            const result = await signLanguageAPI.recognizeImage(formData);

            console.log('📦 Backend response:', JSON.stringify(result, null, 2));
            console.log('🔍 Result details - success:', result.success, 'text:', result.text, 'confidence:', result.confidence);

            // Check one more time before updating state
            if (!isActiveRef.current) {
                isProcessingRef.current = false;
                setRealtimeState(prev => ({ ...prev, isProcessing: false }));
                return;
            }

            // Update state with result - be more flexible with validation
            if (result.success && result.text && result.text.trim().length > 0) {
                const translation: TranslationResult = {
                    text: result.text,
                    confidence: result.confidence / 100,
                    language: signLanguage,
                    timestamp: Date.now(),
                };

                console.log('✨ Translation detected:', translation.text, `(${Math.round(translation.confidence * 100)}%)`);

                setLatestTranslation(translation);
                setTranslationHistory(prev => [...prev.slice(-9), translation]);
            } else {
                console.log('⚠️ No valid translation - success:', result.success, 'text:', `"${result.text}"`, 'text length:', result.text?.length || 0, 'error:', result.error || 'none');
            }

            setRealtimeState(prev => ({
                ...prev,
                frameCount: prev.frameCount + 1,
                error: null,
            }));

        } catch (error) {
            if (isActiveRef.current) {
                console.error('❌ Recognition error:', error);
                setRealtimeState(prev => ({
                    ...prev,
                    error: error instanceof Error ? error.message : 'Recognition failed',
                }));
            }
        } finally {
            isProcessingRef.current = false;
            setRealtimeState(prev => ({ ...prev, isProcessing: false }));
        }
    }, []);

    /**
     * Start real-time recognition with HTTP polling
     */
    const startRealtime = useCallback(async (signLanguage: string = 'asl', intervalMs: number = 500) => {
        if (!cameraRef.current) {
            setRealtimeState(prev => ({ ...prev, error: 'Camera not available' }));
            return false;
        }

        if (isActiveRef.current) {
            console.log('⚠️ Already active, not starting again');
            return false;
        }

        console.log('🚀 Starting HTTP-based real-time recognition...');

        isActiveRef.current = true;

        setRealtimeState({
            isActive: true,
            isProcessing: false,
            error: null,
            frameCount: 0,
        });

        // Start polling interval
        captureIntervalRef.current = setInterval(() => {
            if (isActiveRef.current) {
                captureAndRecognize(signLanguage);
            }
        }, intervalMs);

        console.log(`✅ Polling started with ${intervalMs}ms interval`);

        return true;
    }, [captureAndRecognize]);

    /**
     * Stop real-time recognition
     */
    const stopRealtime = useCallback(() => {
        // Guard against multiple calls
        if (!isActiveRef.current) {
            console.log('⚠️ Already stopped, ignoring stop call');
            return;
        }

        console.log('🛑 Stopping HTTP real-time recognition...');

        // Mark as inactive FIRST
        isActiveRef.current = false;

        // Stop polling interval
        if (captureIntervalRef.current) {
            clearInterval(captureIntervalRef.current);
            captureIntervalRef.current = null;
            console.log('⏹️ Polling stopped');
        }

        // Wait a bit for any in-flight request to complete
        setTimeout(() => {
            setRealtimeState(prev => ({
                ...prev,
                isActive: false,
                isProcessing: false,
            }));
        }, 100);
    }, []);

    /**
     * Clear translation history
     */
    const clearHistory = useCallback(() => {
        setTranslationHistory([]);
        setLatestTranslation(null);
    }, []);

    /**
     * Clear error state
     */
    const clearError = useCallback(() => {
        setRealtimeState(prev => ({ ...prev, error: null }));
    }, []);

    /**
     * Cleanup on unmount
     */
    useEffect(() => {
        return () => {
            console.log('🧹 Component unmounting, cleaning up...');
            isActiveRef.current = false;

            if (captureIntervalRef.current) {
                clearInterval(captureIntervalRef.current);
            }
        };
    }, []);

    return {
        // State
        realtimeState,
        latestTranslation,
        translationHistory,
        isBackendConnected,

        // Actions
        startRealtime,
        stopRealtime,
        clearHistory,
        clearError,
        checkBackendConnection,

        // Refs
        cameraRef,
    };
};
