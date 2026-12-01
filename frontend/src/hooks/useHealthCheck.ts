import { useEffect, useState } from 'react';
import { fetchHealthStatus } from '../services/api';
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
    let isMounted = true;

    async function check() {
      try {
        const res = await fetchHealthStatus();
        if (isMounted) {
          setHealth(res.data);
          setError(null);
        }
      } catch (err) {
        if (isMounted) {
          setError(
            err instanceof Error ? err.message : 'Unable to reach backend API'
          );
        }
      } finally {
        if (isMounted) {
          setLoading(false);
        }
      }
    }

    check();
    return () => {
      isMounted = false;
    };
  }, []);

  return { health, loading, error };
}
