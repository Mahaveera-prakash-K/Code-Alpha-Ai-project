import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import App from '../App';
import * as translationService from '../services/translationService';

vi.mock('../services/translationService', () => ({
  checkBackendHealth: vi.fn(),
  getSupportedLanguages: vi.fn(),
  translateText: vi.fn(),
}));

const mockedService = vi.mocked(translationService);

describe('LinguaAI Frontend Application', () => {
  beforeEach(() => {
    mockedService.checkBackendHealth.mockResolvedValue({
      success: true,
      message: 'LinguaAI backend running',
      data: {
        status: 'ok',
        service: 'LinguaAI Backend',
        version: '0.2.0',
        provider: 'ollama',
        model: 'llama3.2:3b',
        ollama_reachable: true,
        model_available: true,
      },
    });

    mockedService.getSupportedLanguages.mockResolvedValue([
      { code: 'en', name: 'English' },
      { code: 'ta', name: 'Tamil' },
      { code: 'hi', name: 'Hindi' },
      { code: 'es', name: 'Spanish' },
      { code: 'fr', name: 'French' },
    ]);
  });

  it('supports language selection, translation workflow, loading state, and character counter', async () => {
    const user = userEvent.setup();
    let resolveTranslate!: (value: {
      original_text: string;
      translated_text: string;
      source_language: string;
      target_language: string;
      character_count: number;
    }) => void;

    mockedService.translateText.mockImplementation(
      () =>
        new Promise((resolve) => {
          resolveTranslate = resolve;
        })
    );

    render(<App />);

    const sourceSelect = screen.getByLabelText(/^source language$/i);
    const targetSelect = screen.getByLabelText(/^target language$/i);
    await user.selectOptions(sourceSelect, 'en');
    await user.selectOptions(targetSelect, 'ta');

    const input = screen.getByLabelText(/^source text$/i);
    await user.type(input, 'Hello');
    expect(screen.getByText('5 / 5,000')).toBeInTheDocument();

    const translateBtn = screen.getByRole('button', { name: /^translate$/i });
    await user.click(translateBtn);

    expect(
      screen.getByText(/translating with linguaai/i)
    ).toBeInTheDocument();
    expect(
      screen.getByRole('button', { name: /translating/i })
    ).toBeDisabled();

    resolveTranslate({
      original_text: 'Hello',
      translated_text: 'வணக்கம்',
      source_language: 'en',
      target_language: 'ta',
      character_count: 5,
    });

    expect(await screen.findByText('வணக்கம்')).toBeInTheDocument();
    expect(mockedService.translateText).toHaveBeenCalledWith(
      { text: 'Hello', source_language: 'en', target_language: 'ta' },
      expect.any(AbortSignal)
    );
  });

  it('supports swapping source and target languages along with text', async () => {
    const user = userEvent.setup();
    mockedService.translateText.mockResolvedValue({
      original_text: 'Hello',
      translated_text: 'Hola',
      source_language: 'en',
      target_language: 'es',
      character_count: 5,
    });

    render(<App />);

    const sourceSelect = screen.getByLabelText(
      /^source language$/i
    ) as HTMLSelectElement;
    const targetSelect = screen.getByLabelText(
      /^target language$/i
    ) as HTMLSelectElement;

    await user.selectOptions(sourceSelect, 'en');
    await user.selectOptions(targetSelect, 'es');
    await user.type(screen.getByLabelText(/^source text$/i), 'Hello');
    await user.click(screen.getByRole('button', { name: /^translate$/i }));

    expect(await screen.findByText('Hola')).toBeInTheDocument();

    await user.click(
      screen.getByRole('button', { name: /swap source and target languages/i })
    );

    expect(sourceSelect.value).toBe('es');
    expect(targetSelect.value).toBe('en');
    expect((screen.getByLabelText(/^source text$/i) as HTMLTextAreaElement).value).toBe(
      'Hola'
    );
  });

  it('supports copy to clipboard and download as TXT', async () => {
    const user = userEvent.setup();
    const writeTextMock = vi.fn().mockResolvedValue(undefined);
    Object.defineProperty(navigator, 'clipboard', {
      configurable: true,
      value: { writeText: writeTextMock },
    });

    const createObjectUrlMock = vi.fn(() => 'blob:linguaai-test');
    const revokeObjectUrlMock = vi.fn();
    URL.createObjectURL = createObjectUrlMock;
    URL.revokeObjectURL = revokeObjectUrlMock;
    const anchorClickSpy = vi
      .spyOn(HTMLAnchorElement.prototype, 'click')
      .mockImplementation(() => {});

    mockedService.translateText.mockResolvedValue({
      original_text: 'Good morning',
      translated_text: 'Buenos días',
      source_language: 'en',
      target_language: 'es',
      character_count: 12,
    });

    render(<App />);

    await user.type(screen.getByLabelText(/^source text$/i), 'Good morning');
    await user.click(screen.getByRole('button', { name: /^translate$/i }));
    expect(await screen.findByText('Buenos días')).toBeInTheDocument();

    await user.click(
      screen.getByRole('button', { name: /copy translated text/i })
    );
    expect(writeTextMock).toHaveBeenCalledWith('Buenos días');

    await user.click(
      screen.getByRole('button', { name: /download translation as txt/i })
    );
    expect(createObjectUrlMock).toHaveBeenCalled();
    expect(anchorClickSpy).toHaveBeenCalled();
    expect(revokeObjectUrlMock).toHaveBeenCalledWith('blob:linguaai-test');
  });

  it('supports text-to-speech playback and cancellation', async () => {
    const user = userEvent.setup();
    const speakMock = vi.fn();
    const cancelMock = vi.fn();

    class MockUtterance {
      text: string;
      lang = '';
      onend: (() => void) | null = null;
      onerror: (() => void) | null = null;
      constructor(text: string) {
        this.text = text;
      }
    }

    Object.defineProperty(window, 'SpeechSynthesisUtterance', {
      configurable: true,
      value: MockUtterance,
    });
    Object.defineProperty(window, 'speechSynthesis', {
      configurable: true,
      value: { speak: speakMock, cancel: cancelMock },
    });

    mockedService.translateText.mockResolvedValue({
      original_text: 'Hello',
      translated_text: 'Bonjour',
      source_language: 'en',
      target_language: 'fr',
      character_count: 5,
    });

    render(<App />);

    await user.type(screen.getByLabelText(/^source text$/i), 'Hello');
    await user.click(screen.getByRole('button', { name: /^translate$/i }));
    expect(await screen.findByText('Bonjour')).toBeInTheDocument();

    await user.click(
      screen.getByRole('button', { name: /listen to source text/i })
    );
    expect(speakMock).toHaveBeenCalledTimes(1);

    await user.click(
      screen.getByRole('button', { name: /stop speaking source text/i })
    );
    expect(cancelMock).toHaveBeenCalled();
  });

  it('saves translation history and favorites and supports viewing and removing them', async () => {
    const user = userEvent.setup();
    mockedService.translateText.mockResolvedValue({
      original_text: 'Thank you',
      translated_text: 'நன்றி',
      source_language: 'en',
      target_language: 'ta',
      character_count: 9,
    });

    render(<App />);

    await user.selectOptions(screen.getByLabelText(/^source language$/i), 'en');
    await user.selectOptions(screen.getByLabelText(/^target language$/i), 'ta');
    await user.type(screen.getByLabelText(/^source text$/i), 'Thank you');
    await user.click(screen.getByRole('button', { name: /^translate$/i }));
    expect(await screen.findByText('நன்றி')).toBeInTheDocument();

    // Save to favorites
    await user.click(screen.getByRole('button', { name: /save to favorites/i }));
    expect(
      screen.getByRole('button', { name: /remove from favorites/i })
    ).toBeInTheDocument();

    // Navigate to Translation History
    await user.click(
      screen.getByRole('link', { name: /translation history/i })
    );
    expect(screen.getByText('Thank you')).toBeInTheDocument();
    expect(screen.getByText('நன்றி')).toBeInTheDocument();

    // Switch to Favorites tab
    await user.click(screen.getByRole('button', { name: /favorites \(1\)/i }));
    expect(screen.getByText('நன்றி')).toBeInTheDocument();

    // Delete favorite
    await user.click(screen.getByRole('button', { name: /delete item/i }));
    expect(
      await screen.findByText(/no favorite translations yet/i)
    ).toBeInTheDocument();
  });

  it('displays error notifications when translation request fails', async () => {
    const user = userEvent.setup();
    mockedService.translateText.mockRejectedValue(
      new Error('Unable to connect to local Ollama service.')
    );

    render(<App />);

    expect(screen.getByText(/model: llama3\.2:3b/i)).toBeInTheDocument();

    await user.type(screen.getByLabelText(/^source text$/i), 'Test error');
    await user.click(screen.getByRole('button', { name: /^translate$/i }));

    await waitFor(() => {
      expect(screen.getByRole('alert')).toHaveTextContent(
        'Unable to connect to local Ollama service.'
      );
    });
  });

  it('switches light/dark theme and toggles mobile navigation drawer', async () => {
    const user = userEvent.setup();
    render(<App />);

    const themeBtn = screen.getByRole('button', {
      name: /switch to dark theme/i,
    });
    await user.click(themeBtn);
    expect(document.documentElement.classList.contains('dark')).toBe(true);
    expect(localStorage.getItem('linguaai-theme')).toBe('dark');

    const menuBtn = screen.getByRole('button', {
      name: /open navigation menu/i,
    });
    await user.click(menuBtn);
    expect(
      screen.getByRole('navigation', { name: /mobile navigation/i })
    ).toBeInTheDocument();
  });
});
