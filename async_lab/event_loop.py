import asyncio
import time


async def slow_with_blocking(name: str):
    print(f"{name}: before blocking sleep")
    await asyncio.sleep(1)
    print(f"{name}: after blocking sleep")


async def main():
    start = asyncio.get_event_loop().time()
    await asyncio.gather(
        slow_with_blocking("A"),
        slow_with_blocking("B"),
    )
    end = asyncio.get_event_loop().time()
    print(f"Total duration: {end - start:.2f} seconds")


if __name__ == "__main__":
    asyncio.run(main())