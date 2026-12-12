# Prediction: running 1s, 2s, 3s sleeps together should take about 3 seconds (the longest wait),
# not 6 seconds (the sum).
# Measured on my machine: elapsed seconds ≈ 3.01
#
# Comparison with JavaScript:
# - Similarity: asyncio.gather and Promise.all both run multiple async operations and
#   return results in input order.
# - Difference: in Python, calling an async function makes a coroutine object that
#   does not start running until it is awaited/scheduled; in JS, creating the Promise
#   usually starts the work immediately.

import asyncio
import time

async def task_one():
    print("task_one: start")
    await asyncio.sleep(1)
    print("task_one: end")
    return "one"

async def task_two():
    print("task_two: start")
    await asyncio.sleep(2)
    print("task_two: end")
    return "two"


async def task_three():
    print("task_three: start")
    await asyncio.sleep(3)
    print("task_three: end")
    return "three"

async def main():
    start = time.perf_counter()

    print("starting all three tasks")
    results = await asyncio.gather(
        task_one(),
        task_two(), 
        task_three(),
    )

    elapsed = time.perf_counter() - start

    print("gather results:", results)
    print("elapsed seconds:", elapsed)

asyncio.run(main())