import { History as HistoryIcon } from 'lucide-react';
import { TranslationHistory } from '../components/TranslationHistory';
import type { TranslationHistoryItem } from '../types';

interface HistoryPageProps {
  items: TranslationHistoryItem[];
  favorites: TranslationHistoryItem[];
  isFavorite: (
    item: Pick<
      TranslationHistoryItem,
      'sourceText' | 'translatedText' | 'sourceLanguage' | 'targetLanguage'
    >
  ) => boolean;
  onToggleFavorite: (item: TranslationHistoryItem) => boolean;
  onRemoveItem: (id: string) => void;
  onRemoveFavorite: (id: string) => void;
  onClearAll: () => void;
  onClearFavorites: () => void;
}

export function History({
  items,
  favorites,
  isFavorite,
  onToggleFavorite,
  onRemoveItem,
  onRemoveFavorite,
  onClearAll,
  onClearFavorites,
}: HistoryPageProps) {
  return (
    <div className="mx-auto max-w-5xl px-4 py-8 sm:px-6 sm:py-10">
      <div className="mb-6 flex items-center gap-3">
        <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-gradient-to-br from-indigo-600 to-violet-600 text-white shadow-sm">
          <HistoryIcon className="h-5 w-5" />
        </div>
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900 dark:text-white">
            History &amp; Favorites
          </h1>
          <p className="text-sm text-slate-500 dark:text-slate-400">
            Review, favorite, copy, download, listen to, or reopen your
            translations.
          </p>
        </div>
      </div>

      <TranslationHistory
        items={items}
        favorites={favorites}
        isFavorite={isFavorite}
        onToggleFavorite={onToggleFavorite}
        onRemoveItem={onRemoveItem}
        onRemoveFavorite={onRemoveFavorite}
        onClearAll={onClearAll}
        onClearFavorites={onClearFavorites}
      />
    </div>
  );
}
