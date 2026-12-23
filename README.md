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

The existing `estate-traffic.js` and enquiry `src-fields.js` are unchanged.
The current fixed Forensics map has no `writing` or `learn` group. New editorial
page loads are therefore unmeasured by that counter. Enabling a new label
requires explicit owner approval and coordinated shared Worker allowlist/privacy
review. Do not send artificial event POSTs during validation. Public GET totals
are page loads, not people, sessions or confirmed human visits. Do not publish
private audience or enquiry data in the site repository.
