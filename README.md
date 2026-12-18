# 💱 Döviz Kurları MCP Server

Claude gibi yapay zekâ asistanlarına **Türkiye Cumhuriyet Merkez Bankası (TCMB)** verileriyle güncel döviz kuru bilgisi sağlayan bir **MCP (Model Context Protocol) server**.

Yapay zekâ modelleri kendi başlarına canlı verilere erişemez. Bu proje, Claude'a TCMB'nin günlük resmi kur verisini çekebileceği bir araç ekler. Kullanıcı "Bugün euro kaç TL?" diye sorduğunda Claude internette tahmin yürütmek yerine bu server'ı çağırır ve resmi kuru döndürür.

![Demo](demo.png)

## Özellikler

- TCMB'nin resmi günlük kur verisini (`today.xml`) kullanır
- Asenkron (`async`) HTTP istekleri ile veri çeker
- Döviz alış ve satış kurlarını TL cinsinden döndürür
- Geçersiz döviz kodlarında anlaşılır hata mesajı verir
- İşletim sisteminin sertifika deposunu kullanarak güvenli bağlantı kurar
- API anahtarı gerektirmez, tamamen ücretsizdir

## Araçlar (Tools)

| Araç | Açıklama | Parametre |
|---|---|---|
| `guncel_kur` | Bir dövizin bugünkü TCMB alış/satış kurunu getirir | `doviz`: USD, EUR, GBP gibi 3 harfli kod (varsayılan: USD) |

Örnek çıktı:

```json
{"doviz": "EUR", "tarih": "17.12.2026", "birim": "1", "alis": "54.7647", "satis": "54.8634"}
```

## Kullanılan Teknolojiler

- **Python 3.12**
- **MCP Python SDK v2** (`MCPServer`)
- **httpx** (asenkron HTTP istemcisi)
- **truststore** (işletim sisteminin sertifika deposunu kullanmak için)
- **xml.etree.ElementTree** (TCMB XML verisini ayrıştırma)
- **Claude Desktop** (MCP istemcisi olarak)

## Nasıl Çalışır?

```
Kullanıcı → Claude → (MCP / stdio) → server.py → TCMB today.xml
                                         ↓
Claude ← kur bilgisi (JSON) ←────────────┘
```

1. Kullanıcı Claude'a döviz ile ilgili bir soru sorar.
2. Claude, araç açıklamasına bakarak `guncel_kur` aracını çağırmaya karar verir.
3. Server, TCMB'den güncel XML dosyasını çeker ve ilgili dövizi bulur.
4. Sonuç Claude'a döner, Claude da cevabı kullanıcıya anlaşılır şekilde sunar.

## Kurulum

### 1. Projeyi indir ve sanal ortam oluştur

```bash
git clone https://github.com/bulutoglu/doviz-mcp.git
cd doviz-mcp
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

### 2. TCMB bağlantısını test et (Claude olmadan)

```bash
python kur.py
```

`kur.py`, MCP olmadan TCMB bağlantısını test eden bağımsız bir betiktir. USD ve EUR kurunu ekrana yazdırır.

### 3. Claude Desktop'a bağla

`claude_desktop_config.json` dosyasına şu bölümü ekle (yolları kendi bilgisayarına göre düzenle):

```json
{
  "mcpServers": {
    "doviz": {
      "command": "C:\\Users\\KULLANICI\\doviz-mcp\\.venv\\Scripts\\python.exe",
      "args": ["C:\\Users\\KULLANICI\\doviz-mcp\\server.py"]
    }
  }
}
```

**Ayar dosyasının konumu (Windows):**
- Normal kurulum: `%APPDATA%\Claude\claude_desktop_config.json`
- Microsoft Store kurulumu: `%LOCALAPPDATA%\Claude-Data\<paket-adı>\claude_desktop_config.json`

> ⚠️ Dosyayı düzenlemeden önce Claude Desktop'ı tamamen kapat (sistem tepsisinden **Quit**). Düzenledikten sonra yeniden aç. Pencereyi X ile kapatmak yeterli değildir.

### 4. Kullan

Claude Desktop'ı yeniden başlattıktan sonra şöyle sorular sorabilirsin. Cevabın üstünde "used doviz integration" satırını görüyorsan Claude aracı kullanmıştır:

- "Bugün dolar kaç TL?"
- "Euro'nun alış ve satış kuru ne kadar?"
- "Sterlin mi daha pahalı, euro mu?"

## Karşılaşılan Sorunlar ve Çözümler

- **MCP SDK v2 değişikliği:** İnternetteki çoğu örnek eski `from mcp.server.fastmcp import FastMCP` yazımını kullanıyor. SDK v2'de bu sınıfın adı `MCPServer` oldu: `from mcp.server import MCPServer`.
- **Claude Desktop ayar dosyasının yeri:** Microsoft Store sürümü ayarları `%APPDATA%` yerine `%LOCALAPPDATA%\Claude-Data\` altında tutuyor.
- **Server'ın görünmemesi:** Claude Desktop ayar dosyasını sadece açılışta okuyor. Uygulamanın sistem tepsisinden tamamen kapatılıp yeniden açılması gerekiyor.
- **`CERTIFICATE_VERIFY_FAILED` hatası:** Python'un varsayılan sertifika listesi TCMB'nin sertifika zincirini doğrulayamayabiliyor ve araç Claude'da sessizce hata veriyordu. Çözüm olarak `truststore` ile işletim sisteminin sertifika deposu kullanıldı. Nedeni, Claude Desktop'ın `mcp-server-doviz.log` dosyasına bakınca anlaşıldı. Log dosyası Windows'ta `%LOCALAPPDATA%\Claude\logs\` klasöründe bulunuyor.

## Geliştirme Fikirleri

- Geçmiş tarihli kur sorgulama
- Belirli bir süredeki kur değişimini hesaplama
- Dövizden dövize çeviri (ör. EUR → USD)
- Altın fiyatlarının eklenmesi

## Veri Kaynağı

Kur verileri [TCMB Gösterge Niteliğindeki Kurlar](https://www.tcmb.gov.tr/kurlar/today.xml) sayfasından alınmaktadır. Hafta sonu ve resmî tatillerde TCMB yeni kur yayımlamaz.