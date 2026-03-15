import os
from bs4 import BeautifulSoup
import re

SRC_DIR = 'src'
INCLUDES_DIR = os.path.join(SRC_DIR, '_includes')
BASE_LAYOUT_PATH = os.path.join(INCLUDES_DIR, 'base.njk')
NATIVE_CSS_PATH = os.path.join(SRC_DIR, 'css', 'native.css')

def create_base_layout():
    os.makedirs(INCLUDES_DIR, exist_ok=True)
    index_path = os.path.join(SRC_DIR, 'index.html')
    with open(index_path, 'r', encoding='utf-8') as f:
        html = f.read()

    # Find boundaries
    header_end = html.find('<div class="edgtf-content-inner">')
    footer_start = html.find('</div> <!-- close div.content_inner -->')

    if header_end == -1 or footer_start == -1:
        print("Could not find boundaries in index.html")
        return

    header_html = html[:header_end]
    footer_html = html[footer_start + len('</div> <!-- close div.content_inner -->'):]

    # Inject our native CSS into the header
    header_html = header_html.replace('</head>', '    <link rel="stylesheet" href="/css/native.css">\n</head>')
    
    # Remove the edgtf-theme-cursor script from footer if it exists
    header_html = header_html.replace('<body class="', '<body class="native-theme ')

    base_njk = f"""{header_html}
<div class="edgtf-content-inner native-content-inner">
{{{{ content | safe }}}}
</div>
{footer_html}
"""
    with open(BASE_LAYOUT_PATH, 'w', encoding='utf-8') as f:
        f.write(base_njk)
    print(f"Created {BASE_LAYOUT_PATH}")

def process_html_file(filepath):
    print(f"Processing {filepath}...")
    with open(filepath, 'r', encoding='utf-8') as f:
        html = f.read()

    # Skip if already processed (has frontmatter)
    if html.startswith('---'):
        print(f"Skipping {filepath}, already processed.")
        return

    # Special handling for Python injected subpage headers from earlier:
    # We want to strip everything outside the main Elementor content block, 
    # because base.njk will handle the header/footer.
    soup = BeautifulSoup(html, 'html.parser')

    # Find the main content area.
    # Usually it's inside div.elementor on standard pages, or just inside body for basic HTML
    elementor_wrapper = soup.find('div', class_=re.compile(r'elementor-\d+'))
    
    if not elementor_wrapper:
        print(f"No Elementor wrapper found in {filepath}. Wrapping whole body.")
        body = soup.find('body')
        if body:
            content = body.decode_contents()
        else:
            content = html
        new_html = f"---\nlayout: base.njk\n---\n{content}"
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(new_html)
        return

    new_content_sections = []
    
    # Parse Elementor sections
    sections = elementor_wrapper.find_all('section', class_='elementor-section', recursive=False)
    
    if not sections:
        # Sometimes sections are inside a top-level section
        top_section = elementor_wrapper.find('section', class_='elementor-top-section')
        if top_section:
            sections = [top_section] + top_section.find_all('section', class_='elementor-section')
        else:
            sections = elementor_wrapper.find_all('section', class_='elementor-section')

    # Deduplicate sections (BS4 find_all might return nested ones if not careful)
    # We only want top-level or inner-sections that are conceptually rows.
    # For simplicity, we just iterate through all sections and check if they contain columns directly.

    for section in sections:
        # check if this section has columns directly
        columns = section.find_all('div', class_='elementor-column', recursive=False)
        if not columns:
            # Maybe they are wrapped in an elementor-container
            container = section.find('div', class_='elementor-container', recursive=False)
            if container:
                columns = container.find_all('div', class_='elementor-column', recursive=False)
                # Some have elementor-row
                if not columns:
                    row = container.find('div', class_='elementor-row', recursive=False)
                    if row:
                        columns = row.find_all('div', class_='elementor-column', recursive=False)

        if not columns:
            continue
            
        native_section = soup.new_tag('section', **{'class': 'native-section'})
        
        for col in columns:
            native_col = soup.new_tag('div', **{'class': 'native-column'})
            
            # Find all widgets in this column
            widgets = col.find_all('div', class_='elementor-widget')
            for widget in widgets:
                container = widget.find('div', class_='elementor-widget-container')
                if container:
                    # Extract the core semantic content
                    for child in container.contents:
                        if child.name:
                            native_col.append(child)
                            
            if len(native_col.contents) > 0:
                native_section.append(native_col)
                
        if len(native_section.contents) > 0:
            new_content_sections.append(str(native_section))

    # Also grab elements we injected previously (like hero-header-override or custom grids)
    # Let's just find them and prepend/append them if they exist outside the standard elementor flow.
    # For now, replacing the whole elementor block.
    
    final_content = "\\n".join(new_content_sections)
    
    # If the page was jury or unsere-initiativen, they had custom python injected HTML.
    # We should preserve that if it exists outside the elementor wrapper.
    custom_hero = soup.find('section', class_='hero-header-override')
    custom_hero_html = str(custom_hero) + "\\n" if custom_hero else ""
    
    new_html = f"---\nlayout: base.njk\n---\n{custom_hero_html}{final_content}"
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(new_html)
    print(f"Refactored {filepath}")

def create_native_css():
    css_content = """
/* NATIVE 11ty CSS - Replacing Elementor */
.native-content-inner {
    padding-top: 50px;
    padding-bottom: 50px;
}

.native-section {
    max-width: 1200px;
    margin: 0 auto;
    padding: 2rem 1rem;
    display: flex;
    flex-wrap: wrap;
    gap: 2rem;
}

.native-column {
    flex: 1;
    min-width: 300px;
    display: flex;
    flex-direction: column;
    gap: 1rem;
}

/* Image fixes */
.native-column img {
    max-width: 100%;
    height: auto;
    display: block;
}

/* Typography spacing */
.native-column h2, .native-column h3, .native-column h4 {
    margin-bottom: 0.5rem;
}
.native-column p {
    margin-bottom: 1rem;
    line-height: 1.6;
}

/* Partner Logos */
.native-section:has(h4:contains("unsere Partner")) {
    display: block;
}
.native-section:has(h4:contains("unsere Partner")) .native-column {
    display: flex;
    flex-direction: row;
    flex-wrap: wrap;
    align-items: center;
    justify-content: center;
    gap: 2rem;
}
.native-section:has(h4:contains("unsere Partner")) img {
    max-height: 80px;
    width: auto;
    object-fit: contain;
}

/* Center aligned blocks */
.elementor-align-center {
    text-align: center;
}
.elementor-align-center .elementor-button-wrapper {
    display: inline-block;
}

/* Buttons */
.elementor-button {
    background-color: #000;
    color: #fff;
    padding: 10px 20px;
    text-decoration: none;
    font-weight: bold;
    display: inline-block;
    border-radius: 4px;
}
.elementor-button:hover {
    background-color: #333;
    color: #fff;
}
"""
    with open(NATIVE_CSS_PATH, 'w', encoding='utf-8') as f:
        f.write(css_content)
    print(f"Created {NATIVE_CSS_PATH}")

if __name__ == '__main__':
    create_native_css()
    create_base_layout()
    
    html_files = []
    for root, dirs, files in os.walk(SRC_DIR):
        if '_includes' in root:
            continue
        for file in files:
            if file.endswith('.html'):
                html_files.append(os.path.join(root, file))
                
    for f in html_files:
        process_html_file(f)
    print("Done refactoring.")
