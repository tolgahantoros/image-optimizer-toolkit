"""
Belirli bir klasördeki fotoğrafları sıkıştırır.
"""

import os
from pathlib import Path
from PIL import Image
import tempfile
import shutil


def get_file_size_mb(file_path):
    """Dosya boyutunu MB cinsinden döndürür."""
    return os.path.getsize(file_path) / (1024 * 1024)


def compress_image(input_path, output_path, jpeg_quality=85, png_level=6):
    """
    Fotoğrafı çözünürlüğü bozmadan sıkıştırır.
    """
    img = None
    try:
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
                'quality': jpeg_quality,
                'optimize': True,
            }
            if exif:
                save_kwargs['exif'] = exif
            if img.mode in ('RGBA', 'P'):
                img = img.convert('RGB')
                
        elif ext == '.png':
            # PNG için optimize et - daha düşük seviye kullan
            save_kwargs = {
                'optimize': True,
                'compress_level': min(png_level, 4),  # Maksimum 4, daha güvenli
            }
            
        elif ext == '.webp':
            # WebP için optimize et
            save_kwargs = {
                'quality': jpeg_quality,
                'method': 4,  # Daha hızlı ve güvenli
            }
        
        # Kaydet
        img.save(output_path, **save_kwargs)
        
    finally:
        if img:
            img.close()


def compress_folder(folder_path, jpeg_quality=85, png_level=6):
    """Klasördeki ve alt klasörlerdeki tüm fotoğrafları sıkıştırır (orijinal dosyaların üzerine yazar)."""
    
    # Desteklenen formatlar
    supported_formats = {'.jpg', '.jpeg', '.png', '.webp'}
    
    # Klasördeki dosyaları bul
    folder = Path(folder_path)
    if not folder.exists():
        print(f"❌ Klasör bulunamadı: {folder_path}")
        return
    
    # Recursive olarak tüm dosyaları bul
    image_files = [f for f in folder.rglob('*') 
                   if f.is_file() and f.suffix.lower() in supported_formats]
    
    if not image_files:
        print(f"❌ '{folder_path}' klasöründe desteklenen fotoğraf bulunamadı!")
        print(f"   Desteklenen formatlar: {', '.join(supported_formats)}")
        return
    
    print(f"📸 {len(image_files)} fotoğraf bulundu.\n")
    print("-" * 70)
    
    total_original = 0
    total_compressed = 0
    processed = 0
    skipped = 0
    
    for img_path in image_files:
        try:
            # Orijinal boyut
            original_size = get_file_size_mb(img_path)
            total_original += original_size
            
            # Geçici dosyaya sıkıştır
            temp_fd, temp_path = tempfile.mkstemp(suffix=img_path.suffix)
            os.close(temp_fd)
            
            try:
                compress_image(img_path, temp_path, jpeg_quality, png_level)
                
                compressed_size = get_file_size_mb(temp_path)
                
                # Sadece küçüldüyse değiştir
                if compressed_size < original_size:
                    shutil.move(temp_path, img_path)
                    total_compressed += compressed_size
                    reduction = ((original_size - compressed_size) / original_size) * 100
                    print(f"✅ {img_path.name}")
                    print(f"   {original_size:.2f} MB → {compressed_size:.2f} MB ({reduction:.1f}% küçüldü)")
                else:
                    os.remove(temp_path)
                    total_compressed += original_size
                    print(f"⚪ {img_path.name}")
                    print(f"   {original_size:.2f} MB (zaten optimize, değişmedi)")
                
                processed += 1
                
            except Exception as e:
                # Geçici dosyayı sil
                if os.path.exists(temp_path):
                    os.remove(temp_path)
                # Orijinal dosyayı koru
                total_compressed += original_size
                skipped += 1
                print(f"⚠️  {img_path.name}")
                print(f"   Atlandı: {str(e)[:60]}")
            
        except Exception as e:
            skipped += 1
            print(f"❌ {img_path.name} - Okunamadı: {str(e)[:60]}")
            if 'original_size' in dir():
                total_compressed += original_size
    
    print("-" * 70)
    total_saved = total_original - total_compressed
    total_reduction = (total_saved / total_original) * 100 if total_original > 0 else 0
    print(f"\n📊 TOPLAM SONUÇ:")
    print(f"   İşlenen dosya: {processed} adet")
    if skipped > 0:
        print(f"   Atlanan dosya: {skipped} adet")
    print(f"   Orijinal toplam: {total_original:.2f} MB")
    print(f"   Sıkıştırılmış: {total_compressed:.2f} MB")
    print(f"   Kazanç: {total_saved:.2f} MB (%{total_reduction:.1f} küçüldü)")
    print(f"\n✨ İşlem tamamlandı!")


if __name__ == "__main__":
    import sys
    
    print("=" * 70)
    print("       FOTOĞRAF BOYUTU KÜÇÜLTME ARACI")
    print("=" * 70)
    print()
    
    if len(sys.argv) > 1:
        folder_path = sys.argv[1]
    else:
        folder_path = input("Klasör yolu: ")
    
    # JPEG kalitesi
    jpeg_quality = 85
    if len(sys.argv) > 2:
        jpeg_quality = int(sys.argv[2])
    
    # PNG sıkıştırma seviyesi
    png_level = 6
    if len(sys.argv) > 3:
        png_level = int(sys.argv[3])
    
    print(f"📁 Klasör: {folder_path}")
    print(f"⚙️  JPEG Kalitesi: {jpeg_quality}%")
    print(f"⚙️  PNG Sıkıştırma: Seviye {png_level}\n")
    
    compress_folder(folder_path, jpeg_quality, png_level)
