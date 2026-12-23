# Apps by Mostakim Alam

The showcase site for my apps: https://mostakim99m.github.io/

## How it works

- `apps.json` lists the apps: name, icon, screenshot, a short description and the repos (Windows, Android, web).
- `tools/build_data.py` turns it into `data.json` with each repo's latest release and download links.
  A repo that is private shows "coming soon" instead of links, so an app appears with links as soon as its repo is made public.
- The **Update app list** workflow runs that script every 6 hours, on every change to `apps.json`, and on demand (Actions tab, Run workflow).
- `index.html` is the whole page; `icons/`, `shots/` and `fonts/` are its pictures and fonts.

## Adding an app

Add an entry to `apps.json`, put its icon in `icons/` (192×192 PNG) and a screenshot in `shots/` (WebP), then push.

## Publishing

Make this repository public, then Settings → Pages → Source: *Deploy from a branch*, branch `main`, folder `/ (root)`.
