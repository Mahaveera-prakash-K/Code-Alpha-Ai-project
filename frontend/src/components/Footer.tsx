import { Languages } from 'lucide-react';
import { Link } from 'react-router-dom';

export function Footer() {
  return (
    <footer className="mt-auto border-t border-slate-200 bg-white/70 dark:border-slate-800 dark:bg-slate-950/70">
      <div className="mx-auto flex max-w-6xl flex-col items-center justify-between gap-4 px-4 py-6 text-sm text-slate-500 dark:text-slate-400 sm:flex-row sm:px-6">
        <div className="flex items-center gap-2">
          <Languages className="h-4 w-4 text-indigo-600 dark:text-indigo-400" />
          <span className="font-medium text-slate-700 dark:text-slate-200">
            LinguaAI
          </span>
          <span>— CodeAlpha AI Internship Task 1</span>
        </div>

        <div className="flex items-center gap-5">
          <Link
            to="/"
            className="transition-colors hover:text-indigo-600 dark:hover:text-indigo-400"
          >
            Translator
          </Link>
          <Link
            to="/history"
            className="transition-colors hover:text-indigo-600 dark:hover:text-indigo-400"
          >
            History
          </Link>
          <Link
            to="/about"
            className="transition-colors hover:text-indigo-600 dark:hover:text-indigo-400"
          >
            About
          </Link>
          <Link
            to="/help"
            className="transition-colors hover:text-indigo-600 dark:hover:text-indigo-400"
          >
            Help
          </Link>
        </div>
      </div>
    </footer>
  );
}
