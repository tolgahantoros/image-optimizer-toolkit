"""
PNG to JPEG Converter - Modern GUI (PyQt5)
Bamboo tarzı minimalist sürükle-bırak arayüzü.
PNG dosyaları silinir ve yerlerine JPG dosyaları yazılır.
"""

import sys
import os
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QProgressBar, QFileDialog, QMessageBox,
    QDialog, QSlider, QGraphicsOpacityEffect
)
from PyQt5.QtCore import Qt, QThread, pyqtSignal, QMimeData
from PyQt5.QtGui import QFont, QDragEnterEvent, QDropEvent, QPixmap
from PIL import Image


class ConvertThread(QThread):
    """Dönüştürme işlemi için thread"""
    progress = pyqtSignal(int, int, int)  # current, total, converted
    finished_signal = pyqtSignal(int)  # converted count
    error = pyqtSignal(str)
    
    def __init__(self, png_files, quality):
        super().__init__()
        self.png_files = png_files
        self.quality = quality
    
    def run(self):
        converted = 0
        total = len(self.png_files)
        
        for i, png_path in enumerate(self.png_files):
            try:
                jpg_path = os.path.splitext(png_path)[0] + '.jpg'
                self.convert_png_to_jpeg(png_path, jpg_path, self.quality)
                os.remove(png_path)
                converted += 1
            except Exception as e:
                print(f"Hata: {e}")
            
            self.progress.emit(i + 1, total, converted)
        
        self.finished_signal.emit(converted)
    
    def convert_png_to_jpeg(self, input_path, output_path, quality):
        with Image.open(input_path) as img:
            if img.mode in ('RGBA', 'LA', 'P'):
                background = Image.new('RGB', img.size, (255, 255, 255))
                if img.mode == 'P':
                    img = img.convert('RGBA')
                if img.mode == 'RGBA':
                    background.paste(img, mask=img.split()[-1])
                else:
                    background.paste(img)
                img = background
            elif img.mode != 'RGB':
                img = img.convert('RGB')
            img.save(output_path, 'JPEG', quality=quality)


class DropZone(QWidget):
    """Sürükle-bırak alanı"""
    files_dropped = pyqtSignal(list)
    clicked = pyqtSignal()
    
    def __init__(self):
        super().__init__()
        self.setAcceptDrops(True)
        self.setCursor(Qt.PointingHandCursor)
        
    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
            self.setStyleSheet("background-color: rgba(209, 196, 233, 0.5);")
    
    def dragLeaveEvent(self, event):
        self.setStyleSheet("background-color: transparent;")
    
    def dropEvent(self, event: QDropEvent):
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
    def __init__(self, parent, current_quality):
        super().__init__(parent)
        self.setWindowTitle("Ayarlar")
        self.setFixedSize(300, 150)
        self.setStyleSheet("background-color: #EDE7F6;")
        
        self.quality = current_quality
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 20, 30, 20)
        
        # Başlık
        title = QLabel("JPEG Kalitesi")
        title.setFont(QFont("SF Pro Display", 14, QFont.Bold))
        title.setStyleSheet("color: #546E7A;")
        layout.addWidget(title)
        
        # Slider container
        slider_layout = QHBoxLayout()
        
        self.slider = QSlider(Qt.Horizontal)
        self.slider.setRange(1, 100)
        self.slider.setValue(current_quality)
        self.slider.setStyleSheet("""
            QSlider::groove:horizontal { background: #D1C4E9; height: 6px; border-radius: 3px; }
            QSlider::handle:horizontal { background: #9575CD; width: 18px; margin: -6px 0; border-radius: 9px; }
            QSlider::sub-page:horizontal { background: #9575CD; border-radius: 3px; }
        """)
        self.slider.valueChanged.connect(self.update_label)
        
        self.value_label = QLabel(f"{current_quality}%")
        self.value_label.setFont(QFont("SF Pro Display", 12))
        self.value_label.setStyleSheet("color: #78909C;")
        self.value_label.setFixedWidth(45)
        
        slider_layout.addWidget(self.slider)
        slider_layout.addWidget(self.value_label)
        layout.addLayout(slider_layout)
        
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
        save_btn.clicked.connect(self.accept)
        layout.addWidget(save_btn)
    
    def update_label(self, value):
        self.value_label.setText(f"{value}%")
        self.quality = value


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.quality = 95
        self.is_processing = False
        self.setup_ui()
    
    def _create_opacity_effect(self, opacity):
        effect = QGraphicsOpacityEffect()
        effect.setOpacity(opacity)
        return effect
    
    def setup_ui(self):
        self.setWindowTitle("PNG → JPEG")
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
        logo_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logo3.png")
        if os.path.exists(logo_path):
            pixmap = QPixmap(logo_path)
            pixmap = pixmap.scaled(200, 200, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            self.icon_label.setPixmap(pixmap)
            self.icon_label.setStyleSheet("background-color: transparent;")
        self.icon_label.setGraphicsEffect(self._create_opacity_effect(0.6))
        center_layout.addWidget(self.icon_label)
        
        # Ana metin
        self.main_text = QLabel("PNG veya klasör sürükleyin!")
        self.main_text.setFont(QFont("SF Pro Display", 18))
        self.main_text.setAlignment(Qt.AlignCenter)
        self.main_text.setStyleSheet("color: #546E7A; margin-top: 15px;")
        center_layout.addWidget(self.main_text)
        
        # Durum metni
        self.status_text = QLabel("")
        self.status_text.setFont(QFont("SF Pro Display", 14))
        self.status_text.setAlignment(Qt.AlignCenter)
        self.status_text.setStyleSheet("color: #78909C;")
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
        
        # PNG dosyalarını bul
        png_files = []
        for path in paths:
            if os.path.isfile(path) and path.lower().endswith('.png'):
                png_files.append(path)
            elif os.path.isdir(path):
                for root, dirs, files in os.walk(path):
                    for file in files:
                        if file.lower().endswith('.png'):
                            png_files.append(os.path.join(root, file))
        
        if not png_files:
            self.status_text.setText("PNG bulunamadı")
            self.status_text.setStyleSheet("color: #E57373;")
            return
        
        self.is_processing = True
        self.progress_bar.show()
        self.progress_bar.setValue(0)
        self.main_text.setText("Dönüştürülüyor...")
        
        # Thread başlat
        self.thread = ConvertThread(png_files, self.quality)
        self.thread.progress.connect(self.update_progress)
        self.thread.finished_signal.connect(self.on_finished)
        self.thread.start()
    
    def update_progress(self, current, total, converted):
        progress = int((current / total) * 100)
        self.progress_bar.setValue(progress)
        self.status_text.setText(f"{converted}/{total} dönüştürüldü")
        self.status_text.setStyleSheet("color: #78909C;")
    
    def on_finished(self, converted):
        self.is_processing = False
        self.main_text.setText("Tamamlandı! ✓")
        self.status_text.setText(f"{converted} PNG → JPG")
        
        # 3 saniye sonra reset
        from PyQt5.QtCore import QTimer
        QTimer.singleShot(3000, self.reset_ui)
    
    def reset_ui(self):
        self.progress_bar.hide()
        self.main_text.setText("PNG veya klasör sürükleyin!")
        self.status_text.setText("")
    
    def show_help(self):
        QMessageBox.information(
            self,
            "Yardım",
            "PNG → JPEG Dönüştürücü\n\n"
            "Kullanım:\n"
            "• PNG dosyalarını veya klasörleri sürükleyin\n"
            "• Veya + butonuna tıklayarak klasör seçin\n\n"
            "İşlem:\n"
            "• Tüm PNG dosyaları JPEG'e dönüştürülür\n"
            "• Orijinal PNG dosyaları silinir\n"
            "• Klasör yapısı korunur\n\n"
            "Kalite ayarı için ⚙ butonunu kullanın."
        )
    
    def show_settings(self):
        dialog = SettingsDialog(self, self.quality)
        if dialog.exec_():
            self.quality = dialog.quality


def main():
    app = QApplication(sys.argv)
    app.setStyle('Fusion')  # Tutarlı görünüm için
    
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
