# PDF QR Kod Okuyucu

Bu proje, PDF dosyalarındaki sayfaları tarayarak içlerinde bulunan QR kodları bulan ve listeleyen bir uygulamadır.

## Geliştirme Ortamını Kurma

1. Sanal ortam oluşturun (opsiyonel ama önerilir):
   ```bash
   python -m venv venv
   .\venv\Scripts\activate
   ```
2. Bağımlılıkları yükleyin:
   ```bash
   pip install -r requirements.txt
   ```
3. Uygulamayı çalıştırın:
   ```bash
   python main.py
   ```

## Docker Kullanımı
Docker şu anda bağımlılıkları izole bir şekilde kurmak için ayarlanmıştır. GUI (arayüz) gerektirdiği için Windows üzerinden Docker'da direkt görsel arayüz açılamayabilir. CLI geliştirmeleri için uygundur.
```bash
docker build -t pdf-qr-reader .
```
