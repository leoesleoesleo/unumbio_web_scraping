import asyncio
from trademarkscraper import TrademarkScraper


BASE_URL = "https://digitalip.cambodiaip.gov.kh"

async def main():
    filings = [
        "KH/49633/12",
        "KH/59286/14",
        "KH/83498/19"
    ]

    scraper = TrademarkScraper(BASE_URL)
    await scraper.run(filings)


if __name__ == "__main__":
    asyncio.run(main())