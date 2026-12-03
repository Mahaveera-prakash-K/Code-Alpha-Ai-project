import { useEffect, useState } from 'react';
import { extractApiErrorMessage, isRequestCanceled } from '../services/api';
import { checkBackendHealth } from '../services/translationService';
import type { HealthStatus } from '../types';

interface UseHealthCheckResult {
  health: HealthStatus | null;
  loading: boolean;
  error: string | null;
}

export function useHealthCheck(): UseHealthCheckResult {
  const [health, setHealth] = useState<HealthStatus | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const controller = new AbortController();

    async function check() {
      try {
        const res = await checkBackendHealth(controller.signal);
        setHealth(res.data);
        setError(null);
      } catch (err) {
        if (!isRequestCanceled(err)) {
          setError(extractApiErrorMessage(err));
        }
      } finally {
        if (!controller.signal.aborted) {
          setLoading(false);
        }
      }
    }

    check();
    return () => {
      controller.abort();
    };
  }, []);

  return { health, loading, error };
}
