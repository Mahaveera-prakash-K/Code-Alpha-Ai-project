import { useId } from 'react';
import { Globe } from 'lucide-react';
import { AUTO_DETECT_LANGUAGE } from '../data/languages';
import type { Language } from '../types';

interface LanguageSelectorProps {
  label: string;
  value: string;
  onChange: (code: string) => void;
  languages: Language[];
  includeAutoDetect?: boolean;
  disabled?: boolean;
}

export function LanguageSelector({
  label,
  value,
  onChange,
  languages,
  includeAutoDetect = false,
  disabled = false,
}: LanguageSelectorProps) {
  const selectId = useId();

  return (
    <div className="flex flex-1 flex-col gap-1.5">
      <label
        htmlFor={selectId}
        className="text-xs font-semibold uppercase tracking-wider text-slate-500 dark:text-slate-400"
      >
        {label}
      </label>
      <div className="relative">
        <Globe className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400 dark:text-slate-500" />
        <select
          id={selectId}
          value={value}
          onChange={(e) => onChange(e.target.value)}
          disabled={disabled}
          className="w-full appearance-none rounded-xl border border-slate-200 bg-white py-2.5 pl-9 pr-8 text-sm font-medium text-slate-900 shadow-sm transition-colors hover:border-slate-300 focus:border-indigo-500 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 disabled:cursor-not-allowed disabled:opacity-60 dark:border-slate-700 dark:bg-slate-800/90 dark:text-slate-100 dark:hover:border-slate-600"
        >
          {includeAutoDetect && (
            <option value={AUTO_DETECT_LANGUAGE.code}>
              {AUTO_DETECT_LANGUAGE.name}
            </option>
          )}
          {languages.map((lang) => (
            <option key={lang.code} value={lang.code}>
              {lang.name}
              {lang.nativeName && lang.nativeName !== lang.name
                ? ` (${lang.nativeName})`
                : ''}
            </option>
          ))}
        </select>
        <svg
          aria-hidden="true"
          viewBox="0 0 20 20"
          fill="currentColor"
          className="pointer-events-none absolute right-2.5 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400"
        >
          <path
            fillRule="evenodd"
            d="M5.23 7.21a.75.75 0 011.06.02L10 11.168l3.71-3.938a.75.75 0 111.08 1.04l-4.25 4.5a.75.75 0 01-1.08 0l-4.25-4.5a.75.75 0 01.02-1.06z"
            clipRule="evenodd"
          />
        </svg>
      </div>
    </div>
  );
}
