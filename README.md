# Google Maps Excel Konum Genişletici

Excel dosyasındaki Google Maps kısa URL'lerini genişleterek koordinat ve adres bilgilerini çıkaran Python aracı.

## Özellikler

- Google Maps kısa URL'lerini (`maps.app.goo.gl`) genişletme
- URL'lerden enlem ve boylam koordinatlarını çıkarma
- Koordinatlardan adres bilgisi alma (sokak, bina no, mahalle, ilçe, il)
- Google Geocoding API veya Nominatim (OpenStreetMap) desteği
- Sonuçları Excel dosyasına kaydetme

## Gereksinimler

```
pandas
openpyxl
requests
python-dotenv
```

## Kurulum

1. Gereksinimleri yükleyin:
```bash
pip install pandas openpyxl requests python-dotenv
```

2. `.env.example` dosyasını `.env` olarak kopyalayın ve API anahtarınızı ekleyin:
```bash
cp .env.example .env
```

3. `.env` dosyasını düzenleyerek Google API anahtarınızı girin:
```
GOOGLE_API_KEY=your_api_key_here
```

> **Not:** Google API anahtarı opsiyoneldir. Sağlanmazsa Nominatim (OpenStreetMap) kullanılır.

## Kullanım

1. `KONUMLAR.xlsx` dosyasını hazırlayın:
   - İlk sütun: Apartman/konum adı
   - İkinci sütun: Google Maps URL'si

2. Scripti çalıştırın:
```bash
python expand_google_maps.py
```

3. Sonuçlar `SONUCLAR.xlsx` dosyasına kaydedilir.

## Çıktı Formatı

| Sütun | Açıklama |
|-------|----------|
| Apartman | Konum adı |
| Enlem | Latitude |
| Boylam | Longitude |
| Sokak | Sokak/cadde adı |
| Bina/Kapı No | Bina numarası |
| Mahalle | Mahalle adı |
| İlçe | İlçe adı |
| İl | İl/şehir adı |
| Posta Kodu | Posta kodu |
| Tam Adres | Formatlanmış tam adres |
| URL | Genişletilmiş Google Maps URL'si |

## Desteklenen URL Formatları

- `https://maps.app.goo.gl/xxxxx`
- `https://www.google.com/maps/search/lat,lng`
- `https://www.google.com/maps/@lat,lng`
- `https://maps.google.com/?q=lat,lng`

## Lisans

MIT
