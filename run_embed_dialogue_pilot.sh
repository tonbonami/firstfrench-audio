#!/usr/bin/env bash
# A 파일럿: Au supermarché 회화 페이지 다중 음성 임베드
# 사용법:
#   bash run_embed_dialogue_pilot.sh

set -e
cd "$(dirname "$0")"

echo "🧹 1/4  락 파일 정리..."
rm -f .git/index.lock

echo "📝 2/4  변경 사항 스테이징..."
git add scripts/dialogue_supermarche_*.txt audio/dialogue_supermarche_*.mp3 generate_audio.py page_map.json

echo "💾 3/4  커밋 + 푸시..."
git commit -m "feat: 다중 음성 TTS + 회화 파일럿 (Au supermarché 3씬)"
git push

echo ""
echo "🔗 4/4  Notion 임베드 (3씬)..."
python3 notion_embed.py \
  dialogue_supermarche_01_liste \
  dialogue_supermarche_02_magasin \
  dialogue_supermarche_03_caisse

echo ""
echo "✅ 파일럿 완료. 페이지에서 확인:"
echo "  https://www.notion.so/34ab1658e7ec810b9c55f0a60ec862a3"
echo ""
echo "  검증 포인트:"
echo "  - Sophie (밝은 여성) vs Lucas (활기찬 남성) 톤 구분"
echo "  - Scene 2 직원 (조금 나이 있는 남성) 톤 차이"
echo "  - 각 씬 H2 직후에 오디오 블록 자동 삽입"
