import {
  ArrowLeftRight,
  Copy,
  HelpCircle,
  Keyboard,
  Sparkles,
  Volume2,
} from 'lucide-react';

const FEATURES = [
  {
    icon: Sparkles,
    title: 'Auto Language Detection',
    description:
      'Leave Source Language set to "Auto Detect" to let LinguaAI identify the input language automatically.',
  },
  {
    icon: ArrowLeftRight,
    title: 'One-Click Language Swap',
    description:
      'Swap source and target languages—along with your current text—using the swap button between the language selectors.',
  },
  {
    icon: Volume2,
    title: 'Text-to-Speech Playback',
    description:
      'Click "Listen" in either panel to hear spoken pronunciation via your browser’s Web Speech API.',
  },
  {
    icon: Copy,
    title: 'Instant Clipboard Copy',
    description:
      'Copy translated output with one click and receive immediate visual toast confirmation.',
  },
  {
    icon: Keyboard,
    title: 'Keyboard Shortcut',
    description:
      'Press Ctrl + Enter (or Cmd + Enter on macOS) inside the text box to trigger translation immediately.',
  },
];

export function Help() {
  return (
    <div className="mx-auto max-w-5xl px-4 py-8 sm:px-6 sm:py-10">
      <div className="mb-8 flex items-center gap-3">
        <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-gradient-to-br from-indigo-600 to-violet-600 text-white shadow-sm">
          <HelpCircle className="h-5 w-5" />
        </div>
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900 dark:text-white">
            Help &amp; Features
          </h1>
          <p className="text-sm text-slate-500 dark:text-slate-400">
            Learn how to get the most out of the LinguaAI translation workspace.
          </p>
        </div>
      </div>

      <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
        {FEATURES.map((feature) => {
          const Icon = feature.icon;
          return (
            <div
              key={feature.title}
              className="rounded-2xl border border-slate-200/80 bg-white p-6 shadow-sm dark:border-slate-800 dark:bg-slate-900"
            >
              <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-indigo-50 text-indigo-600 dark:bg-indigo-950/60 dark:text-indigo-400">
                <Icon className="h-5 w-5" />
              </div>
              <h2 className="mt-3 text-base font-semibold text-slate-900 dark:text-white">
                {feature.title}
              </h2>
              <p className="mt-1 text-sm leading-relaxed text-slate-600 dark:text-slate-400">
                {feature.description}
              </p>
            </div>
          );
        })}
      </div>

      <div className="mt-8 rounded-2xl border border-slate-200/80 bg-white p-6 shadow-sm dark:border-slate-800 dark:bg-slate-900">
        <h2 className="text-lg font-semibold text-slate-900 dark:text-white">
          Frequently Asked Questions
        </h2>
        <dl className="mt-4 space-y-4 text-sm">
          <div>
            <dt className="font-semibold text-slate-800 dark:text-slate-200">
              Where is my translation history stored?
            </dt>
            <dd className="mt-1 text-slate-600 dark:text-slate-400">
              Your recent translations (up to 50 items) are stored locally in your
              browser via localStorage. You can delete individual items or clear
              all history at any time.
            </dd>
          </div>
          <div>
            <dt className="font-semibold text-slate-800 dark:text-slate-200">
              What is the maximum character limit per translation?
            </dt>
            <dd className="mt-1 text-slate-600 dark:text-slate-400">
              Each request supports up to 5,000 characters, tracked in real time
              by the character counter below the input panel.
            </dd>
          </div>
        </dl>
      </div>
    </div>
  );
}
