# Offline AI Dictation Desktop

> **One-line pitch:** Free, offline, polished desktop dictation app powered by Whisper — no subscription, no cloud, no privacy compromise.

---

## Problem

**Who feels the pain:**

1. **Writers & authors** who dictate drafts (carpal tunnel, flow state, thinking out loud)
2. **Knowledge workers** transcribing meetings, notes, interviews
3. **Accessibility users** who need voice input for daily computing
4. **Privacy-conscious professionals** (lawyers, doctors, therapists) who can't send audio to cloud
5. **Users in poor connectivity** (rural, travel, developing markets)
6. **Students** transcribing lectures for study notes

**How bad:**
- **Google's Eloquent** (best offline dictation) is **iOS-only** — no macOS/Windows/Linux
- **Dragon NaturallySpeaking** is **$700 one-time**, enterprise-focused, Windows-only
- **macOS Dictation** works offline but is **mediocre quality**, no customization
- **Windows Speech Recognition** is **trash-tier** accuracy
- **Web tools (Otter, Rev)** are **subscription-based** ($8-20/month) and require cloud
- **Whisper.cpp exists** but requires **technical setup**, no polish, no integrations
- Average professional doing 30+ minutes of dictation/day would **save $150+/year** vs subscriptions

---

## Solution

A polished desktop application wrapping Whisper (and other local ASR models) with:

### Core Features
- **One-click install** — No Python, no command line, no model downloads
- **System-wide dictation** — Hotkey triggers dictation in any app
- **Real-time transcription** — See words as you speak
- **Offline-first** — Works on airplane, in bunkers, anywhere
- **Multiple models** — Whisper tiny→large, plus distilwhisper, faster-whisper

### Power Features
- **Custom vocabulary** — Add jargon, names, technical terms
- **Voice commands** — "Period", "New paragraph", "Delete that"
- **Punctuation restoration** — Automatic formatting
- **Speaker diarization** — Who said what (for interviews/meetings)
- **Audio file transcription** — Drag and drop mp3/wav/m4a

### Platform Support
- macOS (Apple Silicon optimized)
- Windows (CUDA + CPU)
- Linux (for the nerds)

---

## Why Now

1. **Whisper is a game-changer** — OpenAI's open-source model rivals commercial ASR
2. **Apple Silicon makes local AI viable** — M1/M2/M3 run Whisper fast without discrete GPU
3. **Privacy concerns at all-time high** — Post-COVID, post-AI-hype skepticism
4. **Subscription fatigue** — Users hate paying $10/month for transcription
5. **Eloquent proved demand** — Google made iOS app, ignored desktop despite demand
6. **whisper.cpp proved feasibility** — Technical foundation exists, just needs polish

---

## Market Landscape

### TAM/SAM
- **TAM:** $4B speech recognition market (Grand View Research)
- **SAM:** $500M desktop dictation/transcription
- **SOM:** $30M users who would pay one-time for quality offline dictation

### Competitors

| Product | Price | Platform | Offline | Quality | Weakness |
|---------|-------|----------|---------|---------|----------|
| **Dragon Professional** | $700 | Windows | Yes | Excellent | Expensive, dated UI, Windows-only |
| **Dragon Anywhere** | $15/mo | Mobile | No | Good | Subscription, cloud-required |
| **Eloquent (Google)** | Free | iOS | Yes | Excellent | iOS-only, no desktop |
| **Otter.ai** | $8-20/mo | Web/Mobile | No | Good | Subscription, cloud |
| **Rev** | $10-20/mo | Web | No | Excellent | Subscription, cloud |
| **macOS Dictation** | Free | macOS | Yes | Mediocre | Poor accuracy, limited |
| **Windows Speech** | Free | Windows | Yes | Poor | Terrible accuracy |
| **Whisper.cpp** | Free | All | Yes | Excellent | CLI-only, technical setup |
| **Buzz** | Free | All | Yes | Good | Ugly, limited features |
| **Vibe** | Free | All | Yes | Good | Basic, no system integration |
| **MacWhisper** | $30 | macOS | Yes | Good | Mac-only, transcription focus |

**Gap:** No **polished, free, cross-platform** desktop app with **system-wide dictation** and **power user features**. Whisper wrappers exist but lack the UX of commercial products.

---

## Competitive Advantages

1. **Free & open source** — No subscriptions, no cloud fees, no tracking
2. **Cross-platform** — macOS, Windows, Linux from one codebase
3. **System-wide integration** — Dictate into any application, not just the app
4. **Power user features** — Custom vocabulary, voice commands, hotkeys
5. **Apple Silicon optimized** — First-class M1/M2/M3 support via MLX/Metal
6. **Community-driven** — Open source means community models, vocabularies, plugins

---

## Technical Architecture

```
┌─────────────────────────────────────────────────────────┐
│                     Desktop App                          │
│           (Tauri + Rust + React/Svelte)                 │
├─────────────────────────────────────────────────────────┤
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  │
│  │ System Tray  │  │  Main Window │  │  Settings    │  │
│  │ • Hotkey     │  │  • Real-time │  │  • Models    │  │
│  │ • Status     │  │  • History   │  │  • Hotkeys   │  │
│  │ • Quick      │  │  • Files     │  │  • Vocab     │  │
│  └──────────────┘  └──────────────┘  └──────────────┘  │
└─────────────────────────────────────────────────────────┘
                            │
┌───────────────────────────┴────────────────────────────┐
│                  Audio Pipeline                         │
├─────────────────┬─────────────────┬───────────────────┤
│  Audio Capture  │   Processing    │  Post-Process     │
│  ─────────────  │   ──────────    │  ────────────     │
│  • System mic   │  • VAD (Silero) │  • Punctuation    │
│  • Virtual dev  │  • Chunking     │  • Formatting     │
│  • File input   │  • Streaming    │  • Vocab replace  │
└─────────────────┴─────────────────┴───────────────────┘
                            │
┌───────────────────────────┴────────────────────────────┐
│                  ASR Engine (Pluggable)                 │
├──────────────────┬──────────────────┬─────────────────┤
│  whisper.cpp     │  faster-whisper  │  MLX Whisper    │
│  • CPU inference │  • CUDA/CPU      │  • Apple Silicon│
│  • GGML models   │  • CTranslate2   │  • Native Metal │
└──────────────────┴──────────────────┴─────────────────┘
                            │
┌───────────────────────────┴────────────────────────────┐
│                  Model Management                       │
│  • Auto-download on first run                          │
│  • Model switching (tiny→large)                        │
│  • Custom fine-tuned models                            │
│  • GGML/ONNX/MLX format support                        │
└─────────────────────────────────────────────────────────┘
```

### Tech Stack
- **App framework:** Tauri (Rust + Web frontend) — lightweight, cross-platform
- **Frontend:** Svelte or React — responsive, fast
- **ASR backend:** whisper.cpp (CPU), faster-whisper (CUDA), mlx-whisper (Apple Silicon)
- **Audio:** portaudio, cpal (Rust audio library)
- **VAD:** Silero VAD for voice activity detection
- **Distribution:** GitHub releases, Homebrew, WinGet, Flathub

---

## Build Plan

### Phase 1: MVP (Months 1-2)
- [ ] Tauri app skeleton with system tray
- [ ] Integrate whisper.cpp for transcription
- [ ] Basic real-time dictation with hotkey trigger
- [ ] Auto model download on first launch
- [ ] macOS build with Apple Silicon optimization
- **Deliverable:** Working macOS app, GitHub alpha release

### Phase 2: Cross-Platform + Features (Months 3-4)
- [ ] Windows build with CUDA support
- [ ] Linux build (AppImage, Flatpak)
- [ ] Voice commands (punctuation, formatting)
- [ ] Custom vocabulary support
- [ ] Settings UI (model selection, hotkeys)
- [ ] File transcription mode
- **Deliverable:** Cross-platform beta, 1000+ downloads

### Phase 3: Polish + Growth (Months 5-8)
- [ ] Speaker diarization for meetings
- [ ] Real-time streaming transcription
- [ ] Plugin system for integrations
- [ ] Community model hub
- [ ] Accessibility audit
- [ ] Marketing: ProductHunt, HackerNews, Reddit
- **Deliverable:** v1.0 stable, 10K+ users, community

---

## Risks & Challenges

| Risk | Severity | Mitigation |
|------|----------|------------|
| **Whisper accuracy complaints** | MEDIUM | Offer model size options, community fine-tunes |
| **Cross-platform audio complexity** | HIGH | Use battle-tested libs (cpal), extensive testing |
| **Real-time latency** | MEDIUM | VAD-based chunking, model size tradeoffs |
| **Competition from big tech** | MEDIUM | Focus on privacy, open source, community |
| **Monetization limited** | HIGH | Accept as portfolio/hobby project or find creative revenue |
| **Maintenance burden** | MEDIUM | Simple architecture, community contributions |

---

## Monetization (Path to $1M ARR)

**Honest assessment:** This is a tough business. Free open-source app competing with subscriptions means monetization is creative, not obvious.

### Revenue Streams

1. **Paid "Pro" Version**
   - Free: Core dictation, basic features
   - Pro ($30 one-time): Custom vocabulary, priority models, diarization
   - Target: 20,000 Pro purchases = $600K
   - **Challenge:** One-time purchase, low LTV

2. **Enterprise/Team Licensing**
   - Custom deployment, admin controls, priority support
   - $500-2000/year per organization
   - Target: 100 orgs × $1000 = $100K/year
   - **Challenge:** SMB market, long sales cycle

3. **Consulting/Custom Development**
   - Custom ASR integrations for businesses
   - $5K-20K per engagement
   - Target: 20 engagements/year = $200K

4. **Donations/Sponsorships**
   - GitHub Sponsors, Open Collective
   - Corporate sponsors for OSS sustainability
   - Target: $50K/year (optimistic)

5. **Premium Models/Fine-tunes**
   - Domain-specific models (medical, legal, technical)
   - $10-50 per model pack
   - Target: 10,000 purchases = $200K

### Reality Check: Path to $1M ARR

This is **hard to reach $1M ARR** with this model:
- One-time purchases don't compound
- Free competition (Buzz, Vibe, whisper.cpp)
- Enterprise market is small for dictation

**More realistic outcome:**
- $100-300K over 3 years from Pro purchases + donations
- Excellent portfolio project, consulting lead generator
- Not a VC-backable business

---

## Verdict: 🟢 BUILD

**Why BUILD despite monetization concerns:**

1. **Personal utility** — If you dictate, you'll use it daily. Build for yourself first.
2. **Clear demand** — Eloquent iOS-only gap is real; HackerNews/Reddit threads prove it
3. **Achievable scope** — This is a 2-3 month MVP, not a multi-year bet
4. **Portfolio value** — Cross-platform Tauri + Whisper is excellent resume material
5. **Community potential** — Open source dictation could attract significant contributors
6. **Low risk** — Small time investment, clear user value even if no revenue

**Why this beats MAYBE:**

The difference between BUILD and MAYBE isn't "will this make money." It's "is this worth building at all?" 

This is clearly worth building:
- **Useful to builder** — You'll use it
- **Useful to others** — Clear demand exists
- **Achievable** — Reasonable scope
- **Low downside** — Few months of work, clear deliverable

**Recommended approach:**
1. Build MVP in spare time (nights/weekends)
2. Launch on HN/PH, get feedback
3. Add Pro features if traction emerges
4. Accept $50-200K total outcome, not $1M ARR
5. Let it be a successful open-source project, not a failed company

**Best persona:** Passionate open-source developer scratching own itch. Not venture-backed startup.
