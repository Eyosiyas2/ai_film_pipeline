# Experiments

| Hypothesis | Change | Result |
| --- | --- | --- |
| One reused design will preserve Sara's identity | Draw the same braid, dress and bag geometry in all scenes | The visual identifiers survive scene changes. |
| The Amharic line should set the shot's minimum hold | Take actual WAV durations into account | Shot 1 grew from 6.0 to 6.6 seconds. |
| Retrying immediately will finish a burst of calls | Attempt adjacent requests at the inherited cadence | Repeated HTTP 429; attempts exhausted at shot 7. |
| A pause and per-line cache will recover a rate-limited build | Pause 25 seconds after 429 and resume cached takes | All ten narration WAVs were produced. |
| The dialogue must remain present while it drives ducking | Split the voice signal in FFmpeg | The mix builds with a dedicated detector input and a dedicated dialogue input. |
| One motif can return at the tree reveal | Add upper-register notes near the reprise cue | Gives the closing passage a different register without introducing another theme. |
| A sparse pattern fits the dialogue window | Render 0.85, 0.72 and 1.05-second pluck intervals | Selected the 0.85-second arrangement for its balance of movement and space. |
| Portrait viewers benefit from a larger central picture | Reframe 864 pixels of the landscape master before portrait compositing | The foreground is 600 pixels tall versus 405 pixels for the full-width fit. |
| Runtime schema validation catches malformed data before media calls | Validate against Draft 2020-12 JSON Schema | A malformed shot fails at its JSON path; duplicate IDs receive a dedicated error. |
| Narration edits should only regenerate one asset | Change shot 8 in an isolated storyboard and compare timestamps | See `outputs/cache_demo.json` for the measured cache result. |
