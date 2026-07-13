import asyncio
import time
import httpx

QUERIES = ["fastapi", "httpx", "pydantic", "tavily", "next.js"]

async def fetch(client: httpx.AsyncClient, query: str) -> str:
    """ Make one async HTTP GET and return a short summary line."""
    result = await client.get(
        "https://api.github.com/search/repositories",
        params={"q": query, "per_page": 1},
    )
    result.raise_for_status()
    total = result.json()["total_count"]
    return f"{query} -> {total}:, repos"

async def slow_way(client: httpx.AsyncClient) -> None:
    for q in QUERIES:
        print(await fetch(client, q))

async def fast_way(client: httpx.AsyncClient) -> None:
    results = await asyncio.gather(*(fetch(client, q) for q in QUERIES))
    for line in results:
        print(line)

async def main() -> None:
    async with httpx.AsyncClient() as client:
        print("Sequential (slow):")
        start = time.perf_counter()
        await slow_way(client)
        print(f"    took {time.perf_counter() - start:.2f}s\n")

        print("Concurrent (fast):")
        start = time.perf_counter()
        await fast_way(client)
        print(f"    took {time.perf_counter() - start:.2f}s\n")

if __name__ == "__main__":
    asyncio.run(main())


        