import { useCallback, useEffect, useState } from 'react';
import { loadReferenceData } from '../api/reference';
import type { ReferenceData } from '../api/reference';
import { useAuth } from '../context/auth-context';
import { useToast } from '../context/toast-context';

export function useReferenceData() {
  const { user } = useAuth();
  const { showError } = useToast();
  const [data, setData] = useState<ReferenceData | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  const reload = useCallback(async () => {
    if (!user) return;
    setIsLoading(true);
    try {
      const reference = await loadReferenceData(user.role);
      setData(reference);
    } catch (error) {
      showError(error);
    } finally {
      setIsLoading(false);
    }
  }, [user, showError]);

  useEffect(() => {
    void reload();
  }, [reload]);

  return { reference: data, isLoading, reload };
}
