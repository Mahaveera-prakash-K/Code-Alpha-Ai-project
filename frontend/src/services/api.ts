import axios from 'axios';
import type {
  ApiResponse,
  HealthStatus,
  Language,
  TranslateRequest,
  TranslateResponse,
} from '../types';

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || 'http://localhost:5000/api';

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 15000,
});

export function extractApiErrorMessage(error: unknown): string {
  if (axios.isAxiosError(error)) {
    const serverMessage = (
      error.response?.data as { message?: string; error?: string } | undefined
    )?.message;
    if (serverMessage) {
      return serverMessage;
    }
    if (error.response?.status === 404) {
      return 'Translation API endpoint is not available yet. Ensure the backend translation route is running.';
    }
    if (error.code === 'ECONNABORTED') {
      return 'Request timed out. Please try again.';
    }
    if (!error.response) {
      return 'Unable to connect to the LinguaAI backend server. Please verify it is running.';
    }
    return `Request failed with status ${error.response.status}.`;
  }
  if (error instanceof Error) {
    return error.message;
  }
  return 'An unexpected error occurred during translation.';
}

export async function fetchHealthStatus(): Promise<ApiResponse<HealthStatus>> {
  const response = await apiClient.get<ApiResponse<HealthStatus>>('/health');
  return response.data;
}

export async function translateText(
  payload: TranslateRequest
): Promise<ApiResponse<TranslateResponse>> {
  const response = await apiClient.post<ApiResponse<TranslateResponse>>(
    '/translate',
    payload
  );
  return response.data;
}

export async function fetchSupportedLanguages(): Promise<
  ApiResponse<Language[]>
> {
  const response = await apiClient.get<ApiResponse<Language[]>>('/languages');
  return response.data;
}
