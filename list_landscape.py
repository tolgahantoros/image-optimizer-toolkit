"""
Yatay fotoğrafların klasör bilgilerini kaydeder
"""

from PIL import Image
from pathlib import Path
import sys

def list_landscape_images(folder_path, output_file="yatay_fotograflar.txt"):
    """Yatay fotoğrafları bulur ve dosyaya yazar."""
    
    folder = Path(folder_path)
    supported_formats = {'.jpg', '.jpeg', '.png', '.webp'}
    
    # Tüm görüntüleri bul
    image_files = [f for f in folder.rglob('*') 
                   if f.is_file() and f.suffix.lower() in supported_formats]
    
    if not image_files:
        print("Görüntü bulunamadı!")
        return
    
    landscape = []
    
    print(f"📊 {len(image_files)} görüntü taranıyor...\n")
    
    for img_path in image_files:
        try:
            with Image.open(img_path) as img:
                width, height = img.size
                
                if width > height:
                    # Tam yolu kaydet
                    landscape.append(str(img_path))
        except Exception as e:
            pass
    
    # Dosyaya yaz
    output_path = Path(output_file)
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write("=" * 80 + "\n")
        f.write(f"YATAY (LANDSCAPE) FOTOĞRAFLAR LİSTESİ\n")
        f.write(f"Toplam: {len(landscape)} adet\n")
        f.write(f"Tarih: {Path(__file__).name}\n")
        f.write("=" * 80 + "\n\n")
        
        # Klasöre göre grupla
        from collections import defaultdict
        by_folder = defaultdict(list)
        
        for img_path in landscape:
            folder_name = str(Path(img_path).parent)
            by_folder[folder_name].append(Path(img_path).name)
        
        f.write(f"📁 KLASÖR BAZLI LİSTE ({len(by_folder)} klasör)\n")
        f.write("-" * 80 + "\n\n")
        
        for folder_name in sorted(by_folder.keys()):
            files = by_folder[folder_name]
            f.write(f"📂 {folder_name}\n")
            f.write(f"   ({len(files)} adet yatay fotoğraf)\n\n")
            for file in sorted(files):
                f.write(f"   • {file}\n")
            f.write("\n")
        
        f.write("\n" + "=" * 80 + "\n")
        f.write("DETAYLI LİSTE (Tam Yollar)\n")
        f.write("=" * 80 + "\n\n")
        
        for img_path in sorted(landscape):
            f.write(f"{img_path}\n")
    
    print(f"✅ {len(landscape)} yatay fotoğraf bulundu!")
    print(f"📄 Sonuçlar kaydedildi: {output_path.absolute()}")
    print(f"\n📁 {len(by_folder)} farklı klasörde yatay fotoğraf var:")
    
    for folder_name in sorted(by_folder.keys())[:10]:
        count = len(by_folder[folder_name])
        print(f"   • {folder_name}: {count} adet")
    
    if len(by_folder) > 10:
        print(f"   ... ve {len(by_folder) - 10} klasör daha")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Kullanım: python list_landscape.py <klasör_yolu> [çıktı_dosyası]")
        sys.exit(1)
    
    folder_path = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else "yatay_fotograflar.txt"
    
    list_landscape_images(folder_path, output_file)
