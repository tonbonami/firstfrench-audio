#!/usr/bin/env python3
"""고른 테스트 샘플을 생성기 캐시에 심어서, 재생성 때 '정확히 그 클립'이 쓰이게 함."""
import hashlib, shutil
from pathlib import Path
CH = "fr-FR-Chirp3-HD-Aoede"
def key(voice, text):
    return Path(".tts_cache") / (hashlib.sha256(f"google|{voice}|{text}".encode()).hexdigest()[:24] + ".mp3")
PICKS = [("audio/_test2/o3_hyphen.mp3",      CH,           "les - onze joueurs."),
         ("audio/_test2/p1_plain_again.mp3", CH,           "pas encore."),
         ("audio/_test2/h1_rate085.mp3",     CH + "@0.85", "les héros.")]
Path(".tts_cache").mkdir(exist_ok=True)
for src, v, t in PICKS:
    dst = key(v, t)
    if dst.exists(): dst.unlink()
    shutil.copy(src, dst); print(f"✅ 캐시 등록: {t}")
