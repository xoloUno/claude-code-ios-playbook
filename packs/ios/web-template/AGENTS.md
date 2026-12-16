# AGENTS.md: __WEB_REPO__

The public website for __APP_NAME__, at __WEB_URL__. Static HTML with no build step.
`CLAUDE.md` is a symlink to this file. The app's code is in the private repo `../__APP_REPO__`.

## What changes here

Everything people read or fetch on the website: the landing and support page, the privacy policy,
the terms, and the universal-links file. The app repo keeps only the links to them.

| File | Rule |
|---|---|
| `public/index.html` | App Store support and marketing URL. It must always show a contact address. |
| `public/privacy.html`, `public/terms.html` | The app and App Store metadata link here. Never rename or move them. Update "Last updated" with every change of substance. |
| `public/.well-known/apple-app-site-association` | Universal links. JSON, no file extension, served without a redirect. |
| `public/_headers` | Serves the universal-links file as JSON. |
| `wrangler.jsonc` | Cloudflare settings. Only `public/` is published. |

## Publishing

- **Merging to `main` publishes the site, so every merge needs the owner's OK.** Work on a branch
  and open a PR; Cloudflare adds a preview link to it.
- This repo is public. Keep secrets, private plans and unreleased details out of files, commits
  and PRs.
- Check a change locally with `npx wrangler dev`.

## Universal links

The file starts with no links. When the app gains some, add an entry to `details`, then add
`applinks:<domain>` to the app's associated domains:

```json
{ "appIDs": ["__TEAM_ID__.__BUNDLE_ID__"], "components": [{ "/": "/example/*" }] }
```

Each path also needs a page here, for people who don't have the app. Links already printed or
shared can't be changed, so never drop a path that has been used.
