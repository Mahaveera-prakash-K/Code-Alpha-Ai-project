import { useCallback, useEffect, useState } from 'react';

export type SpeechTarget = 'source' | 'target' | string | null;

export function useSpeech() {
  const [speakingTarget, setSpeakingTarget] = useState<SpeechTarget>(null);
  const isSupported =
    typeof window !== 'undefined' && 'speechSynthesis' in window;

  useEffect(() => {
    return () => {
      if (isSupported) {
        window.speechSynthesis.cancel();
      }
    };
  }, [isSupported]);

  const stop = useCallback(() => {
    if (isSupported) {
      window.speechSynthesis.cancel();
    }
    setSpeakingTarget(null);
  }, [isSupported]);

  const speak = useCallback(
    (text: string, langCode: string, target: SpeechTarget = 'source') => {
      if (!isSupported || !text.trim()) {
        return false;
      }

      if (speakingTarget === target) {
        stop();
        return true;
      }

      window.speechSynthesis.cancel();
      const utterance = new SpeechSynthesisUtterance(text);
      if (langCode && langCode !== 'auto') {
        utterance.lang = langCode;
      }

      utterance.onend = () => setSpeakingTarget(null);
      utterance.onerror = () => setSpeakingTarget(null);

      setSpeakingTarget(target);
      window.speechSynthesis.speak(utterance);
      return true;
    },
    [isSupported, speakingTarget, stop]
  );

  return {
    speak,
    stop,
    speakingTarget,
    isSupported,
  };
}
