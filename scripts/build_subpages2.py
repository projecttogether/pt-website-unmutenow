import os
import json
import urllib.request
import re

with open('src/index.html', 'r', encoding='utf-8') as f:
    template_html = f.read()

# The content starts after <div class="edgtf-page-content-holder edgtf-grid-col-12">
header_split = template_html.split('<div class="edgtf-page-content-holder edgtf-grid-col-12">', 1)
header_part = header_split[0] + '<div class="edgtf-page-content-holder edgtf-grid-col-12">'

# The footer starts exactly at <footer class="edgtf-page-footer">
# So we need everything from <footer onwards. But we need to close the edgtf-grid-col-12 and its parents properly.
# Looking at the original:
# <div class="edgtf-container-inner clearfix">
# <div class="edgtf-grid-row edgtf-grid-large-gutter">
# <div class="edgtf-page-content-holder edgtf-grid-col-12">
# ... elementor stuff ...
# <!-- footer start -->
# Which means we need to find <footer class="edgtf-page-footer"> and go backwards to find the closing div of edgtf-page-content-holder? No, we can just split on the exact string.
footer_split = header_split[1].split('</div>\n</div>\n</div>\n<footer class="edgtf-page-footer">', 1)

if len(footer_split) == 1:
    # Let's just split on <footer class="edgtf-page-footer">
    footer_split = header_split[1].split('<footer class="edgtf-page-footer">', 1)
    footer_part = '</div></div></div>\n<footer class="edgtf-page-footer">' + footer_split[1]
else:
    footer_part = '</div>\n</div>\n</div>\n<footer class="edgtf-page-footer">' + footer_split[1]

pages = [
  { 'slug': 'tour', 'path': 'src/tour/index.html', 'title': 'Unmute Now Tour 2021' },
  { 'slug': 'unsere-initiativen', 'path': 'src/unsere-initiativen/index.html', 'title': 'Unsere Initiativen' },
  { 'slug': 'jury', 'path': 'src/jury/index.html', 'title': 'Jury' },
  { 'slug': 'datenschutzerklaerung', 'path': 'src/datenschutz/index.html', 'title': 'Datenschutz' },
  { 'slug': 'impressum', 'path': 'src/impressum/index.html', 'title': 'Impressum' },
  { 'slug': 'verhaltenskodex', 'path': 'src/verhaltenskodex/index.html', 'title': 'Verhaltenskodex' }
]

def fetch_content(slug):
    url = f"https://bb32jbs.myrdbx.io/wp-json/wp/v2/pages?slug={slug}"
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    try:
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode('utf-8'))
            if data and len(data) > 0:
                print(f"Fetched content for {slug}")
                return data[0]['content']['rendered']
    except Exception as e:
        print(f"Error fetching {slug}: {e}")
    return None

for p in pages:
    content = fetch_content(p['slug'])
    if content:
        page_header = header_part
        page_footer = footer_part
        
        # Change paths to absolute paths instead of relative (so they work perfectly from subdirectories)
        # We know images, css, js are at the root level. E.g. /wp-content/..., /js/...
        page_header = re.sub(r'href="(css|js|images|fonts|wp-content|wp-includes)/', r'href="/\1/', page_header)
        page_header = re.sub(r'src="(css|js|images|fonts|wp-content|wp-includes)/', r'src="/\1/', page_header)
        page_footer = re.sub(r'href="(css|js|images|fonts|wp-content|wp-includes)/', r'href="/\1/', page_footer)
        page_footer = re.sub(r'src="(css|js|images|fonts|wp-content|wp-includes)/', r'src="/\1/', page_footer)
        
        # Replace the <title> with the correct one
        page_header = re.sub(r'<title>.*?</title>', f'<title>{p["title"]} \u2022 UNMUTE NOW</title>', page_header)

        # To ensure styling matches perfectly, inject the content within the Elementor wrapper
        final_html = page_header + '\n<div class="elementor">' + content + '</div>\n' + page_footer
        
        # Also clean up trackers we removed from homepage just in case they snuck into the WP API body response
        final_html = re.sub(r'<iframe class="sproutvideo-player".*?</iframe>', '', final_html, flags=re.DOTALL)
        final_html = re.sub(r'<span class="edgtf-social-network-icon fab fa-tiktok"></span>', '', final_html)
        final_html = re.sub(r'<a[^>]*href=".*tiktok\.com.*?".*?</a>', '', final_html, flags=re.DOTALL)
        final_html = re.sub(r'<li[^>]*><a[^>]*href="https://statement\.unmutenow\.org/".*?</a></li>', '', final_html, flags=re.DOTALL)
        final_html = re.sub(r'<a[^>]*href="https://statement\.unmutenow\.org/".*?</a>', '', final_html, flags=re.DOTALL)

        os.makedirs(os.path.dirname(p['path']), exist_ok=True)
        with open(p['path'], 'w', encoding='utf-8') as f:
            f.write(final_html)
        print(f"Built {p['path']}")
    else:
        print(f"Failed to fetch content for {p['slug']}")

