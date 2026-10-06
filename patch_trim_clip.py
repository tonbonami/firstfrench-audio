#!/usr/bin/env python3
"""
patch_trim_clip.py
------------------
generate_audio.py의 trim_clip()에 짧은 클립 자동 보호 로직 추가.

규칙:
- 트림 후 길이 < 2000ms → normalize 스킵 (노이즈 플로어 증폭 차단)
- 그 외에는 기존대로 peak -3dB 정규화

사용법:
    cd <firstfrench-audio dir>
    python3 patch_trim_clip.py
    # → generate_audio.py 인플레이스 패치 + .bak 백업 생성

검증:
    diff generate_audio.py.bak generate_audio.py
"""

import re, shutil, sys
from pathlib import Path

TARGET = Path("generate_audio.py")
BACKUP = Path("generate_audio.py.bak")

NEW_FUNC = '''def trim_clip(audio: AudioSegment, thresh=-45, min_sil=30, fade=15, target_peak_db=-3.0, short_clip_ms=2000) -> AudioSegment:
    """앞뒤 무음 제거 + 클릭 방지 fade + peak 정규화 (-3dBFS).

    target_peak_db 정규화는 인터-클립 음량 불균형 방지가 핵심.
    ElevenLabs는 짧은 감탄문/느낌표에 음량 부스트를 자주 걸어서,
    여러 클립을 concat하면 한 클립만 폭탄처럼 시끄러워지는 문제 해결.

    단, 짧은 클립(< short_clip_ms)은 normalize 스킵 — 짧은 감탄문/감사 표현은
    TTS 본 신호가 작아서 정규화 시 노이즈 플로어가 함께 증폭되는 부작용이 큼.
    """
    parts = detect_nonsilent(audio, min_silence_len=min_sil, silence_thresh=thresh)
    if not parts:
        return audio
    s = max(0, parts[0][0] - 30)
    e = min(len(audio), parts[-1][1] + 30)
    trimmed = audio[s:e].fade_in(fade).fade_out(fade)
    # 짧은 클립 보호: normalize가 노이즈 플로어 증폭하는 부작용 차단
    if len(trimmed) < short_clip_ms:
        return trimmed
    # Peak normalize to target_peak_db (헤드룸 확보, 인터-클립 음량 균등화)
    return normalize(trimmed, headroom=abs(target_peak_db))'''

def main():
    if not TARGET.exists():
        print(f"❌ {TARGET} 못 찾음. firstfrench-audio 디렉토리에서 실행해줘.")
        sys.exit(1)

    src = TARGET.read_text(encoding="utf-8")

    # trim_clip 함수 전체 매칭 (def trim_clip 부터 다음 빈 줄+def/주석 전까지)
    pattern = re.compile(
        r'def trim_clip\(audio: AudioSegment.*?(?=\n# ── TTS API 호출)',
        re.DOTALL,
    )
    m = pattern.search(src)
    if not m:
        print("❌ 기존 trim_clip 함수 패턴 못 찾음. 수동 수정 필요.")
        print("   힌트: '# ── TTS API 호출' 섹션 헤더 앞에 있어야 함.")
        sys.exit(1)

    old_block = m.group(0).rstrip() + "\n\n"
    new_block = NEW_FUNC + "\n\n"

    if old_block.strip() == new_block.strip():
        print("ℹ 이미 패치된 상태. 스킵.")
        return

    # 백업
    shutil.copy2(TARGET, BACKUP)
    print(f"💾 백업: {BACKUP}")

    # 치환
    new_src = src[:m.start()] + new_block + src[m.end():]
    TARGET.write_text(new_src, encoding="utf-8")

    print(f"✅ {TARGET} 패치 완료.")
    print(f"   변경: trim_clip()에 short_clip_ms=2000 가드 추가")
    print(f"   효과: 2초 미만 클립은 normalize 스킵")
    print(f"\n검증:")
    print(f"   diff {BACKUP} {TARGET}")
    print(f"\n롤백 (필요 시):")
    print(f"   mv {BACKUP} {TARGET}")

if __name__ == "__main__":
    main()
