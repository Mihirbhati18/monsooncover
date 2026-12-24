# Running and hosting

One container serves both the site and the API.

## On your computer

```bash
docker compose up --build
```

Open <http://localhost:8080>. This uses PostgreSQL and keeps its data between runs.

## Live demo on Render's free plan

[`render.yaml`](../render.yaml) describes the service.

1. Sign in to [Render](https://dashboard.render.com) and choose **New > Blueprint**.
2. Pick this repository and approve the plan it shows (one free web service).
3. Wait for the first build, then open the address Render gives you.

Render then redeploys `main` after its CI checks pass.

## How the public demo differs

`PUBLIC_DEMO=true` changes three things:

- Signed-in visitors get a **Restart demo** button, because everyone shares one sandbox.
- Adding borrowers, loans and evidence is turned off, so visitors cannot leave their own records.
- Data is temporary. It lives in a SQLite file inside the container and is seeded again when the container restarts.

A free service sleeps when nobody uses it, so the first visit can take a minute.

| Variable | Purpose |
|---|---|
| `DATABASE_URL` | Database address. SQLite by default in the image. |
| `JWT_SECRET_KEY` | Signs sign-in tokens. A random one is made at start if it is not set. |
| `PUBLIC_DEMO` | `true` for the shared demo. |
| `PORT` | Port to listen on, 8000 by default. |
