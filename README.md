# 🖼️ Image Optimizer Toolkit

Modern görüntü optimizasyon araçları koleksiyonu. PNG'den JPEG'e dönüştürme ve görüntü sıkıştırma işlemlerini hem GUI hem de komut satırı ile yapın.

[English](#english) | [Türkçe](#turkish)

---

<a name="english"></a>
## 🌟 Features

### 1. PNG to JPEG Converter
- **GUI Version**: Drag-and-drop interface with real-time progress
- **CLI Version**: Batch convert entire folders
- Handles transparency by converting to white background
- Preserves image resolution
- Adjustable JPEG quality (1-100)
- Recursive folder processing

### 2. Image Compressor
- **GUI Version**: Modern, user-friendly interface
- **CLI Version**: Batch processing from command line
- Supports JPEG, PNG, and WebP formats
- Lossless PNG compression
- Lossy JPEG compression with quality control
- Original files are replaced only if compressed size is smaller
- Shows exact MB saved and compression percentage

### 3. Clothing Photo Organizer ⭐ NEW
- **GUI Version**: Modern drag-and-drop interface
- **CLI Version**: Batch process multiple clothing folders
- Reorganize from angle-based to color-based structure
- Automatically detect colors from filenames
- Preview mode (dry-run) before actual processing
- Perfect for e-commerce product photography

### 4. Utility Tools
- **Orientation Checker**: Analyze landscape vs portrait images
- **Landscape Lister**: Export list of landscape photos with folder structure
- **Folder Compressor**: Command-line tool for recursive compression

---

## 📦 Installation

### Requirements
- Python 3.7+
- Pillow (PIL)
- PyQt5 (for GUI versions)

### Install Dependencies

```bash
pip install -r requirements.txt
```

Or manually:
```bash
pip install Pillow PyQt5
```

---

## 🚀 Usage

### PNG to JPEG Converter

#### GUI Version
```bash
python png_to_jpeg_gui.py
```
- Drag and drop PNG files or folders
- Click ⚙️ to adjust quality (default: 95%)
- Watch progress in real-time

#### CLI Version
```bash
# Single file
python png_to_jpeg.py image.png

# Entire folder
python png_to_jpeg.py /path/to/folder

# With custom quality
python png_to_jpeg.py folder --quality 90
```

### Image Compressor

#### GUI Version
```bash
cd compressor
python image_compressor_gui.py
```
- Drag and drop images or folders
- Adjust JPEG quality (1-100) and PNG level (0-9)
- See compression results instantly

#### CLI Version
```bash
cd compressor
python image_compressor.py
```
Place images in `input/` folder, compressed versions will be saved to `output/`

#### Folder Compressor (Recursive)
```bash
python compress_folder.py /path/to/folder [jpeg_quality] [png_level]
```
Default: JPEG quality 85%, PNG level 6

### Clothing Photo Organizer

Reorganizes product photos from angle-based folders to color-based folders.

**Before:**
```
Tshirt/
  ├── on/     (front photos: black, white, khaki)
  ├── arka/   (back photos: black, white, khaki)
  ├── sag/    (right side: black, white, khaki)
  └── sol/    (left side: black, white, khaki)
```

**After:**
```
Tshirt/
  ├── siyah/  (black: on.jpg, arka.jpg, sag.jpg, sol.jpg)
  ├── beyaz/  (white: on.jpg, arka.jpg, sag.jpg, sol.jpg)
  └── haki/   (khaki: on.jpg, arka.jpg, sag.jpg, sol.jpg)
```

#### GUI Version
```bash
python reorganize_by_color_gui.py
```
- Drag and drop clothing folder or main folder
- Select "Process ALL clothing folders" for batch processing
- Use "Preview mode" to see changes before applying
- Watch real-time progress

#### CLI Version
```bash
# Single clothing folder (preview)
python reorganize_by_color.py /path/to/Tshirt --dry-run

# Single clothing folder (actual process)
python reorganize_by_color.py /path/to/Tshirt

# All clothing folders in main directory
python reorganize_by_color.py /path/to/ClothingPhotos --all

# Preview all folders first
python reorganize_by_color.py /path/to/ClothingPhotos --all --dry-run
```

**Color Detection:**
Automatically detects colors from filenames (Turkish & English):
- Turkish: siyah, beyaz, haki, gri, lacivert, mavi, kırmızı, yeşil, sarı, mor, pembe, bordo, vizon, bej, etc.
- English: black, white, grey, navy, blue, red, green, yellow, purple, pink, maroon, beige, etc.

### Utility Tools

#### Check Orientations
```bash
python check_orientations.py /path/to/folder
```

#### List Landscape Images
```bash
python list_landscape.py /path/to/folder [output.txt]
```

---

## 📊 Expected Results

### PNG → JPEG Conversion
- **Photos**: 30-50% size reduction
- **Screenshots/Graphics**: 60-80% size reduction
- **Quality**: Minimal visible difference at 95% quality

### JPEG Compression
- **High-quality originals**: 30-40% size reduction
- **Phone photos**: 15-25% size reduction
- **Already compressed**: 5-10% size reduction

### PNG Compression (Lossless)
- **Screenshots**: 20-40% size reduction
- **Photos**: 5-15% size reduction
- **Quality**: NO quality loss (lossless compression)

---

## 🎨 Features in Detail

### Smart Processing
- ✅ Automatic transparency handling (PNG → white background)
- ✅ EXIF data preservation
- ✅ Only replaces files if compression succeeds
- ✅ Safe: Original kept if compressed is larger
- ✅ Recursive folder processing
- ✅ Error handling: Skips corrupted files

### User Interface
- 🎯 Modern, minimalist design
- 🖱️ Drag-and-drop support
- 📊 Real-time progress tracking
- 💾 Shows MB saved and percentage
- ⚙️ Adjustable quality settings
- ❓ Built-in help system

---

## 🖥️ Platform Support

- ✅ **Windows**: Full support
- ✅ **macOS**: Full support (.command launchers included)
- ✅ **Linux**: Full support

---

## 📝 Example Use Cases

### Case 1: Website Optimization
```bash
# Convert PNGs to JPEG
python png_to_jpeg.py ./website-images --quality 85

# Further compress
python compress_folder.py ./website-images 85 4
```
**Result**: ~70-80% total size reduction

### Case 2: Archival Storage
```bash
# Keep high quality but reduce size
python compress_folder.py ./photo-archive 95 6
```
**Result**: ~20-30% size reduction, minimal quality loss

### Case 3: Social Media Preparation
```bash
# Aggressive compression
python png_to_jpeg.py ./social-media --quality 80
python compress_folder.py ./social-media 80 3
```
**Result**: Maximum size reduction for uploads

---

## 🛠️ Technical Details

### Supported Formats
- **Input**: PNG, JPEG, JPG, WebP
- **Output**: JPEG, PNG, WebP (same format after compression)

### Compression Methods
- **JPEG**: Quality-based lossy compression + optimize flag
- **PNG**: Deflate compression levels 0-9 (lossless)
- **WebP**: Quality-based compression with method 4-6

### Safety Features
- Temporary file system (atomic operations)
- Original preserved on error
- Size comparison before replacement
- Proper file handle cleanup
- Error reporting with continue-on-error

---

<a name="turkish"></a>
## 🇹🇷 Türkçe Açıklama

### Özellikler

1. **PNG → JPEG Dönüştürücü**
   - Sürükle-bırak arayüzü
   - Toplu klasör dönüştürme
   - Şeffaflık otomatik beyaz arka plana çevrilir
   - Çözünürlük korunur

2. **Görüntü Sıkıştırıcı**
   - Çözünürlük korunur, sadece dosya boyutu küçülür
   - PNG kayıpsız sıkıştırma
   - JPEG kalite ayarlı sıkıştırma
   - Kazanılan MB ve yüzde gösterir

3. **Kıyafet Fotoğrafı Düzenleyici** ⭐ YENİ
   - Açı bazlı klasörlerden renk bazlı klasörlere dönüştürme
   - Dosya isimlerinden otomatik renk tespiti
   - Önizleme modu (değişiklikleri göster, uygulama)
   - Toplu işleme desteği
   - E-ticaret ürün fotoğrafları için ideal

4. **Yardımcı Araçlar**
   - Oryantasyon kontrolü (yatay/dikey)
   - Yatay fotoğraf listeleme
   - Alt klasör desteği

### Kurulum

```bash
pip install -r requirements.txt
```

### Kullanım

#### PNG'den JPEG'e Çevirme (GUI)
```bash
python png_to_jpeg_gui.py
```
Klasörü sürükle-bırak → Otomatik işleme başlar

#### Görüntü Sıkıştırma (GUI)
```bash
cd compressor
python image_compressor_gui.py
```
Kalite ayarları: ⚙️ butonu

#### Kıyafet Fotoğrafı Düzenleyici (GUI)
```bash
python reorganize_by_color_gui.py
```
- Klasörü sürükle-bırak
- "TÜM kıyafet klasörlerini işle" seçeneğini işaretle
- "Önizleme modu" ile önce kontrol et
- Gerçek zamanlı ilerleme takibi

#### Komut Satırı
```bash
# Klasör sıkıştırma
python compress_folder.py "C:\Fotograflar" 85 6

# PNG'den JPEG'e
python png_to_jpeg.py "C:\Fotograflar" --quality 95

# Kıyafet fotoğrafları düzenleme (önce önizleme)
python reorganize_by_color.py "C:\Kiyafetler\Tshirt" --dry-run

# Gerçek işlem
python reorganize_by_color.py "C:\Kiyafetler\Tshirt"

# Tüm kıyafetler için toplu işlem
python reorganize_by_color.py "C:\Kiyafetler" --all
```

**Renk Tespiti:**
Dosya isimlerinden otomatik tespit eder:
- Türkçe: siyah, beyaz, haki, gri, lacivert, mavi, kırmızı, yeşil, sarı, turuncu, mor, pembe, kahverengi, bordo, vizon, bej, ekru vs.
- English: black, white, grey, navy, blue, red, green, yellow, orange, purple, pink, brown, maroon, beige vs.

**Yapı Değişimi:**
```
Öncesi: Tshirt/on/siyah_on.jpg, beyaz_on.jpg
        Tshirt/arka/siyah_arka.jpg, beyaz_arka.jpg

Sonrası: Tshirt/siyah/on.jpg, arka.jpg
         Tshirt/beyaz/on.jpg, arka.jpg
```

### Beklenen Sonuçlar

- **PNG → JPEG**: %30-80 küçülme
- **JPEG sıkıştırma**: %10-40 küçülme  
- **PNG sıkıştırma**: %5-30 küçülme (kayıpsız)

### Test Edildi
- 1,932 fotoğraf üzerinde test edildi
- 21.5 GB → 4.45 GB (17 GB kazanç)
- %95 JPEG kalitesinde gözle fark edilmez kayıp

---

## 📄 License

MIT License - Use freely for personal or commercial projects.

---

## 🤝 Contributing

Contributions are welcome! Feel free to:
- Report bugs
- Suggest features
- Submit pull requests
- Improve documentation

---

## ⭐ Show Your Support

If this project helped you, please give it a star! ⭐

---

## 📧 Contact

Found a bug or have a question? Open an issue on GitHub.

---

**Made with ❤️ for photographers, designers, and anyone who needs to optimize images.**
