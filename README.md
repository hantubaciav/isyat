# IsYatırım Tarihi Veri Toplayıcı

**BIST piyasası için güvenilir ve profesyonel veri toplama sistemi**  

Bu araç, Türkiye’de işlem gören hisse senetlerinin geçmiş fiyat verilerini toplamak için geliştirilmiştir. Gelişmiş hata yönetimi ve devam edebilme özelliği sayesinde veri kaybı yaşamadan büyük veri setlerini indirebilirsin.

---

## Özellikler

- ✅ **Veri kaybı yok** – Veriler parçalara bölünerek indiriliyor ve doğrulama yapılıyor  
- ✅ **Hata toleranslı** – Bağlantı koparsa otomatik yeniden deneme + oturum yönetimi  
- ✅ **Devam edebilir** – İndirilen veri yarıda kalırsa kaldığı yerden devam edebiliyor  
- ✅ **Esnek ve hızlı** – Asenkron çalışan işçi süreçleri + ayarlanabilir eş zamanlılık  
- ✅ **Kurumsal çıktılar** – Bölümlere ayrılmış Parquet veya CSV dosyaları  
- ✅ **Gelişmiş kayıt tutma** – Yapılandırılmış loglar + dosya döndürme  

---

## Kurulum

```bash
# Projeyi indir ve bağımlılıkları yükle
git clone <repo_link>
cd <repo_adi>
pip install -r requirements.txt

```bash
# Install
pip install -r requirements.txt

# Test single ticker
python -m src.main --tickers-file test_tickers.txt --start 2020-01-01

# Full BIST100 (production)
python -m src.main --tickers-file bist100.txt --start 2000-01-01 --workers 4