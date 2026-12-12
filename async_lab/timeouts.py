import asyncio
import httpx

SLOW_SERVICE_URL = "http://localhost:5001"

async def slow_call():
    await asyncio.sleep(2)

async def fast_call():
    await asyncio.sleep(0.1)
    return "fast result"

async def fetch_with_timeout(client, url: str):
    return await asyncio.wait_for(client.get(url), timeout=1.0)

async def main():
    print("slow service URL:", SLOW_SERVICE_URL)
    print("starting partial result demo")
    results = {}

    async with httpx.AsyncClient() as client:
        try:
            response = await fetch_with_timeout(client, SLOW_SERVICE_URL)
            print("HTTP status:", response.status_code)
        except TimeoutError:
            print("HTTP call TIMED OUT")


if __name__ == "__main__":
    asyncio.run(main())