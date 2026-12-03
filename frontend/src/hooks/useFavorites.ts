import { useCallback, useEffect, useState } from 'react';
import type { TranslationHistoryItem } from '../types';

const FAVORITES_STORAGE_KEY = 'linguaai-favorites';
const MAX_FAVORITES = 100;

function loadFavorites(): TranslationHistoryItem[] {
  if (typeof window === 'undefined') {
    return [];
  }
  try {
    const raw = localStorage.getItem(FAVORITES_STORAGE_KEY);
    if (!raw) return [];
    const parsed = JSON.parse(raw);
    return Array.isArray(parsed) ? parsed : [];
  } catch {
    return [];
  }
}

export function isSameTranslation(
  a: Pick<
    TranslationHistoryItem,
    'sourceText' | 'translatedText' | 'sourceLanguage' | 'targetLanguage'
  >,
  b: Pick<
    TranslationHistoryItem,
    'sourceText' | 'translatedText' | 'sourceLanguage' | 'targetLanguage'
  >
): boolean {
  return (
    a.sourceText === b.sourceText &&
    a.translatedText === b.translatedText &&
    a.targetLanguage === b.targetLanguage &&
    a.sourceLanguage === b.sourceLanguage
  );
}

export function useFavorites() {
  const [favorites, setFavorites] =
    useState<TranslationHistoryItem[]>(loadFavorites);

  useEffect(() => {
    try {
      localStorage.setItem(FAVORITES_STORAGE_KEY, JSON.stringify(favorites));
    } catch {
      // Ignore storage quota errors
    }
  }, [favorites]);

  const isFavorite = useCallback(
    (
      candidate: Pick<
        TranslationHistoryItem,
        'sourceText' | 'translatedText' | 'sourceLanguage' | 'targetLanguage'
      >
    ) => favorites.some((fav) => isSameTranslation(fav, candidate)),
    [favorites]
  );

  const toggleFavorite = useCallback(
    (
      item: Omit<TranslationHistoryItem, 'id' | 'timestamp'> & {
        id?: string;
        timestamp?: string;
      }
    ): boolean => {
      let added = false;
      setFavorites((prev) => {
        const exists = prev.some((fav) => isSameTranslation(fav, item));
        if (exists) {
          added = false;
          return prev.filter((fav) => !isSameTranslation(fav, item));
        }
        added = true;
        const newFav: TranslationHistoryItem = {
          ...item,
          id:
            item.id ||
            (typeof crypto !== 'undefined' && 'randomUUID' in crypto
              ? crypto.randomUUID()
              : `${Date.now()}-${Math.random().toString(36).slice(2, 8)}`),
          timestamp: item.timestamp || new Date().toISOString(),
        };
        return [newFav, ...prev].slice(0, MAX_FAVORITES);
      });
      return added;
    },
    []
  );

  const removeFavorite = useCallback((id: string) => {
    setFavorites((prev) => prev.filter((item) => item.id !== id));
  }, []);

  const clearFavorites = useCallback(() => {
    setFavorites([]);
  }, []);

  return {
    favorites,
    isFavorite,
    toggleFavorite,
    removeFavorite,
    clearFavorites,
  };
}
