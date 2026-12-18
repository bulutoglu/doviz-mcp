import xml.etree.ElementTree as ET

import httpx
from mcp.server import MCPServer
import truststore

truststore.inject_into_ssl()

mcp = MCPServer("Döviz Kurları", version="0.1.0")

URL = "https://www.tcmb.gov.tr/kurlar/today.xml"


@mcp.tool()
async def guncel_kur(doviz: str = "USD") -> dict:
    """TCMB'den bir dövizin bugünkü alış ve satış kurunu (TL cinsinden) getirir.

    doviz: Döviz kodu, örneğin USD, EUR, GBP.
    """
    async with httpx.AsyncClient(timeout=10, follow_redirects=True) as client:
        yanit = await client.get(URL)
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
    mcp.run()