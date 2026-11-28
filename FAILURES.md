# Failure journal

| Observation | Recovery |
| --- | --- |
| Windows resolved bare Python to a Microsoft Store alias | Ran the existing project's `.venv/Scripts/python.exe`. |
| Sandboxed package install and API request returned WinError 10013 | Used approved network runs for package downloads and Gemini TTS. |
| Original speech request expected a WAV and used a mismatched voice field | Switched to the documented prebuilt voice field and wrapped returned PCM in a WAV container. |
| Gemini returned HTTP 429 with a three-requests-per-minute limit | Added a bounded 25-second backoff for rate limiting and resumed from six cached narration takes. |
| The inherited mix graph consumed its narration label twice | Split the voice into a detector and a separate audible input before mixing. |
| The inherited keyframe-only command went on to read narration timing | Made individual stages exit when their work is done. |
| The optional walkthrough voiceover hit a daily speech quota | Released a captioned walkthrough with the project score and the actual cache-audit evidence. |
