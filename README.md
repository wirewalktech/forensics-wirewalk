# Wirewalk Forensics and Security

Jekyll on GitHub Pages, published from `main` at `https://forensics.wirewalk.com/`.
Read the private `wirewalktech/wirewalk-web-ops` README, AGENTS, current claims,
STATUS and `sites/forensics.md` before editing. One managing editor owns site
integration and deployment. Keep drafting and independent review in isolated
scratch directories. No shared Worker, intake, payment or legal-policy changes
are implied by editorial authorization.

## Publication

Articles live in `_posts/` with stable `/writing/<slug>/` URLs. The publication
layouts adapt the owned main site's writing index, base/post layouts and prose
styles while preserving the Forensics paper/ink design and emergency routes.
The homepage is the only existing practice document body changed at launch:
an educational discovery block was added and its revision/version incremented.

Required article fields: title, description, date, revised, version, author,
slug, content_type, format, topics, tools, platforms, artifact_types,
filesystems, methods, level, use_cases, version_scope, execution_status,
prerequisites and related (canonical slugs). Use empty arrays for inapplicable
dimensions, not unverified claims. Use real publication dates. Source URLs and
lab provenance belong beside their supported claims. An unpublished draft is
not permission to publish it.

`writing/catalog.json` contains metadata only. Search reads this fixed resource
and filters in the browser, rendering 12 items at a time. It sends no search
query, uses no local storage and puts optional shareable state in fragments.
Topic collections show at most eight links per topic; the generated archive
provides crawlable pagination at 50 articles per page. Sitemap and Atom feed
provide discovery without JavaScript. No separate search service is required.

## Practice and publication discovery

The homepage links directly to a curated set of published articles. Manage that
selection and contextual practice/article links in `_data/publication_discovery.yml`.
Related reading is rendered outside controlled practice document bodies; it does
not amend their service, legal or engagement terms. Do not add these blocks to
emergency, inquiry, payment or confirmation flows.

`_data/page_metadata.yml` supplies descriptive search titles and summaries without
rewriting practice document headings or source-body hashes. Keep those summaries
faithful to the actual page. `_includes/seo-head.html` owns canonical, social,
WebSite/WebPage/CollectionPage and breadcrumb metadata; article-specific fields
remain in `article-schema.html`. Do not create duplicate schema or invented
credentials, reviews, addresses or service guarantees. Shared navigation updates
do not reset article publication dates. Set `last_modified_at` only when a page
receives a meaningful update; preserve existing article dates and revisions.

## Build and validation

The Python generator needs PyYAML; the output verifier also needs Beautiful Soup 4.
Use the GitHub Pages Jekyll 3.10 rendering stack. A local installation also needs
`jekyll-sitemap` and `kramdown-parser-gfm`. The authoritative deployment check is
the Pages workflow's exact commit SHA plus the live custom-domain output.

```sh
python3 tools/build-publication.py --date YYYY-MM-DD
python3 tools/stamp.py
python3 tools/stamp.py --check
jekyll build --safe
python3 tools/verify-publication.py --site _site
```

Inspect actual output, not just exit codes. Check mobile and desktop layout,
keyboard access, filters, empty results, feed, sitemap, canonical/schema dates,
downloads, source hashes and all old practice routes. Run the private ops site
verifier against the custom domain and record its limitations. Reread current
main and active claims immediately before updating; never force-push.

## Measurement boundary

The owner approved two fixed editorial groups on 2026-12-23:
`/writing/` and its public descendants map to `forensics.page-writing`;
`/learn/` and its public descendants map to `forensics.page-learning`.
The existing home/services/resources/rates groups and enquiry `src-fields.js`
are unchanged. The shared counter's existing name rule accepts both labels;
no Worker, schema or privacy-policy change is required.

The counter sends only a fixed event name and stores UTC date/name/count.
Preserve its noindex, Do Not Track and Global Privacy Control exclusions.
Further labels require explicit owner approval and coordinated shared Worker
allowlist/privacy review. Do not send artificial event POSTs during validation.
Public GET totals are page loads, not people, sessions or confirmed human
visits; new groups have no historical coverage before activation. Owner-approved
January 2 audience-quality labels supplement, never replace, the raw loads.
See the central Wirewalk traffic privacy notice and private traffic runbook for
classification, foreground engagement, QA, activation and limitation semantics. Do not publish
private audience or enquiry data in the site repository.
