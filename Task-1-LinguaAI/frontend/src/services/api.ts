import axios from 'axios';

const rawBaseUrl = (
  import.meta.env.VITE_API_BASE_URL || 'http://localhost:5000'
).replace(/\/+$/, '');

// Normalize so both http://localhost:5000 and http://localhost:5000/api work cleanly
export const API_BASE_URL = rawBaseUrl.endsWith('/api')
  ? rawBaseUrl.slice(0, -4)
  : rawBaseUrl;

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 60000,
});

export function isRequestCanceled(error: unknown): boolean {
  return axios.isCancel(error);
}

export function extractApiErrorMessage(error: unknown): string {
  if (typeof navigator !== 'undefined' && navigator.onLine === false) {
    return 'You appear to be offline. Please check your internet connection and try again.';
  }

  if (axios.isAxiosError(error)) {
    const serverMessage = (
      error.response?.data as { message?: string; error?: string } | undefined
    )?.message;
    if (serverMessage) {
      return serverMessage;
    }

    if (error.code === 'ECONNABORTED') {
      return 'Request timed out. Please try again.';
    }

    if (error.code === 'ERR_NETWORK' || !error.response) {
      return 'Unable to connect to the LinguaAI backend server. Please verify it is running.';
    }

    if (error.response.status === 404) {
      return 'Requested translation endpoint was not found on the backend server.';
    }

    return `Request failed with status ${error.response.status}.`;
  }

  if (error instanceof Error) {
    return error.message;
  }

  return 'An unexpected error occurred while communicating with the server.';
}
