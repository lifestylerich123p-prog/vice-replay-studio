# Google Search Console: owner steps (we can't do these: no API access for inspection)

We read Search Console performance read-only through Windsor; indexing status, URL inspection and sitemap
submission are only in the Search Console website. Never claim a page is indexed without one of these results.

1. Sitemaps (Indexing > Sitemaps): add `sitemap-es.xml` (`sitemap.xml` should already be there). After a few days the
   row shows "Discovered pages"; the Pages report can then be filtered by this sitemap to see how many Spanish pages
   are indexed and why the others aren't.
2. Pages report (Indexing > Pages): filter "Sitemap: sitemap-es.xml". Note the reasons for "not indexed" (e.g.
   "Discovered - currently not indexed", "Crawled - currently not indexed", "Duplicate, Google chose different
   canonical"). Send a screenshot; we fix what's ours (content, canonical, internal links).
3. URL inspection: inspect https://vicereplay.com/es/ and https://vicereplay.com/es/guias/mapa-gta-6/ -> "Test live URL"
   -> check "User-declared canonical" = "Google-selected canonical" -> "Request indexing" (a few per day max).
4. Same for the money pages: /guides/gta-6-ps5-pro-worth-it/ and /es/guias/ps5-pro-gta-6-vale-la-pena/.
5. Optional: Bing Webmaster Tools (import from Search Console in one click); we already ping Bing via IndexNow.
