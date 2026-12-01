import { CheckCircle2, AlertCircle, Loader2, Sparkles } from 'lucide-react';
import { useHealthCheck } from '../hooks/useHealthCheck';

export function HomePage() {
  const { health, loading, error } = useHealthCheck();

  return (
    <main className="mx-auto max-w-4xl px-4 py-12 sm:px-6">
      <div className="rounded-2xl border border-slate-200 bg-white p-8 shadow-sm">
        <div className="inline-flex items-center gap-2 rounded-full bg-indigo-50 px-3 py-1 text-xs font-medium text-indigo-700">
          <Sparkles className="h-3.5 w-3.5" />
          <span>Phase 1 Initialized</span>
        </div>

        <h1 className="mt-4 text-3xl font-bold tracking-tight text-slate-900">
          LinguaAI Translation Platform
        </h1>
        <p className="mt-2 text-slate-600">
          AI-powered language translation web application built with React,
          TypeScript, Tailwind CSS, Flask, and Google Cloud Translation API.
        </p>

        <div className="mt-8 rounded-xl border border-slate-200 bg-slate-50 p-5">
          <h2 className="text-sm font-semibold uppercase tracking-wider text-slate-500">
            Backend Connection Status
          </h2>

          {loading && (
            <div className="mt-3 flex items-center gap-2 text-slate-600">
              <Loader2 className="h-4 w-4 animate-spin text-indigo-600" />
              <span>Checking Flask backend health...</span>
            </div>
          )}

          {!loading && error && (
            <div className="mt-3 flex items-center gap-2 text-amber-700">
              <AlertCircle className="h-4 w-4 shrink-0" />
              <span>Backend offline or unreachable: {error}</span>
            </div>
          )}

          {!loading && health && (
            <div className="mt-3 flex flex-col gap-1 text-sm text-slate-700">
              <div className="flex items-center gap-2 font-medium text-emerald-700">
                <CheckCircle2 className="h-4 w-4" />
                <span>
                  {health.service} v{health.version} ({health.status})
                </span>
              </div>
              <p className="text-slate-500">
                Google Cloud Translation API:{' '}
                {health.translation_api_configured
                  ? 'Configured'
                  : 'Not configured yet (set GOOGLE_TRANSLATE_API_KEY in backend/.env)'}
              </p>
            </div>
          )}
        </div>
      </div>
    </main>
  );
}
