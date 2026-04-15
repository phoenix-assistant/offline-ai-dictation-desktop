import { execFile } from 'child_process';
import { DictationConfig, TranscriptionResult } from './types';

/**
 * Wraps whisper.cpp for offline speech-to-text transcription.
 */
export class Transcriber {
  private config: DictationConfig;

  constructor(config: DictationConfig) {
    this.config = config;
  }

  /**
   * Transcribe an audio file using whisper.cpp.
   */
  async transcribe(audioFile: string): Promise<TranscriptionResult> {
    const start = Date.now();
    const args = [
      '-m', this.config.modelPath,
      '-f', audioFile,
      '-l', this.config.language,
      '-t', String(this.config.threads),
      '--no-timestamps',
      '-otxt',
    ];

    const text = await new Promise<string>((resolve, reject) => {
      execFile(this.config.whisperPath, args, { maxBuffer: 10 * 1024 * 1024 }, (err, stdout, stderr) => {
        if (err) {
          reject(new Error(`Whisper failed: ${stderr || err.message}`));
          return;
        }
        resolve(stdout.trim());
      });
    });

    return {
      text: this.cleanOutput(text),
      language: this.config.language,
      duration: (Date.now() - start) / 1000,
      audioFile,
    };
  }

  /**
   * Check if whisper.cpp binary is available.
   */
  async isAvailable(): Promise<boolean> {
    return new Promise((resolve) => {
      execFile(this.config.whisperPath, ['--help'], (err) => {
        resolve(!err);
      });
    });
  }

  private cleanOutput(raw: string): string {
    // Remove whisper.cpp log lines (they start with "whisper_" or timestamps)
    return raw
      .split('\n')
      .filter((line) => !line.startsWith('whisper_') && !line.match(/^\[\d{2}:\d{2}/))
      .join(' ')
      .replace(/\s+/g, ' ')
      .trim();
  }
}

/**
 * Build the whisper binary path from common install locations.
 */
export function findWhisperBinary(): string | null {
  const candidates = [
    '/usr/local/bin/whisper-cpp',
    '/usr/local/bin/main',
    `${process.env.HOME}/whisper.cpp/main`,
    `${process.env.HOME}/whisper.cpp/build/bin/main`,
  ];
  const fs = require('fs');
  for (const c of candidates) {
    try {
      fs.accessSync(c, fs.constants.X_OK);
      return c;
    } catch {
      continue;
    }
  }
  return null;
}
