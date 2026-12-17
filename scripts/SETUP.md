# Profile setup

Copy the contents into MDahirAbdi/MDahirAbdi, including .github. Remove the previous .github/workflows/snake.yml if overlaying the old files. The original snake workflow is archived as scripts/snake.yml.example. The activity panel now shows 30 daily bars with a pulsing marker on the latest day instead of repeating the yearly grid.

Push to the default branch with Actions enabled. The initial workflow change triggers Refresh profile stats. You can also run it manually under Actions. It runs daily at 04:23 UTC. It uses the built-in GITHUB_TOKEN and needs permission to push stats.svg on that branch. If branch protections forbid direct pushes, use a pull request for generated changes. No personal token is required in the workflow.

The starter panel has no sample numbers. If replacing a previously generated live panel, keep your existing stats.svg until the workflow runs. An API failure aborts the refresh before publication.

- Contributions use the GitHub calendar visible to the workflow over the last year. Private activity can be absent or anonymized. The bars represent the last 30 calendar days, scaled to their peak with a small baseline for zero.
- Streak counts consecutive active calendar days through today or yesterday if today has no activity. A plus sign marks the limit of the available history.
- Public repos include forks. Stars and language bytes exclude forks. Language percentages use all detected bytes. PRs count public pull requests authored across GitHub.
- Edit both each regular SVG and its -small counterpart, plus the README alt text. The small version is selected at viewport widths up to 740px.
