import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from typing import List, Dict, Any, Optional

def fetch_page(url: str, timeout: int = 10, user_agent: str = None) -> Optional[requests.Response]:
    headers = {"User-Agent": user_agent or "Mozilla/5.0"}
    try:
        response = requests.get(url, timeout=timeout, headers=headers)
        response.raise_for_status()
        return response
    except requests.exceptions.RequestException as e:
        print(f"Erreur lors de la récupération de {url} : {e}")
        return None

def extract_titles(soup: BeautifulSoup) -> List[Dict[str, str]]:
    titles = []
    for level in ['h1', 'h2', 'h3']:
        for tag in soup.find_all(level):
            titles.append({"type": tag.name, "texte": tag.get_text(strip=True)})
    return titles

def extract_paragraphs(soup: BeautifulSoup) -> List[str]:
    return [p.get_text(strip=True) for p in soup.find_all('p') if p.get_text(strip=True)]

def extract_links(soup: BeautifulSoup, base_url: str) -> List[Dict[str, str]]:
    links = []
    for a in soup.find_all('a', href=True):
        href = a['href']
        text = a.get_text(strip=True)
        absolute_url = urljoin(base_url, href)
        links.append({"texte": text if text else "[sans texte]", "url": absolute_url})
    return links

def extract_images(soup: BeautifulSoup, base_url: str) -> List[Dict[str, str]]:
    images = []
    for img in soup.find_all('img', src=True):
        src = img['src']
        alt = img.get('alt', '')
        absolute_src = urljoin(base_url, src)
        images.append({"source": absolute_src, "alt": alt, "titre": img.get('title', '')})
    return images

def extract_full_text(soup: BeautifulSoup) -> str:
    return soup.get_text(separator='\n', strip=True)

def extract_data(soup: BeautifulSoup, base_url: str, data_types: List[str]) -> Dict[str, Any]:
    results = {}
    if "titres (h1-h3)" in data_types:
        results["titres"] = extract_titles(soup)
    if "paragraphes" in data_types:
        results["paragraphes"] = extract_paragraphs(soup)
    if "liens" in data_types:
        results["liens"] = extract_links(soup, base_url)
    if "images" in data_types:
        results["images"] = extract_images(soup, base_url)
    if "tous les textes" in data_types:
        results["texte_complet"] = extract_full_text(soup)
    return results

def follow_internal_links(start_url: str, data_types: List[str], timeout: int = 10,
                          user_agent: str = None, max_pages: int = 3) -> List[Dict[str, Any]]:
    all_results = []
    visited = set([start_url])
    to_visit = [start_url]
    domain = urlparse(start_url).netloc

    while to_visit and len(visited) <= max_pages:
        current_url = to_visit.pop(0)
        response = fetch_page(current_url, timeout, user_agent)
        if response and response.status_code == 200:
            soup = BeautifulSoup(response.content, 'html.parser')
            page_data = extract_data(soup, current_url, data_types)
            all_results.append({"url": current_url, "data": page_data})
            for a in soup.find_all('a', href=True):
                link = urljoin(current_url, a['href'])
                if urlparse(link).netloc == domain and link not in visited:
                    visited.add(link)
                    to_visit.append(link)
    return all_results