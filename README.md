# Unmute Now - Static Website Migration

This project contains a static version of the [unmutenow.org](https://unmutenow.org/) website, migrated from WordPress. It includes all necessary assets (HTML, CSS, JS, images, and fonts) served locally to ensure long-term preservation and fast, serverless hosting.

## 🚀 Quick Start

To view the static website locally:

1. Navigate to the `public` directory:
   ```bash
   cd public
   ```
2. Start a local web server:
   ```bash
   python3 -m http.server 8000
   ```
3. Open your browser and go to `http://localhost:8000`.

## 📁 Project Structure

- `public/`: The complete static website. This is the directory you should deploy.
  - `index.html`: The main entry point.
  - `css/`: Processed and cleaned CSS files.
  - `js/`: Localized JavaScript dependencies.
  - `images/`: All images and graphics used on the site.
  - `fonts/`: Icon fonts and web fonts.
- `scripts/`: Python scripts used for the migration.
  - `migrate.py`: The main script that parses HTML, cleans WordPress-specific tags, and downloads assets.
  - `migrate_css.py`: A specialized script to crawl CSS files and resolve internal asset paths (fonts/images).
- `original_index.html`: The raw WordPress export used as a source.
- `unmutenow_static.zip`: A portable archive of the `public` directory.

## 🛠 Migration Details

The migration was performed using custom Python automation to transform a dynamic WordPress site into a clean static version. Key steps included:

- **HTML Sanitization**: Removed WordPress overhead (admin bars, emojis, specific meta tags) while preserving SEO and layout structure.
- **Asset Localization**: All external assets (images, fonts, scripts) were downloaded and paths were rewritten to be relative.
- **CSS Path Resolution**: Fixed protocol-relative URLs (e.g., `//domain/path`) within CSS files and resolved relative font paths to ensure reliability.
- **Responsive Image Fixes**: Stripped `data-srcset` and `data-sizes` attributes to force the browser to use the high-quality local copies.

## 🐳 Docker Deployment

This project includes a `Dockerfile` for easy deployment with Coolify or any other container platform.

### Build and Run Locally

1. Build the image:
   ```bash
   docker build -t unmutenow-static .
   ```
2. Run the container:
   ```bash
   docker run -p 8080:80 unmutenow-static
   ```
3. Open `http://localhost:8080`.

## ⚠️ Known Limitations

- **Embedded Videos**: Video embeds (SproutVideo) are currently showing as unavailable. This is likely due to host-based restrictions on the video platform.
- **External Navigation**: Menu links point to the live `unmutenow.org` domain. For a single-page archival purpose, these remain absolute.
- **Dynamic Forms**: WordPress forms or interactive elements that require a backend are not functional in this static version.

## 📄 License & Attribution

Original content and design are property of **ProjectTogether**. This migration was performed to ensure the accessibility and performance of the "Unmute Now" initiative.
