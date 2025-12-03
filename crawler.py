import requests
from bs4 import BeautifulSoup
import time
from urllib.parse import urljoin, urlparse
import json
from urllib.robotparser import RobotFileParser

SEED_URLS = [
    "https://en.wikipedia.org/wiki/List_of_National_Basketball_Association_players",
    "https://en.wikipedia.org/wiki/2024%E2%80%9325_Toronto_Raptors_season",
    "https://en.wikipedia.org/wiki/2024_Toronto_Blue_Jays_season",
    "https://en.wikipedia.org/wiki/National_Basketball_Association",
    "https://en.wikipedia.org/wiki/Basketball"
]

MAX_PAGES = 500
CRAWL_DELAY_SECONDS = 1.0 
BASE_DOMAIN = "en.wikipedia.org" 

USER_AGENT = 'StudentProjectBot/1.0 (Educational Project; mailto:dpersaud12@gmail.com)'

# --- Data Storage ---
DOCUMENTS = {}
LINK_GRAPH_EDGES = set()
PAGES_VISITED = set()
DOMAIN_LAST_VISITED = {} 
ROBOTS_PARSERS = {} 

def get_robot_parser(base_url):
    """
    Fetches robots.txt using requests (with our polite User-Agent) 
    instead of urllib (which Wikipedia blocks).
    """
    domain = urlparse(base_url).netloc
    if domain in ROBOTS_PARSERS:
        return ROBOTS_PARSERS[domain]
    
    rp = RobotFileParser()
    robots_url = f"{urlparse(base_url).scheme}://{domain}/robots.txt"
    rp.set_url(robots_url)
    
    try:
        print(f"Reading robots.txt for {domain}...")
        # Use requests to fetch with our Custom User-Agent
        response = requests.get(robots_url, headers={'User-Agent': USER_AGENT}, timeout=5)
        
        if response.status_code == 200:
            # Parse the lines we downloaded
            rp.parse(response.text.splitlines())
        else:
            print(f"Warning: robots.txt returned status {response.status_code}")
            
    except Exception as e:
        print(f"Warning: Could not fetch robots.txt (assuming safe): {e}")
    
    ROBOTS_PARSERS[domain] = rp
    return rp

def can_fetch_safe(url):
    try:
        rp = get_robot_parser(url)
        return rp.can_fetch(USER_AGENT, url)
    except Exception:
        return True 

def is_valid_and_local(url):
    parsed = urlparse(url)
    # Filter out special Wikipedia namespaces (Talk, Category, Help, etc.) to keep content focused
    bad_prefixes = ['/wiki/Talk:', '/wiki/User:', '/wiki/User_talk:', 
                    '/wiki/Wikipedia:', '/wiki/Wikipedia_talk:', 
                    '/wiki/File:', '/wiki/Template:', '/wiki/Help:', '/wiki/Category:']
    
    is_content = not any(parsed.path.startswith(prefix) for prefix in bad_prefixes)
    
    return (parsed.netloc == BASE_DOMAIN and 
            parsed.scheme in ['http', 'https'] and 
            is_content and
            not parsed.fragment)

def extract_links(soup, base_url):
    outgoing_links = set()
    for a_tag in soup.find_all('a', href=True):
        href = a_tag['href']
        absolute_url = urljoin(base_url, href).split('#')[0] 
        if is_valid_and_local(absolute_url):
            outgoing_links.add(absolute_url)
    return outgoing_links

def extract_text(soup):
    for element in soup(['script', 'style', 'nav', 'footer', 'header', 'aside', 'table', 'img']):
        element.decompose()
    return " ".join(soup.get_text().split()).strip()

def polite_fetch(url):
    # 1. Check Robots.txt
    if not can_fetch_safe(url):
        print(f"BLOCKED by robots.txt: {url} -> Skipping...")
        return None

    # 2. Politeness Delay
    netloc = urlparse(url).netloc
    if netloc in DOMAIN_LAST_VISITED:
        elapsed = time.time() - DOMAIN_LAST_VISITED[netloc]
        if elapsed < CRAWL_DELAY_SECONDS:
            time.sleep(CRAWL_DELAY_SECONDS - elapsed)
            
    try:
        headers = {'User-Agent': USER_AGENT}
        response = requests.get(url, timeout=10, headers=headers)
        
        if response.status_code == 200:
            DOMAIN_LAST_VISITED[netloc] = time.time()
            return response.text
        elif response.status_code == 429:
            print(f"⚠️ Rate Limited (429) at {url}. Waiting 10s...")
            time.sleep(10) # Back off for 10 seconds
            return None
        else:
            print(f" Failed ({response.status_code}) at {url}")
            return None
            
    except Exception as e:
        print(f"Error fetching {url}: {e}")
    return None

def crawl():
    queue = list(SEED_URLS)
    print(f"Starting crawl with {len(queue)} seed URLs...")
    
    consecutive_failures = 0
    
    while queue and len(PAGES_VISITED) < MAX_PAGES:
        current_url = queue.pop(0)
        
        if current_url in PAGES_VISITED:
            continue
            
        print(f"Crawling ({len(PAGES_VISITED) + 1}/{MAX_PAGES}): {current_url}")
        
        html_content = polite_fetch(current_url)
        
        if html_content:
            consecutive_failures = 0
            PAGES_VISITED.add(current_url) # Only add to visited if success
            
            soup = BeautifulSoup(html_content, 'html.parser')
            DOCUMENTS[current_url] = extract_text(soup)
            
            outgoing_links = extract_links(soup, current_url)
            for link in outgoing_links:
                LINK_GRAPH_EDGES.add((current_url, link))
                if link not in PAGES_VISITED and link not in queue:
                    queue.append(link)
        else:
            consecutive_failures += 1
            if consecutive_failures > 10:
                print("Warning: Many consecutive failures. Checking queue...")

    # Save Results
    with open('corpus_documents.json', 'w', encoding='utf-8') as f:
        json.dump(DOCUMENTS, f, indent=4)
    with open('link_edges.json', 'w') as f:
        json.dump(list(LINK_GRAPH_EDGES), f, indent=4)
        
    print(f"\n--- Crawl Complete! Found {len(DOCUMENTS)} documents. ---")

if __name__ == '__main__':
    crawl()