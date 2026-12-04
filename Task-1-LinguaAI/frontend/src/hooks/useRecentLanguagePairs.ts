import { useCallback, useEffect, useState } from 'react';
import type { LanguagePair } from '../types';

const RECENT_PAIRS_KEY = 'linguaai-recent-pairs';
const MAX_RECENT_PAIRS = 5;

function loadRecentPairs(): LanguagePair[] {
  if (typeof window === 'undefined') {
    return [];
  }
  try {
    const raw = localStorage.getItem(RECENT_PAIRS_KEY);
    if (!raw) return [];
    const parsed = JSON.parse(raw);
    return Array.isArray(parsed) ? parsed : [];
  } catch {
    return [];
  }
}

export function useRecentLanguagePairs() {
  const [recentPairs, setRecentPairs] =
    useState<LanguagePair[]>(loadRecentPairs);

  useEffect(() => {
    try {
      localStorage.setItem(RECENT_PAIRS_KEY, JSON.stringify(recentPairs));
    } catch {
      // Ignore storage quota errors
    }
  }, [recentPairs]);

  const addRecentPair = useCallback((pair: LanguagePair) => {
    setRecentPairs((prev) => {
      const filtered = prev.filter(
        (p) =>
          !(
            p.sourceLanguage === pair.sourceLanguage &&
            p.targetLanguage === pair.targetLanguage
          )
      );
      return [pair, ...filtered].slice(0, MAX_RECENT_PAIRS);
    });
  }, []);

  return {
    recentPairs,
    addRecentPair,
  };
}
