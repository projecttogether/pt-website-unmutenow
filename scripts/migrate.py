import os
import requests
from bs4 import BeautifulSoup
import urllib.parse
import re

# Configuration
SOURCE_HTML = "original_index.html"
OUTPUT_DIR = "public"
ASSET_DIRS = {
    "css": "css",
    "js": "js",
    "image": "images",
    "font": "fonts"
}

# Create directories
for dir_name in ASSET_DIRS.values():
    os.makedirs(os.path.join(OUTPUT_DIR, dir_name), exist_ok=True)

def download_file(url, type_key):
    try:
        # Handle data URIs
        if url.startswith("data:"):
            return None # Skip data URIs for now or handle them if needed, but usually they are embedded

        # Resolve relative URLs (though most in WP are absolute)
        # For this script we assume the input HTML has absolute URLs or we resolve them against base
        # But here we are parsing a local file, so we might need to find the base URL from the file content or hardcode it.
        # The original URL is https://unmutenow.org/
        
        if not url.startswith("http"):
            url = urllib.parse.urljoin("https://unmutenow.org/", url)

        filename = os.path.basename(urllib.parse.urlparse(url).path)
        # Clean filename
        filename = re.sub(r'[^\w\-.]', '_', filename)
        
        # Shorten if too long
        if len(filename) > 50:
             filename = filename[-50:]

        filepath = os.path.join(OUTPUT_DIR, ASSET_DIRS[type_key], filename)
        
        # If file doesn't exist, download it
        if not os.path.exists(filepath):
            print(f"Downloading {url} to {filepath}")
            headers = {'User-Agent': 'Mozilla/5.0'}
            response = requests.get(url, headers=headers, timeout=10)
            if response.status_code == 200:
                with open(filepath, 'wb') as f:
                    f.write(response.content)
            else:
                print(f"Failed to download {url}: Status {response.status_code}")
                return None
        
        return os.path.join(ASSET_DIRS[type_key], filename)

    except Exception as e:
        print(f"Error downloading {url}: {e}")
        return None

def migrate():
    with open(SOURCE_HTML, "r", encoding="utf-8") as f:
        soup = BeautifulSoup(f.read(), "html.parser")

    # 1. Process CSS Links
    for link in soup.find_all("link", rel="stylesheet"):
        href = link.get("href")
        if href:
            local_path = download_file(href, "css")
            if local_path:
                link["href"] = local_path

    # 2. Process Scripts
    for script in soup.find_all("script", src=True):
        src = script.get("src")
        if src:
            # Filter out some tracking scripts if desired, or keep them.
            # For now, we try to download everything to maintain functionality.
            if "google-analytics" in src or "googletagmanager" in src:
                continue # Skip analytics for clean static site? Or keep? Let's skip for now to clean up.
            
            local_path = download_file(src, "js")
            if local_path:
                script["src"] = local_path

    # 3. Process Images
    for img in soup.find_all("img"):
        # Handle lazy loading: data-src usually holds the real image
        src = img.get("src")
        data_src = img.get("data-src")
        
        real_url = data_src if data_src else src
        
        if real_url:
            local_path = download_file(real_url, "image")
            if local_path:
                img["src"] = local_path
                # Remove lazy loading attributes to make it a standard static image
                attrs_to_remove = ["data-src", "srcset", "data-srcset", "data-sizes", "loading"]
                for attr in attrs_to_remove:
                    if img.has_attr(attr):
                        del img[attr]
                
                # Verify standard loading
                img["loading"] = "lazy"

    # 4. Clean up
    # Remove WP specific meta tags
    for meta in soup.find_all("meta", attrs={"name": "generator"}):
        meta.extract()
    for link in soup.find_all("link", rel=["EditURI", "wlwmanifest", "shortlink", "https://api.w.org/"]):
        link.extract()

    # 5. Fix internal links
    # Change links starting with https://unmutenow.org/ to / or # if they are essentially the same page
    # Or keep them as is if we are not crawling the whole site yet.
    # For this task, we are mainly recreating the homepage.
    for a in soup.find_all("a", href=True):
        href = a["href"]
        if href == "https://unmutenow.org/" or href == "https://unmutenow.org":
            a["href"] = "index.html"
            
    
    # Save output
    output_html_path = os.path.join(OUTPUT_DIR, "index.html")
    with open(output_html_path, "w", encoding="utf-8") as f:
        f.write(str(soup))
    
    print(f"Migration completed. Output saved to {output_html_path}")

if __name__ == "__main__":
    migrate()
