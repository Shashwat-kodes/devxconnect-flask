# DevXConnect — Documentation

This `docs/` folder (on the `Docs` branch) contains the full written
documentation for the DevXConnect project: what it is, how it's built, how
it's deployed, and a page-by-page breakdown of every screen in the app.

## Contents

- [`01-overview.md`](01-overview.md) — what the project is, who it's for, core idea
- [`02-tech-stack.md`](02-tech-stack.md) — every technology used and why
- [`03-architecture.md`](03-architecture.md) — how the code is structured, request flow
- [`04-database-schema.md`](04-database-schema.md) — every table, column and relationship
- [`05-deployment.md`](05-deployment.md) — hosting, database, environment variables, how it's actually live
- [`06-pages/`](06-pages/) — one file per page/screen in the app, covering purpose, route, and what happens on it:
  - [`login.md`](06-pages/login.md)
  - [`register.md`](06-pages/register.md)
  - [`dashboard.md`](06-pages/dashboard.md)
  - [`discover.md`](06-pages/discover.md)
  - [`network.md`](06-pages/network.md)
  - [`profile.md`](06-pages/profile.md)
  - [`projects.md`](06-pages/projects.md)
  - [`teams.md`](06-pages/teams.md)
  - [`hackathons.md`](06-pages/hackathons.md)
  - [`showcase.md`](06-pages/showcase.md)
  - [`blueprint.md`](06-pages/blueprint.md)

## How to use this for your project submission/viva

Each page doc explains: what the page is for, what route(s) serve it, what a
user can do there, and which database tables it reads/writes. Read
`02-tech-stack.md` and `05-deployment.md` first if you need to explain "what
did you use and how is it live" — those two cover exactly that.
