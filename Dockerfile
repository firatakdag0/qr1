# Python tabanlı imaj kullanıyoruz
FROM python:3.11-slim

# Çalışma dizinini ayarla
WORKDIR /app

# pyzbar için gerekli olan sistem kütüphanelerini yükle (libzbar0)
RUN apt-get update && apt-get install -y \
    libzbar0 \
    && rm -rf /var/lib/apt/lists/*

# Bağımlılıkları kopyala ve yükle
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Uygulama kodlarını kopyala
COPY . .

# Masaüstü uygulaması olduğu için Docker içinde doğrudan çalıştırılmaz (X11 gerekir),
# Ancak CLI kullanımı için komut eklenebilir. 
# CMD ["python", "main.py"]
