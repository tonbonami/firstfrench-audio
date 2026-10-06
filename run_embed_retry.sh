#!/usr/bin/env bash
# 재시도 — notion_embed.py audio block delete+insert 패치 적용 후 13개 일괄 임베드
# 사용법:
#   bash run_embed_retry.sh

set -e
cd "$(dirname "$0")"

echo "🔧 1/3  notion_embed.py 패치 커밋..."
git add notion_embed.py || true
git commit -m "fix: audio block delete+insert 우회 (Notion API update 미지원)" 2>&1 || echo "  (변경 없음 또는 이미 커밋)"

echo ""
echo "🚀 2/3  GitHub 푸시 (생략 가능, 실패해도 임베드 진행)..."
git push 2>&1 || echo "  (푸시 실패 — 무시하고 진행)"

echo ""
echo "🔗 3/3  Notion 임베드 (13개)..."
python3 notion_embed.py \
  pronon_liaison1_01_formula \
  pronon_liaison1_02_obligatoire \
  pronon_liaison1_03_interdite \
  pronon_special_01_liaison \
  pronon_special_02_enchainement \
  pronon_special_03_elision \
  pronon_nombre_01_1-5 \
  pronon_nombre_02_6-10 \
  pronon_nombre_03_liaison \
  pronon_nombre_04_neuf \
  pronon_nombre_05_11-16 \
  pronon_nombre_06_17-19 \
  pronon_nombre_07_20-vingt

echo ""
echo "✅ 완료. 노션 4개 페이지 새로고침해서 확인:"
echo "  - 리에종 완전 정복 1강 (3 audio)"
echo "  - 프랑스어의 특별한 발음 규칙 (3 audio)"
echo "  - 프랑스어 숫자 읽기 (1~10) (4 audio)"
echo "  - 프랑스어 숫자 읽기 (11~20) (3 audio)"
