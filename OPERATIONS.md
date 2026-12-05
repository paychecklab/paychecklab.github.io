# paychecklab.app — Operations

Owner: Dickson. Operated by Clawdy (agent main).

## Live
- Site: https://paychecklab.app (GitHub Pages, repo paychecklab/paychecklab.github.io, branch main, root = build root)
- DNS: Cloudflare zone 339499463f2aa48e54553d69426b58f8
- AdSense client: ca-pub-8212832228328571

## Layout
- Each page = <slug>/index.html at repo root (trailing-slash URLs).
- Sources for the 34 published pages: draft/*.html (local only, NOT committed).
  To republish a changed page: cp draft/<slug>.html <slug>/index.html, then commit + push.
- index.html (home calculator) is hand-maintained, not generated from draft.
- sitemap.xml is regenerated from the list of page directories.

## Deploy
    cd /root/.openclaw/workspace/projects/paychecklab
    git add -A <slug>/...
    git commit -m "<what changed>"
    set -a; . /root/.openclaw/workspace/.env.secrets; set +a
    git push "https://x-access-token:$GITHUB_TOKEN@github.com/paychecklab/paychecklab.github.io.git" main

draft/ is never staged unless deliberately backing it up.
Then poll GET /repos/paychecklab/paychecklab.github.io/pages/builds/latest until status == built
(usually 30-90 s), then curl the changed URLs and confirm 200.

## Monitoring
- scripts/paychecklab-watch.py — cron 027d180d-beb7-4dbe-9501-33d96c81a83c, every 6h, staggered 0-5 min.
- Checks: home / ads.txt / sitemap HTTP 200, AdSense script present, Pages build state, new commits,
  traffic delta, plus an 8-page rotating sample of every sitemap URL (HTTP 200).
- Prints nothing when healthy (cron suppresses empty output).
- State: .openclaw/tmp/paychecklab-watch-state.json.
- GSC indexing and AdSense review status have NO API — manual dashboard check only.

## Email
- Cloudflare Email Routing is enabled: MX route1-3.mx.cloudflare.net,
  SPF v=spf1 include:_spf.mx.cloudflare.net ~all, DKIM cf2024-1._domainkey.
- Routes / destination addresses CANNOT be managed with the current API token
  (/email/routing/rules and /email/routing/addresses return Authentication error). Dashboard only.
- Pages reference hello@paychecklab.app and privacy@paychecklab.app.
- DNS backup taken before cleanup: .openclaw/tmp/paychecklab-dns-backup.json.
- Outbound port 25 from this host is blocked, so SMTP-level delivery checks are not possible here.

## Known constraints
- Push needs GITHUB_TOKEN from .env.secrets; the plain remote URL has no stored credentials.
- Cloudflare token scopes: DNS edit + Email Routing settings. No rules / addresses scope.
- Pages builds are asynchronous; a 404 right after push is normal for ~1-2 minutes.
