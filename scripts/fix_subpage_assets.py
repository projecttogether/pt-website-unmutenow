import os
import re

directories = ['src/tour', 'src/unsere-initiativen', 'src/jury', 'src/datenschutz', 'src/impressum', 'src/verhaltenskodex']

def fix_assets(filepath):
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        # Fix references to /wp-content/ and /wp-includes/ and /wp-json/ which are missing, 
        # basically anything that starts with / needs to point to the root directory properly
        # the original site used relative links like <link href="css/..."> and since these are now in subfolders, 
        # they need to be <link href="../css/...">

        # First, ensure relative links like "js/..." and "css/..." and "images/..." and "fonts/..." are prefixed with "../"
        # Since the homepage used <link rel="stylesheet" href="css/...">
        content = re.sub(r'href="(css|js|images|fonts|wp-content|wp-includes)/', r'href="../\1/', content)
        content = re.sub(r'src="(css|js|images|fonts|wp-content|wp-includes)/', r'src="../\1/', content)
        
        # Also handle links starting with /
        content = re.sub(r'href="/(css|js|images|fonts|wp-content|wp-includes)/', r'href="../\1/', content)
        content = re.sub(r'src="/(css|js|images|fonts|wp-content|wp-includes)/', r'src="../\1/', content)


        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"Fixed assets in {filepath}")
    except Exception as e:
        print(f"Error fixing {filepath}: {e}")

for d in directories:
    filepath = os.path.join(d, 'index.html')
    if os.path.exists(filepath):
        fix_assets(filepath)
