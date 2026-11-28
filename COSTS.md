# Costs and timing

The verified cut uses a CPU build and Gemini 3.8 Flash TTS. No local or rented GPU minutes were used. Hosted GPU time is not reported by the API. Free-tier model usage logged for this project was $0.

| Measurement | Wall time | Basis |
| --- | ---: | --- |
| Cached keyframes | 3.36 s | Stage command including startup and schema validation |
| Cached narration | 1.52 s | Ten WAVs reused and timing rewritten |
| Cached score | 2.62 s | Three arrangements reused |
| Radio export | 17.64 s | Black picture and audio mix rebuilt |
| Cached moving shots | 2.31 s | Twelve clips reused |
| Final assembly and verification | 56.17 s | Two delivery formats and full decode |
| Film speech calls | 45.32 s total | Ten successful requests, 4.30 s median, excludes backoff and the cache experiment |

The film uses 57.30 seconds of synthesized speech. At Google's standard paid equivalent of $0.00225 per ten audio seconds in November 2026, audio output alone would cost about $0.0129. Text input, optional walkthrough requests and failed attempts are excluded from this estimate. [Google AI Studio pricing](https://aistudio.google.com/docs/pricing#gemini-3.8-flash-tts).

See `runs.jsonl` for attempt-level evidence and `outputs/stage_timings.json` for cached-stage rerun measurements. The configured speech quota produced HTTP 429 responses. The project measured the delivered Gemini voice and local stages. A frontier/open-model quality comparison remains unmeasured.
