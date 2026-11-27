from langchain.tools import tool
import requests
from dotenv import load_dotenv
import os 
from tavily import TavilyClient
from rich import print
from bs4 import BeautifulSoup
from readability import Document
import trafilatura 
import re

load_dotenv()

tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

@tool("web_search", return_direct=True)
def web_search(query: str) -> str:
    """
    Perform a web search using the Tavily API.

    Args:
        query (str): The search query.

    Returns:
        str: The search results.
    """
    results = tavily.search(query=query, max_results=5)
    out = []

    for r in results['results']:
        out.append(f"Title: {r['title']}\nURL: {r['url']}\nSnippet: {r['content'][:300]}\n")
    
    return "\n----\n".join(out)

def scrape_url(url: str) -> str:
    """
    Scrape the content of a given URL.

    Args:
        url (str): The URL to scrape.

    Returns:
        str: The scraped content.
    """
    try:
        response = requests.get(url)
        response.raise_for_status()
        html_content = response.text

        # Use readability to extract the main content
        doc = Document(html_content)
        main_content = doc.summary()

        # Use BeautifulSoup to clean up the HTML
        soup = BeautifulSoup(main_content, 'html.parser')
        text_content = soup.get_text(separator='\n', strip=True)

        return text_content
    except Exception as e:
        print(f"[red]Error scraping URL {url}: {e}[/red]")
        return ""