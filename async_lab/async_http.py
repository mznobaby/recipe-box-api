import asyncio
import httpx
import time

async def fetch_ingredient(client, ingredient: str):
    response = await client.get(f"http://localhost:5001/nutrition/{ingredient}")
    print(f"{ingredient} status:", response.status_code)
    print(f"{ingredient} body:", response.text[:80])
    print("-" * 40)

async def main():
    async with httpx.AsyncClient() as client:
        tasks = [
            fetch_ingredient(client, "tomato"),
            fetch_ingredient(client, "egg"),
            fetch_ingredient(client, "cheddar"),
        ]
        await asyncio.gather(*tasks)

if __name__ == "__main__":
    start = time.perf_counter()
    asyncio.run(main())
    end = time.perf_counter()
    print(f"Total elapsed: {end - start:.2f} seconds")