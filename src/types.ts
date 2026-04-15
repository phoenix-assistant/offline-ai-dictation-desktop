export interface DictationConfig {
  /** Path to whisper.cpp main binary */
  whisperPath: string;
  /** Path to whisper model file (.bin) */
  modelPath: string;
  /** Language code (e.g. 'en', 'es', 'fr') */
  language: string;
  /** Audio sample rate */
  sampleRate: number;
  /** Temp directory for audio files */
  tempDir: string;
  /** Auto-copy transcription to clipboard */
  copyToClipboard: boolean;
  /** Number of threads for whisper */
  threads: number;
}

export interface TranscriptionResult {
  text: string;
  language: string;
  duration: number;
  audioFile: string;
}

export interface RecordingSession {
  audioFile: string;
  startTime: number;
  stop: () => Promise<string>;
}

export const DEFAULT_CONFIG: DictationConfig = {
  whisperPath: '/usr/local/bin/whisper-cpp',
  modelPath: '',
  language: 'en',
  sampleRate: 16000,
  tempDir: '/tmp/offline-dictation',
  copyToClipboard: true,
  threads: 4,
};

export const SUPPORTED_LANGUAGES = [
  'en', 'es', 'fr', 'de', 'it', 'pt', 'nl', 'pl', 'ru', 'ja',
  'zh', 'ko', 'ar', 'hi', 'tr', 'vi', 'th', 'uk', 'cs', 'sv',
] as const;

export type SupportedLanguage = typeof SUPPORTED_LANGUAGES[number];
