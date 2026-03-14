import os
import json
import urllib.request
import re

# We will use src/index.html as the template since it has the correct header, footer, and all our tracking fixes
with open('src/index.html', 'r', encoding='utf-8') as f:
    template_html = f.read()

# Extract the header part (before the main elementor content) and footer part (after it)
# The homepage main content starts with <div data-elementor-type="wp-page" data-elementor-id="2005" class="elementor elementor-2005">
# and ends right before <div data-elementor-type="wp-post" data-elementor-id="1794" class="elementor elementor-1794"> which is the footer area.
# Wait, let's look for a broader split:
# Looking at standard WordPress/Elementor structures, the content sits in div.elementor.
header_split = template_html.split('<div data-elementor-type="wp-page" data-elementor-id="2005"', 1)
header_part = header_split[0]

footer_split = header_split[1].split('</main>', 1)
# Some pages might not use </main>. Let's find exactly where the footprint of the footer begins.
if len(footer_split) > 1:
    footer_part = '</main>' + footer_split[1]
else:
    # Fallback to looking for the footer elementor block
    footer_split = header_split[1].split('<div data-elementor-type="wp-post" data-elementor-id="1794"', 1)
    footer_part = '<div data-elementor-type="wp-post" data-elementor-id="1794"' + footer_split[1]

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
        # We need to fix relative paths in the header and footer for subdirectories
        # e.g., href="css/..." -> href="../css/..."
        # But wait, src/index.html uses relative paths like <link rel="stylesheet" href="css/...">
        # It's better to replace them to absolute paths for the whole site like href="/css/..."
        # Let's just adjust header/footer for subdirs
        
        page_header = header_part
        page_footer = footer_part
        
        # Change paths to root-relative so they work from any level
        # Assuming we eventually serve from root directory (e.g. /css/, /js/)
        # But locally 11ty serves from root as well via http://localhost:8080/
        page_header = re.sub(r'href="(css|js|images|fonts|wp-content|wp-includes)/', r'href="/\1/', page_header)
        page_header = re.sub(r'src="(css|js|images|fonts|wp-content|wp-includes)/', r'src="/\1/', page_header)
        page_footer = re.sub(r'href="(css|js|images|fonts|wp-content|wp-includes)/', r'href="/\1/', page_footer)
        page_footer = re.sub(r'src="(css|js|images|fonts|wp-content|wp-includes)/', r'src="/\1/', page_footer)
        
        # Update title
        page_header = re.sub(r'<title>.*?</title>', f'<title>{p["title"]} \u2022 UNMUTE NOW</title>', page_header)

        # Build final HTML
        final_html = page_header + '<div class="elementor">' + content + '</div>' + page_footer
        
        os.makedirs(os.path.dirname(p['path']), exist_ok=True)
        with open(p['path'], 'w', encoding='utf-8') as f:
            f.write(final_html)
        print(f"Built {p['path']}")
