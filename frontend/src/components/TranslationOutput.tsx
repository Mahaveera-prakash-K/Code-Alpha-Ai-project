import {
  Check,
  Copy,
  Download,
  Languages,
  Loader2,
  Star,
  Volume2,
  VolumeX,
} from 'lucide-react';

interface TranslationOutputProps {
  value: string;
  loading: boolean;
  error: string | null;
  copied: boolean;
  isFavorited: boolean;
  onCopy: () => void;
  onDownload: () => void;
  onToggleFavorite: () => void;
  onSpeak: () => void;
  isSpeaking: boolean;
  speechSupported: boolean;
}

export function TranslationOutput({
  value,
  loading,
  error,
  copied,
  isFavorited,
  onCopy,
  onDownload,
  onToggleFavorite,
  onSpeak,
  isSpeaking,
  speechSupported,
}: TranslationOutputProps) {
  const hasOutput = Boolean(value.trim()) && !loading;

  return (
    <div className="flex flex-col rounded-2xl border border-slate-200 bg-slate-50/70 shadow-sm dark:border-slate-800 dark:bg-slate-900/70">
      <div className="flex items-center justify-between border-b border-slate-200/70 px-4 py-2.5 dark:border-slate-800">
        <span className="text-xs font-semibold uppercase tracking-wider text-slate-500 dark:text-slate-400">
          Translated Text
        </span>
        {hasOutput && (
          <span className="text-xs font-medium text-emerald-600 dark:text-emerald-400">
            Ready
          </span>
        )}
      </div>

      <div
        aria-live="polite"
        className="min-h-[196px] flex-1 p-4 text-base leading-relaxed text-slate-900 dark:text-slate-100"
      >
        {loading ? (
          <div className="flex h-full min-h-[160px] flex-col items-center justify-center gap-3 text-slate-500 dark:text-slate-400">
            <Loader2 className="h-6 w-6 animate-spin text-indigo-600 dark:text-indigo-400" />
            <span className="text-sm font-medium">Translating with LinguaAI...</span>
          </div>
        ) : error ? (
          <div className="flex h-full min-h-[160px] flex-col items-center justify-center gap-2 text-center">
            <p className="max-w-sm text-sm font-medium text-rose-600 dark:text-rose-400">
              {error}
            </p>
          </div>
        ) : value ? (
          <p className="whitespace-pre-wrap break-words">{value}</p>
        ) : (
          <div className="flex h-full min-h-[160px] flex-col items-center justify-center gap-2 text-center text-slate-400 dark:text-slate-500">
            <Languages className="h-8 w-8 opacity-40" />
            <p className="text-sm">
              Your translation will appear here once you click Translate.
            </p>
          </div>
        )}
      </div>

      <div className="flex flex-wrap items-center justify-between gap-2 border-t border-slate-200/70 px-4 py-2.5 dark:border-slate-800">
        <div className="flex flex-wrap items-center gap-1.5">
          <button
            type="button"
            onClick={onSpeak}
            disabled={!hasOutput || !speechSupported}
            aria-label={isSpeaking ? 'Stop speaking translation' : 'Listen to translation'}
            title={
              !speechSupported
                ? 'Text-to-speech is not supported in this browser'
                : isSpeaking
                ? 'Stop speaking'
                : 'Listen to translation'
            }
            className="inline-flex items-center gap-1.5 rounded-lg px-2.5 py-1.5 text-xs font-medium text-slate-600 transition-colors hover:bg-slate-200/70 hover:text-slate-900 focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 disabled:cursor-not-allowed disabled:opacity-40 dark:text-slate-300 dark:hover:bg-slate-800 dark:hover:text-white"
          >
            {isSpeaking ? (
              <VolumeX className="h-4 w-4 text-indigo-600 dark:text-indigo-400" />
            ) : (
              <Volume2 className="h-4 w-4" />
            )}
            <span>{isSpeaking ? 'Stop' : 'Listen'}</span>
          </button>

          <button
            type="button"
            onClick={onCopy}
            disabled={!hasOutput}
            aria-label="Copy translated text"
            title="Copy translation"
            className="inline-flex items-center gap-1.5 rounded-lg px-2.5 py-1.5 text-xs font-medium text-slate-600 transition-colors hover:bg-slate-200/70 hover:text-slate-900 focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 disabled:cursor-not-allowed disabled:opacity-40 dark:text-slate-300 dark:hover:bg-slate-800 dark:hover:text-white"
          >
            {copied ? (
              <>
                <Check className="h-4 w-4 text-emerald-600 dark:text-emerald-400" />
                <span className="text-emerald-600 dark:text-emerald-400">Copied</span>
              </>
            ) : (
              <>
                <Copy className="h-4 w-4" />
                <span>Copy</span>
              </>
            )}
          </button>

          <button
            type="button"
            onClick={onDownload}
            disabled={!hasOutput}
            aria-label="Download translation as TXT"
            title="Download as TXT"
            className="inline-flex items-center gap-1.5 rounded-lg px-2.5 py-1.5 text-xs font-medium text-slate-600 transition-colors hover:bg-slate-200/70 hover:text-slate-900 focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 disabled:cursor-not-allowed disabled:opacity-40 dark:text-slate-300 dark:hover:bg-slate-800 dark:hover:text-white"
          >
            <Download className="h-4 w-4" />
            <span>TXT</span>
          </button>

          <button
            type="button"
            onClick={onToggleFavorite}
            disabled={!hasOutput}
            aria-label={isFavorited ? 'Remove from favorites' : 'Save to favorites'}
            aria-pressed={isFavorited}
            title={isFavorited ? 'Remove from favorites' : 'Save to favorites'}
            className="inline-flex items-center gap-1.5 rounded-lg px-2.5 py-1.5 text-xs font-medium text-slate-600 transition-colors hover:bg-slate-200/70 hover:text-slate-900 focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 disabled:cursor-not-allowed disabled:opacity-40 dark:text-slate-300 dark:hover:bg-slate-800 dark:hover:text-white"
          >
            <Star
              className={`h-4 w-4 ${
                isFavorited
                  ? 'fill-amber-400 text-amber-500 dark:text-amber-400'
                  : ''
              }`}
            />
            <span>{isFavorited ? 'Saved' : 'Favorite'}</span>
          </button>
        </div>

        {hasOutput && (
          <span className="text-xs text-slate-400 dark:text-slate-500 tabular-nums">
            {value.length.toLocaleString()} chars
          </span>
        )}
      </div>
    </div>
  );
}
