# Discovery operations

The public site uses a canonical HTML sitemap, a research-resource sitemap, an Atom feed with WebSub discovery, IndexNow, persistent structured metadata, and a plain-text research index. Publication pages are bibliographic/contextual records, not publisher copies.

## Publication workflow

After adding or editing a canonical HTML page, run `python tools/refresh_discovery.py` and commit the resulting sitemap and feed with the content. The discovery-maintenance workflow also proposes corrections after content changes on main. Its ability to open pull requests depends on the repository's GitHub Actions write and PR permissions. Review and merge any generated correction to publish it. Deployment notifications are independent jobs.

## Search Console

The existing Google account/property owner must enable the Search Console API for a Google Cloud project, create a service account and authorize it on the verified URL-prefix property. Set the repository Actions secret `GSC_SERVICE_ACCOUNT_JSON` to the service account credential and the optional repository variable `GSC_SITE_URL` to the exact authorized property (defaults to https://khalid-saqr.github.io/khalid-saqr/). Do not place credentials or analytics exports in the repository. The post-deployment workflow submits the two sitemaps and the feed only when the secret exists.

Alternatively, submit these URLs directly in the verified Search Console property's Sitemaps screen:
- https://khalid-saqr.github.io/khalid-saqr/sitemap.xml
- https://khalid-saqr.github.io/khalid-saqr/sitemap-resources.xml
- https://khalid-saqr.github.io/khalid-saqr/feed.xml

The project's robots.txt is below the host root. A host-root robots.txt requires control of khalid-saqr.github.io itself; do not assume the project path governs root crawler policy. External authoritative links require access to the actual institutional or profile pages.

## Measurement

Export Search Console metrics privately with `python tools/search_console.py export --start YYYY-MM-DD --end YYYY-MM-DD --output /private/path/queries.csv`. Compare equal periods using `tools/search_metrics.py`. Collect a fixed set of prompts across AI search engines, recording engine, prompt, date, answer and source URLs in a private JSONL file; summarize with `python tools/ai_visibility.py /private/path/answers.jsonl`. Do not infer global rank, index inclusion, or model training from these observations. Submission success is not indexing success.
