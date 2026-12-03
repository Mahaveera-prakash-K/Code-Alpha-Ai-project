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

export interface LanguagesApiResponse {
  success: boolean;
  message: string;
  data: Language[];
  languages?: Language[];
}

export interface TranslateRequest {
  text: string;
  source_language: string;
  target_language: string;
}

export interface TranslateResponse {
  original_text?: string;
  translated_text: string;
  source_language: string;
  target_language: string;
  detected_language?: string;
  character_count?: number;
}

export interface TranslateApiResponse {
  success: boolean;
  message: string;
  original_text: string;
  translated_text: string;
  source_language: string;
  target_language: string;
  detected_language?: string;
  data: TranslateResponse;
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

export interface LanguagePair {
  sourceLanguage: string;
  targetLanguage: string;
}
