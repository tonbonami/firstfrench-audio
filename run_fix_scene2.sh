#!/usr/bin/env bash
# Scene 2 음질 개선: "Merci beaucoup !" → "Merci beaucoup, monsieur !"
# 사용법:
#   bash run_fix_scene2.sh

set -e
cd "$(dirname "$0")"

echo "🧹 1/4  락 파일 정리..."
rm -f .git/index.lock

echo "📝 2/4  변경 사항 스테이징..."
git add scripts/dialogue_supermarche_02_magasin.txt audio/dialogue_supermarche_02_magasin.mp3

echo "💾 3/4  커밋 + 푸시..."
git commit -m "fix(dialogue): Scene 2 Sophie 'Merci beaucoup !' 음질 개선 (monsieur 추가)"
git push

echo ""
echo "🔗 4/4  Scene 2만 재임베드..."
python3 notion_embed.py dialogue_supermarche_02_magasin

echo ""
echo "✅ 완료. 노션에서 Scene 2 다시 들어보고 비교해줘."
