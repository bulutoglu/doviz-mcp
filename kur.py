import httpx
import xml.etree.ElementTree as ET
import truststore

truststore.inject_into_ssl()

URL = "https://www.tcmb.gov.tr/kurlar/today.xml"


def guncel_kur(doviz: str = "USD") -> dict:
    """TCMB'den bugünkü alış ve satış kurunu getirir."""
    yanit = httpx.get(URL, timeout=10, follow_redirects=True)
    yanit.raise_for_status()

    kok = ET.fromstring(yanit.content)
    tarih = kok.get("Tarih")

    for c in kok.findall("Currency"):
        if c.get("CurrencyCode") == doviz.upper():
            return {
                "doviz": c.get("CurrencyCode"),
                "tarih": tarih,
                "birim": c.findtext("Unit"),
                "alis": c.findtext("ForexBuying"),
                "satis": c.findtext("ForexSelling"),
            }

    raise ValueError(f"{doviz} diye bir döviz kodu bulunamadı")


if __name__ == "__main__":
    print(guncel_kur("USD"))
    print(guncel_kur("EUR"))