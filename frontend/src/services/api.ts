import axios from 'axios';
import type { ApiResponse, HealthStatus } from '../types';

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || 'http://localhost:5000/api';

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 10000,
});

export async function fetchHealthStatus(): Promise<ApiResponse<HealthStatus>> {
  const response = await apiClient.get<ApiResponse<HealthStatus>>('/health');
  return response.data;
}
