"""
Kıyafet Fotoğraflarını Renge Göre Yeniden Organize Et
Açı bazlı klasörlerden renk bazlı klasörlere dönüştürür.
"""

import os
import shutil
from pathlib import Path
import re


def extract_color_from_filename(filename):
    """
    Dosya isminden renk bilgisini çıkarır.
    
    Desteklenen formatlar:
    - dosya_siyah_on.jpg
    - siyah_on.jpg
    - on_siyah.jpg
    
    Returns:
        str: Renk ismi veya None
    """
    # Dosya ismini küçük harfe çevir ve uzantıyı kaldır
    name = Path(filename).stem.lower()
    
    # Yaygın renk isimleri (Türkçe ve İngilizce)
    colors = [
        'siyah', 'beyaz', 'haki', 'gri', 'lacivert', 'mavi', 'kirmizi', 'kırmızı',
        'yesil', 'yeşil', 'sari', 'sarı', 'turuncu', 'mor', 'pembe', 'kahverengi',
        'bordo', 'vizon', 'bej', 'ekru', 'fusya', 'füşya', 'indigo', 'hardal',
        'black', 'white', 'grey', 'gray', 'navy', 'blue', 'red', 'green',
        'yellow', 'orange', 'purple', 'pink', 'brown', 'beige', 'maroon'
    ]
    
    # Dosya isminde renk ara
    for color in colors:
        if color in name:
            # Normalize et (Türkçe karakterleri düzelt)
            color_normalized = color.replace('ı', 'i').replace('ş', 's').replace('ü', 'u').replace('ö', 'o').replace('ç', 'c').replace('ğ', 'g')
            return color_normalized
    
    return None


def get_all_images(folder_path):
    """Klasördeki tüm görüntü dosyalarını döndürür."""
    image_extensions = {'.jpg', '.jpeg', '.png', '.webp', '.bmp', '.gif'}
    images = []
    
    for file in os.listdir(folder_path):
        if Path(file).suffix.lower() in image_extensions:
            images.append(file)
    
    return images


def reorganize_clothing_folder(clothing_folder_path, dry_run=False, output_folder=None):
    """
    Bir kıyafet klasörünü açı bazlı yapıdan renk bazlı yapıya dönüştürür.
    
    Args:
        clothing_folder_path: Kıyafet klasörünün yolu
        dry_run: True ise sadece ne yapılacağını gösterir, dosyaları kopyalamaz
        output_folder: Çıktı klasörü (None ise aynı klasörde işlem yapar)
    
    Returns:
        dict: İstatistikler (kaç dosya işlendi, kaç renk bulundu, vb.)
    """
    clothing_path = Path(clothing_folder_path)
    clothing_name = clothing_path.name
    
    print(f"\n{'='*60}")
    print(f"İşleniyor: {clothing_name}")
    print(f"{'='*60}")
    
    # Açı klasörlerini bul (on, arka, sag, sol, capraz vb.)
    angle_folders = []
    has_direct_images = False
    
    for item in clothing_path.iterdir():
        if item.is_dir():
            angle_folders.append(item)
        elif item.is_file() and item.suffix.lower() in {'.jpg', '.jpeg', '.png', '.webp', '.bmp', '.gif'}:
            has_direct_images = True
    
    # DURUM 1: Hiç açı klasörü yok, sadece direkt fotoğraflar var
    if has_direct_images and not angle_folders:
        return handle_direct_images_folder(clothing_folder_path, dry_run=dry_run, output_folder=output_folder)
    
    # DURUM 2: Açı klasörleri var AMA hepsi boş, fotoğraflar üst klasörde
    if angle_folders and has_direct_images:
        # Açı klasörlerinde fotoğraf var mı kontrol et
        total_images_in_angles = 0
        for angle_folder in angle_folders:
            images = get_all_images(angle_folder)
            total_images_in_angles += len(images)
        
        # Açı klasörleri boşsa, üst klasördeki fotoğrafları kullan
        if total_images_in_angles == 0:
            print(f"⚠️  Açı klasörleri boş, üst klasördeki fotoğraflar kullanılacak")
            return handle_direct_images_folder(clothing_folder_path, dry_run=dry_run, output_folder=output_folder)
    
    if not angle_folders:
        print(f"⏭️  Atlaniyor (açı klasörü yok): {clothing_path}")
        return {'processed': 0, 'colors': 0, 'errors': 0}
    
    print(f"📁 Bulunan açı klasörleri: {', '.join([f.name for f in angle_folders])}")
    
    # Renk ve açı bazlı dosya haritası oluştur
    color_angle_map = {}  # {color: {angle: [files]}}
    
    # Her açı klasörünü tara
    for angle_folder in angle_folders:
        angle_name = angle_folder.name
        images = get_all_images(angle_folder)
        
        print(f"\n📷 '{angle_name}' klasöründe {len(images)} fotoğraf bulundu")
        
        for image_file in images:
            # Rengi çıkar
            color = extract_color_from_filename(image_file)
            
            if color:
                print(f"  ✓ {image_file} → Renk: {color}")
                
                # Renk ilk kez görülüyorsa ekle
                if color not in color_angle_map:
                    color_angle_map[color] = {}
                
                # Açı ilk kez görülüyorsa ekle
                if angle_name not in color_angle_map[color]:
                    color_angle_map[color][angle_name] = []
                
                # Dosyayı ekle
                color_angle_map[color][angle_name].append({
                    'original_path': angle_folder / image_file,
                    'filename': image_file
                })
            else:
                print(f"  ⚠️  {image_file} → Renk tespit edilemedi")
    
    # İstatistikler
    total_colors = len(color_angle_map)
    total_files = sum(len(angles[angle]) for color, angles in color_angle_map.items() for angle in angles)
    
    print(f"\n{'='*60}")
    print(f"📊 ÖZET: {total_colors} renk, {total_files} fotoğraf bulundu")
    print(f"{'='*60}")
    
    if not color_angle_map:
        # Renk tespit edilemedi - kıyafet adıyla alt klasör oluştur
        print(f"\n⚠️  {clothing_name}: Renk tespit edilemedi")
        print(f"📦 Alternatif mod: '{clothing_name}' alt klasörü oluşturulacak")
        
        # Çıktı klasörünü belirle
        if output_folder:
            output_base = Path(output_folder) / clothing_name
            # Kıyafet klasörünü oluştur
            if not dry_run:
                output_base.mkdir(parents=True, exist_ok=True)
        else:
            output_base = clothing_path
        
        # Kıyafet adıyla alt klasör oluştur (renk klasörü yerine)
        target_folder = output_base / clothing_name
        
        if not dry_run:
            target_folder.mkdir(parents=True, exist_ok=True)
            print(f"\n📁 {clothing_name}/{clothing_name}/ klasörü oluşturuldu")
        else:
            print(f"\n📁 {clothing_name}/{clothing_name}/ klasörü oluşturulacak:")
        
        # Tüm açı klasörlerindeki dosyaları kopyala
        processed = 0
        errors = 0
        
        for angle_folder in angle_folders:
            angle_name = angle_folder.name
            images = get_all_images(angle_folder)
            
            for image_file in images:
                original_path = angle_folder / image_file
                
                # Yeni dosya ismi: açı ismi ve uzantı
                original_extension = original_path.suffix
                new_filename = f"{angle_name}{original_extension}"
                new_path = target_folder / new_filename
                
                # Aynı isimde dosya varsa numara ekle
                counter = 1
                while new_path.exists() and not dry_run:
                    new_filename = f"{angle_name}_{counter}{original_extension}"
                    new_path = target_folder / new_filename
                    counter += 1
                
                try:
                    if not dry_run:
                        shutil.copy2(original_path, new_path)
                        print(f"  ✓ {original_path.name} → {clothing_name}/{new_filename}")
                    else:
                        print(f"  → {original_path.name} → {clothing_name}/{new_filename}")
                    
                    processed += 1
                
                except Exception as e:
                    print(f"  ❌ HATA: {original_path} kopyalanamadı: {e}")
                    errors += 1
        
        print(f"\n{'='*60}")
        if not dry_run:
            print(f"✅ TAMAMLANDI!")
            print(f"📊 {processed} dosya kopyalandı")
            print(f"📦 1 klasör oluşturuldu ('{clothing_name}')")
        else:
            print(f"🔍 DRY RUN TAMAMLANDI")
            print(f"📊 {processed} dosya kopyalanacak")
            print(f"📦 1 klasör oluşturulacak ('{clothing_name}')")
        
        if errors > 0:
            print(f"⚠️  {errors} hata oluştu")
        print(f"{'='*60}")
        
        return {'processed': processed, 'colors': 0, 'errors': errors}
    
    # Yeni yapıyı oluştur
    if not dry_run:
        print(f"\n🔨 Yeni klasör yapısı oluşturuluyor...")
    else:
        print(f"\n🔍 DRY RUN - Sadece önizleme (dosyalar kopyalanmayacak):")
    
    errors = 0
    processed = 0
    
    # Çıktı klasörünü belirle
    if output_folder:
        output_base = Path(output_folder) / clothing_name
        # Kıyafet klasörünü oluştur
        if not dry_run:
            output_base.mkdir(parents=True, exist_ok=True)
    else:
        output_base = clothing_path
    
    for color, angles in color_angle_map.items():
        # Renk klasörünü oluştur
        color_folder = output_base / color
        
        if not dry_run:
            color_folder.mkdir(exist_ok=True)
            print(f"\n📁 {color}/ klasörü oluşturuldu")
        else:
            print(f"\n📁 {color}/ klasörü oluşturulacak:")
        
        # Her açı için fotoğrafları kopyala
        for angle_name, files in angles.items():
            for file_info in files:
                original_path = file_info['original_path']
                
                # Yeni dosya ismi: sadece açı ismi ve uzantı
                # Örnek: on.jpg, arka.jpg, sag.jpg
                original_extension = original_path.suffix
                new_filename = f"{angle_name}{original_extension}"
                new_path = color_folder / new_filename
                
                # Eğer aynı isimde dosya varsa numara ekle
                counter = 1
                while new_path.exists() and not dry_run:
                    new_filename = f"{angle_name}_{counter}{original_extension}"
                    new_path = color_folder / new_filename
                    counter += 1
                
                try:
                    if not dry_run:
                        shutil.copy2(original_path, new_path)
                        print(f"  ✓ {original_path.name} → {color}/{new_filename}")
                    else:
                        print(f"  → {original_path} → {color}/{new_filename}")
                    
                    processed += 1
                
                except Exception as e:
                    print(f"  ❌ HATA: {original_path} kopyalanamadı: {e}")
                    errors += 1
    
    print(f"\n{'='*60}")
    if not dry_run:
        print(f"✅ TAMAMLANDI!")
        print(f"📊 {processed} dosya kopyalandı")
        print(f"🎨 {total_colors} renk klasörü oluşturuldu")
    else:
        print(f"🔍 DRY RUN TAMAMLANDI")
        print(f"📊 {processed} dosya kopyalanacak")
        print(f"🎨 {total_colors} renk klasörü oluşturulacak")
    
    if errors > 0:
        print(f"⚠️  {errors} hata oluştu")
    print(f"{'='*60}")
    
    return {
        'processed': processed,
        'colors': total_colors,
        'errors': errors
    }


def handle_direct_images_folder(clothing_folder_path, dry_run=False, output_folder=None):
    """
    Direkt fotoğraf içeren klasörü işler (açı klasörleri olmayan).
    
    Args:
        clothing_folder_path: Kıyafet klasörünün yolu
        dry_run: True ise sadece önizleme yapar
        output_folder: Çıktı klasörü
    
    Returns:
        dict: İstatistikler
    """
    clothing_path = Path(clothing_folder_path)
    clothing_name = clothing_path.name
    
    print(f"\n⚠️  {clothing_name}: Direkt fotoğraf klasörü (açı klasörleri yok)")
    print(f"📦 '{clothing_name}' alt klasörü oluşturulacak")
    
    # Çıktı klasörünü belirle
    if output_folder:
        output_base = Path(output_folder) / clothing_name
        if not dry_run:
            output_base.mkdir(parents=True, exist_ok=True)
    else:
        output_base = clothing_path
    
    # Kıyafet adıyla alt klasör oluştur
    target_folder = output_base / clothing_name
    
    if not dry_run:
        target_folder.mkdir(parents=True, exist_ok=True)
        print(f"\n📁 {clothing_name}/{clothing_name}/ klasörü oluşturuldu")
    else:
        print(f"\n📁 {clothing_name}/{clothing_name}/ klasörü oluşturulacak:")
    
    # Tüm fotoğrafları kopyala
    processed = 0
    errors = 0
    image_extensions = {'.jpg', '.jpeg', '.png', '.webp', '.bmp', '.gif'}
    
    for item in clothing_path.iterdir():
        if item.is_file() and item.suffix.lower() in image_extensions:
            original_path = item
            new_path = target_folder / item.name
            
            # Aynı isimde dosya varsa numara ekle
            counter = 1
            original_name = item.stem
            original_ext = item.suffix
            while new_path.exists() and not dry_run:
                new_filename = f"{original_name}_{counter}{original_ext}"
                new_path = target_folder / new_filename
                counter += 1
            
            try:
                if not dry_run:
                    shutil.copy2(original_path, new_path)
                    print(f"  ✓ {item.name} → {clothing_name}/{new_path.name}")
                else:
                    print(f"  → {item.name} → {clothing_name}/{new_path.name}")
                
                processed += 1
            
            except Exception as e:
                print(f"  ❌ HATA: {original_path} kopyalanamadı: {e}")
                errors += 1
    
    print(f"\n{'='*60}")
    if not dry_run:
        print(f"✅ TAMAMLANDI!")
        print(f"📊 {processed} dosya kopyalandı")
    else:
        print(f"🔍 DRY RUN TAMAMLANDI")
        print(f"📊 {processed} dosya kopyalanacak")
    
    if errors > 0:
        print(f"⚠️  {errors} hata oluştu")
    print(f"{'='*60}")
    
    return {'processed': processed, 'colors': 0, 'errors': errors}


def find_all_clothing_folders(base_folder):
    """
    Tüm alt dizinleri recursive olarak tarayarak kıyafet klasörlerini bulur.
    Bir klasörün kıyafet klasörü olup olmadığını anlamak için:
    - En az bir alt klasörü olmalı
    - Alt klasörlerinde fotoğraf dosyaları olmalı
    
    Args:
        base_folder: Ana klasör yolu
    
    Returns:
        list: Kıyafet klasörlerinin listesi
    """
    base_path = Path(base_folder)
    clothing_folders = []
    
    def is_clothing_folder(folder_path):
        """
        Klasörün kıyafet klasörü olup olmadığını kontrol eder.
        
        KURAL:
        - Açı klasörleri varsa (on/arka/sag/sol içeren) -> KIYAFET klasörü
        - Alt klasör yok, sadece fotoğraflar varsa -> KIYAFET klasörü
        - Alt klasörler var AMA onlar da kıyafet klasörüyse -> GRUP klasörü
        - Başka alt klasörler var (açı değil) -> GRUP klasörü (devam et)
        """
        image_extensions = {'.jpg', '.jpeg', '.png', '.webp', '.bmp', '.gif'}
        
        def is_angle_folder(name):
            """Klasör isminin açı klasörü olup olmadığını kontrol eder"""
            name = name.lower()
            
            # Açı kelimeleri (tam kelime olarak)
            angle_words = ['on', 'arka', 'sag', 'sol']
            
            # Rakamla başlayıp açı kelimesi içeren pattern'ler
            # Örnekler: 1-_on, 01-_on, 1-on, 01_on, on_kemerli
            import re
            
            # Pattern 1: Başında rakam + ayırıcı + açı kelimesi (1-_on, 01-on, 1_on)
            for word in angle_words:
                if re.search(rf'^\d+[-_]+{word}', name):
                    return True
                # Pattern 2: Açı kelimesi + ayırıcı (on_, arka_, sol_)
                if re.search(rf'^{word}[-_]', name):
                    return True
                # Pattern 3: Ayırıcı + açı kelimesi + ayırıcı (_on_, -arka-)  
                if re.search(rf'[-_]{word}[-_]', name):
                    return True
            
            # Özel durum: capraz içeren klasörler
            if 'capraz' in name and re.search(r'\d.*capraz|capraz.*\d', name):
                return True
            
            # Özel durum: kapak/kapali klasörleri de açı olabilir
            if re.search(r'^\d+[-_].*kapak', name):
                return True
            
            return False
        
        try:
            # Alt klasörleri al
            subfolders = [item for item in folder_path.iterdir() if item.is_dir()]
            
            # DURUM 1: Açı klasörleri varsa -> KIYAFET klasörü
            for sub in subfolders:
                if is_angle_folder(sub.name):
                    return True
            
            # DURUM 2: Alt klasör YOK -> Fotoğraf kontrolü yap
            if not subfolders:
                # Fotoğraf varsa -> KIYAFET klasörü
                for file in folder_path.iterdir():
                    if file.is_file() and file.suffix.lower() in image_extensions:
                        return True
                # Fotoğraf yoksa -> KIYAFET DEĞİL
                return False
            
            # DURUM 3: Alt klasörler var ama açı klasörleri değil
            # Alt klasörlerin kendisi kıyafet mi kontrol et (recursive grup tespiti)
            for sub in subfolders:
                # Alt klasörün kendi içinde açı klasörleri var mı?
                try:
                    sub_subfolders = [item for item in sub.iterdir() if item.is_dir()]
                    if any(is_angle_folder(ssf.name) for ssf in sub_subfolders):
                        # Alt klasör kıyafet klasörü -> Bu bir GRUP klasörü
                        return False
                except (PermissionError, OSError):
                    continue
            
            # Alt klasörlerde de açı pattern'i bulunamadı -> GRUP klasörü
            return False
            
        except (PermissionError, OSError):
            return False
    
    # Recursive olarak tüm klasörleri tara
    def scan_recursive(current_path, depth=0):
        # Maksimum derinlik kontrolü (sonsuz döngüyü engelle)
        if depth > 10:
            return
        
        try:
            for item in current_path.iterdir():
                if item.is_dir():
                    # Bu klasör kıyafet klasörü mü?
                    if is_clothing_folder(item):
                        clothing_folders.append(item)
                    else:
                        # Grup klasörü - alt klasörlere devam et
                        scan_recursive(item, depth + 1)
        except (PermissionError, OSError):
            pass
    
    # Kök klasörü kontrol et
    if is_clothing_folder(base_path):
        clothing_folders.append(base_path)
    else:
        # Alt klasörleri tara
        scan_recursive(base_path)
    
    return clothing_folders


def reorganize_all_clothing(base_folder, dry_run=False, output_folder=None):
    """
    Ana klasördeki tüm kıyafet klasörlerini recursive olarak bulup organize eder.
    
    Args:
        base_folder: Ana klasör yolu
        dry_run: True ise sadece önizleme yapar
        output_folder: Çıktı klasörü (None ise kaynak klasörde işlem yapar)
    """
    base_path = Path(base_folder)
    
    if not base_path.exists():
        print(f"❌ HATA: Klasör bulunamadı: {base_folder}")
        return
    
    print(f"\n{'#'*60}")
    print(f"🚀 KIYAFET FOTOĞRAFLARI YENİDEN ORGANİZE ARACI")
    print(f"{'#'*60}")
    print(f"📂 Kaynak klasör: {base_folder}")
    if output_folder:
        print(f"📁 Çıktı klasörü: {output_folder}")
    else:
        print(f"📁 Çıktı klasörü: Kaynak klasörle aynı")
    print(f"🔍 Alt dizinler taranıyor (recursive)...")
    print(f"{'#'*60}")
    
    # Tüm kıyafet klasörlerini recursive olarak bul
    clothing_folders = find_all_clothing_folders(base_folder)
    
    if not clothing_folders:
        print(f"\n⚠️  Hiç kıyafet klasörü bulunamadı!")
        print(f"\nİpucu: Kıyafet klasörü şu yapıda olmalı:")
        print(f"  Kiyafet/")
        print(f"    ├── on/     (fotoğraflar)")
        print(f"    ├── arka/   (fotoğraflar)")
        print(f"    └── ...")
        return
    
    print(f"\n📋 {len(clothing_folders)} kıyafet klasörü bulundu:")
    for folder in clothing_folders:
        print(f"  - {folder}")
    
    # Çıktı klasörünü oluştur
    if output_folder and not dry_run:
        Path(output_folder).mkdir(parents=True, exist_ok=True)
    
    # Her kıyafet klasörünü işle
    total_stats = {'processed': 0, 'colors': 0, 'errors': 0, 'no_color': 0}
    
    for clothing_folder in clothing_folders:
        stats = reorganize_clothing_folder(clothing_folder, dry_run=dry_run, output_folder=output_folder)
        total_stats['processed'] += stats['processed']
        total_stats['colors'] += stats['colors']
        total_stats['errors'] += stats['errors']
        if stats['colors'] == 0 and stats['processed'] > 0:
            total_stats['no_color'] += 1
    
    # Genel özet
    print(f"\n{'#'*60}")
    print(f"🎉 GENEL ÖZET")
    print(f"{'#'*60}")
    print(f"📁 Bulunan klasör sayısı: {len(clothing_folders)}")
    print(f"📁 İşlenen klasör sayısı: {len(clothing_folders)}")
    if total_stats['no_color'] > 0:
        print(f"📦 Alternatif modda işlenen: {total_stats['no_color']} (renk tespit edilemedi, kıyafet adıyla kopyalandı)")
    print(f"📊 Toplam kopyalanan dosya: {total_stats['processed']}")
    print(f"🎨 Toplam oluşturulan renk klasörü: {total_stats['colors']}")
    
    if total_stats['errors'] > 0:
        print(f"⚠️  Toplam hata: {total_stats['errors']}")
    else:
        print(f"✅ Hata yok!")
    
    print(f"{'#'*60}")


def main():
    """Ana fonksiyon"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Kıyafet fotoğraflarını açı bazlı klasörlerden renk bazlı klasörlere reorganize eder.',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Kullanım örnekleri:
  
  # Tek bir kıyafet klasörünü işle (önizleme modu)
  python reorganize_by_color.py "C:/Kiyafetler/Tshirt" --dry-run
  
  # Tek bir kıyafet klasörünü işle (gerçek işlem)
  python reorganize_by_color.py "C:/Kiyafetler/Tshirt"
  
  # Ana klasördeki tüm kıyafetleri işle
  python reorganize_by_color.py "C:/Kiyafetler" --all
  
  # Önce dry-run ile test et, sonra gerçek işlemi yap
  python reorganize_by_color.py "C:/Kiyafetler" --all --dry-run
  python reorganize_by_color.py "C:/Kiyafetler" --all
        """
    )
    
    parser.add_argument(
        'folder_path',
        help='Kıyafet klasörünün veya ana klasörün yolu'
    )
    
    parser.add_argument(
        '--all',
        action='store_true',
        help='Ana klasördeki tüm kıyafet klasörlerini işle'
    )
    
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Sadece önizleme yap, dosyaları kopyalama'
    )
    
    parser.add_argument(
        '--output',
        '-o',
        help='Çıktı klasörü (belirtilmezse kaynak klasörde işlem yapar)'
    )
    
    args = parser.parse_args()
    
    if args.all:
        reorganize_all_clothing(args.folder_path, dry_run=args.dry_run, output_folder=args.output)
    else:
        reorganize_clothing_folder(args.folder_path, dry_run=args.dry_run, output_folder=args.output)
    
    print("\n✨ İşlem tamamlandı!")


if __name__ == "__main__":
    main()
