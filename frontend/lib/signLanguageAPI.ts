/**
 * Sign Language API Service
 * Handles communication with the backend API for sign language recognition
 */

// Use environment variable or fallback to localhost
const API_BASE_URL = process.env.EXPO_PUBLIC_API_URL || 'http://localhost:8000';

export interface SignLanguageTranslation {
  text: string;
  confidence: number;
  sign_language: string;
  processing_time: string;
}

export interface VideoMetadata {
  duration: number;
  fps: number;
  frame_count: number;
  file_size: number;
}

export interface TranslationResponse {
  success: boolean;
  translation: SignLanguageTranslation;
  video_metadata: VideoMetadata;
  landmarks_shape: number[];
  error?: string;
}

export interface HealthStatus {
  status: string;
  service: string;
  version: string;
  timestamp: string;
  supported_languages: Record<string, string>;
}

export interface SupportedLanguages {
  supported_languages: Record<string, string>;
  default: string;
}

export interface ModelStatus {
  video_embedding_model: {
    loaded: boolean;
    type: string;
  };
  sign_to_text_model: {
    loaded: boolean;
    type: string;
  };
}

export class SignLanguageAPI {
  private static instance: SignLanguageAPI;
  private baseURL: string;

  private constructor() {
    this.baseURL = API_BASE_URL;
  }

  public static getInstance(): SignLanguageAPI {
    if (!SignLanguageAPI.instance) {
      SignLanguageAPI.instance = new SignLanguageAPI();
    }
    return SignLanguageAPI.instance;
  }

  /**
   * Check if the backend API is healthy and available
   */
  async checkHealth(): Promise<HealthStatus> {
    try {
      const response = await fetch(`${this.baseURL}/health`, {
        headers: {
          'ngrok-skip-browser-warning': 'true'
        }
      });
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      const data = await response.json();
      // Transform backend response to match frontend interface
      return {
        status: data.status || 'healthy',
        service: 'Sign Language Recognition API',
        version: data.version || '1.0.0',
        timestamp: data.timestamp || new Date().toISOString(),
        supported_languages: { 'asl': 'American Sign Language' }
      };
    } catch (error) {
      console.error('Health check failed:', error);
      throw new Error('Backend API is not available');
    }
  }

  /**
   * Get supported sign languages
   */
  async getSupportedLanguages(): Promise<SupportedLanguages> {
    try {
      const response = await fetch(`${this.baseURL}/config`, {
        headers: { 'ngrok-skip-browser-warning': 'true' }
      });
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      const data = await response.json();
      // Transform backend config response to match frontend interface
      return {
        supported_languages: { 'asl': 'American Sign Language' },
        default: 'asl'
      };
    } catch (error) {
      console.error('Failed to get supported languages:', error);
      throw error;
    }
  }

  /**
   * Get model status
   */
  async getModelStatus(): Promise<ModelStatus> {
    try {
      const response = await fetch(`${this.baseURL}/config`, {
        headers: { 'ngrok-skip-browser-warning': 'true' }
      });
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      const data = await response.json();
      // Transform backend config response to match frontend interface
      return {
        video_embedding_model: {
          loaded: true,
          type: data.model_type || 'gemini'
        },
        sign_to_text_model: {
          loaded: true,
          type: data.model_type || 'gemini'
        }
      };
    } catch (error) {
      console.error('Failed to get model status:', error);
      throw error;
    }
  }

  /**
   * Translate sign language image to text (for single frames/real-time recognition)
   */
  async translateImage(
    imageUri: string,
    signLanguage: string = 'asl'
  ): Promise<TranslationResponse> {
    try {
      const formData = new FormData();

      // Create file object from image URI
      const imageFile = {
        uri: imageUri,
        type: 'image/jpeg',
        name: 'sign_frame.jpg',
      } as any;

      formData.append('file', imageFile);

      const response = await fetch(`${this.baseURL}/recognize/image`, {
        method: 'POST',
        headers: {
          'ngrok-skip-browser-warning': 'true'
        },
        body: formData,
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || errorData.error || `HTTP error! status: ${response.status}`);
      }

      const data = await response.json();

      // Transform backend response to match frontend interface
      return {
        success: data.success || false,
        translation: {
          text: data.text || '',
          confidence: (data.confidence || 0) / 100, // Convert percentage to decimal
          sign_language: signLanguage,
          processing_time: `${data.processing_time || 0}s`
        },
        video_metadata: {
          duration: 0,
          fps: 0,
          frame_count: 1,
          file_size: 0
        },
        landmarks_shape: data.landmarks_shape || [],
        error: data.error
      };
    } catch (error) {
      console.error('Image translation failed:', error);
      throw error;
    }
  }

  /**
   * Recognize sign language from image (alias for translateImage, accepts FormData)
   * Used by HTTP real-time recognition
   */
  async recognizeImage(formData: FormData): Promise<{ success: boolean; text: string; confidence: number; error?: string }> {
    try {
      const response = await fetch(`${this.baseURL}/recognize/image`, {
        method: 'POST',
        headers: {
          'ngrok-skip-browser-warning': 'true'
        },
        body: formData,
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || errorData.error || `HTTP error! status: ${response.status}`);
      }

      const data = await response.json();

      return {
        success: data.success || false,
        text: data.text || '',
        confidence: data.confidence || 0,
        error: data.error
      };
    } catch (error) {
      console.error('Image recognition failed:', error);
      throw error;
    }
  }

  /**
   * Translate sign language video to text
   */
  async translateVideo(
    videoUri: string,
    signLanguage: string = 'asl'
  ): Promise<TranslationResponse> {
    try {
      const formData = new FormData();

      // Create file object from video URI
      const videoFile = {
        uri: videoUri,
        type: 'video/mp4',
        name: 'sign_video.mp4',
      } as any;

      formData.append('file', videoFile);
      formData.append('confidence_threshold', '70');

      const response = await fetch(`${this.baseURL}/recognize/video`, {
        method: 'POST',
        headers: {
          'ngrok-skip-browser-warning': 'true'
        },
        body: formData,
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || errorData.error || `HTTP error! status: ${response.status}`);
      }

      const data = await response.json();

      // Transform backend response to match frontend interface
      return {
        success: data.success || false,
        translation: {
          text: data.text || '',
          confidence: (data.confidence || 0) / 100, // Convert percentage to decimal
          sign_language: signLanguage,
          processing_time: `${data.processing_time || 0}s`
        },
        video_metadata: {
          duration: data.video_info?.duration || 0,
          fps: data.video_info?.fps || 30,
          frame_count: data.video_info?.frame_count || 0,
          file_size: data.video_info?.file_size || 0
        },
        landmarks_shape: data.landmarks_shape || [],
        error: data.error
      };
    } catch (error) {
      console.error('Video translation failed:', error);
      throw error;
    }
  }

  /**
   * Translate video from blob data (for web compatibility)
   */
  async translateVideoBlob(
    videoBlob: Blob,
    signLanguage: string = 'asl'
  ): Promise<TranslationResponse> {
    try {
      const formData = new FormData();
      formData.append('file', videoBlob, 'sign_video.mp4');
      formData.append('confidence_threshold', '70');

      const response = await fetch(`${this.baseURL}/recognize/video`, {
        method: 'POST',
        headers: {
          'ngrok-skip-browser-warning': 'true'
        },
        body: formData,
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || errorData.error || `HTTP error! status: ${response.status}`);
      }

      const data = await response.json();

      // Transform backend response to match frontend interface
      return {
        success: data.success || false,
        translation: {
          text: data.text || '',
          confidence: (data.confidence || 0) / 100, // Convert percentage to decimal
          sign_language: signLanguage,
          processing_time: `${data.processing_time || 0}s`
        },
        video_metadata: {
          duration: data.video_info?.duration || 0,
          fps: data.video_info?.fps || 30,
          frame_count: data.video_info?.frame_count || 0,
          file_size: data.video_info?.file_size || 0
        },
        landmarks_shape: data.landmarks_shape || [],
        error: data.error
      };
    } catch (error) {
      console.error('Video blob translation failed:', error);
      throw error;
    }
  }

  /**
   * Complete Sign-to-Speech workflow: Video → Recognition → TTS
   */
  async translateVideoToSpeech(
    videoUri: string,
    signLanguage: string = 'asl',
    returnAudioData: boolean = false
  ): Promise<any> {
    try {
      const formData = new FormData();

      // Create file object from video URI
      const videoFile = {
        uri: videoUri,
        type: 'video/mp4',
        name: 'sign_video.mp4',
      } as any;

      formData.append('file', videoFile);
      formData.append('confidence_threshold', '70');
      formData.append('return_audio_data', returnAudioData.toString());

      const response = await fetch(`${this.baseURL}/sign-to-speech/video`, {
        method: 'POST',
        headers: {
          'ngrok-skip-browser-warning': 'true'
        },
        body: formData,
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || errorData.error || `HTTP error! status: ${response.status}`);
      }

      const data = await response.json();

      // Return the complete Sign-to-Speech result
      return {
        success: data.success || false,
        recognition_result: {
          text: data.recognition_result?.text || '',
          confidence: data.recognition_result?.confidence || 0,
          processing_time: data.recognition_result?.processing_time || 0
        },
        tts_result: data.tts_result ? {
          success: data.tts_result.success || false,
          text: data.tts_result.text || '',
          audio_url: data.tts_result.audio_url || null,
          audio_data: data.tts_result.audio_data || null,
          voice_id: data.tts_result.voice_id || '',
          processing_time: data.tts_result.processing_time || 0
        } : null,
        total_processing_time: data.total_processing_time || 0,
        error: data.error
      };
    } catch (error) {
      console.error('Sign-to-Speech workflow failed:', error);
      throw error;
    }
  }

  /**
   * Direct Text-to-Speech conversion
   */
  async textToSpeech(
    text: string,
    returnAudioData: boolean = false
  ): Promise<any> {
    try {
      const response = await fetch(`${this.baseURL}/tts`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'ngrok-skip-browser-warning': 'true'
        },
        body: JSON.stringify({
          text: text,
          return_audio_data: returnAudioData
        }),
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || errorData.error || `HTTP error! status: ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error('Text-to-Speech failed:', error);
      throw error;
    }
  }

  /**
   * Set custom API base URL (useful for different environments)
   */
  setBaseURL(url: string): void {
    this.baseURL = url;
  }

  /**
   * Get current API base URL
   */
  getBaseURL(): string {
    return this.baseURL;
  }

  // ==================== Real-Time Streaming Methods ====================

  private streamingSocket: WebSocket | null = null;
  private onTranslationCallback: ((translation: any) => void) | null = null;
  private onErrorCallback: ((error: string) => void) | null = null;
  private onConnectionChangeCallback: ((connected: boolean) => void) | null = null;

  /**
   * Connect to real-time streaming endpoint
   */
  connectRealtimeStream(
    onTranslation: (translation: any) => void,
    onError: (error: string) => void,
    onConnectionChange: (connected: boolean) => void
  ): void {
    // Convert http/https to ws/wss
    const wsURL = this.baseURL.replace('http://', 'ws://').replace('https://', 'wss://');
    const streamURL = `${wsURL}/ws/realtime`;

    console.log('🔌 Connecting to streaming endpoint:', streamURL);

    this.onTranslationCallback = onTranslation;
    this.onErrorCallback = onError;
    this.onConnectionChangeCallback = onConnectionChange;

    try {
      this.streamingSocket = new WebSocket(streamURL);

      this.streamingSocket.onopen = () => {
        console.log('✅ WebSocket connected');
        if (this.onConnectionChangeCallback) {
          this.onConnectionChangeCallback(true);
        }
      };

      this.streamingSocket.onmessage = (event) => {
        try {
          const message = JSON.parse(event.data);

          console.log('📨 Received message:', message.type);

          switch (message.type) {
            case 'ready':
              console.log('🟢 Streaming session ready');
              break;

            case 'translation':
              if (this.onTranslationCallback && message.text) {
                this.onTranslationCallback({
                  text: message.text,
                  confidence: message.confidence / 100, // Convert to decimal
                  sign_type: message.sign_type,
                  notes: message.notes,
                  timestamp: message.timestamp
                });
              }
              break;

            case 'error':
              console.error('❌ Streaming error:', message.error);
              if (this.onErrorCallback) {
                this.onErrorCallback(message.error);
              }
              break;

            case 'configured':
              console.log('⚙️ Configuration updated:', message);
              break;
          }
        } catch (error) {
          console.error('Error parsing WebSocket message:', error);
        }
      };

      this.streamingSocket.onerror = (error) => {
        console.error('❌ WebSocket error event:', error);
        console.error('WebSocket state:', this.streamingSocket?.readyState);
        if (this.onErrorCallback) {
          this.onErrorCallback('WebSocket connection error');
        }
      };

      this.streamingSocket.onclose = (event) => {
        console.log('🔴 WebSocket disconnected');
        console.log('Close code:', event.code, 'Reason:', event.reason);
        if (this.onConnectionChangeCallback) {
          this.onConnectionChangeCallback(false);
        }
        this.streamingSocket = null;
      };

    } catch (error) {
      console.error('Failed to create WebSocket:', error);
      if (this.onErrorCallback) {
        this.onErrorCallback('Failed to create WebSocket connection');
      }
    }
  }

  /**
   * Send a video frame to the streaming session
   */
  async sendStreamFrame(frameData: Blob): Promise<void> {
    if (!this.streamingSocket || this.streamingSocket.readyState !== WebSocket.OPEN) {
      throw new Error('WebSocket not connected');
    }

    try {
      // Use FileReader for React Native compatibility
      const arrayBuffer = await new Promise<ArrayBuffer>((resolve, reject) => {
        const reader = new FileReader();
        reader.onloadend = () => {
          if (reader.result instanceof ArrayBuffer) {
            resolve(reader.result);
          } else {
            reject(new Error('Failed to convert to ArrayBuffer'));
          }
        };
        reader.onerror = () => reject(reader.error);
        reader.readAsArrayBuffer(frameData);
      });

      // Send as binary data
      this.streamingSocket.send(arrayBuffer);
    } catch (error) {
      console.error('Error sending frame:', error);
      throw error;
    }
  }

  /**
   * Configure streaming parameters
   */
  configureStreaming(fps: number, quality: number): void {
    if (!this.streamingSocket || this.streamingSocket.readyState !== WebSocket.OPEN) {
      console.warn('Cannot configure: WebSocket not connected');
      return;
    }

    this.streamingSocket.send(JSON.stringify({
      type: 'configure',
      fps,
      quality
    }));
  }

  /**
   * Close the real-time streaming connection
   */
  closeRealtimeStream(): void {
    if (this.streamingSocket) {
      console.log('🔌 Closing WebSocket connection');

      // Send stop signal
      if (this.streamingSocket.readyState === WebSocket.OPEN) {
        this.streamingSocket.send(JSON.stringify({ type: 'stop' }));
      }

      this.streamingSocket.close();
      this.streamingSocket = null;
    }

    this.onTranslationCallback = null;
    this.onErrorCallback = null;
    this.onConnectionChangeCallback = null;
  }

  /**
   * Check if streaming is currently active
   */
  isStreamingActive(): boolean {
    return this.streamingSocket !== null &&
      this.streamingSocket.readyState === WebSocket.OPEN;
  }
}

// Export singleton instance
export const signLanguageAPI = SignLanguageAPI.getInstance();

// Helper function to format confidence as percentage
export const formatConfidence = (confidence: number): string => {
  return `${(confidence * 100).toFixed(1)}%`;
};

// Helper function to format processing time
export const formatProcessingTime = (timestamp: string): string => {
  const date = new Date(timestamp);
  return date.toLocaleTimeString();
};

// Helper function to get language display name
export const getLanguageDisplayName = (
  code: string,
  supportedLanguages: Record<string, string>
): string => {
  return supportedLanguages[code] || code.toUpperCase();
};
