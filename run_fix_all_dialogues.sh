#!/usr/bin/env bash
# 음량 정규화 패치 적용 — 41개 dialogue MP3 일괄 재생성 + 임베드
# 사용법: bash run_fix_all_dialogues.sh
# 소요: 약 15~20분 (TTS 41 + 임베드 42)

set -e
cd "$(dirname "$0")"

echo "🎙️  1/4  41개 MP3 재생성 (패치 적용된 generate_audio.py)..."
echo "   → peak 정규화로 인터-클립 음량 균등화"
python3 generate_audio.py \
  dialogue_supermarche_01_liste \
  dialogue_supermarche_03_caisse \
  dialogue_bonjour_01_premiere dialogue_bonjour_02_personnel dialogue_bonjour_03_contacts \
  dialogue_telephone_01_salutation dialogue_telephone_02_weekend dialogue_telephone_03_plan \
  dialogue_demenagement_01_arrivee dialogue_demenagement_02_organiser dialogue_demenagement_03_pause \
  dialogue_anniversaire_01_preparer dialogue_anniversaire_02_pendant dialogue_anniversaire_03_lendemain \
  dialogue_voyage_01_idee dialogue_voyage_02_itineraire dialogue_voyage_03_budget \
  dialogue_pluvieuse_01_meteo dialogue_pluvieuse_02_scene dialogue_pluvieuse_03_fin \
  dialogue_service_01_porte dialogue_service_02_demande dialogue_service_03_remerciement \
  dialogue_pharmacie_01_symptomes dialogue_pharmacie_02_conseil dialogue_pharmacie_03_caisse \
  dialogue_film_01_sortie dialogue_film_02_debat dialogue_film_03_recommandation \
  dialogue_augmentation_01_meeting dialogue_augmentation_02_argument dialogue_augmentation_03_reponse \
  dialogue_ecologie_01_constat dialogue_ecologie_02_solution dialogue_ecologie_03_responsabilite \
  dialogue_malentendu_01_aborder dialogue_malentendu_02_echange dialogue_malentendu_03_accord \
  dialogue_entretien_01_plan dialogue_entretien_02_simulation dialogue_entretien_03_conseils

echo ""
echo "💾 2/4  락 파일 정리 + 커밋..."
rm -f .git/index.lock
git add audio/ generate_audio.py
git commit -m "fix: 인터-클립 음량 정규화 (peak -3dB) + 41개 dialogue MP3 재생성"

echo ""
echo "🚀 3/4  GitHub 푸시..."
git push

echo ""
echo "🔗 4/4  Notion 42개 오디오 블록 재임베드 (delete + insert)..."
python3 notion_embed.py \
  dialogue_supermarche_01_liste dialogue_supermarche_02_magasin dialogue_supermarche_03_caisse \
  dialogue_bonjour_01_premiere dialogue_bonjour_02_personnel dialogue_bonjour_03_contacts \
  dialogue_telephone_01_salutation dialogue_telephone_02_weekend dialogue_telephone_03_plan \
  dialogue_demenagement_01_arrivee dialogue_demenagement_02_organiser dialogue_demenagement_03_pause \
  dialogue_anniversaire_01_preparer dialogue_anniversaire_02_pendant dialogue_anniversaire_03_lendemain \
  dialogue_voyage_01_idee dialogue_voyage_02_itineraire dialogue_voyage_03_budget \
  dialogue_pluvieuse_01_meteo dialogue_pluvieuse_02_scene dialogue_pluvieuse_03_fin \
  dialogue_service_01_porte dialogue_service_02_demande dialogue_service_03_remerciement \
  dialogue_pharmacie_01_symptomes dialogue_pharmacie_02_conseil dialogue_pharmacie_03_caisse \
  dialogue_film_01_sortie dialogue_film_02_debat dialogue_film_03_recommandation \
  dialogue_augmentation_01_meeting dialogue_augmentation_02_argument dialogue_augmentation_03_reponse \
  dialogue_ecologie_01_constat dialogue_ecologie_02_solution dialogue_ecologie_03_responsabilite \
  dialogue_malentendu_01_aborder dialogue_malentendu_02_echange dialogue_malentendu_03_accord \
  dialogue_entretien_01_plan dialogue_entretien_02_simulation dialogue_entretien_03_conseils

echo ""
echo "✅ 완료. 14개 회화 페이지 새로고침해서 음질 검증."
