"""
Fotoğrafların oryantasyonlarını kontrol eder
"""

from PIL import Image
from pathlib import Path
import sys

def check_orientations(folder_path):
    """Klasördeki fotoğrafların oryantasyonlarını analiz eder."""
    
    folder = Path(folder_path)
    supported_formats = {'.jpg', '.jpeg', '.png', '.webp'}
    
    # Tüm görüntüleri bul
    image_files = [f for f in folder.rglob('*') 
                   if f.is_file() and f.suffix.lower() in supported_formats]
    
    if not image_files:
        print("Görüntü bulunamadı!")
        return
    
    landscape = []  # Yatay (genişlik > yükseklik)
    portrait = []   # Dikey (yükseklik > genişlik)
    square = []     # Kare (eşit)
    errors = []
    
    print(f"📊 {len(image_files)} görüntü analiz ediliyor...\n")
    
    for img_path in image_files:
        try:
            with Image.open(img_path) as img:
                width, height = img.size
                
                if width > height:
                    landscape.append((img_path.name, width, height))
                elif height > width:
                    portrait.append((img_path.name, width, height))
                else:
                    square.append((img_path.name, width, height))
        except Exception as e:
            errors.append((img_path.name, str(e)))
    
    # Sonuçları göster
    print("=" * 70)
    print(f"🖼️  YATAY (Landscape): {len(landscape)} adet")
    print(f"📱 DİKEY (Portrait):   {len(portrait)} adet")
    print(f"⬛ KARE (Square):      {len(square)} adet")
    if errors:
        print(f"❌ HATA:               {len(errors)} adet")
    print("=" * 70)
    
    # Oran hesapla
    total = len(landscape) + len(portrait) + len(square)
    if total > 0:
        print(f"\n📈 Yüzdelik Dağılım:")
        print(f"   Yatay:  %{(len(landscape)/total)*100:.1f}")
        print(f"   Dikey:  %{(len(portrait)/total)*100:.1f}")
        print(f"   Kare:   %{(len(square)/total)*100:.1f}")
    
    # Örnek göster
    if landscape:
        print(f"\n🔍 Örnek Yatay Fotoğraflar (ilk 5):")
        for name, w, h in landscape[:5]:
            print(f"   {name} - {w}x{h}")
    
    if portrait:
        print(f"\n🔍 Örnek Dikey Fotoğraflar (ilk 5):")
        for name, w, h in portrait[:5]:
            print(f"   {name} - {w}x{h}")
    
    if square:
        print(f"\n🔍 Örnek Kare Fotoğraflar (ilk 5):")
        for name, w, h in square[:5]:
            print(f"   {name} - {w}x{h}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Kullanım: python check_orientations.py <klasör_yolu>")
        sys.exit(1)
    
    folder_path = sys.argv[1]
    check_orientations(folder_path)
