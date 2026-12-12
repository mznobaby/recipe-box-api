One call total seconds: 1.2378285999875516
Three calls total seconds: 3.535120700020343
Five calls total seconds: 5.960943400161341
12.10.26 sequential synchronous httpx calls to the slow serice on port 5001
When one coroutine calls a blocking function like time.sleep, it blocks the whole event loop so no other coroutines can run until it finishes.
async_http.py sequential-style (await one by one): 4.04 s
async_http.py concurrent with asyncio.gather: 1.53 s