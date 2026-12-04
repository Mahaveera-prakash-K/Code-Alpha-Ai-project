import { useCallback, useEffect, useRef, useState } from 'react';
import { ArrowLeftRight, AlertCircle, Clock, Cpu, Sparkles } from 'lucide-react';
import { useLocation } from 'react-router-dom';
import {
  getLanguageName,
  POPULAR_TARGET_LANGUAGES,
  SUPPORTED_LANGUAGES,
} from '../data/languages';
import { useHealthCheck } from '../hooks/useHealthCheck';
import { useSpeech } from '../hooks/useSpeech';
import { useToast } from '../hooks/useToast';
import { extractApiErrorMessage, isRequestCanceled } from '../services/api';
import {
  getSupportedLanguages,
  translateText,
} from '../services/translationService';
import type { Language, LanguagePair, TranslationHistoryItem } from '../types';
import { downloadTranslationAsTxt } from '../utils/download';
import { LanguageSelector } from './LanguageSelector';
import { TextInputPanel } from './TextInputPanel';
import { TranslationOutput } from './TranslationOutput';

const MAX_CHARACTERS = 5000;

interface TranslatorWorkspaceProps {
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

interface LocationReuseState {
  sourceText?: string;
  translatedText?: string;
  sourceLanguage?: string;
  targetLanguage?: string;
}

export function TranslatorWorkspace({
  onSaveHistory,
  isFavorite,
  onToggleFavorite,
  recentPairs,
  onAddRecentPair,
}: TranslatorWorkspaceProps) {
  const location = useLocation();
  const reuseState = (location.state as LocationReuseState | null) ?? null;

  const [languages, setLanguages] = useState<Language[]>(SUPPORTED_LANGUAGES);
  const [sourceLanguage, setSourceLanguage] = useState<string>(
    reuseState?.sourceLanguage || 'auto'
  );
  const [targetLanguage, setTargetLanguage] = useState<string>(
    reuseState?.targetLanguage || 'es'
  );
  const [sourceText, setSourceText] = useState<string>(
    reuseState?.sourceText || ''
  );
  const [translatedText, setTranslatedText] = useState<string>(
    reuseState?.translatedText || ''
  );
  const [detectedLanguage, setDetectedLanguage] = useState<string | undefined>(
    undefined
  );
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);
  const [copied, setCopied] = useState<boolean>(false);

  const isSubmittingRef = useRef<boolean>(false);
  const abortControllerRef = useRef<AbortController | null>(null);

  const { showToast } = useToast();
  const { health } = useHealthCheck();
  const { speak, stop, speakingTarget, isSupported: speechSupported } = useSpeech();
  const [activeModel, setActiveModel] = useState<string>('llama3.2:3b');

  useEffect(() => {
    if (health?.model) {
      setActiveModel(health.model);
    }
  }, [health]);

  useEffect(() => {
    const controller = new AbortController();

    getSupportedLanguages('en', controller.signal)
      .then((list) => {
        if (list.length > 0) {
          setLanguages(list);
        }
      })
      .catch((err) => {
        if (!isRequestCanceled(err)) {
          // Keep curated fallback list when backend translation API key isn't configured yet
        }
      });

    return () => {
      controller.abort();
      abortControllerRef.current?.abort();
    };
  }, []);

  const handleSwapLanguages = useCallback(() => {
    if (loading) return;

    const effectiveSource =
      sourceLanguage === 'auto' ? detectedLanguage : sourceLanguage;

    if (!effectiveSource || effectiveSource === 'auto') {
      showToast(
        'Select a specific source language or translate first to swap.',
        'info'
      );
      return;
    }

    setSourceLanguage(targetLanguage);
    setTargetLanguage(effectiveSource);
    setDetectedLanguage(undefined);

    if (translatedText) {
      setSourceText(translatedText);
      setTranslatedText(sourceText);
    }
    setError(null);
  }, [
    detectedLanguage,
    loading,
    showToast,
    sourceLanguage,
    sourceText,
    targetLanguage,
    translatedText,
  ]);

  const handleClear = useCallback(() => {
    abortControllerRef.current?.abort();
    isSubmittingRef.current = false;
    stop();
    setLoading(false);
    setSourceText('');
    setTranslatedText('');
    setDetectedLanguage(undefined);
    setError(null);
    setCopied(false);
  }, [stop]);

  useEffect(() => {
    function onKeyDown(e: KeyboardEvent) {
      if ((e.ctrlKey || e.metaKey) && e.shiftKey && e.key.toLowerCase() === 's') {
        e.preventDefault();
        handleSwapLanguages();
      } else if (
        (e.ctrlKey || e.metaKey) &&
        e.shiftKey &&
        e.key.toLowerCase() === 'x'
      ) {
        e.preventDefault();
        handleClear();
      }
    }
    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, [handleClear, handleSwapLanguages]);

  async function handleTranslate() {
    if (isSubmittingRef.current || loading) {
      return;
    }

    const trimmed = sourceText.trim();
    if (!trimmed) {
      const msg = 'Please enter some text to translate.';
      setError(msg);
      showToast(msg, 'error');
      return;
    }

    if (sourceLanguage !== 'auto' && sourceLanguage === targetLanguage) {
      const msg = 'Source and target languages must be different.';
      setError(msg);
      showToast(msg, 'info');
      return;
    }

    isSubmittingRef.current = true;
    abortControllerRef.current?.abort();
    const controller = new AbortController();
    abortControllerRef.current = controller;

    setLoading(true);
    setError(null);
    setCopied(false);
    stop();

    try {
      const result = await translateText(
        {
          text: trimmed,
          source_language: sourceLanguage,
          target_language: targetLanguage,
        },
        controller.signal
      );

      setTranslatedText(result.translated_text);
      setDetectedLanguage(result.detected_language);
      if (result.model) {
        setActiveModel(result.model);
      }

      const resolvedSource = result.source_language || sourceLanguage;
      const resolvedTarget = result.target_language || targetLanguage;

      onSaveHistory({
        sourceText: trimmed,
        translatedText: result.translated_text,
        sourceLanguage: resolvedSource,
        targetLanguage: resolvedTarget,
        detectedLanguage: result.detected_language,
      });

      onAddRecentPair({
        sourceLanguage: sourceLanguage === 'auto' ? 'auto' : resolvedSource,
        targetLanguage: resolvedTarget,
      });

      showToast('Translation completed.', 'success');
    } catch (err) {
      if (!isRequestCanceled(err)) {
        const msg = extractApiErrorMessage(err);
        setError(msg);
        setTranslatedText('');
        showToast(msg, 'error');
      }
    } finally {
      isSubmittingRef.current = false;
      setLoading(false);
    }
  }

  async function handleCopy() {
    if (!translatedText) return;
    try {
      await navigator.clipboard.writeText(translatedText);
      setCopied(true);
      showToast('Translated text copied to clipboard.', 'success');
      window.setTimeout(() => setCopied(false), 2000);
    } catch {
      showToast('Unable to copy to clipboard.', 'error');
    }
  }

  function handleDownloadTxt() {
    if (!translatedText) return;
    downloadTranslationAsTxt({
      sourceText,
      translatedText,
      sourceLanguage,
      targetLanguage,
      detectedLanguage,
    });
    showToast('Translation downloaded as TXT.', 'success');
  }

  function handleFavoriteCurrent() {
    if (!translatedText.trim() || !sourceText.trim()) return;
    const added = onToggleFavorite({
      sourceText: sourceText.trim(),
      translatedText,
      sourceLanguage: detectedLanguage || sourceLanguage,
      targetLanguage,
      detectedLanguage,
    });
    showToast(
      added ? 'Saved to favorites.' : 'Removed from favorites.',
      added ? 'success' : 'info'
    );
  }

  function handleSpeakSource() {
    const langToSpeak =
      sourceLanguage === 'auto' ? detectedLanguage || 'en' : sourceLanguage;
    const ok = speak(sourceText, langToSpeak, 'source');
    if (!ok) {
      showToast('Text-to-speech is unavailable in this browser.', 'error');
    }
  }

  function handleSpeakTarget() {
    const ok = speak(translatedText, targetLanguage, 'target');
    if (!ok) {
      showToast('Text-to-speech is unavailable in this browser.', 'error');
    }
  }

  const currentFavorited = Boolean(
    translatedText.trim() &&
      sourceText.trim() &&
      isFavorite({
        sourceText: sourceText.trim(),
        translatedText,
        sourceLanguage: detectedLanguage || sourceLanguage,
        targetLanguage,
      })
  );

  return (
    <section
      aria-label="Language Translator Workspace"
      className="rounded-3xl border border-slate-200/80 bg-white/90 p-4 shadow-xl shadow-slate-200/50 backdrop-blur-sm dark:border-slate-800 dark:bg-slate-900/90 dark:shadow-none sm:p-6"
    >
      {/* Language controls */}
      <div className="flex flex-col gap-3 sm:flex-row sm:items-end">
        <LanguageSelector
          label="Source Language"
          value={sourceLanguage}
          onChange={(code) => {
            setSourceLanguage(code);
            setDetectedLanguage(undefined);
          }}
          languages={languages}
          includeAutoDetect
          disabled={loading}
        />

        <div className="flex justify-center sm:pb-0.5">
          <button
            type="button"
            onClick={handleSwapLanguages}
            disabled={loading}
            aria-label="Swap source and target languages"
            title="Swap languages (Ctrl+Shift+S)"
            className="inline-flex h-10 w-10 items-center justify-center rounded-xl border border-slate-200 bg-slate-50 text-slate-600 transition-all hover:border-indigo-300 hover:bg-indigo-50 hover:text-indigo-600 focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 disabled:cursor-not-allowed disabled:opacity-50 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-300 dark:hover:border-indigo-700 dark:hover:bg-indigo-950/60 dark:hover:text-indigo-400"
          >
            <ArrowLeftRight className="h-4 w-4" />
          </button>
        </div>

        <LanguageSelector
          label="Target Language"
          value={targetLanguage}
          onChange={setTargetLanguage}
          languages={languages}
          disabled={loading}
        />
      </div>

      {/* Popular target suggestions & Recent language pairs */}
      <div className="mt-3 flex flex-col gap-2 border-b border-slate-100 pb-3 dark:border-slate-800">
        <div className="flex flex-wrap items-center gap-1.5">
          <span className="text-xs font-medium text-slate-400 dark:text-slate-500">
            Popular:
          </span>
          {POPULAR_TARGET_LANGUAGES.map((lang) => {
            const active = targetLanguage === lang.code;
            return (
              <button
                key={lang.code}
                type="button"
                disabled={loading}
                onClick={() => setTargetLanguage(lang.code)}
                className={`rounded-full px-2.5 py-0.5 text-xs font-medium transition-colors focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 ${
                  active
                    ? 'bg-indigo-600 text-white dark:bg-indigo-500'
                    : 'bg-slate-100 text-slate-600 hover:bg-slate-200 dark:bg-slate-800 dark:text-slate-300 dark:hover:bg-slate-700'
                }`}
              >
                {lang.name}
              </button>
            );
          })}
        </div>

        {recentPairs.length > 0 && (
          <div className="flex flex-wrap items-center gap-1.5">
            <span className="inline-flex items-center gap-1 text-xs font-medium text-slate-400 dark:text-slate-500">
              <Clock className="h-3 w-3" />
              Recent pairs:
            </span>
            {recentPairs.map((pair) => (
              <button
                key={`${pair.sourceLanguage}->${pair.targetLanguage}`}
                type="button"
                disabled={loading}
                onClick={() => {
                  setSourceLanguage(pair.sourceLanguage);
                  setTargetLanguage(pair.targetLanguage);
                  setDetectedLanguage(undefined);
                }}
                className="rounded-full border border-slate-200 bg-white px-2.5 py-0.5 text-xs font-medium text-slate-600 transition-colors hover:border-indigo-300 hover:text-indigo-600 focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 dark:border-slate-700 dark:bg-slate-800/70 dark:text-slate-300 dark:hover:border-indigo-700 dark:hover:text-indigo-400"
              >
                {getLanguageName(pair.sourceLanguage, languages)} →{' '}
                {getLanguageName(pair.targetLanguage, languages)}
              </button>
            ))}
          </div>
        )}
      </div>

      {/* Inline error banner */}
      {error && (
        <div
          role="alert"
          className="mt-4 flex items-center gap-2.5 rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-800 dark:border-rose-800/60 dark:bg-rose-950/50 dark:text-rose-200"
        >
          <AlertCircle className="h-4 w-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {/* Dual input / output panels */}
      <div className="mt-5 grid grid-cols-1 gap-4 lg:grid-cols-2">
        <TextInputPanel
          value={sourceText}
          onChange={setSourceText}
          onClear={handleClear}
          onSpeak={handleSpeakSource}
          isSpeaking={speakingTarget === 'source'}
          speechSupported={speechSupported}
          maxLength={MAX_CHARACTERS}
          detectedLanguage={detectedLanguage}
          sourceLanguage={sourceLanguage}
          onTranslateShortcut={handleTranslate}
        />

        <TranslationOutput
          value={translatedText}
          loading={loading}
          error={error}
          copied={copied}
          isFavorited={currentFavorited}
          onCopy={handleCopy}
          onDownload={handleDownloadTxt}
          onToggleFavorite={handleFavoriteCurrent}
          onSpeak={handleSpeakTarget}
          isSpeaking={speakingTarget === 'target'}
          speechSupported={speechSupported}
        />
      </div>

      {/* Primary action bar */}
      <div className="mt-5 flex flex-col items-center justify-between gap-3 sm:flex-row">
        <div className="flex flex-wrap items-center gap-2 text-xs text-slate-500 dark:text-slate-400">
          <span className="inline-flex items-center gap-1 rounded-full border border-indigo-200 bg-indigo-50/80 px-2.5 py-0.5 font-medium text-indigo-700 dark:border-indigo-800/60 dark:bg-indigo-950/60 dark:text-indigo-300">
            <Cpu className="h-3 w-3" />
            Model: {activeModel}
          </span>
          <span>
            Shortcuts:{' '}
            <kbd className="rounded border border-slate-300 bg-slate-100 px-1.5 py-0.5 font-mono text-[11px] dark:border-slate-700 dark:bg-slate-800">
              Ctrl+Enter
            </kbd>{' '}
            translate ·{' '}
            <kbd className="rounded border border-slate-300 bg-slate-100 px-1.5 py-0.5 font-mono text-[11px] dark:border-slate-700 dark:bg-slate-800">
              Ctrl+Shift+S
            </kbd>{' '}
            swap ·{' '}
            <kbd className="rounded border border-slate-300 bg-slate-100 px-1.5 py-0.5 font-mono text-[11px] dark:border-slate-700 dark:bg-slate-800">
              Ctrl+Shift+X
            </kbd>{' '}
            clear
          </span>
        </div>

        <button
          type="button"
          onClick={handleTranslate}
          disabled={loading || !sourceText.trim()}
          className="inline-flex w-full items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-indigo-600 to-violet-600 px-6 py-3 text-sm font-semibold text-white shadow-md shadow-indigo-500/25 transition-all hover:from-indigo-500 hover:to-violet-500 focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-50 dark:focus-visible:ring-offset-slate-900 sm:w-auto"
        >
          <Sparkles className="h-4 w-4" />
          <span>{loading ? 'Translating...' : 'Translate'}</span>
        </button>
      </div>
    </section>
  );
}
