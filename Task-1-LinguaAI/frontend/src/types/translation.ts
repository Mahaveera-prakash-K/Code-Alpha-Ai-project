export interface ApiResponse<T> {
  success: boolean;
  message: string;
  data: T;
}

export interface HealthStatus {
  status: string;
  service: string;
  version: string;
  provider?: string;
  model?: string;
  ollama_url?: string;
  ollama_reachable?: boolean;
  model_available?: boolean;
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
  model?: string;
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
  model?: string;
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
