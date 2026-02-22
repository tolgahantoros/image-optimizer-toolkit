"""
Kıyafet Fotoğraflarını Renge Göre Yeniden Organize Et - GUI Versiyonu
"""

import sys
import os
from pathlib import Path
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QPushButton, QLabel, QTextEdit, 
                             QFileDialog, QCheckBox, QGroupBox, QProgressBar,
                             QLineEdit)
from PyQt5.QtCore import Qt, QThread, pyqtSignal
from PyQt5.QtGui import QFont, QDragEnterEvent, QDropEvent
import shutil


class ReorganizeWorker(QThread):
    """Arka planda reorganizasyon işlemini yapan thread"""
    progress = pyqtSignal(str)  # Log mesajları
    finished = pyqtSignal(dict)  # İstatistikler
    
    def __init__(self, folder_path, is_all_folders, dry_run, output_folder=None):
        super().__init__()
        self.folder_path = folder_path
        self.is_all_folders = is_all_folders
        self.dry_run = dry_run
        self.output_folder = output_folder
    
    def log(self, message):
        """Log mesajı gönder"""
        self.progress.emit(message)
    
    def extract_color_from_filename(self, filename):
        """Dosya isminden renk bilgisini çıkarır"""
        name = Path(filename).stem.lower()
        
        colors = [
            'siyah', 'beyaz', 'haki', 'gri', 'lacivert', 'mavi', 'kirmizi', 'kırmızı',
            'yesil', 'yeşil', 'sari', 'sarı', 'turuncu', 'mor', 'pembe', 'kahverengi',
            'bordo', 'vizon', 'bej', 'ekru', 'fusya', 'füşya', 'indigo', 'hardal',
            'black', 'white', 'grey', 'gray', 'navy', 'blue', 'red', 'green',
            'yellow', 'orange', 'purple', 'pink', 'brown', 'beige', 'maroon'
        ]
        
        for color in colors:
            if color in name:
                return color.replace('ı', 'i').replace('ş', 's').replace('ü', 'u').replace('ö', 'o').replace('ç', 'c').replace('ğ', 'g')
        
        return None
    
    def get_all_images(self, folder_path):
        """Klasördeki tüm görüntü dosyalarını döndürür"""
        image_extensions = {'.jpg', '.jpeg', '.png', '.webp', '.bmp', '.gif'}
        images = []
        
        for file in os.listdir(folder_path):
            if Path(file).suffix.lower() in image_extensions:
                images.append(file)
        
        return images
    
    def find_all_clothing_folders(self, base_folder):
        """Tüm alt dizinleri recursive olarak tarayarak kıyafet klasörlerini bulur"""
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
        
        def scan_recursive(current_path, depth=0):
            if depth > 10:
                return
            
            try:
                for item in current_path.iterdir():
                    if item.is_dir():
                        if is_clothing_folder(item):
                            clothing_folders.append(item)
                        else:
                            # Grup klasörü - alt klasörlere devam et
                            scan_recursive(item, depth + 1)
            except (PermissionError, OSError):
                pass
        
        if is_clothing_folder(base_path):
            clothing_folders.append(base_path)
        else:
            scan_recursive(base_path)
        
        return clothing_folders
    
    def reorganize_clothing_folder(self, clothing_folder_path):
        """Bir kıyafet klasörünü reorganize eder"""
        clothing_path = Path(clothing_folder_path)
        clothing_name = clothing_path.name
        
        self.log(f"\n{'='*60}")
        self.log(f"İşleniyor: {clothing_name}")
        self.log(f"{'='*60}")
        
        # Açı klasörlerini bul
        angle_folders = []
        has_direct_images = False
        
        for item in clothing_path.iterdir():
            if item.is_dir():
                angle_folders.append(item)
            elif item.is_file() and item.suffix.lower() in {'.jpg', '.jpeg', '.png', '.webp', '.bmp', '.gif'}:
                has_direct_images = True
        
        # DURUM 1: Hiç açı klasörü yok, sadece direkt fotoğraflar var
        if has_direct_images and not angle_folders:
            return self.handle_direct_images_folder(clothing_folder_path)
        
        # DURUM 2: Açı klasörleri var AMA hepsi boş, fotoğraflar üst klasörde
        if angle_folders and has_direct_images:
            # Açı klasörlerinde fotoğraf var mı kontrol et
            total_images_in_angles = 0
            for angle_folder in angle_folders:
                images = self.get_all_images(angle_folder)
                total_images_in_angles += len(images)
            
            # Açı klasörleri boşsa, üst klasördeki fotoğrafları kullan
            if total_images_in_angles == 0:
                self.log(f"⚠️  Açı klasörleri boş, üst klasördeki fotoğraflar kullanılacak")
                return self.handle_direct_images_folder(clothing_folder_path)
        
        if not angle_folders:
            self.log(f"⏭️  Atlaniyor (açı klasörü yok): {clothing_path}")
            return {'processed': 0, 'colors': 0, 'errors': 0}
        
        self.log(f"📁 Bulunan açı klasörleri: {', '.join([f.name for f in angle_folders])}")
        
        # Renk ve açı bazlı dosya haritası oluştur
        color_angle_map = {}
        
        # Her açı klasörünü tara
        for angle_folder in angle_folders:
            angle_name = angle_folder.name
            images = self.get_all_images(angle_folder)
            
            self.log(f"\n📷 '{angle_name}' klasöründe {len(images)} fotoğraf bulundu")
            
            for image_file in images:
                color = self.extract_color_from_filename(image_file)
                
                if color:
                    self.log(f"  ✓ {image_file} → Renk: {color}")
                    
                    if color not in color_angle_map:
                        color_angle_map[color] = {}
                    
                    if angle_name not in color_angle_map[color]:
                        color_angle_map[color][angle_name] = []
                    
                    color_angle_map[color][angle_name].append({
                        'original_path': angle_folder / image_file,
                        'filename': image_file
                    })
                else:
                    self.log(f"  ⚠️  {image_file} → Renk tespit edilemedi")
        
        total_colors = len(color_angle_map)
        total_files = sum(len(angles[angle]) for color, angles in color_angle_map.items() for angle in angles)
        
        self.log(f"\n{'='*60}")
        self.log(f"📊 ÖZET: {total_colors} renk, {total_files} fotoğraf bulundu")
        self.log(f"{'='*60}")
        
        if not color_angle_map:
            # Renk tespit edilemedi - kıyafet adıyla alt klasör oluştur
            self.log(f"\n⚠️  {clothing_name}: Renk tespit edilemedi")
            self.log(f"📦 Alternatif mod: '{clothing_name}' alt klasörü oluşturulacak")
            
            # Çıktı klasörünü belirle
            if self.output_folder:
                output_base = Path(self.output_folder) / clothing_name
                # Kıyafet klasörünü oluştur
                if not self.dry_run:
                    output_base.mkdir(parents=True, exist_ok=True)
            else:
                output_base = clothing_path
            
            # Kıyafet adıyla alt klasör oluştur (renk klasörü yerine)
            target_folder = output_base / clothing_name
            
            if not self.dry_run:
                target_folder.mkdir(parents=True, exist_ok=True)
                self.log(f"\n📁 {clothing_name}/{clothing_name}/ klasörü oluşturuldu")
            else:
                self.log(f"\n📁 {clothing_name}/{clothing_name}/ klasörü oluşturulacak:")
            
            # Tüm açı klasörlerindeki dosyaları kopyala
            processed = 0
            errors = 0
            
            for angle_folder in angle_folders:
                angle_name = angle_folder.name
                images = self.get_all_images(angle_folder)
                
                for image_file in images:
                    original_path = angle_folder / image_file
                    
                    # Yeni dosya ismi: açı ismi ve uzantı
                    original_extension = original_path.suffix
                    new_filename = f"{angle_name}{original_extension}"
                    new_path = target_folder / new_filename
                    
                    # Aynı isimde dosya varsa numara ekle
                    counter = 1
                    while new_path.exists() and not self.dry_run:
                        new_filename = f"{angle_name}_{counter}{original_extension}"
                        new_path = target_folder / new_filename
                        counter += 1
                    
                    try:
                        if not self.dry_run:
                            shutil.copy2(original_path, new_path)
                            self.log(f"  ✓ {original_path.name} → {clothing_name}/{new_filename}")
                        else:
                            self.log(f"  → {original_path.name} → {clothing_name}/{new_filename}")
                        
                        processed += 1
                    
                    except Exception as e:
                        self.log(f"  ❌ HATA: {original_path} kopyalanamadı: {e}")
                        errors += 1
            
            self.log(f"\n{'='*60}")
            if not self.dry_run:
                self.log(f"✅ TAMAMLANDI!")
                self.log(f"📊 {processed} dosya kopyalandı")
                self.log(f"📦 1 klasör oluşturuldu ('{clothing_name}')")
            else:
                self.log(f"🔍 DRY RUN TAMAMLANDI")
                self.log(f"📊 {processed} dosya kopyalanacak")
                self.log(f"📦 1 klasör oluşturulacak ('{clothing_name}')")
            
            if errors > 0:
                self.log(f"⚠️  {errors} hata oluştu")
            self.log(f"{'='*60}")
            
            return {'processed': processed, 'colors': 0, 'errors': errors}
        
        # Yeni yapıyı oluştur
        if not self.dry_run:
            self.log(f"\n🔨 Yeni klasör yapısı oluşturuluyor...")
        else:
            self.log(f"\n🔍 DRY RUN - Sadece önizleme (dosyalar kopyalanmayacak):")
        
        errors = 0
        processed = 0
        
        # Çıktı klasörünü belirle
        if self.output_folder:
            output_base = Path(self.output_folder) / clothing_name
            # Kıyafet klasörünü oluştur
            if not self.dry_run:
                output_base.mkdir(parents=True, exist_ok=True)
        else:
            output_base = clothing_path
        
        for color, angles in color_angle_map.items():
            color_folder = output_base / color
            
            if not self.dry_run:
                color_folder.mkdir(exist_ok=True)
                self.log(f"\n📁 {color}/ klasörü oluşturuldu")
            else:
                self.log(f"\n📁 {color}/ klasörü oluşturulacak:")
            
            for angle_name, files in angles.items():
                for file_info in files:
                    original_path = file_info['original_path']
                    original_extension = original_path.suffix
                    new_filename = f"{angle_name}{original_extension}"
                    new_path = color_folder / new_filename
                    
                    counter = 1
                    while new_path.exists() and not self.dry_run:
                        new_filename = f"{angle_name}_{counter}{original_extension}"
                        new_path = color_folder / new_filename
                        counter += 1
                    
                    try:
                        if not self.dry_run:
                            shutil.copy2(original_path, new_path)
                            self.log(f"  ✓ {original_path.name} → {color}/{new_filename}")
                        else:
                            self.log(f"  → {original_path.name} → {color}/{new_filename}")
                        
                        processed += 1
                    
                    except Exception as e:
                        self.log(f"  ❌ HATA: {original_path} kopyalanamadı: {e}")
                        errors += 1
        
        self.log(f"\n{'='*60}")
        if not self.dry_run:
            self.log(f"✅ TAMAMLANDI!")
            self.log(f"📊 {processed} dosya kopyalandı")
            self.log(f"🎨 {total_colors} renk klasörü oluşturuldu")
        else:
            self.log(f"🔍 DRY RUN TAMAMLANDI")
            self.log(f"📊 {processed} dosya kopyalanacak")
            self.log(f"🎨 {total_colors} renk klasörü oluşturulacak")
        
        if errors > 0:
            self.log(f"⚠️  {errors} hata oluştu")
        self.log(f"{'='*60}")
        
        return {
            'processed': processed,
            'colors': total_colors,
            'errors': errors
        }
    
    def handle_direct_images_folder(self, clothing_folder_path):
        """Direkt fotoğraf içeren klasörü işler (açı klasörleri olmayan)"""
        clothing_path = Path(clothing_folder_path)
        clothing_name = clothing_path.name
        
        self.log(f"\n⚠️  {clothing_name}: Direkt fotoğraf klasörü (açı klasörleri yok)")
        self.log(f"📦 '{clothing_name}' alt klasörü oluşturulacak")
        
        # Çıktı klasörünü belirle
        if self.output_folder:
            output_base = Path(self.output_folder) / clothing_name
            if not self.dry_run:
                output_base.mkdir(parents=True, exist_ok=True)
        else:
            output_base = clothing_path
        
        # Kıyafet adıyla alt klasör oluştur
        target_folder = output_base / clothing_name
        
        if not self.dry_run:
            target_folder.mkdir(parents=True, exist_ok=True)
            self.log(f"\n📁 {clothing_name}/{clothing_name}/ klasörü oluşturuldu")
        else:
            self.log(f"\n📁 {clothing_name}/{clothing_name}/ klasörü oluşturulacak:")
        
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
                while new_path.exists() and not self.dry_run:
                    new_filename = f"{original_name}_{counter}{original_ext}"
                    new_path = target_folder / new_filename
                    counter += 1
                
                try:
                    if not self.dry_run:
                        shutil.copy2(original_path, new_path)
                        self.log(f"  ✓ {item.name} → {clothing_name}/{new_path.name}")
                    else:
                        self.log(f"  → {item.name} → {clothing_name}/{new_path.name}")
                    
                    processed += 1
                
                except Exception as e:
                    self.log(f"  ❌ HATA: {original_path} kopyalanamadı: {e}")
                    errors += 1
        
        self.log(f"\n{'='*60}")
        if not self.dry_run:
            self.log(f"✅ TAMAMLANDI!")
            self.log(f"📊 {processed} dosya kopyalandı")
        else:
            self.log(f"🔍 DRY RUN TAMAMLANDI")
            self.log(f"📊 {processed} dosya kopyalanacak")
        
        if errors > 0:
            self.log(f"⚠️  {errors} hata oluştu")
        self.log(f"{'='*60}")
        
        return {'processed': processed, 'colors': 0, 'errors': errors}
    
    def run(self):
        """Thread'i çalıştır"""
        try:
            if self.is_all_folders:
                # Tüm klasörleri recursive olarak işle
                self.log(f"\n{'#'*60}")
                self.log(f"🚀 KIYAFET FOTOĞRAFLARI YENİDEN ORGANİZE ARACI")
                self.log(f"{'#'*60}")
                self.log(f"📂 Kaynak klasör: {self.folder_path}")
                if self.output_folder:
                    self.log(f"📁 Çıktı klasörü: {self.output_folder}")
                else:
                    self.log(f"📁 Çıktı klasörü: Kaynak klasörle aynı")
                self.log(f"🔍 Alt dizinler taranıyor (recursive)...")
                self.log(f"{'#'*60}")
                
                # Recursive olarak tüm kıyafet klasörlerini bul
                clothing_folders = self.find_all_clothing_folders(self.folder_path)
                
                if not clothing_folders:
                    self.log(f"\n⚠️  Hiç kıyafet klasörü bulunamadı!")
                    self.log(f"\nİpucu: Kıyafet klasörü şu yapıda olmalı:")
                    self.log(f"  Kiyafet/")
                    self.log(f"    ├── on/     (fotoğraflar)")
                    self.log(f"    ├── arka/   (fotoğraflar)")
                    self.log(f"    └── ...")
                    self.finished.emit({'processed': 0, 'colors': 0, 'errors': 0})
                    return
                
                self.log(f"\n📋 {len(clothing_folders)} kıyafet klasörü bulundu:")
                for folder in clothing_folders:
                    self.log(f"  - {folder}")
                
                # Çıktı klasörünü oluştur
                if self.output_folder and not self.dry_run:
                    Path(self.output_folder).mkdir(parents=True, exist_ok=True)
                
                total_stats = {'processed': 0, 'colors': 0, 'errors': 0, 'no_color': 0}
                
                for clothing_folder in clothing_folders:
                    stats = self.reorganize_clothing_folder(clothing_folder)
                    total_stats['processed'] += stats['processed']
                    total_stats['colors'] += stats['colors']
                    total_stats['errors'] += stats['errors']
                    if stats['colors'] == 0 and stats['processed'] > 0:
                        total_stats['no_color'] += 1
                
                self.log(f"\n{'#'*60}")
                self.log(f"🎉 GENEL ÖZET")
                self.log(f"{'#'*60}")
                self.log(f"📁 Bulunan klasör sayısı: {len(clothing_folders)}")
                self.log(f"📁 İşlenen klasör sayısı: {len(clothing_folders)}")
                if total_stats['no_color'] > 0:
                    self.log(f"📦 Alternatif modda işlenen: {total_stats['no_color']} (renk tespit edilemedi, kıyafet adıyla kopyalandı)")
                self.log(f"📊 Toplam kopyalanan dosya: {total_stats['processed']}")
                self.log(f"🎨 Toplam oluşturulan renk klasörü: {total_stats['colors']}")
                
                if total_stats['errors'] > 0:
                    self.log(f"⚠️  Toplam hata: {total_stats['errors']}")
                else:
                    self.log(f"✅ Hata yok!")
                
                self.log(f"{'#'*60}")
                
                self.finished.emit(total_stats)
            
            else:
                # Tek klasör işle
                # Önce bu klasörün kıyafet mi grup mu olduğunu kontrol et
                self.log(f"\n{'#'*60}")
                self.log(f"🔍 Klasör analiz ediliyor...")
                self.log(f"{'#'*60}")
                
                # Klasör tipini kontrol et
                clothing_folders = self.find_all_clothing_folders(self.folder_path)
                
                if not clothing_folders:
                    self.log(f"\n⚠️  Hiç kıyafet klasörü bulunamadı!")
                    self.finished.emit({'processed': 0, 'colors': 0, 'errors': 0})
                    return
                
                # Eğer sadece 1 klasör bulunduysa VE o da seçilen klasörse, direkt işle
                # Eğer birden fazla klasör bulunduysa, hepsi alt klasörler demektir
                if len(clothing_folders) == 1 and str(clothing_folders[0]) == str(self.folder_path):
                    self.log(f"📁 Bu klasör direkt bir kıyafet klasörü")
                else:
                    self.log(f"📋 {len(clothing_folders)} kıyafet klasörü bulundu:")
                    for folder in clothing_folders:
                        self.log(f"  - {folder.name}")
                
                # Çıktı klasörünü oluştur
                if self.output_folder and not self.dry_run:
                    Path(self.output_folder).mkdir(parents=True, exist_ok=True)
                
                # Her kıyafet klasörünü işle
                total_stats = {'processed': 0, 'colors': 0, 'errors': 0, 'no_color': 0}
                
                for clothing_folder in clothing_folders:
                    stats = self.reorganize_clothing_folder(clothing_folder)
                    total_stats['processed'] += stats['processed']
                    total_stats['colors'] += stats['colors']
                    total_stats['errors'] += stats['errors']
                    if stats['colors'] == 0 and stats['processed'] > 0:
                        total_stats['no_color'] += 1
                
                if len(clothing_folders) > 1:
                    self.log(f"\n{'#'*60}")
                    self.log(f"🎉 ÖZET")
                    self.log(f"{'#'*60}")
                    self.log(f"📁 İşlenen klasör sayısı: {len(clothing_folders)}")
                    if total_stats['no_color'] > 0:
                        self.log(f"📦 Alternatif modda işlenen: {total_stats['no_color']}")
                    self.log(f"📊 Toplam kopyalanan dosya: {total_stats['processed']}")
                    self.log(f"🎨 Toplam oluşturulan renk klasörü: {total_stats['colors']}")
                    if total_stats['errors'] > 0:
                        self.log(f"⚠️  Toplam hata: {total_stats['errors']}")
                    self.log(f"{'#'*60}")
                
                self.finished.emit(total_stats)
        
        except Exception as e:
            self.log(f"\n❌ HATA: {str(e)}")
            self.finished.emit({'processed': 0, 'colors': 0, 'errors': 1})


class ReorganizeGUI(QMainWindow):
    """Ana GUI penceresi"""
    
    def __init__(self):
        super().__init__()
        self.worker = None
        self.selected_folder = None
        self.initUI()
    
    def initUI(self):
        """UI'ı oluştur"""
        self.setWindowTitle('🎨 Kıyafet Fotoğrafları - Renk Bazlı Organizasyon')
        self.setGeometry(100, 100, 900, 700)
        
        # Ana widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Başlık
        title = QLabel('🎨 Kıyafet Fotoğraflarını Renge Göre Organize Et')
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title.setFont(title_font)
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        # Açıklama
        desc = QLabel(
            'Açı bazlı klasörlerden (ön, arka, sağ, sol) → Renk bazlı klasörlere (siyah, beyaz, haki) dönüştürür.\n'
            'Her renk klasöründe o rengin tüm açıları bir arada olur.'
        )
        desc.setAlignment(Qt.AlignCenter)
        desc.setWordWrap(True)
        layout.addWidget(desc)
        
        # Klasör seçim grubu
        folder_group = QGroupBox('📁 Klasör Seçimi')
        folder_layout = QVBoxLayout()
        
        # Drag & drop alanı
        self.drop_label = QLabel('🔽 Klasörü buraya sürükle-bırak\nveya aşağıdaki butona tıkla')
        self.drop_label.setAlignment(Qt.AlignCenter)
        self.drop_label.setMinimumHeight(100)
        self.drop_label.setStyleSheet("""
            QLabel {
                border: 3px dashed #999;
                border-radius: 10px;
                background-color: #f0f0f0;
                font-size: 14px;
                padding: 20px;
            }
            QLabel:hover {
                background-color: #e0e0e0;
                border-color: #666;
            }
        """)
        self.drop_label.setAcceptDrops(True)
        self.drop_label.dragEnterEvent = self.dragEnterEvent
        self.drop_label.dropEvent = self.dropEvent
        folder_layout.addWidget(self.drop_label)
        
        # Klasör seç butonu
        select_btn = QPushButton('📂 Klasör Seç')
        select_btn.setMinimumHeight(40)
        select_btn.clicked.connect(self.select_folder)
        folder_layout.addWidget(select_btn)
        
        # Seçili klasör label
        self.folder_label = QLabel('Seçili klasör: -')
        self.folder_label.setWordWrap(True)
        self.folder_label.setStyleSheet('color: #0066cc; font-weight: bold;')
        folder_layout.addWidget(self.folder_label)
        
        folder_group.setLayout(folder_layout)
        layout.addWidget(folder_group)
        
        # Çıktı klasörü grubu
        output_group = QGroupBox('📁 Çıktı Klasörü (Opsiyonel)')
        output_layout = QVBoxLayout()
        
        # Açıklama
        output_desc = QLabel('Boş bırakılırsa kaynak klasörde işlem yapılır.')
        output_desc.setStyleSheet('color: #666; font-size: 11px;')
        output_layout.addWidget(output_desc)
        
        # Çıktı klasörü seçim bölümü
        output_select_layout = QHBoxLayout()
        
        self.output_path_input = QLineEdit()
        self.output_path_input.setPlaceholderText('D:\\kadin_yeni_eklenen')
        self.output_path_input.setMinimumHeight(35)
        output_select_layout.addWidget(self.output_path_input)
        
        output_select_btn = QPushButton('📂 Seç')
        output_select_btn.setMinimumHeight(35)
        output_select_btn.setMinimumWidth(80)
        output_select_btn.clicked.connect(self.select_output_folder)
        output_select_layout.addWidget(output_select_btn)
        
        output_layout.addLayout(output_select_layout)
        output_group.setLayout(output_layout)
        layout.addWidget(output_group)
        
        # Seçenekler grubu
        options_group = QGroupBox('⚙️ Seçenekler')
        options_layout = QVBoxLayout()
        
        self.all_folders_check = QCheckBox('Ana klasördeki TÜM kıyafet klasörlerini işle')
        self.all_folders_check.setToolTip('İşaretlenirse, seçili klasördeki tüm alt klasörleri ayrı ayrı işler')
        options_layout.addWidget(self.all_folders_check)
        
        self.dry_run_check = QCheckBox('Önizleme modu (dosyaları kopyalama, sadece göster)')
        self.dry_run_check.setToolTip('İşaretlenirse, dosyalar kopyalanmaz, sadece ne yapılacağı gösterilir')
        self.dry_run_check.setChecked(True)  # Varsayılan olarak açık
        options_layout.addWidget(self.dry_run_check)
        
        options_group.setLayout(options_layout)
        layout.addWidget(options_group)
        
        # Başlat butonu
        self.start_btn = QPushButton('▶️ Başlat')
        self.start_btn.setMinimumHeight(50)
        self.start_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                font-size: 16px;
                font-weight: bold;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QPushButton:disabled {
                background-color: #cccccc;
            }
        """)
        self.start_btn.clicked.connect(self.start_reorganize)
        self.start_btn.setEnabled(False)
        layout.addWidget(self.start_btn)
        
        # Log alanı
        log_label = QLabel('📋 İşlem Günlüğü:')
        layout.addWidget(log_label)
        
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setMinimumHeight(200)
        self.log_text.setStyleSheet("""
            QTextEdit {
                background-color: #1e1e1e;
                color: #d4d4d4;
                font-family: 'Consolas', 'Courier New', monospace;
                font-size: 11px;
                border: 1px solid #ccc;
                border-radius: 5px;
            }
        """)
        layout.addWidget(self.log_text)
        
        # Durum çubuğu
        self.statusBar().showMessage('Hazır')
    
    def dragEnterEvent(self, event: QDragEnterEvent):
        """Drag enter event"""
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
    
    def dropEvent(self, event: QDropEvent):
        """Drop event"""
        urls = event.mimeData().urls()
        if urls:
            folder_path = urls[0].toLocalFile()
            if os.path.isdir(folder_path):
                self.selected_folder = folder_path
                self.folder_label.setText(f'Seçili klasör: {folder_path}')
                self.start_btn.setEnabled(True)
                self.log(f'✓ Klasör seçildi: {folder_path}')
    
    def select_folder(self):
        """Klasör seçim dialogu"""
        folder_path = QFileDialog.getExistingDirectory(self, 'Klasör Seç')
        if folder_path:
            self.selected_folder = folder_path
            self.folder_label.setText(f'Seçili klasör: {folder_path}')
            self.start_btn.setEnabled(True)
            self.log(f'✓ Klasör seçildi: {folder_path}')
    
    def select_output_folder(self):
        """Çıktı klasörü seçim dialogu"""
        folder_path = QFileDialog.getExistingDirectory(self, 'Çıktı Klasörü Seç')
        if folder_path:
            self.output_path_input.setText(folder_path)
            self.log(f'✓ Çıktı klasörü seçildi: {folder_path}')
    
    def log(self, message):
        """Log mesajı ekle"""
        self.log_text.append(message)
        self.log_text.verticalScrollBar().setValue(
            self.log_text.verticalScrollBar().maximum()
        )
    
    def start_reorganize(self):
        """Reorganizasyon işlemini başlat"""
        if not self.selected_folder:
            self.log('❌ Lütfen önce bir klasör seçin!')
            return
        
        # UI'ı kilitle
        self.start_btn.setEnabled(False)
        self.start_btn.setText('⏳ İşlem devam ediyor...')
        self.statusBar().showMessage('İşlem devam ediyor...')
        
        # Log'u temizle
        self.log_text.clear()
        
        # Çıktı klasörünü al
        output_folder = self.output_path_input.text().strip()
        if not output_folder:
            output_folder = None
        
        # Worker oluştur ve başlat
        self.worker = ReorganizeWorker(
            self.selected_folder,
            self.all_folders_check.isChecked(),
            self.dry_run_check.isChecked(),
            output_folder
        )
        self.worker.progress.connect(self.log)
        self.worker.finished.connect(self.on_finished)
        self.worker.start()
    
    def on_finished(self, stats):
        """İşlem tamamlandığında"""
        # UI kilidini aç
        self.start_btn.setEnabled(True)
        self.start_btn.setText('▶️ Başlat')
        
        # Durum mesajı
        if stats['errors'] > 0:
            self.statusBar().showMessage(
                f'Tamamlandı - {stats["processed"]} dosya, {stats["colors"]} renk, '
                f'{stats["errors"]} hata'
            )
        else:
            self.statusBar().showMessage(
                f'Başarıyla tamamlandı! {stats["processed"]} dosya, '
                f'{stats["colors"]} renk klasörü oluşturuldu'
            )
        
        self.log('\n✨ İşlem tamamlandı!')


def main():
    app = QApplication(sys.argv)
    
    # Uygulama stili
    app.setStyle('Fusion')
    
    window = ReorganizeGUI()
    window.show()
    
    sys.exit(app.exec_())


if __name__ == '__main__':
    main()
