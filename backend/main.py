import os
from contextlib import asynccontextmanager

import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from tavily import AsyncTavilyClient

# TODO: Import tavily_search from websearch local module
from websearch import tavily_search

load_dotenv()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Runs ONCE at startup: build clients, we will reuse for every request.
    app.state.http_client = httpx.AsyncClient()
    app.state.tavily_client = AsyncTavilyClient(
        api_key=os.environ.get("TAVILY_API_KEY", "")
    )
    yield 
    # Runs ONCE at shutdown: clean up.
    await app.state.http_client.aclose()

app = FastAPI(title="PIEDS-BootCamp", version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    # TODO: add allow origins, allow credentials, allow methods, allow headers
)

# --- SCHEMAS ---
# TODO: Shift the schemas to a standalone file later.
class SearchRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=500, description="The search query.")
    count: int = Field(default=5, ge=1, le=25, description="Number of results to return.")

class SearchResultItem(BaseModel):
    title: str
    url: str
    description: str | None = None

class SearchResponse(BaseModel):
    query: str
    results: list[SearchResultItem]
    count: int


# --- ROUTES ---
# TODO: Shift the routes to a seperate routes file later.
@app.get("/health")
async def health_check():
    return {"status": "ok"}

@app.post("/search", response_model=SearchResponse, tags=["Search"])
async def search_endpoint(request: SearchRequest):
    # TODO: create the webserach module
    # Step 1: initialize the Tavily Client
    tavily_client: AsyncTavilyClient = app.state.tavily_client
    # Step 2: Call the tavily search function (from websearch module)A
    try: 
        raw_results = await tavily_search.search(tavily_client, request.query, request.count)
    except ValueError as e:
        raise HTTPException(status_code=502, detail=str(e))
    # Step 3: format the response (optional)
    results = [
        SearchResultItem(title=r.title, url=r.url, description=r.description)
        for r in raw_results
    ]
    # Step 4: return back the response
    return SearchResponse(query=request.query, results=results, count=len(results))