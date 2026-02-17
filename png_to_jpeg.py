"""
PNG to JPEG Converter
PNG dosyalarını JPEG formatına dönüştürür.
"""

from PIL import Image
import os
import sys


def convert_png_to_jpeg(input_path, output_path=None, quality=95):
    """
    Tek bir PNG dosyasını JPEG'e dönüştürür.
    
    Args:
        input_path: PNG dosyasının yolu
        output_path: Çıktı JPEG dosyasının yolu (opsiyonel)
        quality: JPEG kalitesi (1-100, varsayılan 95)
    """
    if output_path is None:
        output_path = os.path.splitext(input_path)[0] + '.jpg'
    
    # PNG dosyasını aç
    with Image.open(input_path) as img:
        # PNG'de şeffaflık (alpha) varsa, beyaz arka plana dönüştür
        if img.mode in ('RGBA', 'LA', 'P'):
            # Beyaz arka plan oluştur
            background = Image.new('RGB', img.size, (255, 255, 255))
            if img.mode == 'P':
                img = img.convert('RGBA')
            background.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
            img = background
        elif img.mode != 'RGB':
            img = img.convert('RGB')
        
        # JPEG olarak kaydet
        img.save(output_path, 'JPEG', quality=quality)
        print(f"✓ Dönüştürüldü: {input_path} -> {output_path}")
    
    return output_path


def convert_folder(folder_path, output_folder=None, quality=95):
    """
    Bir klasördeki tüm PNG dosyalarını JPEG'e dönüştürür.
    
    Args:
        folder_path: PNG dosyalarının bulunduğu klasör
        output_folder: Çıktı klasörü (opsiyonel, varsayılan aynı klasör)
        quality: JPEG kalitesi (1-100)
    """
    if output_folder is None:
        output_folder = folder_path
    
    # Çıktı klasörünü oluştur
    os.makedirs(output_folder, exist_ok=True)
    
    converted_count = 0
    
    for filename in os.listdir(folder_path):
        if filename.lower().endswith('.png'):
            input_path = os.path.join(folder_path, filename)
            output_filename = os.path.splitext(filename)[0] + '.jpg'
            output_path = os.path.join(output_folder, output_filename)
            
            try:
                convert_png_to_jpeg(input_path, output_path, quality)
                converted_count += 1
            except Exception as e:
                print(f"✗ Hata ({filename}): {e}")
    
    print(f"\nToplam {converted_count} dosya dönüştürüldü.")
    return converted_count


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Kullanım:")
        print("  Tek dosya:  python png_to_jpeg.py dosya.png")
        print("  Klasör:     python png_to_jpeg.py klasor_yolu")
        print("  Kalite:     python png_to_jpeg.py dosya.png --quality 90")
        sys.exit(1)
    
    path = sys.argv[1]
    quality = 95
    
    # Kalite parametresini kontrol et
    if "--quality" in sys.argv:
        idx = sys.argv.index("--quality")
        if idx + 1 < len(sys.argv):
            quality = int(sys.argv[idx + 1])
    
    if os.path.isfile(path):
        # Tek dosya dönüştür
        convert_png_to_jpeg(path, quality=quality)
    elif os.path.isdir(path):
        # Klasördeki tüm PNG'leri dönüştür
        convert_folder(path, quality=quality)
    else:
        print(f"Hata: '{path}' bulunamadı!")
        sys.exit(1)
