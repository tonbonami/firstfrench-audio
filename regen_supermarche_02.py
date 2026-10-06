#!/usr/bin/env python3
"""
regen_supermarche_02.py
-----------------------
Au supermarché Scene 2 핀포인트 재생성.

문제: 마지막 클립 "Merci beaucoup, monsieur !" 잡음
원인: trim_clip의 normalize(peak -3dB)가 짧은 감탄문의 노이즈 플로어를 증폭
해결: 그 한 줄만 normalize 스킵 + stability 0.85 (vs 0.75)

다른 41개 dialogue 파일은 안 건드림.

사용법:
    cd ~/firstfrench-audio
    python regen_supermarche_02.py

이후:
    git add audio/dialogue_supermarche_02_magasin.mp3
    git commit -m "fix: regen scene 2 with safe-mode last clip"
    git push
    python notion_embed.py dialogue_supermarche_02_magasin   # 또는 그쪽 임베드 명령
"""

import os, sys, io, requests
from pathlib import Path
from pydub import AudioSegment
from pydub.silence import detect_nonsilent
from dotenv import load_dotenv

load_dotenv()

# 메인 모듈 재사용
sys.path.insert(0, str(Path(__file__).parent))
from generate_audio import (
    parse_script, resolve_voice_id, inject_sibilant_breaks,
    VOICES, BASE_URL, tts as tts_normal,
)

API_KEY = os.environ["ELEVENLABS_API_KEY"]

SCRIPT_PATH = Path("scripts/dialogue_supermarche_02_magasin.txt")
OUT_PATH    = Path("audio/dialogue_supermarche_02_magasin.mp3")
SAFE_MARKER = "Merci beaucoup, monsieur"

# ── 안전 모드 트림: normalize 스킵 ─────────────────────────────────
def trim_clip_safe(audio, thresh=-45, min_sil=30, fade=15):
    parts = detect_nonsilent(audio, min_silence_len=min_sil, silence_thresh=thresh)
    if not parts:
        return audio
    s = max(0, parts[0][0] - 30)
    e = min(len(audio), parts[-1][1] + 30)
    return audio[s:e].fade_in(fade).fade_out(fade)
    # ← normalize() 호출 없음. 노이즈 플로어 증폭 차단.

# ── 안전 모드 음성 설정: stability ↑ ────────────────────────────────
SAFE_VOICE_SETTINGS = {
    "stability":         0.85,   # ← 0.75 → 0.85 (변동 ↓ = 잡음 ↓)
    "similarity_boost":  0.75,
    "style":             0.0,
    "use_speaker_boost": True,
}

def tts_safe(text: str, lang: str, voice_id: str) -> AudioSegment:
    """안전 모드 TTS — stability ↑ + normalize 스킵."""
    voice = VOICES[lang]
    payload = {
        "text":           inject_sibilant_breaks(text),
        "model_id":       voice["model"],
        "language_code":  voice["language_code"],
        "voice_settings": SAFE_VOICE_SETTINGS,
    }
    headers = {"xi-api-key": API_KEY, "Content-Type": "application/json"}
    url     = f"{BASE_URL}/text-to-speech/{voice_id}"
    resp = requests.post(url, json=payload, headers=headers)
    resp.raise_for_status()
    return trim_clip_safe(AudioSegment.from_mp3(io.BytesIO(resp.content)))

# ── 메인 ──────────────────────────────────────────────────────────
def main():
    segments, char_map = parse_script(SCRIPT_PATH)

    # safe marker가 들어간 마지막 speech 세그먼트 인덱스 찾기
    safe_idx = None
    for i, (typ, val) in enumerate(segments):
        if typ == "speech" and SAFE_MARKER in val[1]:
            safe_idx = i

    if safe_idx is None:
        print(f"❌ '{SAFE_MARKER}' 라인 못 찾음. 스크립트 확인 필요.")
        sys.exit(1)

    print(f"✓ '{SAFE_MARKER}' 발견 — segment #{safe_idx}")
    print(f"  → normalize: SKIP")
    print(f"  → stability: 0.85 (기본 0.75)")
    print(f"  🎭 voices: {', '.join(f'{c}→{t}' for c, t in char_map.items())}\n")

    combined = AudioSegment.empty()

    for i, (typ, val) in enumerate(segments):
        if typ == "break":
            combined += AudioSegment.silent(duration=val)
        elif typ == "speech":
            lang, text, char = val
            voice_id = resolve_voice_id(char, char_map, SCRIPT_PATH.name)
            tag = f"{lang}-{char}" if char else lang

            if i == safe_idx:
                print(f"  [{tag}] {text[:60]}  🛡 SAFE MODE")
                clip = tts_safe(text, lang, voice_id)
            else:
                print(f"  [{tag}] {text[:60]}")
                clip = tts_normal(text, lang, voice_id=voice_id)

            combined += clip

    OUT_PATH.parent.mkdir(exist_ok=True)
    combined.export(OUT_PATH, format="mp3", bitrate="128k")
    print(f"\n✨ {OUT_PATH} ({len(combined)/1000:.1f}s)")
    print("\n다음 단계:")
    print("  git add audio/dialogue_supermarche_02_magasin.mp3")
    print("  git commit -m 'fix: regen scene 2 safe-mode last clip'")
    print("  git push")
    print("  # 그리고 notion_embed.py로 dialogue_supermarche_02_magasin 한 항목만 재임베드")

if __name__ == "__main__":
    main()
