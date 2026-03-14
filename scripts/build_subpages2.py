import os
import json
import urllib.request
import re

with open('src/index.html', 'r', encoding='utf-8') as f:
    template_html = f.read()

# We want to extract EVERYTHING up to the *end* of the homepage header.
# Fortunately, the header is neatly enclosed in `<header class="edgtf-mobile-header">...</header>` 
# Or `<div class="edgtf-page-content-holder edgtf-grid-col-12">`
# Let's split on `<div class="edgtf-page-content-holder edgtf-grid-col-12">` like before,
# BUT we need to ensure we keep the `<header class="edgtf-page-header">` which we already do!
header_split = template_html.split('<div class="edgtf-page-content-holder edgtf-grid-col-12">', 1)
header_part = header_split[0] + '<div class="edgtf-page-content-holder edgtf-grid-col-12">'

# However, wait, in index.html, the main header was inside the `elementor-page` container.
# No, actually the elementor-page container STARTS inside `edgtf-page-content-holder`. 
# We need to ensure we are wrapping our injected content with `<div class="elementor">`
# Actually, the header_split currently splits AFTER the headers. So the header is INCLUDED.
# What the user meant by "missing the header" is probably that the header elements existed but were broken?
# Oh! The subpages in the header navi are all missing the header. Wait, no. "the subpages in header navi are all missing the header. add it"
# On the subpages, the header is not missing, however, they might be missing the "hero" section.
# Actually, on the published `/tour/index.html` the header navigation `<header class="edgtf-page-header">` IS present, but perhaps it's transparent or the logo is white text on white background because the homepage hero is dark, but the tour page has no dark hero?
# Let's check `src/index.html` line 40. The body class is `home `. The header might behave differently if it's not `home`.
# Let's add a `<div style="height:100px;"></div>` padding to the top of the body or change the header class so it's visible.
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
        # We need a bit of margin-top for subpages because the transparent header assumes a dark full-screen hero image.
        
        # Inject the Hero section specifically for the tour page since it was missing in the API
        injected_hero = ""
        injected_css = ""
        
        if p['slug'] in ['tour', 'unsere-initiativen', 'jury']:
            # All three subpages are missing their main title heroes
            hero_title = p['title'].upper()
            if p['slug'] == 'tour': hero_title = "UNMUTE NOW TOUR"
            
            injected_hero = f"""
            <section class="hero-header-override" style="min-height: 40vh; padding-top: 20vh; padding-bottom: 5vh; background-color: #ffffff; width: 100%; text-align: center;">
                <h1 style="font-size: clamp(36px, 5vw, 60px); font-weight: 500; font-family: inherit;">{hero_title}</h1>
            </section>
            """
            
        if p['slug'] in ['unsere-initiativen', 'jury']:
            # The Elementor Javascript masonry is missing for the Grids, so we inject native CSS grids!
            injected_css = """
            <style>
            /* Modern Mobile-First CSS Grid for Elementor Cards */
            .elementor-section.elementor-top-section {
                padding-top: 2rem !important;
                padding-bottom: 4rem !important;
            }
            .elementor-container.elementor-column-gap-default {
                display: grid !important;
                grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)) !important;
                gap: 2.5rem !important;
                width: 100% !important;
                max-width: 1400px !important;
                margin: 0 auto !important;
            }
            /* Reset the fixed percentage columns so the grid takes over */
            .elementor-column.elementor-col-50,
            .elementor-column.elementor-col-33,
            .elementor-column.elementor-col-100 {
                width: 100% !important;
                display: flex !important;
                flex-direction: column !important;
            }
            .elementor-widget-wrap {
                display: flex !important;
                flex-direction: column !important;
                height: 100% !important;
                background: #fbfbfb !important;
                border-radius: 16px !important;
                padding: 2rem !important;
                box-shadow: 0 4px 15px rgba(0,0,0,0.03) !important;
                transition: transform 0.3s ease, box-shadow 0.3s ease !important;
            }
            .elementor-widget-wrap:hover {
                transform: translateY(-8px) !important;
                box-shadow: 0 12px 30px rgba(0,0,0,0.08) !important;
            }
            .elementor-image-box-wrapper {
                display: flex !important;
                flex-direction: column !important;
                align-items: center !important;
                text-align: center !important;
                flex-grow: 1 !important;
            }
            .elementor-image-box-img {
                margin-bottom: 1.5rem !important;
            }
            .elementor-image-box-img img {
                border-radius: 50% !important;
                width: 140px !important;
                height: 140px !important;
                object-fit: cover !important;
                border: 3px solid #fff !important;
                box-shadow: 0 4px 10px rgba(0,0,0,0.05) !important;
            }
            .elementor-image-box-title,
            .elementor-image-box-title a {
                font-size: 1.4rem !important;
                font-weight: 700 !important;
                margin-bottom: 1rem !important;
                color: #111 !important;
                text-decoration: none !important;
            }
            .elementor-image-box-description {
                font-size: 1rem !important;
                line-height: 1.6 !important;
                color: #555 !important;
                flex-grow: 1 !important;
            }
            /* Style the social icons dynamically */
            .elementor-inner-section {
                margin-top: auto !important;
                padding-top: 1.5rem !important;
                border-top: 1px solid #eaeaea !important;
                width: 100% !important;
            }
            .elementor-inner-section .elementor-container {
                display: flex !important;
                flex-direction: row !important;
                flex-wrap: wrap !important;
                justify-content: center !important;
                gap: 1rem !important;
            }
            .elementor-inner-column {
                width: auto !important;
            }
            .elementor-widget-icon a,
            .edgtf-iwt-title-text {
                color: #333 !important;
                transition: color 0.2s !important;
            }
            .elementor-widget-icon a:hover,
            .edgtf-iwt-title-text:hover {
                color: #ff3366 !important;
            }
            .edgtf-icon-shortcode {
                display: none !important; /* Hide weird icon shortcodes */
            }
            </style>
            """
            
        final_html = page_header + injected_css + '\n<div class="elementor" style="margin-top: 100px;">' + injected_hero + content + '</div>\n' + page_footer
        
        # Also clean up trackers we removed from homepage just in case they snuck into the WP API body response
        final_html = re.sub(r'<iframe class="sproutvideo-player".*?</iframe>', '', final_html, flags=re.DOTALL)
        final_html = re.sub(r'<span class="edgtf-social-network-icon fab fa-tiktok"></span>', '', final_html)
        final_html = re.sub(r'<a[^>]*href="[^"]*tiktok\.com[^"]*"[^>]*>.*?</a>', '', final_html, flags=re.DOTALL)
        final_html = re.sub(r'<li[^>]*><a[^>]*href="[^"]*statement\.unmutenow\.org[^"]*"[^>]*>.*?</a></li>', '', final_html, flags=re.DOTALL)
        final_html = re.sub(r'<a[^>]*href="[^"]*statement\.unmutenow\.org[^"]*"[^>]*>.*?</a>', '', final_html, flags=re.DOTALL)
        
        # Remove Instagram blockquotes and embed.js
        final_html = re.sub(r'<blockquote class="instagram-media".*?</blockquote>', '', final_html, flags=re.DOTALL)
        final_html = re.sub(r'<script async src="//www\.instagram\.com/embed\.js"></script>', '', final_html)
        
        # Remove Eventbrite registration links on /tour
        final_html = re.sub(r'<p><span[^>]*><a[^>]*href="[^"]*eventbrite\.de[^"]*"[^>]*>.*?</a></span></p>', '', final_html, flags=re.DOTALL)
        # Catch any stray eventbrite links
        final_html = re.sub(r'<a[^>]*href="[^"]*eventbrite\.de[^"]*"[^>]*>.*?</a>', '', final_html, flags=re.DOTALL)

        os.makedirs(os.path.dirname(p['path']), exist_ok=True)
        with open(p['path'], 'w', encoding='utf-8') as f:
            f.write(final_html)
        print(f"Built {p['path']}")
    else:
        print(f"Failed to fetch content for {p['slug']}")

