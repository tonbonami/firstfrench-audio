#!/bin/bash
# Vocabulaire mp3 일괄 생성 (30개)
# Usage: ./run_vocab_batch.sh [start_index] [end_index]
#   ./run_vocab_batch.sh           # 전체 30개
#   ./run_vocab_batch.sh 1 5       # 1~5번만 (테스트)
#   ./run_vocab_batch.sh 6         # 6번부터 끝까지

set -e
cd "$(dirname "$0")"

START=${1:-1}
END=${2:-30}

# 30개 vocab 스크립트 정렬된 목록
SCRIPTS=(
    vocab_jours
    vocab_profession
    vocab_bureau
    vocab_vetements
    vocab_couleurs
    vocab_corps
    vocab_nourriture
    vocab_famille
    vocab_maison
    vocab_transports
    vocab_meteo
    vocab_emotions
    vocab_voyage
    vocab_ecole
    vocab_animaux
    vocab_ville
    vocab_achats
    vocab_loisirs
    vocab_caractere
    vocab_sante
    vocab_nombres
    vocab_heure
    vocab_nature
    vocab_pays
    vocab_technologie
    vocab_cuisine
    vocab_verbes
    vocab_adjectifs
    vocab_travail
    vocab_expressions
)

total=${#SCRIPTS[@]}
echo "▶ Vocabulaire 일괄 생성 ($START~$END / $total)"
echo ""

success=0
failed=0
for i in $(seq $((START-1)) $((END-1))); do
    if [ $i -ge $total ]; then break; fi
    name="${SCRIPTS[$i]}"
    idx=$((i+1))

    # 이미 생성된 파일은 스킵
    if [ -f "audio/${name}.mp3" ]; then
        echo "  [$idx/$total] $name — 이미 있음, 스킵"
        continue
    fi

    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "  [$idx/$total] $name 생성 시작"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

    if python3 generate_audio.py "$name"; then
        success=$((success+1))
        echo "  ✓ $name 완료"
    else
        failed=$((failed+1))
        echo "  ✗ $name 실패"
    fi
    echo ""
    sleep 1   # API rate limit 방지
done

echo ""
echo "═════════════════════════════════════════"
echo "  완료: 성공 $success / 실패 $failed"
echo "═════════════════════════════════════════"
ls -la audio/vocab_*.mp3 2>/dev/null | wc -l | xargs echo "  현재 vocab mp3 파일 수:"
