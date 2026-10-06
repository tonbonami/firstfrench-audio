#!/usr/bin/env python3
"""
test_vingt_alphabet.py — #10(vingt-deux t 소리) + #12(알파벳) 해결책 비교용 샘플 생성.
결과: audio/_test/ 폴더. 들어보고 가장 좋은 번호를 알려주세요.
"""
import os, io, base64, requests
from pathlib import Path
from pydub import AudioSegment
from pydub.silence import detect_nonsilent
from dotenv import load_dotenv

load_dotenv()
KEY = os.environ["GOOGLE_TTS_API_KEY"]
URL = "https://texttospeech.googleapis.com/v1/text:synthesize"
OUT = Path("audio/_test"); OUT.mkdir(parents=True, exist_ok=True)
V = {
    "chirp":   {"languageCode": "fr-FR", "name": "fr-FR-Chirp3-HD-Aoede"},
    "neural2": {"languageCode": "fr-FR", "name": "fr-FR-Neural2-A"},
    "studio":  {"languageCode": "fr-FR", "name": "fr-FR-Studio-A"},
    "wavenet": {"languageCode": "fr-FR", "name": "fr-FR-Wavenet-A"},
}

def tts(text, voice, ssml=False):
    inp = {"ssml": f"<speak>{text}</speak>"} if ssml else {"text": text}
    r = requests.post(f"{URL}?key={KEY}", json={"input": inp, "voice": V[voice],
        "audioConfig": {"audioEncoding": "MP3", "sampleRateHertz": 24000}}, timeout=30)
    if r.status_code != 200:
        return None, f"{r.status_code} {r.text[:120]}"
    return AudioSegment.from_file(io.BytesIO(base64.b64decode(r.json()["audioContent"])), format="mp3"), None

def trim(seg):
    p = detect_nonsilent(seg, min_silence_len=30, silence_thresh=-50)
    if not p: return seg
    return seg[max(0, p[0][0]-30):p[-1][1]+30].fade_in(5).fade_out(15)

# ── #10 vingt-deux ─────────────────────────────────────────────
print("\n=== #10 vingt-deux (목표: [vɛ̃t.dø], t가 들려야 함) ===")
VINGT = [
    ("v01_chirp_plain",      "chirp",   "vingt-deux.",  False),
    ("v02_chirp_vingte",     "chirp",   "vingte-deux.", False),
    ("v03_chirp_vinte",      "chirp",   "vinte-deux.",  False),
    ("v04_chirp_space",      "chirp",   "vingt deux.",  False),
    ("v05_neural2_phoneme",  "neural2", '<phoneme alphabet="ipa" ph="vɛ̃t.dø">vingt-deux</phoneme>.', True),
    ("v06_studio_phoneme",   "studio",  '<phoneme alphabet="ipa" ph="vɛ̃t.dø">vingt-deux</phoneme>.', True),
    ("v07_neural2_plain",    "neural2", "vingt-deux.",  False),
    ("v08_studio_plain",     "studio",  "vingt-deux.",  False),
    ("v09_neural2_sayas",    "neural2", '<say-as interpret-as="cardinal">22</say-as>.', True),
    ("v10_chirp_digits",     "chirp",   "22.",          False),
]
for label, voice, text, ssml in VINGT:
    seg, err = tts(text, voice, ssml)
    if err: print(f"  ❌ {label}: {err}"); continue
    seg = trim(seg); seg.export(OUT / f"{label}.mp3", format="mp3")
    print(f"  ✅ {label}.mp3  ({len(seg)}ms)")

# ── #12 알파벳 (A~Z 전체를 방법별로 하나씩) ────────────────────
print("\n=== #12 알파벳 A~Z (방법별 1파일) ===")
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
NAMES = ["a", "bé", "cé", "dé", "eu", "effe", "gé", "hache", "i", "ji", "ka", "elle", "emme",
         "enne", "o", "pé", "cu", "erre", "esse", "té", "u", "vé", "double vé", "ixe", "i grec", "zède"]
METHODS = {
    "a1_neural2_sayas_characters": ("neural2", True,  lambda L, n: f'<say-as interpret-as="characters">{L}</say-as>'),
    "a2_studio_sayas_characters":  ("studio",  True,  lambda L, n: f'<say-as interpret-as="characters">{L}</say-as>'),
    "a3_chirp_letter_names":       ("chirp",   False, lambda L, n: f"{n}."),
    "a4_neural2_letter_names":     ("neural2", False, lambda L, n: f"{n}."),
}
for label, (voice, ssml, make) in METHODS.items():
    track = AudioSegment.silent(duration=500); short = []; fail = []
    for L, n in zip(LETTERS, NAMES):
        seg, err = tts(make(L, n), voice, ssml)
        if err: fail.append(L); continue
        seg = trim(seg)
        if len(seg) < 250: short.append(f"{L}({len(seg)}ms)")
        track += seg + AudioSegment.silent(duration=900)
    track.export(OUT / f"{label}.mp3", format="mp3")
    msg = f"  ✅ {label}.mp3  ({len(track)/1000:.1f}s)"
    if short: msg += f"  ⚠ 너무 짧음: {', '.join(short)}"
    if fail:  msg += f"  ❌ 실패: {''.join(fail)}"
    print(msg)

print("\n→ audio/_test/ 에서 v01~v10, a1~a4 들어보고 번호 알려주세요.")
