# Song Detector

Sing (or hum) a song into your mic — the bot records you, transcribes the lyrics, analyzes your pitch, and identifies the track.

## How it works

1. **Records** your voice via microphone (`sounddevice`)
2. **Transcribes** whatever lyrics you sing using OpenAI Whisper (local, no API cost)
3. **Analyzes** pitch, key, and tempo via `librosa`
4. **Identifies** the song using:
   - **AudD** audio fingerprinting (primary — works even for humming)
   - **Genius** lyrics search (fallback — uses transcribed lyrics)

## Setup

```bash
# 1. Clone & enter
git clone https://github.com/v1hns/song-detector
cd song-detector

# 2. Create virtual environment
python3 -m venv .venv
source .venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set up API keys
cp .env.example .env
# Edit .env and add your keys:
#   AUDD_API_KEY       → free at https://audd.io/
#   GENIUS_ACCESS_TOKEN → free at https://genius.com/api-clients
```

## Run

```bash
python main.py              # 15-second recording (default)
python main.py --duration 20  # custom recording length
```

## API Keys

| Key | Where to get | Free tier |
|-----|-------------|-----------|
| `AUDD_API_KEY` | [audd.io](https://audd.io/) | 100 requests/month |
| `GENIUS_ACCESS_TOKEN` | [genius.com/api-clients](https://genius.com/api-clients) | Unlimited |

Both keys are optional — the bot will still run without them, but identification accuracy drops significantly without AudD.

## Tips for best results

- Sing the **chorus** — it's the most recognizable part
- Sing **clearly** so Whisper can catch the lyrics
- A **quiet environment** helps the audio fingerprinter
- 15 seconds is usually enough, but use `--duration 20` for longer clips
