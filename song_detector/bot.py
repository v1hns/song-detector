import os
import time
from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich import box

from .recorder import record_audio
from .transcriber import transcribe
from .analyzer import analyze_tone
from .identifier import identify_song

load_dotenv()

console = Console()

AUDD_KEY = os.getenv("AUDD_API_KEY")
GENIUS_TOKEN = os.getenv("GENIUS_ACCESS_TOKEN")

BANNER = """
 ____                   ____       _            _
/ ___|  ___  _ __   __ |  _ \  ___| |_ ___  ___| |_ ___  _ __
\___ \ / _ \| '_ \ / _` | | | |/ _ \ __/ _ \/ __| __/ _ \| '__|
 ___) | (_) | | | | (_| | |_| |  __/ ||  __/ (__| || (_) | |
|____/ \___/|_| |_|\__, |____/ \___|\__\___|\___|\__\___/|_|
                   |___/
"""


def _spinner(label: str):
    return Progress(
        SpinnerColumn(),
        TextColumn(f"[bold cyan]{label}[/bold cyan]"),
        transient=True,
    )


def _print_result(result: dict, tone: dict, lyrics: str) -> None:
    console.print()

    if result:
        title = result.get("title", "Unknown Title")
        artist = result.get("artist", "Unknown Artist")
        album = result.get("album") or "—"
        release = result.get("release_date") or "—"
        source = result.get("source", "")

        lines = Text()
        lines.append(f"  {title}\n", style="bold white")
        lines.append(f"  by {artist}\n", style="bold yellow")
        lines.append(f"  Album: {album}   Released: {release}\n", style="dim white")

        if result.get("spotify_url"):
            lines.append(f"\n  Spotify: {result['spotify_url']}\n", style="green")
        if result.get("apple_music_url"):
            lines.append(f"  Apple Music: {result['apple_music_url']}\n", style="cyan")
        if result.get("genius_url"):
            lines.append(f"  Genius: {result['genius_url']}\n", style="magenta")

        source_label = "(audio fingerprint)" if "audd" in source else "(lyrics match)"
        lines.append(f"\n  Match via {source_label}", style="dim")

        console.print(
            Panel(lines, title="[bold green]Song Found![/bold green]", box=box.DOUBLE_EDGE)
        )
    else:
        console.print(
            Panel(
                "[bold red]Couldn't identify the song.[/bold red]\n"
                "Try singing a more recognizable part, or check your API keys.",
                box=box.ROUNDED,
            )
        )

    # Tone analysis panel
    tone_text = Text()
    tone_text.append(f"  Estimated Key:    {tone.get('estimated_key', '?')}\n", style="cyan")
    tone_text.append(f"  Dominant Note:    {tone.get('dominant_note', '?')}\n", style="cyan")
    tone_text.append(f"  Avg Pitch:        {tone.get('avg_pitch_hz', 0):.1f} Hz\n", style="cyan")
    tone_text.append(f"  Tempo:            ~{tone.get('tempo_bpm', 0)} BPM\n", style="cyan")

    if lyrics:
        tone_text.append(f"\n  Heard lyrics:     \"{lyrics[:120]}\"", style="italic dim white")

    console.print(
        Panel(tone_text, title="[bold blue]Tone Analysis[/bold blue]", box=box.ROUNDED)
    )


def run(record_seconds: int = 15) -> None:
    console.print(f"[bold cyan]{BANNER}[/bold cyan]")
    console.print(
        Panel(
            "[bold white]I'll listen to you sing, then find the song![/bold white]\n"
            "[dim]Tip: sing a chorus or the most recognizable part for best results.[/dim]",
            box=box.ROUNDED,
        )
    )

    if not AUDD_KEY and not GENIUS_TOKEN:
        console.print(
            "[bold yellow]Warning:[/bold yellow] No API keys found in .env — "
            "set AUDD_API_KEY and/or GENIUS_ACCESS_TOKEN for best results."
        )

    console.print()
    console.input("[bold]Press [green]Enter[/green] when you're ready to sing...[/bold]")

    console.print(
        f"\n[bold green]Recording for {record_seconds} seconds — start singing![/bold green]\n"
    )

    for i in range(3, 0, -1):
        console.print(f"  [bold cyan]{i}...[/bold cyan]")
        time.sleep(1)

    console.print("  [bold green]GO![/bold green]\n")

    audio_path = record_audio(duration=record_seconds)

    console.print(f"\n[dim]Recording saved to {audio_path}[/dim]\n")

    # Transcribe
    lyrics = ""
    with _spinner("Transcribing lyrics with Whisper...") as p:
        p.add_task("")
        try:
            tx = transcribe(audio_path)
            lyrics = tx.get("text", "")
        except Exception as e:
            console.print(f"[yellow]Transcription failed: {e}[/yellow]")

    # Tone analysis
    tone = {}
    with _spinner("Analyzing pitch and tone...") as p:
        p.add_task("")
        try:
            tone = analyze_tone(audio_path)
        except Exception as e:
            console.print(f"[yellow]Tone analysis failed: {e}[/yellow]")

    # Identify song
    result = None
    with _spinner("Identifying song...") as p:
        p.add_task("")
        try:
            result = identify_song(
                audio_path,
                lyrics_snippet=lyrics,
                audd_key=AUDD_KEY,
                genius_token=GENIUS_TOKEN,
            )
        except Exception as e:
            console.print(f"[yellow]Identification failed: {e}[/yellow]")

    _print_result(result, tone, lyrics)

    # Clean up temp file
    try:
        os.remove(audio_path)
    except OSError:
        pass
