# Polymarket Autonomous Trading Bot

Bu proje, Polymarket tahmin piyasasında çalışan özerk bir ticaret botunun temel bir uygulamasıdır. Bot, piyasaları tarar, basit bir "Adil Değer" (Fair Value) hesaplaması yapar ve Kelly Kriteri kullanarak pozisyon boyutunu belirler.

## ⚠️ YASAL UYARI VE RİSK BİLDİRİMİ

**BU YAZILIM YALNIZCA EĞİTİM VE DENEYSEL AMAÇLIDIR.**

*   **Finansal Kayıp Riski:** Kripto para ticareti ve tahmin piyasaları yüksek risk içerir. Paranızı kaybedebilirsiniz.
*   **Yazılım Hatası:** Bot hatalı kararlar verebilir veya teknik sorunlar nedeniyle işlem yapamayabilir.
*   **Garanti Yoktur:** Bu yazılım "olduğu gibi" sunulmaktadır. Geliştirici herhangi bir kar veya performans garantisi vermez.
*   **Sorumluluk Reddi:** Bu botu kullanarak oluşabilecek her türlü finansal kayıptan tamamen siz sorumlusunuz.

## Özellikler

*   **Otomatik Tarama:** Her 10 dakikada bir piyasaları kontrol eder.
*   **Strateji Çerçevesi:** `strategy.py` içinde kendi istatistiksel modellerinizi entegre edebileceğiniz bir yapı sunar. Mevcut haliyle rastgele bir "fair value" simülasyonu yapar.
*   **Risk Yönetimi:** Kelly Kriteri kullanarak bakiyenizi korumaya çalışır.
*   **Simülasyon Modu (Dry Run):** Gerçek para harcamadan stratejiyi test etmenizi sağlar.

## Kurulum

### Gereksinimler

*   Python 3.8+
*   Polygon ağında MATIC (Gaz ücretleri için) ve USDC (İşlem yapmak için) bulunan bir cüzdan.

### Adım 1: Depoyu Klonlayın ve Klasöre Girin

```bash
cd polymarket_bot
```

### Adım 2: Bağımlılıkları Yükleyin

```bash
pip install -r requirements.txt
```

### Adım 3: Yapılandırma

`.env.example` dosyasının adını `.env` olarak değiştirin ve gerekli bilgileri girin:

```bash
mv .env.example .env
nano .env
```

*   **POLYMARKET_API_KEY:** Polymarket Developer Dashboard'dan alacağınız API anahtarı.
*   **PRIVATE_KEY:** Cüzdanınızın özel anahtarı (Private Key). **Bunu kimseyle paylaşmayın!**
*   **DRY_RUN:** Test etmek için `True`, gerçek işlem yapmak için `False` yapın.

## Çalıştırma

Botu başlatmak için:

```bash
python main.py
```

## Strateji Geliştirme

Botun kalbi `strategy.py` dosyasındadır. `calculate_fair_value` fonksiyonunu kendi algoritmanızla (örneğin; makine öğrenimi modelleri, anket verileri veya arbitraj mantığı) güncelleyerek botu daha akıllı hale getirebilirsiniz.

## Botun Durdurulması

Botu durdurmak için terminalde `Ctrl + C` tuşlarına basın.
