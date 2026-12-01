import { useState } from 'react';
import {
  ArrowRight,
  Copy,
  History as HistoryIcon,
  RotateCcw,
  Search,
  Trash2,
  Volume2,
  VolumeX,
} from 'lucide-react';
import { Link, useNavigate } from 'react-router-dom';
import { getLanguageName } from '../data/languages';
import { useSpeech } from '../hooks/useSpeech';
import { useToast } from '../hooks/useToast';
import type { TranslationHistoryItem } from '../types';

interface TranslationHistoryProps {
  items: TranslationHistoryItem[];
  onRemoveItem: (id: string) => void;
  onClearAll: () => void;
}

export function TranslationHistory({
  items,
  onRemoveItem,
  onClearAll,
}: TranslationHistoryProps) {
  const [query, setQuery] = useState('');
  const navigate = useNavigate();
  const { showToast } = useToast();
  const { speak, speakingTarget, isSupported: speechSupported } = useSpeech();

  const filtered = items.filter((item) => {
    const q = query.trim().toLowerCase();
    if (!q) return true;
    return (
      item.sourceText.toLowerCase().includes(q) ||
      item.translatedText.toLowerCase().includes(q) ||
      getLanguageName(item.sourceLanguage).toLowerCase().includes(q) ||
      getLanguageName(item.targetLanguage).toLowerCase().includes(q)
    );
  });

  async function handleCopy(text: string) {
    try {
      await navigator.clipboard.writeText(text);
      showToast('Copied translation to clipboard.', 'success');
    } catch {
      showToast('Unable to copy to clipboard.', 'error');
    }
  }

  function handleReuse(item: TranslationHistoryItem) {
    navigate('/', {
      state: {
        sourceText: item.sourceText,
        translatedText: item.translatedText,
        sourceLanguage: item.detectedLanguage || item.sourceLanguage,
        targetLanguage: item.targetLanguage,
      },
    });
  }

  if (items.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center rounded-3xl border border-dashed border-slate-300 bg-white/80 px-6 py-16 text-center dark:border-slate-700 dark:bg-slate-900/60">
        <div className="flex h-14 w-14 items-center justify-center rounded-2xl bg-indigo-50 text-indigo-600 dark:bg-indigo-950/60 dark:text-indigo-400">
          <HistoryIcon className="h-7 w-7" />
        </div>
        <h2 className="mt-4 text-lg font-semibold text-slate-900 dark:text-white">
          No translations yet
        </h2>
        <p className="mt-1 max-w-md text-sm text-slate-500 dark:text-slate-400">
          Your completed translations are automatically saved here so you can
          copy, listen, or reuse them anytime.
        </p>
        <Link
          to="/"
          className="mt-6 inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-5 py-2.5 text-sm font-semibold text-white shadow-sm transition-colors hover:bg-indigo-500"
        >
          <span>Start Translating</span>
          <ArrowRight className="h-4 w-4" />
        </Link>
      </div>
    );
  }

  return (
    <div className="space-y-4">
      {/* Search & Clear bar */}
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div className="relative flex-1 sm:max-w-sm">
          <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
          <input
            type="search"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search history by text or language..."
            aria-label="Search translation history"
            className="w-full rounded-xl border border-slate-200 bg-white py-2 pl-9 pr-3 text-sm text-slate-900 placeholder:text-slate-400 focus:border-indigo-500 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-100"
          />
        </div>

        <button
          type="button"
          onClick={() => {
            onClearAll();
            showToast('Translation history cleared.', 'info');
          }}
          className="inline-flex items-center justify-center gap-1.5 rounded-xl border border-rose-200 bg-rose-50 px-4 py-2 text-sm font-medium text-rose-700 transition-colors hover:bg-rose-100 focus:outline-none focus-visible:ring-2 focus-visible:ring-rose-500 dark:border-rose-900/60 dark:bg-rose-950/50 dark:text-rose-300 dark:hover:bg-rose-950"
        >
          <Trash2 className="h-4 w-4" />
          <span>Clear All</span>
        </button>
      </div>

      {filtered.length === 0 ? (
        <div className="rounded-2xl border border-slate-200 bg-white p-8 text-center text-sm text-slate-500 dark:border-slate-800 dark:bg-slate-900 dark:text-slate-400">
          No matching translations found for &ldquo;{query}&rdquo;.
        </div>
      ) : (
        <ul className="space-y-3">
          {filtered.map((item) => {
            const sourceLabel = item.detectedLanguage
              ? `${getLanguageName(item.detectedLanguage)} (Auto)`
              : getLanguageName(item.sourceLanguage);
            const targetLabel = getLanguageName(item.targetLanguage);
            const isSpeakingThis = speakingTarget === item.id;

            return (
              <li
                key={item.id}
                className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm transition-shadow hover:shadow-md dark:border-slate-800 dark:bg-slate-900"
              >
                <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 pb-2.5 dark:border-slate-800">
                  <div className="flex items-center gap-2 text-xs font-semibold text-indigo-700 dark:text-indigo-300">
                    <span className="rounded-md bg-indigo-50 px-2 py-0.5 dark:bg-indigo-950/70">
                      {sourceLabel}
                    </span>
                    <ArrowRight className="h-3.5 w-3.5 text-slate-400" />
                    <span className="rounded-md bg-violet-50 px-2 py-0.5 text-violet-700 dark:bg-violet-950/70 dark:text-violet-300">
                      {targetLabel}
                    </span>
                  </div>

                  <time
                    dateTime={item.timestamp}
                    className="text-xs text-slate-400 dark:text-slate-500"
                  >
                    {new Date(item.timestamp).toLocaleString()}
                  </time>
                </div>

                <div className="mt-3 grid grid-cols-1 gap-3 sm:grid-cols-2">
                  <p className="whitespace-pre-wrap break-words text-sm text-slate-600 dark:text-slate-300">
                    {item.sourceText}
                  </p>
                  <p className="whitespace-pre-wrap break-words text-sm font-medium text-slate-900 dark:text-white">
                    {item.translatedText}
                  </p>
                </div>

                <div className="mt-3 flex flex-wrap items-center justify-end gap-2 border-t border-slate-100 pt-2.5 dark:border-slate-800">
                  <button
                    type="button"
                    disabled={!speechSupported}
                    onClick={() =>
                      speak(item.translatedText, item.targetLanguage, item.id)
                    }
                    className="inline-flex items-center gap-1 rounded-lg px-2.5 py-1 text-xs font-medium text-slate-600 transition-colors hover:bg-slate-100 disabled:opacity-40 dark:text-slate-300 dark:hover:bg-slate-800"
                  >
                    {isSpeakingThis ? (
                      <VolumeX className="h-3.5 w-3.5 text-indigo-500" />
                    ) : (
                      <Volume2 className="h-3.5 w-3.5" />
                    )}
                    <span>{isSpeakingThis ? 'Stop' : 'Listen'}</span>
                  </button>

                  <button
                    type="button"
                    onClick={() => handleCopy(item.translatedText)}
                    className="inline-flex items-center gap-1 rounded-lg px-2.5 py-1 text-xs font-medium text-slate-600 transition-colors hover:bg-slate-100 dark:text-slate-300 dark:hover:bg-slate-800"
                  >
                    <Copy className="h-3.5 w-3.5" />
                    <span>Copy</span>
                  </button>

                  <button
                    type="button"
                    onClick={() => handleReuse(item)}
                    className="inline-flex items-center gap-1 rounded-lg px-2.5 py-1 text-xs font-medium text-indigo-600 transition-colors hover:bg-indigo-50 dark:text-indigo-400 dark:hover:bg-indigo-950/60"
                  >
                    <RotateCcw className="h-3.5 w-3.5" />
                    <span>Open in Translator</span>
                  </button>

                  <button
                    type="button"
                    onClick={() => {
                      onRemoveItem(item.id);
                      showToast('Removed from history.', 'info');
                    }}
                    aria-label="Delete translation item"
                    className="inline-flex items-center gap-1 rounded-lg px-2.5 py-1 text-xs font-medium text-rose-600 transition-colors hover:bg-rose-50 dark:text-rose-400 dark:hover:bg-rose-950/60"
                  >
                    <Trash2 className="h-3.5 w-3.5" />
                    <span>Delete</span>
                  </button>
                </div>
              </li>
            );
          })}
        </ul>
      )}
    </div>
  );
}
