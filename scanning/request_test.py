import asyncio
import httpx

BASE_URL = "https://digitalip.cambodiaip.gov.kh"


async def search_trademark(filing_number: str):
    url = f"{BASE_URL}/api/v1/web/trademark-search"

    payload = {
        "data": {
            "page": 1,
            "perPage": 20,
            "search": {
                "key": "all",
                "value": filing_number  # 🔥 aquí metemos el filing number
            },
            "filter": {
                "province": [],
                "country": [],
                "status": [],
                "applicationType": [],
                "markFeature": [],
                "classification": [],
                "date": [],
                "fillDate": [],
                "regisDate": [],
                "receptionDate": []
            },
            "advanceSearch": [
                {
                    "type": "all",
                    "strategy": "contains_word",
                    "selectedValues": [],
                    "inputValue": "",
                    "connectingOperator": "OR"
                }
            ],
            "isAdvanceSearch": False,
            "dateOption": ""
        }
    }

    async with httpx.AsyncClient(timeout=30) as client:
        response = await client.post(url, json=payload)

        print("STATUS:", response.status_code)

        data = response.json()
        print("RESULT:", data)


async def main():
    await search_trademark("KH/59286/14")


if __name__ == "__main__":
    asyncio.run(main())