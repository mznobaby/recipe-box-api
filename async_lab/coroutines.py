import asyncio

async def fetch_data():
    print("inside fetch_data")
    return 42

async def process_data():
    print("starting process_data")
    result = await fetch_data()
    print("got from fetch_data:", result)
    processed = result * 2
    print("process done:", processed)
    return processed

async def main():
    print("before await process_data")
    final_result = await process_data()
    print("final result:", final_result)

asyncio.run(main())