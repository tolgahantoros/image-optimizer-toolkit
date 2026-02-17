"""
Görüntü Sıkıştırıcı - Modern GUI (PyQt5)
Bamboo tarzı minimalist sürükle-bırak arayüzü.
Çözünürlüğü bozmadan dosya boyutunu küçültür.
Orijinal dosyalar silinir, yerlerine sıkıştırılmış dosyalar yazılır.
"""

import sys
import os
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QProgressBar, QFileDialog, QMessageBox,
    QDialog, QSlider, QGraphicsOpacityEffect
)
from PyQt5.QtCore import Qt, QThread, pyqtSignal
from PyQt5.QtGui import QFont, QPixmap
from PIL import Image
from pathlib import Path
import tempfile
import shutil


class CompressThread(QThread):
    """Sıkıştırma işlemi için thread"""
    progress = pyqtSignal(int, int, int, float, float)  # current, total, processed, saved_mb, original_mb
    finished_signal = pyqtSignal(int, float, float)  # processed count, total_saved, total_original
    
    def __init__(self, image_files, jpeg_quality, png_level):
        super().__init__()
        self.image_files = image_files
        self.jpeg_quality = jpeg_quality
        self.png_level = png_level
    
    def run(self):
        processed = 0
        total = len(self.image_files)
        total_original = 0
        total_compressed = 0
        
        for i, img_path in enumerate(self.image_files):
            try:
                original_size = os.path.getsize(img_path) / (1024 * 1024)  # MB
                total_original += original_size
                
                # Geçici dosyaya sıkıştır
                temp_fd, temp_path = tempfile.mkstemp(suffix=Path(img_path).suffix)
                os.close(temp_fd)
                
                self.compress_image(img_path, temp_path)
                
                compressed_size = os.path.getsize(temp_path) / (1024 * 1024)  # MB
                
                # Sadece küçüldüyse değiştir
                if compressed_size < original_size:
                    shutil.move(temp_path, img_path)
                    total_compressed += compressed_size
                else:
                    os.remove(temp_path)
                    total_compressed += original_size
                
                processed += 1
                
            except Exception as e:
                print(f"Hata: {e}")
                total_compressed += original_size if 'original_size' in dir() else 0
            
            saved = total_original - total_compressed
            self.progress.emit(i + 1, total, processed, saved, total_original)
        
        total_saved = total_original - total_compressed
        self.finished_signal.emit(processed, total_saved, total_original)
    
    def compress_image(self, input_path, output_path):
        """Fotoğrafı çözünürlüğü bozmadan sıkıştırır."""
        img = Image.open(input_path)
        
        # EXIF verilerini koru (varsa)
        exif = img.info.get('exif', None)
        
        ext = Path(input_path).suffix.lower()
        save_kwargs = {}
        
        if ext in ['.jpg', '.jpeg']:
            save_kwargs = {
                'quality': self.jpeg_quality,
                'optimize': True,
            }
            if exif:
                save_kwargs['exif'] = exif
            if img.mode in ('RGBA', 'P'):
                img = img.convert('RGB')
                
        elif ext == '.png':
            save_kwargs = {
                'optimize': True,
                'compress_level': self.png_level,
            }
            
        elif ext == '.webp':
            save_kwargs = {
                'quality': self.jpeg_quality,
                'method': 6,
            }
        
        img.save(output_path, **save_kwargs)
        img.close()


class DropZone(QWidget):
    """Sürükle-bırak alanı"""
    files_dropped = pyqtSignal(list)
    clicked = pyqtSignal()
    
    def __init__(self):
        super().__init__()
        self.setAcceptDrops(True)
        self.setCursor(Qt.PointingHandCursor)
        
    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
            self.setStyleSheet("background-color: rgba(209, 196, 233, 0.5);")
    
    def dragLeaveEvent(self, event):
        self.setStyleSheet("background-color: transparent;")
    
    def dropEvent(self, event):
        self.setStyleSheet("background-color: transparent;")
        files = []
        for url in event.mimeData().urls():
            files.append(url.toLocalFile())
        if files:
            self.files_dropped.emit(files)
    
    def mousePressEvent(self, event):
        self.clicked.emit()


class SettingsDialog(QDialog):
    """Ayarlar penceresi"""
    def __init__(self, parent, jpeg_quality, png_level):
        super().__init__(parent)
        self.setWindowTitle("Ayarlar")
        self.setFixedSize(320, 220)
        self.setStyleSheet("background-color: #EDE7F6;")
        
        self.jpeg_quality = jpeg_quality
        self.png_level = png_level
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 20, 30, 20)
        
        # JPEG Kalitesi
        jpeg_title = QLabel("JPEG Kalitesi")
        jpeg_title.setFont(QFont("SF Pro Display", 12, QFont.Bold))
        jpeg_title.setStyleSheet("color: #546E7A;")
        layout.addWidget(jpeg_title)
        
        jpeg_layout = QHBoxLayout()
        self.jpeg_slider = QSlider(Qt.Horizontal)
        self.jpeg_slider.setRange(1, 100)
        self.jpeg_slider.setValue(jpeg_quality)
        self.jpeg_slider.setStyleSheet("""
            QSlider::groove:horizontal { background: #D1C4E9; height: 6px; border-radius: 3px; }
            QSlider::handle:horizontal { background: #9575CD; width: 18px; margin: -6px 0; border-radius: 9px; }
            QSlider::sub-page:horizontal { background: #9575CD; border-radius: 3px; }
        """)
        
        self.jpeg_label = QLabel(f"{jpeg_quality}%")
        self.jpeg_label.setStyleSheet("color: #78909C;")
        self.jpeg_label.setFixedWidth(45)
        self.jpeg_slider.valueChanged.connect(lambda v: self.jpeg_label.setText(f"{v}%"))
        
        jpeg_layout.addWidget(self.jpeg_slider)
        jpeg_layout.addWidget(self.jpeg_label)
        layout.addLayout(jpeg_layout)
        
        layout.addSpacing(10)
        
        # PNG Sıkıştırma
        png_title = QLabel("PNG Sıkıştırma (0-9)")
        png_title.setFont(QFont("SF Pro Display", 12, QFont.Bold))
        png_title.setStyleSheet("color: #546E7A;")
        layout.addWidget(png_title)
        
        png_layout = QHBoxLayout()
        self.png_slider = QSlider(Qt.Horizontal)
        self.png_slider.setRange(0, 9)
        self.png_slider.setValue(png_level)
        self.png_slider.setStyleSheet("""
            QSlider::groove:horizontal { background: #D1C4E9; height: 6px; border-radius: 3px; }
            QSlider::handle:horizontal { background: #9575CD; width: 18px; margin: -6px 0; border-radius: 9px; }
            QSlider::sub-page:horizontal { background: #9575CD; border-radius: 3px; }
        """)
        
        self.png_label = QLabel(str(png_level))
        self.png_label.setStyleSheet("color: #78909C;")
        self.png_label.setFixedWidth(45)
        self.png_slider.valueChanged.connect(lambda v: self.png_label.setText(str(v)))
        
        png_layout.addWidget(self.png_slider)
        png_layout.addWidget(self.png_label)
        layout.addLayout(png_layout)
        
        # Kaydet butonu
        save_btn = QPushButton("Kaydet")
        save_btn.setFont(QFont("SF Pro Display", 12))
        save_btn.setFixedHeight(36)
        save_btn.setCursor(Qt.PointingHandCursor)
        save_btn.setStyleSheet("""
            QPushButton {
                background-color: #9575CD;
                color: white;
                border: none;
                border-radius: 8px;
            }
            QPushButton:hover { background-color: #7E57C2; }
        """)
        save_btn.clicked.connect(self.save_and_close)
        layout.addWidget(save_btn)
    
    def save_and_close(self):
        self.jpeg_quality = self.jpeg_slider.value()
        self.png_level = self.png_slider.value()
        self.accept()


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.jpeg_quality = 85
        self.png_level = 6
        self.is_processing = False
        self.setup_ui()
    
    def _create_opacity_effect(self, opacity):
        effect = QGraphicsOpacityEffect()
        effect.setOpacity(opacity)
        return effect
    
    def setup_ui(self):
        self.setWindowTitle("Görüntü Sıkıştırıcı")
        self.setMinimumSize(500, 400)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setStyleSheet("background-color: transparent;")
        
        # Ana widget
        central = QWidget()
        central.setStyleSheet("""
            QWidget {
                background-color: rgba(179, 157, 219, 0.35);
                border-radius: 15px;
            }
        """)
        self.setCentralWidget(central)
        
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(5, 5, 5, 0)
        main_layout.setSpacing(0)
        
        # Drop zone container (iç pencere)
        drop_container = QWidget()
        drop_container.setStyleSheet("""
            QWidget {
                background-color: rgba(237, 231, 246, 0.98);
                border-radius: 12px;
            }
        """)
        
        # Drop zone
        self.drop_zone = DropZone()
        self.drop_zone.setStyleSheet("background-color: transparent;")
        self.drop_zone.files_dropped.connect(self.process_files)
        self.drop_zone.clicked.connect(self.browse_files)
        
        drop_layout = QVBoxLayout(self.drop_zone)
        drop_layout.setAlignment(Qt.AlignCenter)
        
        # Ortadaki içerik
        center_widget = QWidget()
        center_widget.setStyleSheet("background-color: transparent;")
        center_layout = QVBoxLayout(center_widget)
        center_layout.setAlignment(Qt.AlignCenter)
        
        # Logo
        self.icon_label = QLabel()
        self.icon_label.setAlignment(Qt.AlignCenter)
        logo_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logo1.png")
        if os.path.exists(logo_path):
            pixmap = QPixmap(logo_path)
            pixmap = pixmap.scaled(300, 300, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            self.icon_label.setPixmap(pixmap)
            self.icon_label.setStyleSheet("background-color: transparent;")
        self.icon_label.setGraphicsEffect(self._create_opacity_effect(0.6))
        center_layout.addWidget(self.icon_label)
        
        # Ana metin
        self.main_text = QLabel("Görüntüleri veya klasör sürükleyin!")
        self.main_text.setFont(QFont("SF Pro Display", 18))
        self.main_text.setAlignment(Qt.AlignCenter)
        self.main_text.setStyleSheet("color: #546E7A; margin-top: 15px;")
        center_layout.addWidget(self.main_text)
        
        # Alt açıklama
        self.sub_text = QLabel("JPG, PNG, WebP desteklenir")
        self.sub_text.setFont(QFont("SF Pro Display", 12))
        self.sub_text.setAlignment(Qt.AlignCenter)
        self.sub_text.setStyleSheet("color: #78909C;")
        center_layout.addWidget(self.sub_text)
        
        # Durum metni
        self.status_text = QLabel("")
        self.status_text.setFont(QFont("SF Pro Display", 16, QFont.Bold))
        self.status_text.setAlignment(Qt.AlignCenter)
        self.status_text.setStyleSheet("color: #5E35B1; margin-top: 10px; margin-bottom: 10px;")
        self.status_text.setMinimumHeight(30)
        center_layout.addWidget(self.status_text)
        
        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setFixedWidth(250)
        self.progress_bar.setFixedHeight(8)
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setStyleSheet("""
            QProgressBar { background-color: #D1C4E9; border-radius: 4px; }
            QProgressBar::chunk { background-color: #9575CD; border-radius: 4px; }
        """)
        self.progress_bar.hide()
        center_layout.addWidget(self.progress_bar, alignment=Qt.AlignCenter)
        
        drop_layout.addWidget(center_widget)
        
        # Drop zone'u container'a ekle
        container_layout = QVBoxLayout(drop_container)
        container_layout.setContentsMargins(0, 0, 0, 0)
        container_layout.addWidget(self.drop_zone)
        
        main_layout.addWidget(drop_container, 1)
        
        # Alt toolbar
        toolbar = QWidget()
        toolbar.setFixedHeight(80)
        toolbar.setStyleSheet("background-color: transparent;")
        toolbar_layout = QHBoxLayout(toolbar)
        toolbar_layout.setAlignment(Qt.AlignCenter)
        
        # Yardım butonu
        help_btn = QPushButton("?")
        help_btn.setFont(QFont("SF Pro Display", 18))
        help_btn.setFixedSize(45, 45)
        help_btn.setCursor(Qt.PointingHandCursor)
        help_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                color: #78909C;
                border: none;
                border-radius: 22px;
            }
            QPushButton:hover { background-color: #D1C4E9; }
        """)
        help_btn.clicked.connect(self.show_help)
        
        # Ana buton (+)
        add_btn = QPushButton("+")
        add_btn.setFont(QFont("SF Pro Display", 28, QFont.Bold))
        add_btn.setFixedSize(60, 60)
        add_btn.setCursor(Qt.PointingHandCursor)
        add_btn.setStyleSheet("""
            QPushButton {
                background-color: #9575CD;
                color: white;
                border: none;
                border-radius: 30px;
            }
            QPushButton:hover { background-color: #7E57C2; }
        """)
        add_btn.clicked.connect(self.browse_files)
        
        # Ayarlar butonu
        settings_btn = QPushButton("⚙")
        settings_btn.setFont(QFont("SF Pro Display", 18))
        settings_btn.setFixedSize(45, 45)
        settings_btn.setCursor(Qt.PointingHandCursor)
        settings_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                color: #78909C;
                border: none;
                border-radius: 22px;
            }
            QPushButton:hover { background-color: #D1C4E9; }
        """)
        settings_btn.clicked.connect(self.show_settings)
        
        toolbar_layout.addWidget(help_btn)
        toolbar_layout.addSpacing(30)
        toolbar_layout.addWidget(add_btn)
        toolbar_layout.addSpacing(30)
        toolbar_layout.addWidget(settings_btn)
        
        main_layout.addWidget(toolbar)
    
    def browse_files(self):
        if self.is_processing:
            return
        
        folder = QFileDialog.getExistingDirectory(self, "Klasör Seçin")
        if folder:
            self.process_files([folder])
    
    def process_files(self, paths):
        if self.is_processing:
            return
        
        # Desteklenen formatlar
        supported = {'.jpg', '.jpeg', '.png', '.webp'}
        
        # Görüntü dosyalarını bul
        image_files = []
        for path in paths:
            if os.path.isfile(path):
                if Path(path).suffix.lower() in supported:
                    image_files.append(path)
            elif os.path.isdir(path):
                for root, dirs, files in os.walk(path):
                    for file in files:
                        if Path(file).suffix.lower() in supported:
                            image_files.append(os.path.join(root, file))
        
        if not image_files:
            self.status_text.setText("Görüntü bulunamadı")
            self.status_text.setStyleSheet("color: #E57373;")
            return
        
        self.is_processing = True
        self.progress_bar.show()
        self.progress_bar.setValue(0)
        self.main_text.setText("Sıkıştırılıyor...")
        self.sub_text.hide()
        
        # Thread başlat
        self.thread = CompressThread(image_files, self.jpeg_quality, self.png_level)
        self.thread.progress.connect(self.update_progress)
        self.thread.finished_signal.connect(self.on_finished)
        self.thread.start()
    
    def update_progress(self, current, total, processed, saved_mb, original_mb):
        progress = int((current / total) * 100)
        self.progress_bar.setValue(progress)
        self.status_text.setText(f"{processed}/{total} işlendi • {saved_mb:.1f} MB kazanıldı")
        self.status_text.setStyleSheet("color: #5E35B1; margin-top: 10px; margin-bottom: 10px;")
    
    def on_finished(self, processed, total_saved, total_original):
        self.is_processing = False
        
        if total_original > 0:
            reduction = (total_saved / total_original) * 100
        else:
            reduction = 0
        
        self.main_text.setText("Tamamlandı! ✓")
        self.status_text.setText(f"{total_saved:.1f} MB kazanıldı ({reduction:.0f}%)")
        
        # 3 saniye sonra reset
        from PyQt5.QtCore import QTimer
        QTimer.singleShot(3000, self.reset_ui)
    
    def reset_ui(self):
        self.progress_bar.hide()
        self.main_text.setText("Görüntüleri veya klasör sürükleyin!")
        self.sub_text.show()
        self.status_text.setText("")
    
    def show_help(self):
        QMessageBox.information(
            self,
            "Yardım",
            "Görüntü Sıkıştırıcı\n\n"
            "Kullanım:\n"
            "• Görüntü dosyalarını veya klasörleri sürükleyin\n"
            "• Veya + butonuna tıklayarak klasör seçin\n\n"
            "Desteklenen formatlar:\n"
            "• JPEG (.jpg, .jpeg)\n"
            "• PNG (.png)\n"
            "• WebP (.webp)\n\n"
            "İşlem:\n"
            "• Çözünürlük korunur, sadece dosya boyutu küçülür\n"
            "• Orijinal dosyalar sıkıştırılmış hallerle değiştirilir\n"
            "• Klasör yapısı korunur\n\n"
            "Kalite ayarları için ⚙ butonunu kullanın."
        )
    
    def show_settings(self):
        dialog = SettingsDialog(self, self.jpeg_quality, self.png_level)
        if dialog.exec_():
            self.jpeg_quality = dialog.jpeg_quality
            self.png_level = dialog.png_level


def main():
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
