# Guild Bot Worker

Slash commands for the WoW Forever Discord, running on a Cloudflare Worker with a D1 database. Nothing moves in game automatically.

| Command | What it does |
|---|---|
| `/link <character> <member> [main or alt]` | Officers. Ties a character to the member who plays it: class color, rank role, roster grouping, AH tracker. |
| `/unlink <character> [member]` | Officers. Removes a link; the two top guild ranks only by that player or an administrator. |
| `/post-welcome` | Officers. Posts the welcome card with the Tank, Healer, DPS and Dings buttons. |
| `/status` | Officers. Health check. |

Members have no commands (27 Dec 2026: nobody used them). The gift, request, stock and poll code is unreachable and can be deleted later.

Character data comes from the tracker's `state.json` on GitHub (refreshed about every 15 minutes, cached 2 minutes in the Worker).

Cron (every 5 minutes): settles expired gifts, sends the Received reminder, closes stale requests, and on Sunday at 19:00 (`REPORT_DAY`, `REPORT_HOUR`, `TIMEZONE`) posts "This week in the Workshop" to `REPORT_CHANNEL_ID` (falls back to `GENERAL_CHANNEL_ID`). Quiet weeks post nothing. With secret `GITHUB_TOKEN` set (fine-grained token, this repo only, Actions: read and write), the cron also triggers the tracker workflow every 15 minutes, because GitHub's own schedule has been firing only every few hours.

## Layout
- `src/index.js` handlers, `src/strings.js` every member-facing string.
- `scripts/build.mjs` inlines the two files into `dist/worker.js` (readable) and `dist/worker.flat.js` and `dist/worker.paste.js` (comment-free, for pasting into the Cloudflare editor). Run it after any change to `src/`.
- `schema.sql` tables: `gifts`, `claims`, `chars`, `requests`, `stock`, `meta`. Schema changes are applied by hand in the D1 console (`ALTER TABLE` / `CREATE TABLE IF NOT EXISTS`).
- `test/` offline checks: `npm test`.

## Deploy
Live Worker: `guild-bot` on Cloudflare, database `guild-bot` (D1). Two ways to ship a change:
1. Cloudflare dashboard → Workers → guild-bot → Edit code → replace with `dist/worker.paste.js` → Deploy. The bot sends its command list to Discord by itself within 5 minutes when it changes (there is no /register page any more).
2. Cloudflare Builds (once connected: Settings → Build → repo `Jcenno/wowforever-guild-bot`, root `worker`, deploy command `npx wrangler deploy`). Every push to `main` deploys itself.

### First-time setup (already done)
1. `wrangler d1 create guild-bot` → database_id into `wrangler.toml`; `wrangler d1 execute guild-bot --remote --file=schema.sql`.
2. Variables: `DISCORD_APP_ID`, `DISCORD_PUBLIC_KEY`, `GUILD_ID`, `GENERAL_CHANNEL_ID`, `REPORT_CHANNEL_ID`, `DINGS_ROLE_ID`, `BLIZZARD_REGION`, `BLIZZARD_STATIC_NS`, `CLAIM_HOURS`; optional `REGISTER_KEY`, `REPORT_DAY`, `REPORT_HOUR`, `TIMEZONE`, `GITHUB_REPO`, `STATE_URL`. Secrets (`GITHUB_TOKEN` too): `DISCORD_BOT_TOKEN`, `BLIZZARD_CLIENT_ID`, `BLIZZARD_CLIENT_SECRET`.
3. Discord developer portal → General Information → Interactions Endpoint URL = the Worker URL.
4. Invite with scopes `bot` + `applications.commands`.

### Class colors (for `/link`)
The bot creates one role per class (Warrior, Mage, ...) with the standard class colors the first time someone links that class. For that it needs:
- Server Settings → Roles → Guild Bot → Manage Roles on.
- The Guild Bot role dragged above the class roles, and the class roles above any other colored role (Officer), since Discord shows the highest colored role.
Until then `/link` still saves the link and says the color comes later.
