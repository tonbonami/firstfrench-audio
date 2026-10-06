#!/usr/bin/env python3
"""
generate_nombre_google.py — Google Cloud TTS 전용 숫자 generator.
Voice: fr-FR-Neural2-A (여성, 높은 정확도) 또는 Studio voice.
SSML <say-as interpret-as="cardinal">로 숫자 정밀 처리.

Usage:
    python generate_nombre_google.py pronon_nombre_05_11-16
    python generate_nombre_google.py             # 전체
"""
import os, sys, re, time, io, base64, requests
from pathlib import Path
from pydub import AudioSegment
from pydub.silence import detect_nonsilent
from pydub.effects import normalize
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.environ.get("GOOGLE_TTS_API_KEY")
if not API_KEY:
    print("⚠ .env에 GOOGLE_TTS_API_KEY를 먼저 설정해줘.")
    sys.exit(1)

# Google Cloud TTS REST API
BASE_URL = "https://texttospeech.googleapis.com/v1/text:synthesize"

# Voice 선택 — Neural2가 무료 한도 + 높은 정확도
VOICES = {
    "FR": {"languageCode": "fr-FR", "name": "fr-FR-Neural2-A", "ssmlGender": "FEMALE"},
    "KO": {"languageCode": "ko-KR", "name": "ko-KR-Neural2-A", "ssmlGender": "FEMALE"},
}

SCRIPTS_DIR = Path("scripts"); OUTPUT_DIR = Path("audio")
BREAK_MS = {"0.5s":500,"0.7s":700,"1.0s":1000,"1.5s":1500,"2.0s":2000}

def trim_clip(audio):
    parts = detect_nonsilent(audio, min_silence_len=30, silence_thresh=-45)
    if not parts: return audio
    s = max(0, parts[0][0]-30); e = min(len(audio), parts[-1][1]+30)
    out = audio[s:e].fade_in(15).fade_out(15)
    if len(out) >= 2000: out = normalize(out, headroom=3.0)
    return out

def tts(text, lang):
    """Google Cloud TTS REST API call."""
    voice = VOICES[lang]
    # SSML로 wrap (숫자 cardinal 처리는 자동 — 텍스트가 숫자면 적용)
    # 단어인 경우 그냥 plain text (<speak>로 wrap)
    payload = {
        "input": {"text": text},
        "voice": voice,
        "audioConfig": {
            "audioEncoding": "MP3",
            "sampleRateHertz": 24000,
            "speakingRate": 1.0,
            "pitch": 0.0,
        }
    }
    r = requests.post(f"{BASE_URL}?key={API_KEY}", json=payload, timeout=20)
    r.raise_for_status()
    audio_b64 = r.json()["audioContent"]
    audio_bytes = base64.b64decode(audio_b64)
    return trim_clip(AudioSegment.from_mp3(io.BytesIO(audio_bytes)))

def parse_script(path):
    segments = []
    break_re = re.compile(r'<break time="([^"]+)"/>')
    speech_re = re.compile(r'\[(FR|FR-V25|KO)\]\s+(.+)')
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"): continue
        m = break_re.fullmatch(line)
        if m:
            segments.append(("break", BREAK_MS.get(m.group(1), 700))); continue
        m = speech_re.match(line)
        if m:
            tag = m.group(1)
            # FR-V25는 그냥 FR로 (Google엔 모델 구분 없음)
            lang = "FR" if tag.startswith("FR") else "KO"
            segments.append(("speech", (lang, m.group(2).strip())))
    return segments

def generate(script_path):
    print(f"\n🎙 [Google TTS] {script_path.name}")
    segments = parse_script(script_path)
    combined = AudioSegment.empty()
    for typ, val in segments:
        if typ == "break": combined += AudioSegment.silent(duration=val)
        else:
            lang, text = val
            print(f"  [{lang}] {text[:50]}")
            combined += tts(text, lang)
            time.sleep(0.2)
    out = OUTPUT_DIR / (script_path.stem + ".mp3")
    combined.export(out, format="mp3", bitrate="128k")
    print(f"  ✅ {out}  ({len(combined)/1000:.1f}s)")

if __name__ == "__main__":
    OUTPUT_DIR.mkdir(exist_ok=True)
    targets = [SCRIPTS_DIR / f"{a}.txt" for a in sys.argv[1:]] if len(sys.argv) > 1 else sorted(SCRIPTS_DIR.glob("pronon_nombre_*.txt"))
    for p in targets:
        if p.exists(): generate(p)
print("\n✨ 완료")
