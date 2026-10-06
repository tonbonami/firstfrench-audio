#!/usr/bin/env python3
"""
ElevenLabs 한국어 보이스 찾기 (라이브러리 검색)
사용: python3 find_korean_voices.py
"""
import os, requests
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.environ["ELEVENLABS_API_KEY"]

# 1) 내 보이스 목록 (이미 추가한 거)
print("=" * 70)
print("📚 내 보이스 라이브러리에 있는 한국어 보이스")
print("=" * 70)
r = requests.get(
    "https://api.elevenlabs.io/v1/voices",
    headers={"xi-api-key": API_KEY}
)
voices = r.json().get("voices", [])
korean_mine = [v for v in voices if "ko" in (v.get("labels", {}).get("language", "") or "").lower()
               or "korean" in (v.get("labels", {}).get("language", "") or "").lower()
               or "ko" in (v.get("fine_tuning", {}).get("language", "") or "").lower()]

if korean_mine:
    for v in korean_mine:
        print(f"\n🎤 {v['name']}")
        print(f"   ID: {v['voice_id']}")
        print(f"   labels: {v.get('labels', {})}")
        if v.get('preview_url'):
            print(f"   preview: {v['preview_url']}")
else:
    print("(내 라이브러리에 명시적 한국어 라벨 보이스 없음 — 전체 목록):")
    for v in voices[:20]:
        print(f"  {v['name']:30s} {v['voice_id']}  labels={v.get('labels', {})}")

# 2) 공개 라이브러리에서 한국어 보이스 검색
print("\n" + "=" * 70)
print("🌐 공개 보이스 라이브러리 (한국어)")
print("=" * 70)
r = requests.get(
    "https://api.elevenlabs.io/v1/shared-voices",
    headers={"xi-api-key": API_KEY},
    params={"language": "ko", "page_size": 30}
)
shared = r.json().get("voices", [])
print(f"\n총 {len(shared)}개 한국어 보이스 발견:\n")
for v in shared[:30]:
    name = v.get('name', '?')
    vid = v.get('voice_id', '?')
    desc = v.get('description', '')[:60]
    gender = v.get('gender', '?')
    age = v.get('age', '?')
    accent = v.get('accent', '?')
    print(f"🎤 {name}")
    print(f"   ID: {vid}")
    print(f"   {gender} / {age} / {accent}")
    if desc: print(f"   설명: {desc}")
    if v.get('preview_url'):
        print(f"   미리듣기: {v['preview_url']}")
    print()
