#!/bin/bash

echo "🔍 Debugging Modal Issue"
echo "======================="
echo ""

echo "1. Testing API directly:"
curl -s "http://localhost:3000/api/comments-by-emotion?emotion=Kemarahan&limit=2" | jq '.emotion, .total, .comments | length'
echo ""

echo "2. Checking dashboard page:"
DASHBOARD_CONTENT=$(curl -s http://localhost:3000)
if echo "$DASHBOARD_CONTENT" | grep -q "EmotionCommentsModal"; then
    echo "   ✅ Modal component found in page"
else
    echo "   ❌ Modal component NOT found in page"
fi

if echo "$DASHBOARD_CONTENT" | grep -q "Klik untuk lihat"; then
    echo "   ✅ Clickable text found"
else
    echo "   ❌ Clickable text NOT found"
fi
echo ""

echo "3. Browser console instructions:"
echo "   • Buka http://localhost:3000"
echo "   • Tekan F12 untuk buka Developer Tools"
echo "   • Klik tab Console"
echo "   • Klik salah satu emosi (Kemarahan, Kebanggaan, dll)"
echo "   • Lihat apakah ada log 'Emotion clicked:' dan 'Fetching comments for emotion:'"
echo ""

echo "4. Manual test:"
echo "   • Klik emosi 'Kemarahan (54.8%)' di dashboard"
echo "   • Modal seharusnya muncul dengan data komentar"
echo "   • Jika tidak muncul, cek console browser untuk error"
