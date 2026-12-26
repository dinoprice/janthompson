# janthompsonsolutions.com: notes for Claude sessions
- Pages are generated: edit `build/build.py`, run `python3 build/build.py`, commit source and HTML together.
- `python3 build/build.py --preview DIR` writes a one-file preview of every page.
- `main` is live once Cloudflare is connected. After launch, work on a branch and open a pull request.
- Links use clean URLs (`/services`, not `/services.html`).
- `_headers` sets a strict Content Security Policy: no inline scripts, no outside fonts or images.
- Brand: navy #0D1C3D, sage #4A7C82, teal #0B7F83, bright teal #22B3B4. Red #B9262C is only for contract markup. Montserrat for headings, Source Serif 4 for text.
- Owner decisions (Dec 26, 2026): no prices, fees or credit terms on the site. The Employer Guide and HealthQuest are left out until the owner uploads the material and approves its use.
- Never publish Jan's home address or personal email, client names, or HealthQuest material. Don't invent results or testimonials.
- Secrets go in the Cloudflare dashboard, never here.
