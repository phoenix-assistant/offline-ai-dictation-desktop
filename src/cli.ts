#!/usr/bin/env node
import { Command } from 'commander';
import { DictationDaemon } from './daemon';
import { Transcriber, findWhisperBinary } from './transcriber';
import { copyToClipboard } from './clipboard';
import { DEFAULT_CONFIG, SUPPORTED_LANGUAGES, DictationConfig } from './types';
import * as path from 'path';
import * as os from 'os';

const program = new Command();

function resolveConfig(opts: any): DictationConfig {
  const modelPath =
    opts.model ||
    process.env.WHISPER_MODEL ||
    path.join(os.homedir(), 'whisper.cpp', 'models', 'ggml-base.en.bin');

  const whisperPath =
    opts.whisperPath || process.env.WHISPER_PATH || findWhisperBinary() || DEFAULT_CONFIG.whisperPath;

  return {
    ...DEFAULT_CONFIG,
    whisperPath,
    modelPath,
    language: opts.language || DEFAULT_CONFIG.language,
    copyToClipboard: opts.clipboard !== false,
    threads: opts.threads ? parseInt(opts.threads, 10) : DEFAULT_CONFIG.threads,
  };
}

program
  .name('offline-dictation')
  .description('Free offline speech-to-text using Whisper')
  .version('1.0.0');

program
  .command('daemon')
  .description('Start dictation daemon (press Enter to record/stop)')
  .option('-m, --model <path>', 'Path to whisper model file')
  .option('-l, --language <lang>', 'Language code', 'en')
  .option('-w, --whisper-path <path>', 'Path to whisper.cpp binary')
  .option('-t, --threads <n>', 'Number of threads', '4')
  .option('--no-clipboard', 'Disable auto-copy to clipboard')
  .action(async (opts) => {
    const config = resolveConfig(opts);
    const daemon = new DictationDaemon(config);
    await daemon.start();
  });

program
  .command('transcribe <file>')
  .description('Transcribe a single audio file')
  .option('-m, --model <path>', 'Path to whisper model file')
  .option('-l, --language <lang>', 'Language code', 'en')
  .option('-w, --whisper-path <path>', 'Path to whisper.cpp binary')
  .option('-t, --threads <n>', 'Number of threads', '4')
  .option('--no-clipboard', 'Disable auto-copy to clipboard')
  .action(async (file, opts) => {
    const config = resolveConfig(opts);
    const transcriber = new Transcriber(config);
    try {
      const result = await transcriber.transcribe(file);
      console.log(result.text);
      if (config.copyToClipboard) {
        await copyToClipboard(result.text);
        console.error('📋 Copied to clipboard');
      }
    } catch (err: any) {
      console.error(`❌ ${err.message}`);
      process.exit(1);
    }
  });

program
  .command('languages')
  .description('List supported languages')
  .action(() => {
    console.log('Supported languages:');
    SUPPORTED_LANGUAGES.forEach((l) => console.log(`  ${l}`));
  });

program.parse();
