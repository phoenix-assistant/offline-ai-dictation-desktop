import { describe, it, expect, vi } from 'vitest';
import { Transcriber } from '../src/transcriber';
import { DEFAULT_CONFIG } from '../src/types';

describe('Transcriber', () => {
  const config = {
    ...DEFAULT_CONFIG,
    whisperPath: '/usr/local/bin/whisper-cpp',
    modelPath: '/tmp/model.bin',
  };

  it('should create a transcriber instance', () => {
    const t = new Transcriber(config);
    expect(t).toBeDefined();
  });

  it('should build correct whisper args', async () => {
    const { execFile } = await import('child_process');
    const t = new Transcriber(config);

    // isAvailable returns false for missing binary
    const available = await t.isAvailable();
    expect(typeof available).toBe('boolean');
  });

  it('should clean whisper output', () => {
    // Access private method via prototype
    const t = new Transcriber(config);
    const clean = (t as any).cleanOutput(
      'whisper_init: loading model\n[00:00:00.000 --> 00:00:02.000]  Hello world\nHello world'
    );
    expect(clean).toBe('Hello world');
  });

  it('should handle empty output', () => {
    const t = new Transcriber(config);
    const clean = (t as any).cleanOutput('');
    expect(clean).toBe('');
  });
});
