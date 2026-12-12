# DRAFT decision rule for execution model

- **Use plain synchronous code when** the work is simple, small, or just a few calls, and I don’t need extra complexity.

- **Use threads when** I have several blocking I/O calls (like your HTTP test) and I want to overlap their waiting time while keeping a normal sync API.

- **Use async when** I expect lots of I/O operations at larger scale (many network calls, downloads, etc.) and I’m okay designing the app around async from the start.
When a Flask view needs to call several independent HTTP services that are mostly waiting on I/O, we prefer an async + httpx.AsyncClient + asyncio.gather approach, because in our measurements three nutrition calls went from 4.04 s down to 1.53 s when run concurrently.

This does not make the slow service itself faster or increase CPU parallelism; it only overlaps the waiting time of multiple outbound requests.