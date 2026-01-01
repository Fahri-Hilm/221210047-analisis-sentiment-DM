#!/bin/bash

echo "🔧 Quick Fix - Testing Emotion Click"
echo "==================================="
echo ""

echo "✅ Status Check:"
echo "   • API: $(curl -s "http://localhost:3000/api/comments-by-emotion?emotion=Kemarahan&limit=1" | jq -r '.total') komentar tersedia"
echo "   • Dashboard: $(curl -s http://localhost:3000 | grep -o "Dashboard Overview" | head -1) ✅"
echo ""

echo "📋 Instruksi Manual Test:"
echo ""
echo "1. Buka browser ke: http://localhost:3000"
echo "2. Scroll ke bagian 'Top 3 Emosi'"
echo "3. Klik pada salah satu emosi (contoh: Kemarahan 54.8%)"
echo "4. Seharusnya muncul alert popup dengan daftar komentar"
echo ""

echo "🔍 Jika tidak berfungsi:"
echo "   • Tekan F12 di browser"
echo "   • Klik tab Console"
echo "   • Klik emosi lagi"
echo "   • Lihat apakah ada error atau log 'Emotion clicked:'"
echo ""

echo "📊 Test API langsung:"
echo "   curl 'http://localhost:3000/api/comments-by-emotion?emotion=Kemarahan&limit=3'"
echo ""

echo "🎯 Expected Result:"
echo "   Alert popup menampilkan 5 komentar teratas untuk emosi yang diklik"
