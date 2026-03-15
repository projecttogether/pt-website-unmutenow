import glob

files = glob.glob('src/**/*.html', recursive=True)

to_remove = """<div class="widget_text widget edgtf-footer-column-1 widget_custom_html" id="custom_html-4"><div class="textwidget custom-html-widget"><p style="color: white;">
	Schreib uns unter: <a href="mailto:unmutenow@projecttogether.org" style="color:white;">unmutenow@projecttogether.org</a>
</p></div></div><div class="widget edgtf-separator-widget"><div class="edgtf-separator-holder clearfix edgtf-separator-center edgtf-separator-normal">
<div class="edgtf-separator" style="border-style: solid;margin-top: 30px;margin-bottom: 15px"></div>
</div>
</div>"""

to_replace = """<a href="/impressum/" style="color:#ffffff; text-transform:uppercase; font-size:16px">Impressum</a>"""

replace_with = """<a href="/impressum/" style="color:#ffffff; text-transform:uppercase; font-size:16px">Impressum</a><a href="https://projecttogether.org/kontakt/" style="color:#ffffff; text-transform:uppercase; font-size:16px">Kontakt</a>"""

for file in files:
    with open(file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Remove the exact block if present
    content = content.replace(to_remove, "")
    
    # Replace the nav item list to inject Kontakt
    content = content.replace(to_replace, replace_with)
    
    with open(file, 'w', encoding='utf-8') as f:
        f.write(content)

print(f"Updated {len(files)} files.")
