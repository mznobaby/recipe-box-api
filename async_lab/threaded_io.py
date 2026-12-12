import time
import requests
from concurrent.futures import ThreadPoolExecutor

URL = "http://localhost:5001/slow"  # use the same URL you used before

def fetch_one(n):
    # n is just a label so we can see which call finished
    response = requests.get(URL)
    return f"call {n}: {response.text}"

def main():
    start = time.perf_counter()

    # run 3 calls in a small thread pool
    with ThreadPoolExecutor(max_workers=3) as executor:
        futures = []
        for i in range(1, 4):
            futures.append(executor.submit(fetch_one, i))

        # collect results; this waits for each future to finish
        for future in futures:
            print(future.result())

    end = time.perf_counter()
    print(f"threaded total: {end - start:.3f} seconds")

if __name__ == "__main__":
    main()