import os
import re
import requests
import urllib.parse

# Configuration
CSS_DIR = "public/css"
OUTPUT_DIR = "public"
ASSET_DIRS = {
    "image": "images",
    "font": "fonts"
}

# Regex to find url(...)
URL_REGEX = re.compile(r'url\((?![\'"]?data:)([\'"]?)(.*?)\1\)')

def download_asset(url, source_css_url_base):
    try:
        # Resolve absolute URL
        # All original assets are on https://unmutenow.org/
        # But we need to be careful. The URL in CSS might be relative to the CSS file location on the server.
        # Most WP CSS files are themes/media etc.
        
        # Heuristic: if it starts with http, use it.
        # If it starts with /, prepend domain.
        # If relative, resolve against the CSS file's original location? 
        # But we downloaded CSS files to public/css naming them by their filename.
        # We don't easily know the original URL of the CSS file unless we track it.
        # However, checking the migration script, we see the CSS URLs were:
        # https://unmutenow.org/wp-content/cache/autoptimize/css/...
        # So relative URLs in there would be relative to that path.
        
        # Best guess for now: try to resolve against https://unmutenow.org/ if it looks like a root path
        # or just try to find it.
        
        full_url = url
        if url.startswith("//"):
            full_url = "https:" + url
        elif not url.startswith("http"):
            if url.startswith("/"):
                full_url = "https://unmutenow.org" + url
            else:
                # Relative URL like 'fonts/foo.eot' or '../images/bar.png'
                # Since we don't know the original CSS location easily, we can speculate or skip.
                # But many might be relative to the domain root if users wrote them that way?
                # Or relative to the theme.
                # Let's try to resolve against the root just in case, or ignore.
                
                # If it's just a filename "foo.png", it might be in the same dir as the CSS.
                # But we don't know where the CSS was.
                # However, looking at the grep, we saw valid absolute-path-like relative URLs (//...) 
                # and some ../images/... which are problematic.
                
                # Let's Skip truly relative URLs for now if we can't determine base, 
                # OR try to resolve them against a common theme path if we want to be aggressive.
                # For this task, let's just log them and fail them gracefully, 
                # but fixing the // ones is the big win.
                print(f"Skipping relative URL without base: {url}")
                return None

        # Normalize path to remove /../
        parsed = urllib.parse.urlparse(full_url)
        path = parsed.path
        # Collapse ..
        # We can use os.path.normpath but have to be careful about non-path strings
        # simple slash replacement might be enough for typical cases
        while '//' in path:
            path = path.replace('//', '/')
        
        # A simple resolve for .. 
        # But requests typically handles this? 
        # Actually standard web servers handle .. in GET requests fine usually.
        # But let's leave it to requests unless it failed before.
        # The previous failure was 404 on `https://unmutenow.org//unmutenow.org/...`
        # which was due to the bad double prefix.
        
        # Reconstruct full_url with normalized path if needed?
        # Let's just use the fixed logic for // and see.


        # Determine type
        ext = os.path.splitext(urllib.parse.urlparse(full_url).path)[1].lower()
        type_key = "font" if ext in ['.woff', '.woff2', '.ttf', '.eot', '.otf'] else "image"
        
        filename = os.path.basename(urllib.parse.urlparse(full_url).path)
        # Clean filename
        filename = re.sub(r'[^\w\-.]', '_', filename)
         # Shorten if too long
        if len(filename) > 50:
             filename = filename[-50:]
        
        filepath = os.path.join(OUTPUT_DIR, ASSET_DIRS[type_key], filename)
        
        # Download if missing
        if not os.path.exists(filepath):
            print(f"Downloading {full_url} to {filepath}")
            headers = {'User-Agent': 'Mozilla/5.0'}
            response = requests.get(full_url, headers=headers, timeout=10)
            if response.status_code == 200:
                with open(filepath, 'wb') as f:
                    f.write(response.content)
            else:
                print(f"Failed to download reference {full_url}: {response.status_code}")
                # Try fallback for relative paths in autoptimize context?
                # If the URL was ../fonts/foo.woff, and we are at wp-content/cache/autoptimize/css/
                # Then it effectively goes to wp-content/cache/autoptimize/fonts/foo.woff
                # Let's not overengineer yet.
                return None
        
        # Return relative path from CSS dir to asset dir
        # CSS is in public/css/
        # Asset is in public/images/ or public/fonts/
        # So ../images/filename
        return f"../{ASSET_DIRS[type_key]}/{filename}"

    except Exception as e:
        print(f"Error handling asset {url}: {e}")
        return None

def process_css_file(filepath):
    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
        content = f.read()
    
    def replace_match(match):
        quote = match.group(1)
        url = match.group(2).strip("'\"")
        
        new_path = download_asset(url, "")
        if new_path:
            return f"url({quote}{new_path}{quote})"
        return match.group(0) # No change if failed

    new_content = URL_REGEX.sub(replace_match, content)
    
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(new_content)

if __name__ == "__main__":
    for root, dirs, files in os.walk(CSS_DIR):
        for file in files:
            if file.endswith(".css"):
                print(f"Processing {file}...")
                process_css_file(os.path.join(root, file))
