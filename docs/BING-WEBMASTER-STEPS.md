# Bing Webmaster Tools → Windsor (owner-only, optional, free)

Why: Bing (and the engines that use its index) is a second search source for vicereplay.com; we can't read Bing data
today. Checked Nov 29: Windsor offers a `bing_webmaster` connector, which isn't connected. Windsor's account is on its
**free Trial plan (not paid)**, so connecting costs nothing now. **Never upgrade**: if Windsor asks for a plan, payment
or upgrade at any step, stop and tell the main chat. Trial limits/end date: not shown to us. When the trial ends, Windsor
data (Search Console and TikTok too) may stop; the report will then say "unavailable", never zero.

## Steps (about 5 minutes)
1. Go to bing.com/webmasters and sign in with a Microsoft account.
2. **Add the site with "Import from Google Search Console"** (verifies vicereplay.com automatically, no DNS change).
   If import isn't offered, choose "Add manually" → `https://vicereplay.com/` → verification by **DNS (Cloudflare)**
   or the HTML meta tag (tell the main chat the tag; we add it to the site).
3. In Bing Webmaster: Sitemaps → submit `https://vicereplay.com/sitemap.xml` and `https://vicereplay.com/sitemap-es.xml`
   (IndexNow already pings Bing on every publish; the sitemaps are the backup).
4. Settings (gear icon) → **API access** → **API key** → generate. Keep it private: never paste it into a chat.
5. Open Windsor's Bing connect page (link from the main chat's report or the Windsor app: Connectors → Bing
   Webmaster Tools) and enter the **API key** and the website `https://vicereplay.com/` in Windsor's own form.
6. Tell the main chat "Bing connected". The 1 PM report then reads it read-only (clicks, impressions, top queries;
   EN vs ES) and lists it as its own line. No write actions, no spending.

What we will never do: ask for the key in chat, store it in the repo, or upgrade Windsor.
