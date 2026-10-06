#!/bin/bash
# Vocabulaire 섹션 mp3 일괄 생성 (156개)
# Usage: ./run_vocab_section_batch.sh [start_index] [end_index]
#   ./run_vocab_section_batch.sh           # 전체 156개
#   ./run_vocab_section_batch.sh 1 10      # 1~10번만 (테스트)

set -e
cd "$(dirname "$0")"

# scripts 폴더에서 vocab_*_NN.txt 형식의 섹션 스크립트만 (pattern: vocab_TOPIC_NN)
SCRIPTS=($(cd scripts && ls vocab_*_[0-9][0-9].txt 2>/dev/null | sed 's/\.txt$//' | sort))

total=${#SCRIPTS[@]}
START=${1:-1}
END=${2:-$total}

echo "▶ Vocabulaire 섹션 mp3 일괄 생성 ($START~$END / $total)"
echo ""

success=0
failed=0
for i in $(seq $((START-1)) $((END-1))); do
    if [ $i -ge $total ]; then break; fi
    name="${SCRIPTS[$i]}"
    idx=$((i+1))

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
    sleep 1
done

echo ""
echo "═════════════════════════════════════════"
echo "  완료: 성공 $success / 실패 $failed"
echo "═════════════════════════════════════════"
ls audio/vocab_*_[0-9][0-9].mp3 2>/dev/null | wc -l | xargs echo "  현재 섹션 mp3 파일 수:"
