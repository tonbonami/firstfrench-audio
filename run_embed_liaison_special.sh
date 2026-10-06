#!/usr/bin/env bash
# 리에종 + 특별 발음 6개 일괄 커밋·푸시·임베드
# 사용법 (Mac 터미널에서):
#   cd "/Users/mydang/Documents/Claude/Projects/French Books/My first French 3.0/firstfrench-audio"
#   bash run_embed_liaison_special.sh

set -e
cd "$(dirname "$0")"

echo "🧹 1/5  락 파일 정리..."
rm -f .git/index.lock

echo "📝 2/5  변경 사항 스테이징..."
git add scripts/ audio/

echo "💾 3/5  커밋..."
git commit -m "audio: 리에종 1강 + 특별 발음 규칙 6개 (FR→KO 1.0s 타이밍 정렬)"

echo "🚀 4/5  GitHub 푸시..."
git push

echo "🔗 5/5  Notion 임베드 (6개)..."
python3 notion_embed.py \
  pronon_liaison1_01_formula \
  pronon_liaison1_02_obligatoire \
  pronon_liaison1_03_interdite \
  pronon_special_01_liaison \
  pronon_special_02_enchainement \
  pronon_special_03_elision

echo ""
echo "✅ 완료. 노션에서 확인:"
echo "  - 리에종 완전 정복 1강 페이지"
echo "  - 프랑스어의 특별한 발음 규칙 페이지"
