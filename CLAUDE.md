# Yarden Kaplan Photography site (yardenkaplan.co.il)

- Edit **src/site.html** only. It holds every page as `<section class="page" id="...">`.
- Then run `python3 tools/build.py`. It writes the real pages (index.html, packages/index.html, pregnancy-photography/index.html, ...), sitemap.xml and 404.html. Commit the source and the built files together.
- Links inside src/site.html stay as `#pageid`; the build turns them into real URLs. Page titles, descriptions, URLs and structured data live in `PAGES` in tools/build.py. A new page needs a section in src/site.html and an entry in `PAGES` (and `CRUMB`).
- Netlify publishes the repo root on every push to main. No build step runs on Netlify.
- The site is in Hebrew (RTL). Talk to Yarden in Hebrew.
- The workshop page (/workshop/, "ליצור עולם") is stand-alone: edit **src/workshop.html**, photos in workshop/img/, then run the build. It is listed in `STANDALONE` in tools/build.py.
- **src/workshop-en.html** is the English version of the workshop page (/workshop/en/). When dates, prices or terms change in src/workshop.html, change them there too.
