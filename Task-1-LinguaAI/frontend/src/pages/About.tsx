import {
  CheckCircle2,
  Cpu,
  Globe2,
  Layers,
  Server,
  AlertCircle,
  Loader2,
} from 'lucide-react';
import { useHealthCheck } from '../hooks/useHealthCheck';

const STACK_ITEMS = [
  {
    icon: Layers,
    title: 'Modern React Frontend',
    description:
      'Built with React 18, TypeScript, Vite, Tailwind CSS, Lucide Icons, Axios, and React Router.',
  },
  {
    icon: Server,
    title: 'Modular Flask Backend',
    description:
      'Python 3 Flask REST API with blueprint routing, CORS protection, environment config, and standardized responses.',
  },
  {
    icon: Globe2,
    title: 'Local Ollama (llama3.2:3b)',
    description:
      'Powered by local Ollama LLM inference via /api/chat for private, zero-cost multilingual translation without API keys.',
  },
  {
    icon: Cpu,
    title: 'CodeAlpha AI Internship',
    description:
      'Developed as Task 1 (Language Translation Tool) with production-ready architecture and accessible UI/UX.',
  },
];

export function About() {
  const { health, loading, error } = useHealthCheck();

  return (
    <div className="mx-auto max-w-5xl px-4 py-8 sm:px-6 sm:py-10">
      <div className="rounded-3xl border border-slate-200/80 bg-white p-6 shadow-sm dark:border-slate-800 dark:bg-slate-900 sm:p-8">
        <span className="inline-flex items-center rounded-full bg-indigo-50 px-3 py-1 text-xs font-semibold text-indigo-700 dark:bg-indigo-950/60 dark:text-indigo-300">
          About LinguaAI
        </span>
        <h1 className="mt-3 text-3xl font-bold tracking-tight text-slate-900 dark:text-white">
          Intelligent, private AI language translation
        </h1>
        <p className="mt-3 max-w-3xl text-base leading-relaxed text-slate-600 dark:text-slate-400">
          LinguaAI is a full-stack AI language translation platform designed for
          clarity, speed, and privacy. It pairs a responsive React &amp;
          TypeScript workspace with a modular Python Flask API connected to
          local Ollama running the Llama 3.2 3B model.
        </p>

        {/* Live Backend Status */}
        <div className="mt-6 rounded-2xl border border-slate-200 bg-slate-50 p-4 dark:border-slate-800 dark:bg-slate-950/60">
          <h2 className="text-xs font-semibold uppercase tracking-wider text-slate-500 dark:text-slate-400">
            Live System Status
          </h2>
          {loading ? (
            <div className="mt-2 flex items-center gap-2 text-sm text-slate-600 dark:text-slate-300">
              <Loader2 className="h-4 w-4 animate-spin text-indigo-600 dark:text-indigo-400" />
              <span>Checking backend &amp; Ollama health...</span>
            </div>
          ) : error ? (
            <div className="mt-2 flex items-center gap-2 text-sm text-amber-700 dark:text-amber-400">
              <AlertCircle className="h-4 w-4 shrink-0" />
              <span>Backend unreachable: {error}</span>
            </div>
          ) : health ? (
            <div className="mt-2 flex flex-wrap items-center gap-x-4 gap-y-1 text-sm">
              <span className="inline-flex items-center gap-1.5 font-medium text-emerald-700 dark:text-emerald-400">
                <CheckCircle2 className="h-4 w-4" />
                {health.service} v{health.version} ({health.status})
              </span>
              <span className="text-slate-600 dark:text-slate-300">
                Model: <strong className="font-semibold">{health.model || 'llama3.2:3b'}</strong>
              </span>
              <span className="text-slate-500 dark:text-slate-400">
                Ollama:{' '}
                {health.ollama_reachable
                  ? health.model_available
                    ? 'Connected & Model Ready'
                    : 'Connected (Model not pulled)'
                  : 'Offline'}
              </span>
            </div>
          ) : null}
        </div>
      </div>

      <div className="mt-6 grid grid-cols-1 gap-4 sm:grid-cols-2">
        {STACK_ITEMS.map((item) => {
          const Icon = item.icon;
          return (
            <div
              key={item.title}
              className="rounded-2xl border border-slate-200/80 bg-white p-6 shadow-sm dark:border-slate-800 dark:bg-slate-900"
            >
              <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-indigo-50 text-indigo-600 dark:bg-indigo-950/60 dark:text-indigo-400">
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
