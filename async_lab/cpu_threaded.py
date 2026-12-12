import time
from concurrent.futures import ThreadPoolExecutor

def count_up_to(n):
    total = 0
    for i in range(n):
        total += i
    return total

def main():
    N = 50_000_000  # same as in cpu_sequential.py
    NUM_THREADS = 2

    start = time.perf_counter()

    with ThreadPoolExecutor(max_workers=NUM_THREADS) as executor:
        futures = []
        for _ in range(NUM_THREADS):
            futures.append(executor.submit(count_up_to, N))

        results = [f.result() for f in futures]

    end = time.perf_counter()

    print(f"threaded results: {results}")
    print(f"threaded total: {end - start:.3f} seconds")

if __name__ == "__main__":
    main()