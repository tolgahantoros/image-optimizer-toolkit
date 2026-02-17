"""
Fotoğraf Boyutu Küçültme Scripti
Çözünürlüğü bozmadan dosya boyutunu küçültür.
"""

import os
from pathlib import Path
from PIL import Image

# Ayarlar
INPUT_FOLDER = "input"  # Küçültülecek fotoğrafların bulunduğu klasör
OUTPUT_FOLDER = "output"  # Küçültülmüş fotoğrafların kaydedileceği klasör
JPEG_QUALITY = 85  # JPEG kalitesi (1-100, 85 genelde iyi bir denge)
PNG_COMPRESS_LEVEL = 6  # PNG sıkıştırma seviyesi (0-9)


def create_folders():
    """Input ve output klasörlerini oluşturur."""
    Path(INPUT_FOLDER).mkdir(exist_ok=True)
    Path(OUTPUT_FOLDER).mkdir(exist_ok=True)


def get_file_size_mb(file_path):
    """Dosya boyutunu MB cinsinden döndürür."""
    return os.path.getsize(file_path) / (1024 * 1024)


def compress_image(input_path, output_path):
    """
    Fotoğrafı çözünürlüğü bozmadan sıkıştırır.
    """
    img = Image.open(input_path)
    
    # EXIF verilerini koru (varsa)
    exif = img.info.get('exif', None)
    
    # Dosya uzantısını al
    ext = Path(input_path).suffix.lower()
    
    # Kaydetme ayarları
    save_kwargs = {}
    
    if ext in ['.jpg', '.jpeg']:
        # JPEG için optimize et
        save_kwargs = {
            'quality': JPEG_QUALITY,
            'optimize': True,
        }
        if exif:
            save_kwargs['exif'] = exif
            
    elif ext == '.png':
        # PNG için optimize et
        save_kwargs = {
            'optimize': True,
            'compress_level': PNG_COMPRESS_LEVEL,
        }
        
    elif ext == '.webp':
        # WebP için optimize et
        save_kwargs = {
            'quality': JPEG_QUALITY,
            'method': 6,  # En yavaş ama en iyi sıkıştırma
        }
    
    # RGB moduna çevir (JPEG için gerekli olabilir)
    if ext in ['.jpg', '.jpeg'] and img.mode in ('RGBA', 'P'):
        img = img.convert('RGB')
    
    # Kaydet
    img.save(output_path, **save_kwargs)
    img.close()


def compress_all_images():
    """Tüm fotoğrafları sıkıştırır."""
    create_folders()
    
    # Desteklenen formatlar
    supported_formats = {'.jpg', '.jpeg', '.png', '.webp'}
    
    # Input klasöründeki dosyaları bul
    input_files = [f for f in Path(INPUT_FOLDER).iterdir() 
                   if f.suffix.lower() in supported_formats]
    
    if not input_files:
        print(f"❌ '{INPUT_FOLDER}' klasöründe fotoğraf bulunamadı!")
        print(f"   Lütfen fotoğraflarınızı '{INPUT_FOLDER}' klasörüne koyun.")
        return
    
    print(f"📸 {len(input_files)} fotoğraf bulundu.\n")
    print("-" * 60)
    
    total_original = 0
    total_compressed = 0
    
    for input_path in input_files:
        output_path = Path(OUTPUT_FOLDER) / input_path.name
        
        # Orijinal boyut
        original_size = get_file_size_mb(input_path)
        total_original += original_size
        
        # Sıkıştır
        try:
            compress_image(input_path, output_path)
            
            # Yeni boyut
            compressed_size = get_file_size_mb(output_path)
            total_compressed += compressed_size
            
            # Kazanç yüzdesi
            reduction = ((original_size - compressed_size) / original_size) * 100
            
            print(f"✅ {input_path.name}")
            print(f"   {original_size:.2f} MB → {compressed_size:.2f} MB ({reduction:.1f}% küçüldü)")
            
        except Exception as e:
            print(f"❌ {input_path.name} - Hata: {e}")
    
    print("-" * 60)
    total_reduction = ((total_original - total_compressed) / total_original) * 100 if total_original > 0 else 0
    print(f"\n📊 TOPLAM:")
    print(f"   Orijinal: {total_original:.2f} MB")
    print(f"   Sıkıştırılmış: {total_compressed:.2f} MB")
    print(f"   Kazanç: {total_original - total_compressed:.2f} MB ({total_reduction:.1f}%)")
    print(f"\n✨ Sıkıştırılmış fotoğraflar '{OUTPUT_FOLDER}' klasörüne kaydedildi.")


if __name__ == "__main__":
    print("=" * 60)
    print("       FOTOĞRAF BOYUTU KÜÇÜLTME ARACI")
    print("=" * 60)
    print()
    compress_all_images()
