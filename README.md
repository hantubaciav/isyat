# IsYatırım Tarihi Veri Toplayıcı


[![Python](https://img.shields.io/badge/python-3.12-blue?logo=python)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![Build](https://img.shields.io/github/actions/workflow/status/hantubaciav/isyat/python-app.yml?branch=main)](https://github.com/hantubaciav/isyat/actions)
[![Issues](https://img.shields.io/github/issues/hantubaciav/isyat)](https://github.com/hantubaciav/isyat/issues)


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


Kullanım
Tek bir hisseyi test etmek
python -m src.main --tickers-file test_tickers.txt --start 2020-01-01

Tüm BIST100 verisini indirmek
python -m src.main --tickers-file bist100.txt --start 2000-01-01 --workers 4

--tickers-file: İndirilecek hisse kodlarının listesi
--start: Veri indirmeye başlama tarihi (YYYY-MM-DD)
--workers: Aynı anda çalışacak işçi sayısı (hız için)