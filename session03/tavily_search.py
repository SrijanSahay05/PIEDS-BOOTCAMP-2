import asyncio
import os 
import sys 

from typing import Optional

from dotenv import load_dotenv
from pydantic import BaseModel, ValidationError
from tavily import AsyncTavilyClient
from tavily.errors import InvalidAPIKeyError, UsageLimitExceededError

load_dotenv()

SEARCH_DEPTH = "basic" # Basic by default -> fast/cheap || "Advanced" -> deeper/slower/costlier


# Schemas Defintion
class SearchResult(BaseModel):
    title: str
    url: str
    description: Optional[str]= None # the page content / snippet 

class TavilyResult(BaseModel):
    title: str
    url: str
    content: str
    score: float

class TavilySearchResponse(BaseModel):
    query: str
    results: list[TavilyResult]


# Search Function
async def search(
    client: AsyncTavilyClient,
    query: str,
    count: int = 5,
    depth: str = SEARCH_DEPTH,
) -> list[SearchResult]:
    """ Run a web search and return our typed SearchResult list."""

    raw = await client.search(query=query, max_results=count, search_depth=depth)

    try:
        parsed = TavilySearchResponse.model_validate(raw)
    except ValidationError as e:
        raise ValueError(f"unexpected tavily response shapre: {e}") 

    return [
        SearchResult(title=r.title, url=r.url, description=r.content) for r in parsed.results
    ]

def print_results(results: list[SearchResult]) -> None:
    for i, result in enumerate(results, 1):
        print(f"{i}: {result.title}")
        print(f"       {result.url}")
        if result.description:
            print(f"    {result.description}")
        print("---------")

async def main() -> None:
    api_key = os.environ.get("TAVILY_API_KEY")
    if not api_key:
        print("Error: TAVILY API KEY MISSING IN .ENV")
        return 

    client = AsyncTavilyClient(api_key=api_key)
    # query = "What is FastAPI # TODO: switch to taking user input later
    query = input("search query: ")

    try: 
        results = await search(client, query)
    except InvalidAPIKeyError:
        print("Erorr: Tavily API Key invalid")
        return
    except UsageLimitExceededError:
        print("Error: Usage limit exceeded")
        return
    except ValueError as e:
        print(f"Response error: {e}")
        return

    print_results(results)


if __name__ == "__main__":
    asyncio.run(main())

