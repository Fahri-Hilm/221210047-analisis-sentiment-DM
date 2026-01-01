#!/usr/bin/env python3
"""
Script untuk membersihkan semua referensi 'live' dari project
Karena sekarang project ini 100% static-only
"""

import os
import re
import glob

def clean_readme():
    """Bersihkan README.md dari referensi live"""
    readme_path = "README.md"
    
    with open(readme_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Hapus section Live Comments
    content = re.sub(r'### \*\*Live Comments\*\*.*?```\n\n', '', content, flags=re.DOTALL)
    
    # Hapus referensi live-comments API
    content = content.replace('GET /api/live-comments?videoId=VIDEO_ID&sentiment=true&filter=true', '')
    content = content.replace('curl "/api/live-comments?filter=false"', '')
    
    # Update konfigurasi
    content = content.replace('- **Rate Limiting**: N/A (no live API calls)', '- **Rate Limiting**: N/A (static data only)')
    
    # Hapus Live Demo placeholder
    content = content.replace('🚀 **Live Demo**: [Your Demo URL]', '🚀 **Static Dashboard**: Fully offline capable')
    
    with open(readme_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("✅ README.md cleaned")

def clean_markdown_files():
    """Bersihkan file markdown lainnya"""
    md_files = [
        "SMART_COMMENT_FILTER.md",
        "GEMINI_AI_INTEGRATION.md"
    ]
    
    for md_file in md_files:
        if os.path.exists(md_file):
            with open(md_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Ganti live dengan static
            content = content.replace('live-comments', 'static-analysis')
            content = content.replace('/api/live-comments', '/api/static-analysis')
            content = content.replace('Live Comments', 'Static Analysis')
            content = content.replace('live comments', 'static analysis')
            
            with open(md_file, 'w', encoding='utf-8') as f:
                f.write(content)
            
            print(f"✅ {md_file} cleaned")

def clean_dashboard_files():
    """Bersihkan file dashboard dari referensi live"""
    dashboard_files = glob.glob("dashboard-next/**/*.tsx", recursive=True) + \
                     glob.glob("dashboard-next/**/*.ts", recursive=True)
    
    for file_path in dashboard_files:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            original_content = content
            
            # Ganti referensi live
            content = content.replace('live-comments', 'static-analysis')
            content = content.replace('/api/live-comments', '/api/static-analysis')
            content = content.replace('LiveComments', 'StaticAnalysis')
            content = content.replace('liveComments', 'staticAnalysis')
            
            if content != original_content:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                print(f"✅ {file_path} cleaned")
                
        except Exception as e:
            print(f"⚠️  Error cleaning {file_path}: {e}")

def remove_live_api_endpoints():
    """Hapus endpoint API live yang tidak digunakan"""
    api_dir = "dashboard-next/app/api"
    live_dirs = [
        os.path.join(api_dir, "live-comments"),
        os.path.join(api_dir, "live"),
    ]
    
    for live_dir in live_dirs:
        if os.path.exists(live_dir):
            import shutil
            shutil.rmtree(live_dir)
            print(f"✅ Removed {live_dir}")

def update_env_files():
    """Update environment files"""
    env_files = [".env", ".env.production"]
    
    for env_file in env_files:
        if os.path.exists(env_file):
            with open(env_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Hapus atau comment API keys yang tidak diperlukan
            if "GEMINI_API_KEY" in content and not content.startswith("#"):
                content = "# GEMINI_API_KEY not needed for static-only mode\n" + content
            
            with open(env_file, 'w', encoding='utf-8') as f:
                f.write(content)
            
            print(f"✅ {env_file} updated")

def main():
    print("🧹 Membersihkan referensi 'live' dari project...")
    print("📁 Project sekarang 100% STATIC-ONLY")
    print()
    
    clean_readme()
    clean_markdown_files()
    clean_dashboard_files()
    remove_live_api_endpoints()
    update_env_files()
    
    print()
    print("✨ SELESAI! Project sudah bersih dari referensi live")
    print("🎯 Sekarang project ini benar-benar static-only")
    print()
    print("📋 Yang sudah dibersihkan:")
    print("   - README.md")
    print("   - File dokumentasi (.md)")
    print("   - File dashboard (.tsx/.ts)")
    print("   - API endpoints live")
    print("   - Environment files")

if __name__ == "__main__":
    main()
