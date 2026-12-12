import time

def count_up_to(n):
    total = 0
    for i in range(n):
        total += i
    return total

def main():
    N = 50_000_000  # adjust down if this is too slow for your machine

    start = time.perf_counter()
    result = count_up_to(N)
    end = time.perf_counter()

    print(f"sequential result: {result}")
    print(f"sequential total: {end - start:.3f} seconds")

if __name__ == "__main__":
    main()