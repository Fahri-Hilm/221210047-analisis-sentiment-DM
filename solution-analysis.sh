#!/bin/bash

echo "🎯 Analisis Masalah & Solusi Data CSV"
echo "===================================="
echo ""

# Get current data
STATS=$(curl -s http://localhost:3000/api/stats)
NEG_PERCENT=$(echo $STATS | jq -r '.negativePercent')
TOP_EMOTION=$(echo $STATS | jq -r '.topEmotions[0].name')
TOP_EMOTION_PERCENT=$(echo $STATS | jq -r '.topEmotions[0].percentage')

echo "📊 Masalah Saat Ini:"
echo "   • Sentimen Negatif: $NEG_PERCENT% (dominan)"
echo "   • Emosi Dominan: $TOP_EMOTION ($TOP_EMOTION_PERCENT%)"
echo "   • Inkonsistensi: Emosi positif dominan padahal sentimen negatif tinggi"
echo ""

echo "🔍 Penyebab Masalah:"
echo "   • Data CSV sudah di-preprocessing dengan labeling yang berbeda"
echo "   • football_emotion ≠ core_sentiment"
echo "   • neutral_observation (9,057) di-map ke Kebanggaan"
echo "   • Mayoritas komentar negatif di-label sebagai neutral_observation"
echo ""

echo "💡 Solusi yang Tersedia:"
echo ""
echo "1️⃣  BIARKAN SAJA (Gunakan Data Asli)"
echo "   ✅ Pro: Data otentik dari preprocessing"
echo "   ❌ Kon: Inkonsistensi visualisasi"
echo ""

echo "2️⃣  PERBAIKI MAPPING EMOSI"
echo "   ✅ Pro: Konsisten dengan sentimen"
echo "   ❌ Kon: Mengubah data asli"
echo ""

echo "3️⃣  HYBRID APPROACH"
echo "   ✅ Pro: Gunakan sentimen untuk override emosi"
echo "   ❌ Kon: Kompleksitas tambahan"
echo ""

echo "4️⃣  TAMPILKAN KEDUA DATA"
echo "   ✅ Pro: Transparansi data"
echo "   ❌ Kon: UI lebih kompleks"
echo ""

echo "🎯 Rekomendasi:"
echo "   Pilih solusi berdasarkan tujuan:"
echo "   • Jika untuk penelitian: BIARKAN SAJA (data asli)"
echo "   • Jika untuk user experience: PERBAIKI MAPPING"
echo "   • Jika untuk analisis mendalam: HYBRID APPROACH"
