#!/usr/bin/env bash
# 일괄 처리: 6개 (리에종+특별발음) + 7개 (숫자) = 13개 MP3 일괄 커밋·푸시·임베드
# 사용법 (Mac 터미널에서):
#   cd "/Users/mydang/Documents/Claude/Projects/French Books/My first French 3.0/firstfrench-audio"
#   bash run_embed_batch.sh

set -e
cd "$(dirname "$0")"

echo "🧹 1/5  락 파일 정리..."
rm -f .git/index.lock

echo "📝 2/5  변경 사항 스테이징 (scripts/ + audio/ + page_map.json)..."
git add scripts/ audio/ page_map.json

echo "💾 3/5  커밋..."
git commit -m "audio: 리에종 1강(3) + 특별 발음(3) + 숫자 1~20(7) = 13개 MP3"

echo "🚀 4/5  GitHub 푸시..."
git push

echo "🔗 5/5  Notion 임베드 (13개)..."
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
echo "✅ 완료. 노션에서 확인:"
echo "  - 리에종 완전 정복 1강 (3 audio)"
echo "  - 프랑스어의 특별한 발음 규칙 (3 audio)"
echo "  - 프랑스어 숫자 읽기 (1~10) (4 audio)"
echo "  - 프랑스어 숫자 읽기 (11~20) (3 audio)"
