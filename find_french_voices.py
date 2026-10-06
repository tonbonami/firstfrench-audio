#!/usr/bin/env python3
"""
ElevenLabs 프랑스어 보이스 찾기 — 비음 잘 처리하는 여성 성우 후보 검색
사용: python3 find_french_voices.py
"""
import os, requests
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.environ["ELEVENLABS_API_KEY"]

# 1) 내 라이브러리 보이스 (이미 추가한 거)
print("=" * 70)
print("📚 내 보이스 라이브러리 — 모든 보이스")
print("=" * 70)
r = requests.get(
    "https://api.elevenlabs.io/v1/voices",
    headers={"xi-api-key": API_KEY}
)
voices = r.json().get("voices", [])
for v in voices:
    labels = v.get('labels', {})
    print(f"\n🎤 {v['name']}")
    print(f"   ID: {v['voice_id']}")
    print(f"   labels: {labels}")
    if v.get('preview_url'):
        print(f"   preview: {v['preview_url']}")

# 2) 공개 라이브러리 — 프랑스어 여성
print("\n" + "=" * 70)
print("🌐 공개 라이브러리 — 프랑스어 여성 보이스")
print("=" * 70)
r = requests.get(
    "https://api.elevenlabs.io/v1/shared-voices",
    headers={"xi-api-key": API_KEY},
    params={"language": "fr", "gender": "female", "page_size": 30}
)
shared = r.json().get("voices", [])
print(f"\n총 {len(shared)}개 후보:\n")
for v in shared[:30]:
    name = v.get('name', '?')
    vid = v.get('voice_id', '?')
    desc = (v.get('description', '') or '')[:80]
    accent = v.get('accent', '?')
    age = v.get('age', '?')
    use_case = v.get('use_case', '?')
    print(f"🎤 {name}  ({age}, {accent}, {use_case})")
    print(f"   ID: {vid}")
    if desc: print(f"   설명: {desc}")
    if v.get('preview_url'):
        print(f"   미리듣기: {v['preview_url']}")
    print()
