import { apiClient } from './api';
import type {
  ApiResponse,
  HealthStatus,
  Language,
  LanguagesApiResponse,
  TranslateApiResponse,
  TranslateRequest,
  TranslateResponse,
} from '../types/translation';

export async function checkBackendHealth(
  signal?: AbortSignal
): Promise<ApiResponse<HealthStatus>> {
  const response = await apiClient.get<ApiResponse<HealthStatus>>(
    '/api/health',
    { signal }
  );
  return response.data;
}

export async function getSupportedLanguages(
  target = 'en',
  signal?: AbortSignal
): Promise<Language[]> {
  const response = await apiClient.get<LanguagesApiResponse>('/api/languages', {
    params: { target },
    signal,
  });
  const payload = response.data;
  if (!payload.success) {
    throw new Error(payload.message || 'Failed to load supported languages.');
  }
  const list = Array.isArray(payload.data)
    ? payload.data
    : payload.languages || [];
  return list;
}

export async function translateText(
  payload: TranslateRequest,
  signal?: AbortSignal
): Promise<TranslateResponse> {
  const response = await apiClient.post<TranslateApiResponse>(
    '/api/translate',
    payload,
    { signal }
  );
  const body = response.data;

  if (!body.success) {
    throw new Error(body.message || 'Translation failed.');
  }

  const translatedText =
    body.translated_text ?? body.data?.translated_text ?? '';
  if (!translatedText) {
    throw new Error('Received empty translation response from server.');
  }

  return {
    original_text: body.original_text ?? body.data?.original_text ?? payload.text,
    translated_text: translatedText,
    source_language:
      body.source_language ??
      body.data?.source_language ??
      payload.source_language,
    target_language:
      body.target_language ??
      body.data?.target_language ??
      payload.target_language,
    detected_language:
      body.detected_language ?? body.data?.detected_language,
    model: body.model ?? body.data?.model,
    character_count: body.data?.character_count ?? payload.text.length,
  };
}
