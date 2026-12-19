# How this profile is built

Nothing here needs a server, an API key you pay for, or any browser JavaScript.

| What | Source | Updated |
|---|---|---|
| Hero, terminal, projects, principles, stack, radar, footer, link buttons | `scripts/assets_a.py`, `assets_b.py` → `assets/*.svg` | By hand: edit, then run `python3 scripts/build_assets.py` and commit `assets/` |
| Statistics and weekly activity | `scripts/build_stats.py` → `output` branch | Daily, by `.github/workflows/profile.yml` |

Every graphic has a `-mobile` twin. The README picks it with `<picture>` at widths up to 600px.

## First run

1. Merge to `main`. The workflow runs on that push (or start it from **Actions → Update profile statistics → Run workflow**).
2. It creates or updates the `output` branch with `stats.svg`, `stats-mobile.svg`, `activity.svg`, `activity-mobile.svg`. It also removes the old snake files from that branch.
3. Delete `.github/workflows/snake.yml` if it still exists. This design no longer uses it.

## Why the old statistics showed dashes

`stats.svg` was a hand-made placeholder and the workflow that should have replaced it (`profile.yml`) was never committed, so nothing ever ran.

## If the contribution count looks low

The built-in `GITHUB_TOKEN` can only see what a signed-out visitor can see. If your profile counts private work (Profile → *Contribution settings → Private contributions*), the count is included. If it still differs from your profile, create a fine-grained or classic token with read access to your public data and save it as the repository secret `PROFILE_TOKEN`. Nothing else changes.

## Safety

- The workflow has `contents: write` for one job only, to push generated SVGs to `output`.
- It publishes nothing unless every API request succeeded and the numbers validated, so the last good files stay in place after a failure.
- Only public data is used. Private repository names never appear in any graphic.
- `--fixture` exists for layout testing and refuses to run inside GitHub Actions.

## Notes

- Languages exclude markup, styles and templates (HTML, CSS, SCSS, Blade and similar), otherwise they dominate by file size.
- Icons are inlined from [Simple Icons](https://simpleicons.org) (CC0) and [Devicon](https://devicon.dev) (MIT) into `scripts/icons.json`. No icon is fetched at view time. Logos remain property of their owners.
- Animations are CSS-only and switch off for `prefers-reduced-motion`. With animation off, every graphic shows its finished state.
