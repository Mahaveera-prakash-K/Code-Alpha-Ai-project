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
