import { History, Sparkles, Volume2 } from 'lucide-react';
import { TranslatorWorkspace } from '../components/TranslatorWorkspace';
import type { LanguagePair, TranslationHistoryItem } from '../types';

interface HomeProps {
  onSaveHistory: (
    item: Omit<TranslationHistoryItem, 'id' | 'timestamp'>
  ) => void;
  isFavorite: (
    item: Pick<
      TranslationHistoryItem,
      'sourceText' | 'translatedText' | 'sourceLanguage' | 'targetLanguage'
    >
  ) => boolean;
  onToggleFavorite: (
    item: Omit<TranslationHistoryItem, 'id' | 'timestamp'>
  ) => boolean;
  recentPairs: LanguagePair[];
  onAddRecentPair: (pair: LanguagePair) => void;
}

const HIGHLIGHTS = [
  {
    icon: Sparkles,
    title: 'Automatic Language Detection',
    description:
      'Identify the source language automatically before translating into your chosen target language.',
  },
  {
    icon: Volume2,
    title: 'Built-in Text-to-Speech',
    description:
      'Listen to natural pronunciation for both source and translated text directly in your browser.',
  },
  {
    icon: History,
    title: 'History, Favorites & TXT Export',
    description:
      'Save favorite translations, browse recent language pairs, and export translations as TXT files.',
  },
];

export function Home({
  onSaveHistory,
  isFavorite,
  onToggleFavorite,
  recentPairs,
  onAddRecentPair,
}: HomeProps) {
  return (
    <div className="mx-auto max-w-6xl px-4 py-8 sm:px-6 sm:py-10">
      {/* Hero header */}
      <div className="mb-8 text-center">
        <div className="inline-flex items-center gap-2 rounded-full border border-indigo-200/80 bg-indigo-50/80 px-3.5 py-1 text-xs font-semibold text-indigo-700 dark:border-indigo-800/60 dark:bg-indigo-950/60 dark:text-indigo-300">
          <Sparkles className="h-3.5 w-3.5" />
          <span>AI-Powered Language Translation</span>
        </div>
        <h1 className="mt-3 text-3xl font-extrabold tracking-tight text-slate-900 dark:text-white sm:text-4xl">
          Break language barriers with{' '}
          <span className="bg-gradient-to-r from-indigo-600 via-violet-600 to-purple-600 bg-clip-text text-transparent dark:from-indigo-400 dark:via-violet-400 dark:to-purple-400">
            LinguaAI
          </span>
        </h1>
        <p className="mx-auto mt-2.5 max-w-2xl text-sm text-slate-600 dark:text-slate-400 sm:text-base">
          Fast, accurate neural translation with automatic language detection,
          instant audio playback, favorites, and searchable history.
        </p>
      </div>

      {/* Main Translator Workspace */}
      <TranslatorWorkspace
        onSaveHistory={onSaveHistory}
        isFavorite={isFavorite}
        onToggleFavorite={onToggleFavorite}
        recentPairs={recentPairs}
        onAddRecentPair={onAddRecentPair}
      />

      {/* Feature highlights */}
      <div className="mt-10 grid grid-cols-1 gap-4 md:grid-cols-3">
        {HIGHLIGHTS.map((item) => {
          const Icon = item.icon;
          return (
            <div
              key={item.title}
              className="rounded-2xl border border-slate-200/80 bg-white/80 p-5 shadow-sm transition-all hover:-translate-y-0.5 hover:shadow-md dark:border-slate-800 dark:bg-slate-900/80"
            >
              <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-br from-indigo-500/10 to-violet-500/10 text-indigo-600 dark:text-indigo-400">
                <Icon className="h-5 w-5" />
              </div>
              <h2 className="mt-3 text-base font-semibold text-slate-900 dark:text-white">
                {item.title}
              </h2>
              <p className="mt-1 text-sm leading-relaxed text-slate-600 dark:text-slate-400">
                {item.description}
              </p>
            </div>
          );
        })}
      </div>
    </div>
  );
}
