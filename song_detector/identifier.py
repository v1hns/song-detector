import os
import base64
import requests


AUDD_API_URL = "https://api.audd.io/"


def identify_via_audd(audio_path: str, api_key: str) -> dict | None:
    """Send audio to AudD for fingerprint-based song recognition.
    Returns result dict or None if not found."""
    with open(audio_path, "rb") as f:
        audio_b64 = base64.b64encode(f.read()).decode("utf-8")

    data = {
        "api_token": api_key,
        "audio": audio_b64,
        "return": "apple_music,spotify",
    }

    try:
        resp = requests.post(AUDD_API_URL, data=data, timeout=30)
        resp.raise_for_status()
        result = resp.json()
    except requests.RequestException as e:
        return {"error": str(e)}

    if result.get("status") == "success" and result.get("result"):
        song = result["result"]
        return {
            "title": song.get("title"),
            "artist": song.get("artist"),
            "album": song.get("album"),
            "release_date": song.get("release_date"),
            "spotify_url": (
                song.get("spotify", {}).get("external_urls", {}).get("spotify")
                if song.get("spotify")
                else None
            ),
            "apple_music_url": (
                song.get("apple_music", {}).get("url")
                if song.get("apple_music")
                else None
            ),
            "source": "audd_fingerprint",
        }

    return None


def search_via_genius(lyrics_snippet: str, access_token: str) -> dict | None:
    """Search Genius for a song using a lyrics snippet.
    Returns best match or None."""
    if not lyrics_snippet or not lyrics_snippet.strip():
        return None

    headers = {"Authorization": f"Bearer {access_token}"}
    params = {"q": lyrics_snippet[:200]}

    try:
        resp = requests.get(
            "https://api.genius.com/search",
            headers=headers,
            params=params,
            timeout=15,
        )
        resp.raise_for_status()
        data = resp.json()
    except requests.RequestException as e:
        return {"error": str(e)}

    hits = data.get("response", {}).get("hits", [])
    if not hits:
        return None

    best = hits[0]["result"]
    return {
        "title": best.get("title"),
        "artist": best.get("primary_artist", {}).get("name"),
        "album": None,
        "release_date": best.get("release_date_for_display"),
        "genius_url": best.get("url"),
        "thumbnail": best.get("song_art_image_thumbnail_url"),
        "source": "genius_lyrics_search",
    }


def identify_song(
    audio_path: str,
    lyrics_snippet: str = "",
    audd_key: str | None = None,
    genius_token: str | None = None,
) -> dict | None:
    """Try AudD fingerprinting first, fall back to Genius lyrics search."""
    result = None

    if audd_key:
        result = identify_via_audd(audio_path, audd_key)

    if not result and genius_token and lyrics_snippet:
        result = search_via_genius(lyrics_snippet, genius_token)

    return result
