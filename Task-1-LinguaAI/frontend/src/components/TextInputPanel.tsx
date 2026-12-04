import { useId } from 'react';
import { Sparkles, Volume2, VolumeX, X } from 'lucide-react';
import { getLanguageName } from '../data/languages';

interface TextInputPanelProps {
  value: string;
  onChange: (value: string) => void;
  onClear: () => void;
  onSpeak: () => void;
  isSpeaking: boolean;
  speechSupported: boolean;
  maxLength: number;
  detectedLanguage?: string;
  sourceLanguage: string;
  onTranslateShortcut?: () => void;
}

export function TextInputPanel({
  value,
  onChange,
  onClear,
  onSpeak,
  isSpeaking,
  speechSupported,
  maxLength,
  detectedLanguage,
  sourceLanguage,
  onTranslateShortcut,
}: TextInputPanelProps) {
  const textareaId = useId();
  const charCount = value.length;
  const isNearLimit = charCount >= maxLength * 0.9;

  return (
    <div className="flex flex-col rounded-2xl border border-slate-200 bg-white shadow-sm transition-colors focus-within:border-indigo-400 focus-within:ring-2 focus-within:ring-indigo-500/15 dark:border-slate-800 dark:bg-slate-900">
      <div className="flex items-center justify-between border-b border-slate-100 px-4 py-2.5 dark:border-slate-800">
        <div className="flex items-center gap-2">
          <label
            htmlFor={textareaId}
            className="text-xs font-semibold uppercase tracking-wider text-slate-500 dark:text-slate-400"
          >
            Source Text
          </label>
          {sourceLanguage === 'auto' && detectedLanguage && (
            <span className="inline-flex items-center gap-1 rounded-full bg-indigo-50 px-2.5 py-0.5 text-xs font-medium text-indigo-700 dark:bg-indigo-950/70 dark:text-indigo-300">
              <Sparkles className="h-3 w-3" />
              Detected: {getLanguageName(detectedLanguage)}
            </span>
          )}
        </div>

        {value.length > 0 && (
          <button
            type="button"
            onClick={onClear}
            aria-label="Clear source text"
            title="Clear text"
            className="inline-flex items-center gap-1 rounded-lg px-2 py-1 text-xs font-medium text-slate-500 transition-colors hover:bg-slate-100 hover:text-slate-800 focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 dark:text-slate-400 dark:hover:bg-slate-800 dark:hover:text-slate-200"
          >
            <X className="h-3.5 w-3.5" />
            <span>Clear</span>
          </button>
        )}
      </div>

      <textarea
        id={textareaId}
        value={value}
        onChange={(e) => onChange(e.target.value.slice(0, maxLength))}
        onKeyDown={(e) => {
          if ((e.ctrlKey || e.metaKey) && e.key === 'Enter' && onTranslateShortcut) {
            e.preventDefault();
            onTranslateShortcut();
          }
        }}
        placeholder="Enter or paste text to translate... (Ctrl+Enter to translate)"
        rows={7}
        maxLength={maxLength}
        className="w-full resize-none bg-transparent p-4 text-base leading-relaxed text-slate-900 placeholder:text-slate-400 focus:outline-none dark:text-slate-100 dark:placeholder:text-slate-500"
      />

      <div className="flex items-center justify-between border-t border-slate-100 px-4 py-2.5 dark:border-slate-800">
        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={onSpeak}
            disabled={!value.trim() || !speechSupported}
            aria-label={isSpeaking ? 'Stop speaking source text' : 'Listen to source text'}
            title={
              !speechSupported
                ? 'Text-to-speech is not supported in this browser'
                : isSpeaking
                ? 'Stop speaking'
                : 'Listen to source text'
            }
            className="inline-flex items-center gap-1.5 rounded-lg px-2.5 py-1.5 text-xs font-medium text-slate-600 transition-colors hover:bg-slate-100 hover:text-slate-900 focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 disabled:cursor-not-allowed disabled:opacity-40 dark:text-slate-300 dark:hover:bg-slate-800 dark:hover:text-white"
          >
            {isSpeaking ? (
              <VolumeX className="h-4 w-4 text-indigo-600 dark:text-indigo-400" />
            ) : (
              <Volume2 className="h-4 w-4" />
            )}
            <span>{isSpeaking ? 'Stop' : 'Listen'}</span>
          </button>
        </div>

        <span
          aria-live="polite"
          className={`text-xs font-medium tabular-nums ${
            isNearLimit
              ? 'text-amber-600 dark:text-amber-400'
              : 'text-slate-400 dark:text-slate-500'
          }`}
        >
          {charCount.toLocaleString()} / {maxLength.toLocaleString()}
        </span>
      </div>
    </div>
  );
}
