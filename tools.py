from langchain.tools import tool
import requests
from bs4 import BeautifulSoup
from tavily import TavilyClient
import os
from dotenv import load_dotenv

load_dotenv()

tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))


def raw_search(query: str):
    """Return raw Tavily results."""
    return tavily.search(query=query, max_results=5)


@tool
def web_search(query: str) -> str:
    """Search the web for recent and reliable information on a topic."""

    result = raw_search(query)

    out = []

    for i in result["results"]:
        out.append(
            f"Title: {i['title']}\n"
            f"URL: {i['url']}\n"
            f"Snippet: {i['content'][:300]}\n"
        )

    return "\n------\n".join(out)


@tool
def scrape_url(url: str) -> str:
    """Scrape and return clean text content from a given URL."""

    print(f"\nSCRAPING URL: {url}")

    try:
        resp = requests.get(
            url,
            timeout=10,
            headers={"User-Agent": "Mozilla/5.0"}
        )

        soup = BeautifulSoup(resp.text, "html.parser")

        for tag in soup(["script", "style", "nav", "footer"]):
            tag.decompose()

        return soup.get_text(separator=" ", strip=True)[:3000]

    except Exception as e:
        return f"Error scraping URL: {str(e)}"