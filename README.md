# janthompsonsolutions.com

Website for Jan Thompson Consulting, LLC. Static pages plus a small Cloudflare Worker that handles the contact form.

## Editing
Page text lives in `build/build.py`. Change it there, run `python3 build/build.py`, and commit the updated HTML with it.
Styles are in `css/style.css`, the form script in `js/main.js`, the form handler in `worker/index.js`.

## Connect to Cloudflare (once)
1. **Workers & Pages > Create > Import a repository**, then choose `dinoprice/janthompson`. Keep the name `janthompson`, leave the build command empty, and use `npx wrangler deploy` as the deploy command.
2. Check the `workers.dev` address it gives you.
3. In the Worker, open **Settings > Domains & Routes > Add > Custom domain** and add `janthompsonsolutions.com`. The domain must be a zone in the same Cloudflare account.
4. Add a proxied `www` DNS record and a redirect rule from `www.janthompsonsolutions.com` to `https://janthompsonsolutions.com`.
5. Under **SSL/TLS > Edge Certificates**, turn on **Always Use HTTPS**.

## Turn on the form (before launch)
Until one of these is done, the form asks visitors to call 214-734-9950, so no request is lost silently.

- **Email each lead (Resend, as on agilegrc.com):** verify `janthompsonsolutions.com` in Resend. Then add these under the Worker's **Settings > Variables and Secrets**, as secrets: `RESEND_API_KEY`, and `LEAD_ALERT_TO` (the inbox, or several separated by commas). Optional: `LEAD_ALERT_FROM`.
- **Keep a record (D1):** done. The `janthompson-leads` database is bound as `DB` in `wrangler.jsonc`, and the `leads` table is created on the first lead. Read leads in the dashboard under **Storage & Databases > D1 > janthompson-leads > Console**, with `SELECT * FROM leads ORDER BY id DESC;`.
- **Spam check (optional):** create a Turnstile widget, put its site key in `js/main.js`, and add its secret as `TURNSTILE_SECRET_KEY`.

## Before launch
- [ ] Send a test from the contact form on the live site.
- [ ] Jan approves her bio and the career timeline.
- [ ] An attorney reviews the privacy page.
- [ ] Submit `https://janthompsonsolutions.com/sitemap.xml` in Google Search Console.
