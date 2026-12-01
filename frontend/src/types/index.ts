export interface ApiResponse<T> {
  success: boolean;
  message: string;
  data: T;
}

export interface HealthStatus {
  status: string;
  service: string;
  version: string;
  translation_api_configured: boolean;
}

export interface Language {
  code: string;
  name: string;
  nativeName?: string;
}

export interface TranslateRequest {
  text: string;
  source_language: string;
  target_language: string;
}

export interface TranslateResponse {
  translated_text: string;
  source_language: string;
  target_language: string;
  detected_language?: string;
  character_count?: number;
}

export interface TranslationHistoryItem {
  id: string;
  sourceText: string;
  translatedText: string;
  sourceLanguage: string;
  targetLanguage: string;
  detectedLanguage?: string;
  timestamp: string;
}

export type ToastType = 'success' | 'error' | 'info';

export interface ToastMessage {
  id: string;
  type: ToastType;
  message: string;
}

export type Theme = 'light' | 'dark';
