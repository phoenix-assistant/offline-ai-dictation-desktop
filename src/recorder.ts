import { spawn } from 'child_process';
import * as fs from 'fs';
import * as path from 'path';
import { DictationConfig, RecordingSession } from './types';

/**
 * Records audio using sox (rec) or arecord, saving as 16kHz mono WAV.
 */
export class Recorder {
  private config: DictationConfig;

  constructor(config: DictationConfig) {
    this.config = config;
    fs.mkdirSync(config.tempDir, { recursive: true });
  }

  /**
   * Start recording audio. Returns a session that can be stopped.
   */
  start(): RecordingSession {
    const audioFile = path.join(
      this.config.tempDir,
      `recording-${Date.now()}.wav`
    );
    const startTime = Date.now();
    const tool = this.detectTool();

    const args =
      tool === 'sox'
        ? ['-d', '-r', String(this.config.sampleRate), '-c', '1', '-b', '16', audioFile]
        : ['-f', 'S16_LE', '-r', String(this.config.sampleRate), '-c', '1', audioFile];

    const proc = spawn(tool === 'sox' ? 'rec' : 'arecord', args, {
      stdio: 'ignore',
    });

    return {
      audioFile,
      startTime,
      stop: () =>
        new Promise<string>((resolve, reject) => {
          proc.on('close', () => resolve(audioFile));
          proc.on('error', reject);
          proc.kill('SIGTERM');
        }),
    };
  }

  private detectTool(): 'sox' | 'arecord' {
    // Prefer sox on macOS, arecord on Linux
    if (process.platform === 'darwin') return 'sox';
    return 'arecord';
  }

  /** Clean up temp audio files */
  cleanup(audioFile: string): void {
    try {
      fs.unlinkSync(audioFile);
    } catch {
      // ignore
    }
  }
}
