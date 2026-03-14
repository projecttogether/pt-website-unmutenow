import os
import re

directories = ['src/tour', 'src/unsere-initiativen', 'src/jury', 'src/datenschutz', 'src/impressum', 'src/verhaltenskodex']

def clean_html(filepath):
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        # Remove lazyload class
        content = re.sub(r'\blazyload\b', '', content)
        
        # Remove elementor-invisible class
        content = re.sub(r'\belementor-invisible\b', '', content)

        # Replace unmutenow.org and bb32jbs.myrdbx.io with relative paths
        content = re.sub(r'https://unmutenow\.org', '', content)
        content = re.sub(r'https://bb32jbs\.myrdbx\.io', '', content)

        # Remove cookieconsent script
        content = re.sub(r'<script>\s*window\.cookieconsent\.initialise.*?</script>', '', content, flags=re.DOTALL)
        
        # Remove gaoptoutSettings
        content = re.sub(r'<script type="text/javascript"[^>]*>\s*var\s+gaoptoutSettings\s*=.*?</script>', '', content, flags=re.DOTALL)
        content = re.sub(r'<script type="text/javascript"[^>]*>.*?gaoptoutSettings.*?</script>', '', content, flags=re.DOTALL)

        # Remove statement.unmutenow.org links
        content = re.sub(r'<li[^>]*><a[^>]*href="https://statement\.unmutenow\.org/".*?</a></li>', '', content, flags=re.DOTALL)
        content = re.sub(r'<a[^>]*href="https://statement\.unmutenow\.org/".*?</a>', '', content, flags=re.DOTALL)
        
        # Remove Tiktok icons and links
        content = re.sub(r'<span class="edgtf-social-network-icon fab fa-tiktok"></span>', '', content)
        content = re.sub(r'<a[^>]*href=".*tiktok\.com.*?".*?</a>', '', content, flags=re.DOTALL)

        # Remove sproutvideo frames
        content = re.sub(r'<iframe class="sproutvideo-player".*?</iframe>', '', content, flags=re.DOTALL)


        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"Cleaned {filepath}")
    except Exception as e:
        print(f"Error cleaning {filepath}: {e}")

for d in directories:
    filepath = os.path.join(d, 'index.html')
    if os.path.exists(filepath):
        clean_html(filepath)

