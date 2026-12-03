import { getLanguageName } from '../data/languages';

interface DownloadTranslationOptions {
  sourceText: string;
  translatedText: string;
  sourceLanguage: string;
  targetLanguage: string;
  detectedLanguage?: string;
}

export function buildTranslationTxtContent({
  sourceText,
  translatedText,
  sourceLanguage,
  targetLanguage,
  detectedLanguage,
}: DownloadTranslationOptions): string {
  const sourceLabel = detectedLanguage
    ? `${getLanguageName(detectedLanguage)} (Auto-detected)`
    : getLanguageName(sourceLanguage);
  const targetLabel = getLanguageName(targetLanguage);
  const exportedAt = new Date().toLocaleString();

  return [
    'LinguaAI Translation Export',
    `Exported: ${exportedAt}`,
    `Languages: ${sourceLabel} -> ${targetLabel}`,
    '',
    '--- Original Text ---',
    sourceText,
    '',
    '--- Translated Text ---',
    translatedText,
    '',
  ].join('\n');
}

export function downloadTranslationAsTxt(
  options: DownloadTranslationOptions
): void {
  const content = buildTranslationTxtContent(options);
  const blob = new Blob([content], { type: 'text/plain;charset=utf-8' });
  const url = URL.createObjectURL(blob);

  const link = document.createElement('a');
  const safeTarget = options.targetLanguage.replace(/[^a-zA-Z0-9_-]/g, '');
  link.href = url;
  link.download = `linguaai-translation-${safeTarget || 'output'}.txt`;
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  URL.revokeObjectURL(url);
}
