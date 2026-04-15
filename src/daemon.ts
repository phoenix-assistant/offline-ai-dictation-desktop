import * as readline from 'readline';
import { DictationConfig } from './types';
import { Recorder } from './recorder';
import { Transcriber, findWhisperBinary } from './transcriber';
import { copyToClipboard } from './clipboard';

/**
 * Daemon mode — listens for Enter key to toggle recording.
 * Press Enter to start, Enter again to stop and transcribe.
 */
export class DictationDaemon {
  private config: DictationConfig;
  private recorder: Recorder;
  private transcriber: Transcriber;
  private recording = false;
  private currentSession: ReturnType<Recorder['start']> | null = null;

  constructor(config: DictationConfig) {
    this.config = config;
    this.recorder = new Recorder(config);
    this.transcriber = new Transcriber(config);
  }

  async start(): Promise<void> {
    // Verify whisper is available
    const available = await this.transcriber.isAvailable();
    if (!available) {
      const found = findWhisperBinary();
      if (found) {
        this.config.whisperPath = found;
      } else {
        console.error(
          '❌ whisper.cpp not found. Run: scripts/install-whisper.sh'
        );
        process.exit(1);
      }
    }

    console.log('🎙️  Offline Dictation Daemon');
    console.log(`   Language: ${this.config.language}`);
    console.log(`   Model: ${this.config.modelPath}`);
    console.log(`   Clipboard: ${this.config.copyToClipboard ? 'on' : 'off'}`);
    console.log('');
    console.log('Press ENTER to start/stop recording. Ctrl+C to quit.');
    console.log('─'.repeat(50));

    const rl = readline.createInterface({ input: process.stdin });

    rl.on('line', async () => {
      if (!this.recording) {
        this.startRecording();
      } else {
        await this.stopAndTranscribe();
      }
    });

    // Handle graceful shutdown
    process.on('SIGINT', () => {
      console.log('\n👋 Shutting down...');
      if (this.currentSession) {
        this.currentSession.stop().catch(() => {});
      }
      process.exit(0);
    });
  }

  private startRecording(): void {
    this.recording = true;
    this.currentSession = this.recorder.start();
    console.log('\n🔴 Recording... (press ENTER to stop)');
  }

  private async stopAndTranscribe(): Promise<void> {
    if (!this.currentSession) return;
    this.recording = false;

    console.log('⏹️  Stopped. Transcribing...');
    const audioFile = await this.currentSession.stop();
    this.currentSession = null;

    try {
      const result = await this.transcriber.transcribe(audioFile);
      console.log(`\n📝 ${result.text}`);
      console.log(`   ⏱️  ${result.duration.toFixed(1)}s`);

      if (this.config.copyToClipboard) {
        await copyToClipboard(result.text);
        console.log('   📋 Copied to clipboard');
      }
    } catch (err: any) {
      console.error(`❌ Transcription failed: ${err.message}`);
    } finally {
      this.recorder.cleanup(audioFile);
    }

    console.log('\nPress ENTER to record again.');
  }
}
