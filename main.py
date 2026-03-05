from fastapi import FastAPI
from pydantic import BaseModel
import re

def extract_symtoms(user_text: str):
    symtoms = re.findall(r"\b(headache|fever|nausea|fatigue|pain)\b", user_text.lower())
    return list(set(symtoms))

# can ignore this function 
def get_diagnosis(symptoms: list[str]) -> str:
    # suggest some possible medical diagnosis for this symptoms and cure for them
    pass

import requests
from bs4 import BeautifulSoup

def search_pubmed(disease, max_results=5, use_mock_if_empty=True):
    base_url = "https://pubmed.ncbi.nlm.nih.gov"
    search_url = f"{base_url}/?term={disease.replace(' ', '+')}"
    
    headers = {
        "User-Agent": "Mozilla/5.0"
    }
    
    response = requests.get(search_url, headers=headers)
    response.raise_for_status()
    
    soup = BeautifulSoup(response.text, "html.parser")
    
    # Check if no results found
    no_results = soup.find("div", class_="no-results-message")
    
    if no_results:
        if use_mock_if_empty:
            return [{
                "title": f"No results found for '{disease}'",
                "abstract": "No abstract available.",
                "authors": [],
                "publication_date": "",
                "article_url": ""
            }]
        else:
            return []
    
    # Extract article links
    links = soup.find_all("a", class_="docsum-title")
    
    if not links:
        if use_mock_if_empty:
            return [{
                "title": f"No results found for '{disease}'",
                "abstract": "No abstract available.",
                "authors": [],
                "publication_date": "",
                "article_url": ""
            }]
        else:
            return []
    
    article_urls = []
    for link in links[:max_results]:
        href = link.get("href")
        article_urls.append(base_url + href)
    
    results = []
    
    # Visit each article page
    for url in article_urls:
        article_response = requests.get(url, headers=headers)
        article_response.raise_for_status()
        
        article_soup = BeautifulSoup(article_response.text, "html.parser")
        
        # Title
        title_tag = article_soup.find("h1", class_="heading-title")
        title = title_tag.get_text(strip=True) if title_tag else ""
        
        # Abstract (handles multiple abstract sections)
        abstract_parts = article_soup.find_all("div", class_="abstract-content")
        abstract = " ".join([a.get_text(" ", strip=True) for a in abstract_parts])
        
        # Authors
        authors = []
        author_tags = article_soup.find_all("a", class_="full-name")
        for author in author_tags:
            authors.append(author.get_text(strip=True))
        
        # Publication date
        citation = article_soup.find("span", class_="cit")
        publication_date = citation.get_text(strip=True) if citation else ""
        
        results.append({
            "title": title,
            "abstract": abstract,
            "authors": authors,
            "publication_date": publication_date,
            "article_url": url
        })
    
    return results

# query -> extract symtoms -> pubmed extract articles -> pass to LLM and generate a summary of the articles
# -> response (summarized text)

class UserRequest(BaseModel):
    query: str

def diagnosis(data: UserRequest):
    symtoms = extract_symtoms(data.query)
    pubmed_articles = search_pubmed

app = FastAPI()


if __name__ == "__main__":
    main()
