# Rolling back

If a deploy breaks something, this is how I put the last good version back. The 911 and 988 buttons are plain phone links, so they keep working even while the API is down.

## API (AWS Lambda)

Every deploy publishes a new numbered version of the `medtier-api` function, and the public URL points at an alias called `live`. Rolling back means pointing `live` at the version before. No rebuild, and it takes effect in seconds.

In the AWS console (region US West, Oregon): Lambda, then `medtier-api`, then Aliases, then `live`, then Edit. Pick the previous version number and save.

Or from a terminal with AWS access:

```bash
aws lambda list-versions-by-function --function-name medtier-api \
  --query "Versions[].[Version,LastModified]" --output table
aws lambda update-alias --function-name medtier-api --name live --function-version <previous>
```

Then check it: `curl <api url>/healthz` and `curl <api url>/readyz`.

The lasting fix is a revert on `main` (`git revert <commit>` in a pull request). Merging it deploys again, and the deploy workflow's smoke test confirms the API answers and still sends "chest pain" to 911.

## Database (Neon)

Migrations run before each deploy. To undo the last one:

```bash
cd apps/api
uv run alembic downgrade -1
```

Only do this if the migration itself is the problem, and read its `downgrade()` first: dropping a table loses its rows. Neon also keeps a restore window, so a branch can be restored to a point in time from the Neon console if data was lost.

## Web app (Vercel)

In the Vercel dashboard, open the project's Deployments, find the last good one and choose Instant Rollback. It switches the live site back without a rebuild.

## Last checked

Not yet. I'll run a real rollback of the API and record the date and result here.
