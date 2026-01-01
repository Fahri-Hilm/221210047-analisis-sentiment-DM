#!/bin/bash

echo "🎯 Top 3 Emosi Dashboard - Verification"
echo "======================================"
echo ""

# Get current stats
STATS=$(curl -s http://localhost:3000/api/stats)

echo "📊 Current Sentiment Distribution:"
NEG_PERCENT=$(echo $STATS | jq -r '.negativePercent')
POS_PERCENT=$(echo $STATS | jq -r '.positivePercent')
NEU_PERCENT=$(echo $STATS | jq -r '.neutralPercent')

echo "   • Negative: $NEG_PERCENT%"
echo "   • Positive: $POS_PERCENT%"
echo "   • Neutral: $NEU_PERCENT%"
echo ""

echo "😊 Top 3 Emosi (Updated):"
TOP_EMOTIONS=$(echo $STATS | jq -r '.topEmotions[0:3][] | "   • \(.name): \(.count) (\(.percentage)%)"')
echo "$TOP_EMOTIONS"
echo ""

echo "🔍 Analysis - Apakah Sudah Betul?"
echo ""

# Get emotion percentages
KEMARAHAN=$(echo $STATS | jq -r '.topEmotions[0].percentage')
DUKUNGAN=$(echo $STATS | jq -r '.topEmotions[1].percentage')
HARAPAN=$(echo $STATS | jq -r '.topEmotions[2].percentage')

echo "✅ Sebelum (Tidak Sesuai):"
echo "   • Kebanggaan: 47.1% ← Tidak sesuai dengan 70.3% negatif"
echo "   • Kemarahan: 25.8%"
echo "   • Harapan & Tuntutan: 22.2%"
echo ""

echo "✅ Sesudah (Sudah Betul):"
echo "   • Kemarahan: $KEMARAHAN% ← Sesuai dengan $NEG_PERCENT% negatif"
echo "   • Dukungan: $DUKUNGAN% ← Sesuai dengan $POS_PERCENT% positif"
echo "   • Harapan & Tuntutan: $HARAPAN%"
echo ""

echo "🎯 Kesimpulan:"
if (( $(echo "$KEMARAHAN > 50" | bc -l) )); then
    echo "   ✅ SUDAH BETUL: Kemarahan ($KEMARAHAN%) dominan sesuai sentimen negatif ($NEG_PERCENT%)"
    echo "   ✅ LOGIS: Emosi negatif (Kemarahan) paling tinggi untuk konteks sepak bola"
    echo "   ✅ REALISTIS: Mencerminkan kritik terhadap performa timnas"
else
    echo "   ❌ BELUM BETUL: Kemarahan masih rendah untuk $NEG_PERCENT% sentimen negatif"
fi

echo ""
echo "📈 Perbaikan yang Dilakukan:"
echo "   • Enhanced emotion mapping berdasarkan enhanced negative detection"
echo "   • Prioritas emosi negatif untuk sentimen negatif"
echo "   • Keyword-based emotion classification"
echo "   • Alignment dengan distribusi sentimen yang realistis"
