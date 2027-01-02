/* Anonymous Wirewalk page counts. Only a fixed site and page group leave the browser. */
(() => {
  "use strict";

  const endpoint = "https://wirewalk-orders.wirewalk-upload.workers.dev/event";
  const pages = {
    www: {
      about: "about", capabilities: "services", experience: "about", guides: "guides",
      infrastructure: "services", investigations: "writing", lab: "labs", partners: "services",
      procurement: "services", samples: "resources", "security-compliance": "services",
      services: "services", signal: "signal", "working-together": "services", writing: "writing"
    },
    ai: {
      "ai-adoption": "services", "ai-for-business": "services", assurance: "services",
      "how-it-works": "services", industries: "industries", simple: "simple", writing: "writing"
    },
    studio: {
      photography: "portfolio", video: "portfolio", audio: "portfolio", work: "portfolio",
      family: "services", business: "services", process: "services"
    },
    print: {},
    rentals: {
      area: "property", "the-house": "property", "house-rules": "property", rates: "rates"
    },
    forensics: {
      ediscovery: "services", engagement: "services", "evidence-handling": "resources",
      limits: "resources", matters: "services", method: "resources", rates: "rates",
      roles: "resources", scope: "services", security: "resources", "specimen-report": "resources",
      standby: "services", versions: "resources", writing: "writing", learn: "learning"
    },
    research: { hpc: "services", "research-ai": "services", pricing: "rates" }
  };

  const dns = /^([a-z]+)\.wirewalk\.com$/.exec(location.hostname);
  if (location.protocol !== "https:" || !dns || !Object.hasOwn(pages, dns[1])) return;
  const site = dns[1];
  if (window.__wirewalkTrafficSent || navigator.globalPrivacyControl === true) return;
  if ([navigator.doNotTrack, window.doNotTrack, navigator.msDoNotTrack]
    .some(value => /^(1|yes)$/i.test(String(value)))) return;
  if ([...document.querySelectorAll('meta[name="robots"]')]
    .some(meta => /\b(noindex|none)\b/i.test(meta.content))) return;

  const path = location.pathname.replace(/\/index\.html$/, "/");
  const section = path.split("/")[1]?.replace(/\.html$/, "");
  const group = path === "/" ? "home" : Object.hasOwn(pages[site], section) ? pages[site][section] : "";
  if (!group || !window.fetch) return;

  window.__wirewalkTrafficSent = true;
  const send = name => fetch(endpoint, {
    method: "POST",
    body: JSON.stringify({ name }),
    headers: { "Content-Type": "text/plain;charset=UTF-8" },
    mode: "cors",
    credentials: "omit",
    referrerPolicy: "no-referrer",
    keepalive: true
  }).catch(() => {});
  send(site + ".page-" + group);
  // Audience classes are estimates, not people or sessions. Keep the raw page
  // event unchanged; these fixed labels supplement it without identifiers.
  function classifyTraffic(site, group, send) {
    const optedOut = () => navigator.globalPrivacyControl === true ||
      [navigator.doNotTrack, window.doNotTrack, navigator.msDoNotTrack]
        .some(value => /^(1|yes)$/i.test(String(value)));
    const record = label => { if (!optedOut()) send(site + "." + label); };
    const ua = String(navigator.userAgent || "");
    let markedQA = window.__wirewalkQA === true || /\bWirewalk-(?:QA|Validation|SmokeTest|aggregate-report)\b/i.test(ua);
    try { markedQA ||= new URLSearchParams(location.search).get("ww_qa") === "1"; }
    catch (_) { /* no query contents are sent */ }
    const crawler = /\b(?:Googlebot|Bingbot|DuckDuckBot|Baiduspider|YandexBot|Applebot|GPTBot|OAI-SearchBot|ChatGPT-User|ClaudeBot|Claude-SearchBot|Claude-User|PerplexityBot|CCBot|AhrefsBot|SemrushBot|MJ12bot|facebookexternalhit|Twitterbot|LinkedInBot)\b/i.test(ua);
    const automation = navigator.webdriver === true ||
      /\b(?:HeadlessChrome|PhantomJS|Playwright|Puppeteer|Selenium|python-requests|curl|wget|Go-http-client)\b/i.test(ua);
    const kind = markedQA ? "qa" : crawler ? "crawler" : automation ? "automation" :
      document.prerendering === true ? "prerender" : "browser";
    record("class-" + kind);
    // A reload may be human or automated; it is a separate signal, not a verdict.
    try {
      if (performance.getEntriesByType("navigation")[0]?.type === "reload") record("class-reload");
    } catch (_) { /* unsupported Navigation Timing */ }
    if (kind !== "browser") return kind;

    // Count foreground dwell and explicit trusted input; never collect input
    // values, coordinates, scroll position, URL, user agent, or raw dwell time.
    // 10 seconds foreground plus input -> likely-human engagement proxy.
    // 30 seconds foreground -> visible-reading proxy (not proof of a human).
    let accumulated = 0, visibleSince = null, timer = null;
    let interacted = false, engaged = false, visible = false;
    const now = () => performance.now();
    const onScreen = () => document.visibilityState === "visible" && document.prerendering !== true;
    const elapsed = () => accumulated + (visibleSince === null ? 0 : Math.max(0, now() - visibleSince));
    const cleanup = () => {
      if (timer !== null) clearTimeout(timer);
      timer = null;
      document.removeEventListener("visibilitychange", onVisibility);
      for (const event of ["pointerdown", "keydown", "touchstart", "wheel"]) {
        document.removeEventListener(event, onInput, true);
      }
    };
    function tick() {
      if (timer !== null) clearTimeout(timer);
      timer = null;
      if (optedOut()) { cleanup(); return; }
      if (!onScreen() || visibleSince === null) return;
      const ms = elapsed();
      if (!engaged && interacted && ms >= 10000) {
        engaged = true;
        record("class-engaged");
        if (/^[a-z0-9_-]{1,16}$/.test(group)) record("engaged-" + group);
      }
      if (!visible && ms >= 30000) {
        visible = true;
        record("class-visible");
      }
      if (engaged && visible) { cleanup(); return; }
      const due = [];
      if (!engaged && interacted) due.push(10000 - ms);
      if (!visible) due.push(30000 - ms);
      if (due.length) timer = setTimeout(tick, Math.max(1, Math.ceil(Math.min(...due))));
    }
    function onVisibility() {
      if (visibleSince !== null && !onScreen()) {
        accumulated += Math.max(0, now() - visibleSince);
        visibleSince = null;
      } else if (visibleSince === null && onScreen()) visibleSince = now();
      tick();
    }
    function onInput(event) {
      if (event.isTrusted === true && onScreen()) { interacted = true; tick(); }
    }
    document.addEventListener("visibilitychange", onVisibility);
    for (const event of ["pointerdown", "keydown", "touchstart", "wheel"]) {
      document.addEventListener(event, onInput, {capture: true, passive: true});
    }
    onVisibility();
    return kind;
  }

  classifyTraffic(site, group, send);
})();
