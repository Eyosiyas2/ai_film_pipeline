# የአንድ ጠብታ ተስፋ · A Drop of Hope

Sara carries an elderly neighbour's water can home. In return she receives a sapling that eventually provides shade for the village. This ten-shot Amharic short includes English subtitles, an original instrumental score, and a bilingual AI disclosure.

## Build in VS Code

Open the repository folder and run these commands in the PowerShell terminal.

```powershell
python -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.txt
.venv/Scripts/python.exe main.py
```

Use the project's existing `.env` or supply your own `GEMINI_API_KEY` there. The build uses the key when a narration line is missing or changes. It uses the Windows Nyala font for Ethiopic lettering.

| Deliverable | File |
| --- | --- |
| Portrait film, 720 × 1280 | `outputs/film_9x16.mp4` |
| Landscape film, 1280 × 720 | `outputs/film_16x9.mp4` |
| Radio cut | `outputs/radio_cut.mp4` |
| Walkthrough | `outputs/walkthrough.mp4` |
| Technical report | `outputs/report.pdf` |
| Evidence | `runs.jsonl`, `outputs/timing.json`, `outputs/cache_demo.json` |

`main.py --stage keyframes`, `--stage narration`, `--stage music`, `--stage radio`, `--stage shots`, and `--stage assemble` run individual steps. Stages that use earlier outputs require those files. Run `cache_demo.py` after the film build to change one narration line in a temporary copy, synthesize it, and verify that its nine neighbours are reused.

The delivered cut uses Gemini 3.8 Flash TTS for Amharic, seeded Pillow illustrations for keyframes, a NumPy score and FFmpeg for movement and export. Local stages have no model usage fees. Gemini calls use the configured account's quota. See [COSTS.md](COSTS.md) for measured usage and the paid equivalent.

### Rebuild the walkthrough and report

Run `.venv/Scripts/python.exe walkthrough.py` after running the cache demonstration. The default uses captions and the original score. Optionally add `--voiceover` when speech quota is available.

To rebuild the text-selectable report, install the optional `reportlab` dependency and run `.venv/Scripts/python.exe make_report.py`.
