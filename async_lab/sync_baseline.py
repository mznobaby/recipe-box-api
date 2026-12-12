import httpx
import time

start = time.perf_counter()
response = httpx.get("http://127.0.0.1:5001/nutrition/eggs")
end = time.perf_counter()
print("One call total seconds:", end - start)

start = time.perf_counter()
httpx.get("http://127.0.0.1:5001/nutrition/eggs")
httpx.get("http://127.0.0.1:5001/nutrition/milk")
httpx.get("http://127.0.0.1:5001/nutrition/rice")
end = time.perf_counter()
print("Three calls total seconds:", end - start)

start = time.perf_counter()
httpx.get("http://127.0.0.1:5001/nutrition/eggs")
httpx.get("http://127.0.0.1:5001/nutrition/milk")
httpx.get("http://127.0.0.1:5001/nutrition/rice")
httpx.get("http://127.0.0.1:5001/nutrition/beans")
httpx.get("http://127.0.0.1:5001/nutrition/chicken")
end = time.perf_counter()
print("Five calls total seconds:", end - start)


