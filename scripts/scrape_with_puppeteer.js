const puppeteer = require('puppeteer');
const fs = require('fs');

const pages = [
  { url: 'https://bb32jbs.myrdbx.io/tour/', path: 'src/tour/index.html' },
  { url: 'https://bb32jbs.myrdbx.io/unsere-initiativen/', path: 'src/unsere-initiativen/index.html' },
  { url: 'https://bb32jbs.myrdbx.io/jury/', path: 'src/jury/index.html' },
  { url: 'https://bb32jbs.myrdbx.io/datenschutz/', path: 'src/datenschutz/index.html' },
  { url: 'https://bb32jbs.myrdbx.io/impressum/', path: 'src/impressum/index.html' },
  { url: 'https://bb32jbs.myrdbx.io/verhaltenskodex/', path: 'src/verhaltenskodex/index.html' }
];

(async () => {
  const browser = await puppeteer.launch();
  const page = await browser.newPage();
  
  for (const pageInfo of pages) {
    console.log(`Scraping ${pageInfo.url}...`);
    try {
      await page.goto(pageInfo.url, { waitUntil: 'networkidle0', timeout: 30000 });
      // Wait a bit extra for any animations/lazy loading
      await page.waitForTimeout(2000);
      
      const html = await page.content();
      fs.writeFileSync(pageInfo.path, html);
      console.log(`Saved to ${pageInfo.path}`);
    } catch (e) {
      console.error(`Failed to scrape ${pageInfo.url}:`, e);
    }
  }

  await browser.close();
  console.log('Scraping complete.');
})();
