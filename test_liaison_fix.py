#!/usr/bin/env python3
"""les onze(리에종 X) / pas encore(리에종 O) / les héros(천천히) 해결책 비교 → audio/_test2/"""
import os, io, base64, requests
from pathlib import Path
from pydub import AudioSegment
from pydub.silence import detect_nonsilent
from dotenv import load_dotenv

load_dotenv()
KEY = os.environ["GOOGLE_TTS_API_KEY"]
URL = "https://texttospeech.googleapis.com/v1/text:synthesize"
OUT = Path("audio/_test2"); OUT.mkdir(parents=True, exist_ok=True)
CHIRP = {"languageCode": "fr-FR", "name": "fr-FR-Chirp3-HD-Aoede"}
N2 = {"languageCode": "fr-FR", "name": "fr-FR-Neural2-A"}

def tts(label, text, voice=CHIRP, ssml=False, rate=1.0):
    inp = {"ssml": f"<speak>{text}</speak>"} if ssml else {"text": text}
    r = requests.post(f"{URL}?key={KEY}", json={"input": inp, "voice": voice,
        "audioConfig": {"audioEncoding": "MP3", "sampleRateHertz": 24000, "speakingRate": rate}}, timeout=30)
    if r.status_code != 200:
        print(f"  ❌ {label}: {r.status_code} {r.text[:100]}"); return
    seg = AudioSegment.from_file(io.BytesIO(base64.b64decode(r.json()["audioContent"])), format="mp3")
    p = detect_nonsilent(seg, min_silence_len=30, silence_thresh=-50)
    if p: seg = seg[max(0, p[0][0]-30):p[-1][1]+30]
    seg.export(OUT / f"{label}.mp3", format="mp3"); print(f"  ✅ {label}.mp3 ({len(seg)}ms)")

print("=== les onze joueurs — 목표 [le ɔ̃z ʒwɛʁ], 리에종 없음 ===")
tts("o1_comma",      "les, onze joueurs.")
tts("o2_ellipsis",   "les… onze joueurs.")
tts("o3_hyphen",     "les - onze joueurs.")
tts("o4_le_onze",    "le onze.")                       # 대안 예시: '11일(날짜)/11번' — 리에종·엘리지옹 모두 없음
tts("o5_n2_phoneme", '<phoneme alphabet="ipa" ph="le ɔ̃z ʒwɛʁ">les onze joueurs</phoneme>.', N2, True)

print("=== pas encore — 목표 [pa.zɑ̃.kɔʁ], 리에종 있음 ===")
tts("p1_plain_again", "pas encore.")
tts("p2_z_apos",      "pas z'encore.")
tts("p3_pazencore",   "pazencore.")
tts("p4_n2_phoneme",  '<phoneme alphabet="ipa" ph="pa.zɑ̃.kɔʁ">pas encore</phoneme>.', N2, True)
tts("p5_alt_cest",    "c'est important.")              # 대안 예시: c'est‿important [sɛ.tɛ̃.pɔʁ.tɑ̃]
tts("p6_alt_sont",    "ils sont arrivés.")             # 대안 예시: sont‿arrivés [sɔ̃.ta.ʁi.ve]

print("=== les héros — 천천히 ===")
tts("h1_rate085",  "les héros.", rate=0.85)
tts("h2_rate075",  "les héros.", rate=0.75)
tts("h3_reroll",   "les héros")
print("\n→ audio/_test2/ 에서 o·p·h 각각 하나씩 골라주세요.")
