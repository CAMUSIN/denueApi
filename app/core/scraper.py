import httpx
from bs4 import BeautifulSoup
import logging
from typing import Dict, Any, Optional
import re

logger = logging.getLogger(__name__)

class ScraperService:
    def __init__(self):
        self.client = httpx.AsyncClient(
            timeout=30.0,
            follow_redirects=True,
            headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            }
        )

    async def scrape_website(self, url: str) -> Dict[str, Any]:
        if not url.startswith(("http://", "https://")):
            url = "https://" + url
            
        try:
            response = await self.client.get(url)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, "html.parser")
            
            # Remove script and style elements
            for script in soup(["script", "style"]):
                script.decompose()
                
            # Extract basic info
            title = soup.title.string if soup.title else ""
            meta_desc = soup.find("meta", attrs={"name": "description"})
            description = meta_desc["content"] if meta_desc else ""
            
            # Extract text content
            text = soup.get_text(separator=" ", strip=True)
            # Clean up whitespace
            text = re.sub(r'\s+', ' ', text).strip()
            
            # Extract emails
            emails = list(set(re.findall(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', response.text)))
            
            # Extract social links
            social_links = {}
            for link in soup.find_all("a", href=True):
                href = link["href"]
                if "facebook.com" in href: social_links["facebook"] = href
                if "twitter.com" in href or "x.com" in href: social_links["twitter"] = href
                if "instagram.com" in href: social_links["instagram"] = href
                if "linkedin.com" in href: social_links["linkedin"] = href
            
            return {
                "url": url,
                "title": title.strip() if title else "",
                "description": description.strip() if description else "",
                "content_markdown": text[:5000], # Limit content size
                "found_emails": emails,
                "social_media_links": social_links,
                "status": "success"
            }
            
        except Exception as e:
            logger.error(f"Error scraping {url}: {str(e)}")
            return {
                "url": url,
                "status": "error",
                "error_message": str(e)
            }

    async def close(self):
        await self.client.aclose()

scraper_service = ScraperService()
