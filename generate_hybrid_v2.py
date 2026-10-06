#!/usr/bin/env python3
"""
generate_hybrid_v2.py — Google FR + ElevenLabs KO 하이브리드 (캐시·재사용 내장)

generate_nombre_hybrid.py의 후속판. 차이점:
  1) 디스크 캐시(.tts_cache/) — 같은 텍스트는 API를 다시 부르지 않음
     -> FR-KO-FR 반복이 항상 '같은 클립'이 되어 두 번 발음이 달라지는 문제 해결
     -> 재실행 비용 거의 0
  2) [FR-SSML] 태그 — SSML 입력 지원 (phoneme, say-as 등)
  3) 첫 세그먼트 잘림 방지 3종 세트 (500ms 패딩, -50dB trim, fade_in 5ms)
  4) --fresh <텍스트 일부> — 해당 문장만 캐시 무시하고 새로 합성

사용법:
  python3 generate_hybrid_v2.py pronon_nombre_06_17-19
  python3 generate_hybrid_v2.py pronon_nombre_05_11-16 pronon_nombre_06_17-19
  python3 generate_hybrid_v2.py pronon_nombre_06_17-19 --fresh "dix-neuf"

태그:
  [FR] / [FR-V25] -> Google Chirp3-HD-Aoede
  [FR-SSML]       -> Google Neural2-A, SSML 입력 (<speak> 자동으로 감쌈)
  [FR-SLOW]       -> Chirp3, 속도 0.85 (너무 빨리 읽히는 줄)
  [KO]            -> ElevenLabs 한국어 보이스
"""
import os, sys, re, io, base64, hashlib, time
from pathlib import Path
import requests
from pydub import AudioSegment
from pydub.silence import detect_nonsilent
from pydub.effects import normalize
from dotenv import load_dotenv

load_dotenv()
GOOGLE_KEY = os.environ.get("GOOGLE_TTS_API_KEY")
ELEVEN_KEY = os.environ.get("ELEVENLABS_API_KEY")
if not GOOGLE_KEY or not ELEVEN_KEY:
    sys.exit("⚠ .env에 GOOGLE_TTS_API_KEY / ELEVENLABS_API_KEY가 필요해요")

GOOGLE_URL = "https://texttospeech.googleapis.com/v1/text:synthesize"
FR_VOICE      = {"languageCode": "fr-FR", "name": "fr-FR-Chirp3-HD-Aoede"}
FR_SSML_VOICE = {"languageCode": "fr-FR", "name": "fr-FR-Neural2-A"}

KO_VOICE = "uyVNoMrnUku1dZyVEXwD"
KO_MODEL = "eleven_turbo_v2_5"
KO_VS = {"stability": 0.75, "similarity_boost": 0.75, "style": 0.0, "use_speaker_boost": True}

SCRIPTS = Path("scripts"); OUT = Path("audio"); CACHE = Path(".tts_cache")
CACHE.mkdir(exist_ok=True); OUT.mkdir(exist_ok=True)

LINE_RE  = re.compile(r'^\[(FR|FR-V25|FR-SSML|FR-SLOW|KO)\]\s*(.+)$')
BREAK_RE = re.compile(r'^<break\s+time="([\d.]+)s"\s*/>$')
api_calls = {"google": 0, "eleven": 0}


def post_retry(*args, **kwargs):
    """네트워크가 잠깐 끊기는 경우(SSL EOF 등) 3번까지 다시 시도"""
    for i in range(4):
        try:
            return requests.post(*args, **kwargs)
        except requests.exceptions.RequestException as e:
            if i == 3:
                raise
            wait = 2 * (i + 1)
            print(f"    ⚠ 네트워크 오류, {wait}초 뒤 다시 시도 ({i+1}/3): {type(e).__name__}")
            time.sleep(wait)


def trim_clip(seg):
    parts = detect_nonsilent(seg, min_silence_len=30, silence_thresh=-50)
    if not parts:
        return seg
    s = max(0, parts[0][0] - 30); e = min(len(seg), parts[-1][1] + 30)
    out = seg[s:e].fade_in(5).fade_out(15)
    if len(out) >= 2000:
        out = normalize(out, headroom=3.0)
    return out


def cache_path(engine, voice, text):
    key = hashlib.sha256(f"{engine}|{voice}|{text}".encode()).hexdigest()[:24]
    return CACHE / f"{key}.mp3"


def google(text, ssml=False, rate=1.0):
    voice = FR_SSML_VOICE if ssml else FR_VOICE
    if ssml and not text.strip().startswith("<speak>"):
        text = f"<speak>{text}</speak>"
    payload = {"input": {"ssml": text} if ssml else {"text": text},
               "voice": voice,
               "audioConfig": {"audioEncoding": "MP3", "sampleRateHertz": 24000, "speakingRate": rate}}
    r = post_retry(f"{GOOGLE_URL}?key={GOOGLE_KEY}", json=payload, timeout=30)
    if r.status_code != 200:
        raise RuntimeError(f"Google TTS {r.status_code}: {r.text[:300]}")
    api_calls["google"] += 1
    return base64.b64decode(r.json()["audioContent"])


def eleven_ko(text):
    body = {"text": text, "model_id": KO_MODEL, "language_code": "ko", "voice_settings": KO_VS}
    r = post_retry(f"https://api.elevenlabs.io/v1/text-to-speech/{KO_VOICE}",
                      headers={"xi-api-key": ELEVEN_KEY, "Content-Type": "application/json"},
                      json=body, timeout=30)
    r.raise_for_status()
    api_calls["eleven"] += 1
    return r.content


def tts(tag, text, fresh_terms, refreshed):
    engine = "eleven" if tag == "KO" else "google"
    voice = KO_VOICE if tag == "KO" else (FR_SSML_VOICE["name"] if tag == "FR-SSML" else FR_VOICE["name"])
    if tag == "FR-SLOW":
        voice += "@0.85"
    cp = cache_path(engine, voice, text)
    # --fresh 대상은 '이번 실행에서 처음 만날 때 한 번만' 새로 합성 → 반복분은 같은 클립 재사용
    force = any(t in text for t in fresh_terms) and cp not in refreshed
    if cp.exists() and not force:
        print(f"  [{tag}] (cache) {text[:60]}")
        return trim_clip(AudioSegment.from_file(cp, format="mp3"))
    print(f"  [{tag}] (API)   {text[:60]}")
    data = eleven_ko(text) if tag == "KO" else google(text, ssml=(tag == "FR-SSML"), rate=(0.85 if tag == "FR-SLOW" else 1.0))
    cp.write_bytes(data); refreshed.add(cp)
    time.sleep(0.2)
    return trim_clip(AudioSegment.from_file(io.BytesIO(data), format="mp3"))


def build(name, fresh_terms):
    path = SCRIPTS / f"{name}.txt"
    if not path.exists():
        print(f"❌ 스크립트 없음: {path}"); return
    print(f"\n🎙 {name}")
    refreshed = set()
    combined = AudioSegment.silent(duration=500)
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line[0] in "#=-":
            continue
        b = BREAK_RE.match(line)
        if b:
            combined += AudioSegment.silent(duration=int(float(b.group(1)) * 1000)); continue
        m = LINE_RE.match(line)
        if m:
            combined += tts(m.group(1), m.group(2).strip(), fresh_terms, refreshed)
    out = OUT / f"{name}.mp3"
    combined.export(out, format="mp3", bitrate="128k")
    print(f"  ✅ {out}  ({len(combined)/1000:.1f}s)")


if __name__ == "__main__":
    args = sys.argv[1:]
    fresh = []
    if "--fresh" in args:
        i = args.index("--fresh"); fresh = args[i + 1:]; args = args[:i]
    if not args:
        sys.exit("사용법: python3 generate_hybrid_v2.py <script_name> [...] [--fresh 텍스트 ...]")
    for n in args:
        build(n.replace(".txt", ""), fresh)
    print(f"\n✨ 완료 — API 호출: Google {api_calls['google']}회, ElevenLabs {api_calls['eleven']}회")
