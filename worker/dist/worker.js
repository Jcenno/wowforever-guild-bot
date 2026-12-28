// Guild Bot gifting Worker (C1): /give with item autocomplete, Need/Greed card, expiry, winner DMs.
// ---- strings.js (inlined)
// Every member-facing string in one place. One verb per line. No tool names.
const S = {
  giveTitle: (item) => `**${item}**`,
  giveMeta: (parts) => parts.filter(Boolean).join(" · "),
  giveFrom: (giver, closes) => `From **${giver}** · closes <t:${closes}:R>`,
  giveFromClosed: (giver) => `From **${giver}** · closed`,
  counts: (need, greed) => `Need **${need}** · Greed **${greed}**`,
  needBtn: "Need", greedBtn: "Greed", closeBtn: "Close early", receivedBtn: "Received",
  notYours: "Only the giver can do that.",
  closed: "This one is closed.",
  ownGift: "That one is yours.",
  wrongClass: (classes) => `That one is for ${classes.join(", ")}. Greed is fine.`,
  linkFirst: "Run `/iam` once so the bot knows your class, then press Need.",
  nudge: (item, winner) => `${winner}, did **${item}** arrive? Press Received on the card when it does.`,
  youIn: (kind) => `You're in as ${kind === "need" ? "Need" : "Greed"}.`,
  youSwitched: (kind) => `Switched to ${kind === "need" ? "Need" : "Greed"}.`,
  alreadyIn: (kind) => `Already in as ${kind === "need" ? "Need" : "Greed"}. The card updates when it closes.`,
  needExpired: "Nobody picked this up in a week. Post it again when you still need it.",
  awarded: (item, winner) => `**${item}** → **${winner}**. Mail when you can.`,
  noTakers: (item) => `**${item}** · no takers · stays with the giver`,
  handoff: (item, winner, giver) => `**${item}** → ${winner}. ${giver}, mail or trade it when you're on. ${winner} presses *Received* on the card when it lands.`,
  itemNotFound: "No item by that name. Pick one from the list.",
  helpLine: "`/give` an item you don't need. `/need` something crafted; it pings the people who can make it. Press Need or Greed on a gift card; when it closes the bot names the winner under the card and the winner presses Received. `/iam` links your main so your name takes its class color. `/professions` and `/who-crafts` look things up.",
  iamLinked: (name, cls) => `You are **${name}** (${cls}).`,
  iamAlt: (name, cls) => ` Alt: **${name}** (${cls}).`,
  iamTracked: "Now tracked: you'll show on the roster within about 15 minutes and on the AH tracker within the hour.",
  unlinkWhich: (name, list) => `More than one member claims **${name}**: ${list}. Run it again and pick the member.`,
  unlinkTop: (name) => `**${name}** holds one of the two top guild ranks. Only that player or an administrator can unlink it.`,
  staffUnlink: (name, who, by) => `🔓 ${by} removed the link between **${name}** and ${who}.`,
  unlinkDone: (name) => `**${name}** is no longer linked.`,
  unlinkNone: (name) => `Nobody has linked **${name}**. Use the full name as in game.`,
  needTooMany: "You already have this request open, or three others. Finish or cancel one first.",
  linkDone: (name, who) => `**${name}** is linked to ${who}. Rank role within 5 minutes, roster within about 15.`,
  linkTaken: (name, who) => `**${name}** is already linked to ${who}. Use \`/unlink\` first if that is wrong.`,
  linkMainFirst: "Link their main first, then the alt.",
  linkSame: "That is already their main.",
  staffLink: (name, who, by) => `🔗 ${by} linked **${name}** to ${who}.`,
  linkFull: "The roster is full right now. Ask an officer to make room.",
  iamFailed: "Something went wrong saving that. Try again in a minute.",
  iamAltSame: "Your alt is the same character as your main. Pick a different alt, or leave it out.",
  specOn: (role) => `${role} added.`,
  specOff: (role) => `${role} removed.`,
  specMissing: (role) => `The ${role} role does not exist on this server yet. Ask an officer.`,
  iamRoleLater: "Class color comes once an officer lets the bot manage roles.",
  iamNoClass: "Class not recorded yet; the color comes after the next roster check.",
  notWinner: "Only the winner can do that.",
  needClosed: "This request is closed.",
  postFailed: "Couldn't post here. Check the bot can send messages in this channel.",
  unknownCommand: "That isn't used any more. Ask an officer if you need something.",
  noSuchChar: "No tracked character by that name.",
  needTitle: (who, recipe, prof) => `**${who}** needs **${recipe}**${prof ? ` · ${prof}` : ""}`,
  needMats: (mats) => (mats.length ? `Mats: ${mats.map((m) => `${m.qty}× ${m.name}`).join(", ")}` : "Mats: not listed"),
  needCrafters: (list) => `Can make it: ${list}`,
  needOpen: "Bring the mats or ask the crafter what they need.",
  needClaimed: (maker) => `**${maker}** is on it.`,
  needDone: (maker) => `Made by **${maker}**.`,
  needCancelled: "Cancelled.",
  makeBtn: "I'll make it", doneBtn: "Done", cancelBtn: "Cancel",
  needNotOpen: "Someone already took this one.",
  needNotYours: "Only the requester or the crafter can do that.",
  needNobody: (q) => `Nobody in the guild knows **${q}** yet. Ask in <#1560804753963745392> or try /who-crafts with part of the name.`,
  noRecipes: "No recipes recorded yet. They appear after the next check.",
  nobodyCrafts: (q) => `Nobody in the guild knows a recipe matching "${q}" yet.`,
  whoCraftsTitle: (q) => `Who can make "${q}"`,
  reportTitle: "This week in the Workshop",
  pollHow: "Pick your top 4. 1st choice gets 4 points, 2nd gets 3, 3rd gets 2, 4th gets 1. You can vote again to change your picks.",
  pollBallots: (n) => `**${n}** ballot${n === 1 ? "" : "s"} in. Results show when the poll closes.`,
  pollVoteBtn: "Vote",
  pollCloseBtn: "Close poll",
  pollStep: (step, split) => `Pick your **${["1st", "2nd", "3rd", "4th"][step - 1]} choice** (${step} of 4).${split ? " The names are split across two menus, use either one." : ""}`,
  pollPick: (step) => `${["1st", "2nd", "3rd", "4th"][step - 1]} choice`,
  pollPickPart: (step, a, b) => `${["1st", "2nd", "3rd", "4th"][step - 1]} choice: ${a} to ${b}`.slice(0, 150),
  pollSoFar: (names) => names.map((n, k) => `${k + 1}. ${n}`).join("\n"),
  pollDone: (names) => `Your ballot:\n${names.map((n, k) => `${k + 1}. **${n}**`).join("\n")}\nPress Vote again any time to change it.`,
  pollWinner: (name) => `🏆 **${name}** wins.`,
  pollNoVotes: "No votes came in.",
  pollClosed: (n) => `Closed · ${n} ballot${n === 1 ? "" : "s"}`,
  pollNeedOptions: "Give at least 3 choices, separated by semicolons.",
  pollGone: "That poll is gone.",
  pollPosted: (ch) => `Poll posted in <#${ch}>.`,
  pollIsClosed: "This poll is closed.",
  linkTitle: "Add your character",
  linkLabel: "Character name (first and last)",
  linkPlaceholder: "Steel Appeal",
  linkNotFound: (name) => `Couldn't find **${name}**. Check the spelling, log in with that character once, then try again in a few minutes.`,
  welcome: [
    "**Welcome to Short Shaft Mining Co**",
    "",
    "**Guild chat in Discord**",
    "<#1572971002214748210> is our in-game guild chat. Type there and it shows up in game. Type in guild chat in game and it shows up there. Works from your phone too.",
    "",
    "To join in, link your accounts once. It takes a few clicks:",
    "1. In game, press **Escape** and open **Options**.",
    "2. Go to the **Social** tab, or type `disc` in the search box.",
    "3. Turn on **Enable Discord Functionality** and press **Connect**.",
    "4. Approve the link to your Discord account.",
    "",
    "That's it. Until you link, your guild chat shows in Discord only as a note saying you haven't linked.",
    "Tip: set **Display Name** to **Last Online Character Name** so everyone knows who is talking.",
    "",
    "**Show up on <#1568797253680767078>**",
    "Everyone in the guild is on it automatically. Tell an officer your main and you get your class color and rank here.",
    "",
    "**Where things go**",
    "<#1560804753963745392>: ding cards every 10 levels and big profession milestones.",
    "<#1569828382584082603>: skills, recipes and rep.",
    "<#1568797262065311856>: ask for something crafted, or offer what you don't need.",
    "",
    "**Tank, Healer, DPS:** press what you play. More than one is fine.",
    "**Dings pings** are off unless you turn them on below.",
  ].join("\n"),
  dingsBtn: "Dings pings: on / off",
  dingsOn: "Dings pings on. You'll be pinged for the big milestones.",
  dingsOff: "Dings pings off.",
  dingsNoRole: "Ask an officer to let the bot manage roles first.",
  dingsNotSet: "The Dings role isn't set up yet. Ask an officer.",
  welcomePosted: "Posted. Pin it from the message menu.",
  officersOnly: "Officers only.",
  statusTitle: "The Canary status",
  stockTitle: "Spare mats in the guild",
  stockEmpty: "Nobody has listed spare mats yet. `/stock-set` adds yours.",
  stockSet: (item, qty) => (qty > 0 ? `You have **${qty}× ${item}** spare. Listed.` : `**${item}** removed from your spares.`),
  stockLine: (item, entries) => `**${item}** · ${entries.map((e) => `${e.qty} ${e.user_name}`).join(", ")}`,
  workshopTitle: "Workshop · open right now",
  workshopEmpty: "Nothing open. `/need` something or `/give` something.",
  workshopGift: (item, giver, closes) => `🎁 **${item}** from ${giver} · closes <t:${closes}:R>`,
  workshopReq: (recipe, who, maker) => `🔨 **${recipe}** for ${who}${maker ? ` · ${maker} is on it` : " · nobody yet"}`,
  reportGifts: (n, top) => `**${n}** item${n === 1 ? "" : "s"} passed on${top ? ` · most from **${top}**` : ""}`,
  reportCrafts: (n, top) => `**${n}** craft${n === 1 ? "" : "s"} made${top ? ` · most by **${top}**` : ""}`,
  reportOpen: (gifts, reqs) => `Open now: ${gifts} gift${gifts === 1 ? "" : "s"}, ${reqs} request${reqs === 1 ? "" : "s"}`,
};

// ---- index.js

const API = "https://discord.com/api/v10";
const T = { PING: 1, COMMAND: 2, COMPONENT: 3, AUTOCOMPLETE: 4, MODAL_SUBMIT: 5 };
const R = { PONG: 1, MESSAGE: 4, DEFER: 5, UPDATE: 7, AUTOCOMPLETE: 8, MODAL: 9 };
const FLAGS = { EPHEMERAL: 1 << 6, V2: 1 << 15 };
const QUALITY_COLOR = { POOR: 0x9d9d9d, COMMON: 0xffffff, UNCOMMON: 0x1eff00, RARE: 0x0070dd, EPIC: 0xa335ee, LEGENDARY: 0xff8000 };
const SLOT = { HEAD: "Head", NECK: "Neck", SHOULDER: "Shoulder", CHEST: "Chest", ROBE: "Chest", WAIST: "Waist", LEGS: "Legs", FEET: "Feet", WRIST: "Wrist", HAND: "Hands",
  FINGER: "Ring", TRINKET: "Trinket", CLOAK: "Back", WEAPON: "One-hand", SHIELD: "Shield", RANGED: "Ranged", RANGEDRIGHT: "Ranged", TWOHWEAPON: "Two-hand",
  WEAPONMAINHAND: "Main hand", WEAPONOFFHAND: "Off hand", HOLDABLE: "Off hand", BAG: "Bag", NON_EQUIP: "" };

// ---------------------------------------------------------------- Discord plumbing
async function verify(req, body, publicKey) {
  const sig = req.headers.get("x-signature-ed25519"), ts = req.headers.get("x-signature-timestamp");
  if (!sig || !ts) return false;
  const key = await crypto.subtle.importKey("raw", hex(publicKey), { name: "Ed25519" }, false, ["verify"]);
  return crypto.subtle.verify("Ed25519", key, hex(sig), new TextEncoder().encode(ts + body));
}
const hex = (h) => new Uint8Array(h.match(/.{2}/g).map((b) => parseInt(b, 16)));
const json = (o, status = 200) => new Response(JSON.stringify(o), { status, headers: { "content-type": "application/json" } });

async function discord(env, method, path, body) {
  const r = await fetch(API + path, { method, headers: { Authorization: `Bot ${env.DISCORD_BOT_TOKEN}`, "content-type": "application/json", "User-Agent": "GuildBot (gifting, 1.0)" },
    body: body ? JSON.stringify(body) : undefined });
  if (!r.ok) console.log(`[discord] ${method} ${path} -> ${r.status} ${await r.text()}`);
  return r.ok ? (r.status === 204 ? null : r.json()) : null;
}
const who = (i) => (i.member?.user || i.user);
// A nickname goes into the bot's own cards, so it must not be able to carry a link, a mention or formatting.
export const plainName = (n) => String(n || "").replace(/https?:/gi, "").replace(/[\\\[\]()*_~|<>@`#:\/]/g, "").replace(/\s+/g, " ").trim().slice(0, 32) || "Member";
const display = (i) => plainName(i.member?.nick || who(i).global_name || who(i).username);

// ---------------------------------------------------------------- Blizzard
let tokenCache = { value: null, exp: 0 };
async function bnetToken(env) {
  if (tokenCache.value && Date.now() < tokenCache.exp) return tokenCache.value;
  const r = await fetch("https://oauth.battle.net/token", { method: "POST",
    headers: { Authorization: "Basic " + btoa(`${env.BLIZZARD_CLIENT_ID}:${env.BLIZZARD_CLIENT_SECRET}`), "content-type": "application/x-www-form-urlencoded" },
    body: "grant_type=client_credentials" });
  const j = await r.json();
  tokenCache = { value: j.access_token, exp: Date.now() + (j.expires_in - 60) * 1000 };
  return j.access_token;
}
async function bnet(env, path, params = {}, namespace = env.BLIZZARD_STATIC_NS) {
  const tok = await bnetToken(env);
  const u = new URL(`https://${env.BLIZZARD_REGION}.api.blizzard.com${path}`);
  u.searchParams.set("namespace", namespace);
  u.searchParams.set("locale", "en_US");
  for (const [k, v] of Object.entries(params)) u.searchParams.set(k, v);
  const r = await fetch(u, { headers: { Authorization: `Bearer ${tok}` } });
  return r.ok ? r.json() : null;
}
const JUNK = /^(\[PH\]|\[DEPRECATED\]|Monster - |OLD |QA |TEST |Deprecated|zz|AHNQIRAJ TEST|\[UNUSED\]|UNUSED|NYI)|\b(test item|Deprecated|Unused|DEBUG|PLACEHOLDER)\b/i;
async function searchItems(env, q) {
  const j = await bnet(env, "/data/wow/search/item", { "name.en_US": q, orderby: "id", _pageSize: 100 });
  const seen = new Set(), out = [], ql = q.toLowerCase();
  for (const r of j?.results || []) {
    const name = r.data?.name?.en_US || r.data?.name; const id = r.data?.id;
    if (!name || !id || seen.has(name) || JUNK.test(name)) continue;
    seen.add(name); out.push({ name: `${name}`.slice(0, 100), value: String(id) });
  }
  // Blizzard returns by id; put the exact name first, then names that start with the query.
  const rank = (n) => (n.toLowerCase() === ql ? 0 : n.toLowerCase().startsWith(ql) ? 1 : 2);
  return out.sort((a, b) => rank(a.name) - rank(b.name) || a.name.localeCompare(b.name)).slice(0, 25);
}
async function itemDetails(env, id) {
  const [it, media] = await Promise.all([bnet(env, `/data/wow/item/${id}`), bnet(env, `/data/wow/media/item/${id}`)]);
  if (!it) return null;
  const name = it.name?.en_US || it.name;
  const classes = it.preview_item?.requirements?.playable_classes?.links?.map((c) => c.name?.en_US || c.name) || null;
  return {
    id, name, icon: media?.assets?.[0]?.value || null, level: it.level || null,
    slot: SLOT[it.inventory_type?.type] ?? (it.inventory_type?.name?.en_US || it.inventory_type?.name || ""),
    armor: it.item_class?.name?.en_US === "Armor" || it.item_class?.name === "Armor" ? (it.item_subclass?.name?.en_US || it.item_subclass?.name) : (it.item_subclass?.name?.en_US || it.item_subclass?.name || ""),
    quality: (it.quality?.type || "COMMON"), req_level: it.required_level || null, classes,
  };
}

// ---------------------------------------------------------------- Tracker state (roster, professions, recipes)
// The tracker's files, read through GitHub's API with the bot's own token so the repo can be private. While the token has
// no "Contents: read" permission this falls back to the public address.
export async function repoFile(env, path, override) {
  if (override) return fetch(override);
  const repo = env.GITHUB_REPO || "Jcenno/wowforever-guild-bot";
  if (env.GITHUB_TOKEN) {
    const r = await fetch(`https://api.github.com/repos/${repo}/contents/${path}?ref=main`, { headers: { Authorization: `Bearer ${env.GITHUB_TOKEN}`, Accept: "application/vnd.github.raw+json", "User-Agent": "GuildBot (files)" } }).catch(() => null);
    if (r?.ok) return r;
    console.log(`[files] ${path} through the API -> ${r ? r.status : "no answer"}`);
  }
  return fetch(`https://raw.githubusercontent.com/${repo}/main/${path}`, { cf: { cacheTtl: 120 } });
}
let stateCache = { value: null, exp: 0 };
async function trackerState(env) {
  if (stateCache.value && Date.now() < stateCache.exp) return stateCache.value;
  try {
    const r = await repoFile(env, "state.json", env.STATE_URL);
    if (!r.ok) throw new Error(`state ${r.status}`);
    const j = await r.json();
    stateCache = { value: j, exp: Date.now() + 2 * 60 * 1000 };
    return j;
  } catch (e) {
    console.log(`[state] ${e}`);
    return stateCache.value || { characters: {} }; // keep the last good copy, do not cache the failure
  }
}
const dec = (w) => { try { return decodeURIComponent(w); } catch { return w; } };
const charName = (key) => key.split(":").pop().split("-").map(dec).filter(Boolean).map((w) => w[0].toUpperCase() + w.slice(1)).join(" ");
const tier = (sk) => (sk >= 225 ? "Artisan" : sk >= 150 ? "Expert" : sk >= 75 ? "Journeyman" : "Apprentice");
const bar = (sk, w = 6) => { const f = Math.max(0, Math.min(w, Math.round((sk / 300) * w))); return "▰".repeat(f) + "▱".repeat(w - f); };
const SECONDARY = new Set(["cooking", "first aid", "fishing", "riding"]);
const CLASS_COLOR = { Warrior: 0xc69b6d, Paladin: 0xf48cba, Hunter: 0xaad372, Rogue: 0xfff468, Priest: 0xffffff, Shaman: 0x0070dd, Mage: 0x3fc7eb, Warlock: 0x8788ee, Druid: 0xff7c0a };
// A character's Armory page, from a tracker key like "us:steel-appeal".
const armory = (key) => { const [region, slug] = String(key || "").includes(":") ? key.split(":") : ["us", key]; return `https://worldofwarcraft.blizzard.com/en-us/forever/${region || "us"}/armory/character/${slug}`; };
const charLink = (key, name) => `[${name || charName(key)}](<${armory(key)}>)`;
function findChar(st, q) {
  q = (q || "").trim().toLowerCase();
  if (!q) return null;
  const keys = Object.keys(st.characters || {});
  return keys.find((k) => k.endsWith(":" + q)) || keys.find((k) => charName(k).toLowerCase() === q) || keys.find((k) => charName(k).toLowerCase().startsWith(q)) || null;
}

// ---------------------------------------------------------------- /iam: link a Discord user to their main, give them the class role
async function syncClassRole(env, userId, cls) {
  // Needs Manage Roles on the bot and the bot's role above the class roles. Returns true when the role is on.
  if (!CLASS_COLOR[cls]) return false;
  const roles = await discord(env, "GET", `/guilds/${env.GUILD_ID}/roles`);
  if (!roles) return false;
  let role = roles.find((r) => r.name === cls);
  if (!role) {
    role = await discord(env, "POST", `/guilds/${env.GUILD_ID}/roles`, { name: cls, color: CLASS_COLOR[cls], permissions: "0", hoist: false, mentionable: false });
    if (!role) return false;
    // Discord shows the highest colored role, so new class roles go just above Officer (needs the bot's role above that spot).
    const officer = roles.find((r) => r.name === "Shaft Master" || r.name === "Officer");
    if (officer) await discord(env, "PATCH", `/guilds/${env.GUILD_ID}/roles`, [{ id: role.id, position: officer.position }]);
  }
  const member = await discord(env, "GET", `/guilds/${env.GUILD_ID}/members/${userId}`);
  if (!member) return false;
  const others = roles.filter((r) => r.name !== cls && CLASS_COLOR[r.name] && member.roles.includes(r.id));
  for (const o of others) await discord(env, "DELETE", `/guilds/${env.GUILD_ID}/members/${userId}/roles/${o.id}`);
  if (member.roles.includes(role.id)) return true;
  const r = await fetch(`${API}/guilds/${env.GUILD_ID}/members/${userId}/roles/${role.id}`, { method: "PUT", headers: { Authorization: `Bot ${env.DISCORD_BOT_TOKEN}`, "User-Agent": "GuildBot (gifting, 1.0)" } });
  if (!r.ok) console.log(`[iam] role add -> ${r.status} ${await r.text()}`);
  return r.ok;
}
// /iam (Joe 16 Nov: "Let /iam add the character"): a name the tracker already has links at once. Any other name is looked
// up on Blizzard, as the welcome card's Link button does; a real character is linked and saved, and GET /linked hands it to
// the guild tracker (roster, dings) and to the AH tracker (its character list), so nobody has to add it by hand.
// Order: exact tracked name, then Blizzard, then a tracked name that starts with what was typed (autocomplete leftovers).
export const LINK_MAX = 40;
export async function resolveChar(env, st, q, lookup = blizzChar) {
  q = String(q || "").trim();
  if (!q) return null;
  const keys = Object.keys(st.characters || {}), ql = q.toLowerCase();
  const exact = keys.find((k) => k.endsWith(":" + ql)) || keys.find((k) => charName(k).toLowerCase() === ql.replace(/\s+/g, " "));
  if (exact) return { key: exact, name: charName(exact), cls: st.characters[exact].class || "", isNew: false };
  const b = await lookup(env, q);
  if (b) return { ...b, isNew: true };
  const part = keys.find((k) => charName(k).toLowerCase().startsWith(ql));
  if (part) return { key: part, name: charName(part), cls: st.characters[part].class || "", isNew: false };
  return { miss: (parseCharName(q) || {}).display || q };
}
async function blizzChar(env, raw) {
  const c = parseCharName(raw);
  if (!c) return null;
  const region = (env.BLIZZARD_REGION || "us").toLowerCase();
  const prof = await bnet(env, `/profile/wow/character/${c.slug}`, {}, env.BLIZZARD_PROFILE_NS || `profile-forever-${region}`).catch(() => null);
  if (!prof?.name) return null;
  return { key: `${region}:${c.slug}`, name: [prof.name, prof.surname].filter(Boolean).join(" ") || c.display, cls: prof.character_class?.name || "", level: prof.level || null };
}
// ---------------------------------------------------------------- Confirmed characters (27 Dec)
// Linking only says "this is me". A rank role, crafter pings, the crew roster and the AH tracker use a character only after an
// officer confirms it (/confirm). Rows from before this rule were checked by hand and are confirmed once, on the first run.
let confirmReady = null; // the database it was done for
export async function ensureConfirmed(env) {
  if (confirmReady === env.DB) return;
  await env.DB.prepare("CREATE TABLE IF NOT EXISTS confirmed (key TEXT PRIMARY KEY, user_id TEXT NOT NULL, by_id TEXT, at INTEGER)").run();
  if (!(await env.DB.prepare("SELECT value FROM meta WHERE key='confirm_seeded'").first())) {
    for (const col of ["surname", "alt"]) await env.DB.prepare(`INSERT OR IGNORE INTO confirmed (key,user_id,by_id,at) SELECT ${col}, user_id, 'seed', ? FROM chars WHERE ${col} IS NOT NULL ORDER BY updated_at`).bind(now()).run();
    await env.DB.prepare("INSERT OR IGNORE INTO meta (key,value) VALUES ('confirm_seeded','1')").run();
  }
  confirmReady = env.DB;
}
export async function confirmedOwner(env, key, exceptUser) {
  await ensureConfirmed(env);
  return env.DB.prepare("SELECT user_id FROM confirmed WHERE key=? AND user_id<>?").bind(key, exceptUser || "").first();
}
// chars rows with every unconfirmed character blanked out.
export async function confirmedRows(env) {
  await ensureConfirmed(env);
  const rows = (await env.DB.prepare("SELECT user_id, name, surname, alt, owner FROM chars ORDER BY updated_at, user_id").all()).results;
  const ok = new Set((await env.DB.prepare("SELECT key, user_id FROM confirmed").all()).results.map((c) => c.key + "|" + c.user_id));
  const keep = (k, u) => (k && ok.has(k + "|" + u) ? k : null);
  return rows.map((r) => ({ ...r, surname: keep(r.surname, r.user_id), alt: keep(r.alt, r.user_id) }));
}
// Officers see every claim, confirmation and removal in their channel, so nobody can do one quietly.
async function tellOfficers(env, content) {
  return discord(env, "POST", `/channels/${env.STAFF_CHANNEL_ID || "1571567545826287736"}/messages`, { content, flags: 4096, allowed_mentions: { parse: [] } });
}
const claimKey = (env, raw) => { const c = parseCharName(raw); return c ? `${(env.BLIZZARD_REGION || "us").toLowerCase()}:${c.slug}` : null; };
const optOf = (i, n) => i.data.options?.find((o) => o.name === n)?.value;
// Takes one character off one member. A member whose main goes keeps the alt as the new main; one with nothing left loses the roles.
async function removeClaim(env, key, uid) {
  await env.DB.prepare("DELETE FROM confirmed WHERE key=? AND user_id=?").bind(key, uid).run();
  await env.DB.prepare("UPDATE chars SET alt=NULL, alt_class=NULL WHERE alt=? AND user_id=?").bind(key, uid).run();
  const row = await env.DB.prepare("SELECT alt, alt_class FROM chars WHERE surname=? AND user_id=?").bind(key, uid).first();
  if (!row) return;
  if (row.alt) await env.DB.prepare("UPDATE chars SET surname=alt, class=alt_class, name=?, alt=NULL, alt_class=NULL WHERE user_id=?").bind(charName(row.alt), uid).run();
  else {
    await env.DB.prepare("DELETE FROM chars WHERE user_id=?").bind(uid).run();
    // The rank sync only visits linked members, so the cron takes the roles off and keeps trying until Discord agrees.
    await env.DB.prepare("INSERT OR REPLACE INTO meta (key,value) VALUES (?,?)").bind("drop_roles:" + uid, String(now())).run();
  }
}
// /link: an officer ties a character to the member who plays it. Members cannot link anything themselves (Joe, 27 Dec).
export async function onLink(i, env, ctx) {
  const eph = (content) => json({ type: R.MESSAGE, data: { content, flags: FLAGS.EPHEMERAL, allowed_mentions: { parse: [] } } });
  if (!isOfficer(i)) return eph(S.officersOnly);
  const raw = optOf(i, "character"), uid = String(optOf(i, "member") || ""), asAlt = optOf(i, "as") === "alt";
  const owner = plainName(i.data.resolved?.members?.[uid]?.nick || i.data.resolved?.users?.[uid]?.global_name || i.data.resolved?.users?.[uid]?.username);
  const reply = (content) => fetch(`${API}/webhooks/${env.DISCORD_APP_ID}/${i.token}/messages/@original`, { method: "PATCH",
    headers: { "content-type": "application/json" }, body: JSON.stringify({ content, allowed_mentions: { parse: [] } }) }).catch((e) => console.log(`[link] edit ${e}`));
  ctx.waitUntil((async () => { try {
    const c = await resolveChar(env, await trackerState(env), raw);
    if (!c || c.miss || !uid) return reply(S.linkNotFound(plainName(c?.miss || raw)));
    await ensureOwnerColumn(env);
    const other = await confirmedOwner(env, c.key, uid);
    if (other) return reply(S.linkTaken(c.name, `<@${other.user_id}>`));
    const row = await env.DB.prepare("SELECT surname, alt FROM chars WHERE user_id=?").bind(uid).first();
    if (asAlt && !row) return reply(S.linkMainFirst);
    if (!row && ((await env.DB.prepare("SELECT COUNT(*) AS n FROM chars").first())?.n || 0) >= LINK_MAX) return reply(S.linkFull);
    if (asAlt && row.surname === c.key) return reply(S.linkSame);
    const old = asAlt ? row.alt : row?.surname;
    if (old && old !== c.key) await env.DB.prepare("DELETE FROM confirmed WHERE key=? AND user_id=?").bind(old, uid).run();
    if (asAlt) await env.DB.prepare("UPDATE chars SET alt=?, alt_class=?, updated_at=? WHERE user_id=?").bind(c.key, c.cls, now(), uid).run();
    else await env.DB.prepare("INSERT INTO chars (user_id,name,surname,class,owner,updated_at) VALUES (?,?,?,?,?,?) ON CONFLICT(user_id) DO UPDATE SET name=excluded.name, surname=excluded.surname, class=excluded.class, alt=CASE WHEN chars.alt=excluded.surname THEN NULL ELSE chars.alt END, alt_class=CASE WHEN chars.alt=excluded.surname THEN NULL ELSE chars.alt_class END, owner=excluded.owner, updated_at=excluded.updated_at")
      .bind(uid, c.name, c.key, c.cls, owner, now()).run();
    await env.DB.prepare("INSERT OR IGNORE INTO confirmed (key,user_id,by_id,at) VALUES (?,?,?,?)").bind(c.key, uid, who(i).id, now()).run();
    if (!asAlt && c.cls) await syncClassRole(env, uid, c.cls).catch((e) => console.log(`[link] ${e}`));
    await tellOfficers(env, S.staffLink(c.name, `<@${uid}>`, `<@${who(i).id}>`)).catch(() => null);
    return reply(S.linkDone(c.name, `<@${uid}>`));
  } catch (e) { console.log(`[link] ${e}`); return reply(S.iamFailed); } })());
  return json({ type: R.DEFER, data: { flags: FLAGS.EPHEMERAL } });
}
const isAdmin = (i) => (BigInt(i.member?.permissions || "0") & 8n) !== 0n;
export async function onUnlink(i, env, ctx) {
  const eph = (content) => json({ type: R.MESSAGE, data: { content, flags: FLAGS.EPHEMERAL, allowed_mentions: { parse: [] } } });
  if (!isOfficer(i)) return eph(S.officersOnly);
  const raw = optOf(i, "character"), key = claimKey(env, raw), me = who(i).id;
  await ensureConfirmed(env);
  const users = key ? (await env.DB.prepare("SELECT user_id FROM chars WHERE surname=? OR alt=? UNION SELECT user_id FROM confirmed WHERE key=?").bind(key, key, key).all()).results.map((r) => r.user_id) : [];
  const uid = optOf(i, "member") || (users.length === 1 ? users[0] : null);
  if (!users.length || (uid && !users.includes(uid))) return eph(S.unlinkNone(plainName(raw)));
  if (!uid) return eph(S.unlinkWhich(charName(key), users.map((u) => `<@${u}>`).join(", ")));
  // The two top guild ranks: only the player or an administrator, so one officer cannot take over the Guild Master's name.
  const confirmed = await env.DB.prepare("SELECT key FROM confirmed WHERE key=? AND user_id=?").bind(key, uid).first();
  const rank = ((await trackerState(env)).roster?.members_full || []).find((m) => rankKey(m) === key)?.rank;
  if (confirmed && (rank === 0 || rank === 1) && uid !== me && !isAdmin(i)) return eph(S.unlinkTop(charName(key)));
  await removeClaim(env, key, uid);
  ctx.waitUntil(tellOfficers(env, S.staffUnlink(charName(key), `<@${uid}>`, `<@${me}>`)).catch(() => null));
  ctx.waitUntil(dropLinkRoles(env).catch((e) => console.log(`[unlink] ${e}`)));
  return eph(S.unlinkDone(charName(key)));
}
export async function dropLinkRoles(env) {
  const due = (await env.DB.prepare("SELECT key FROM meta WHERE key LIKE 'drop_roles:%' LIMIT 10").all()).results;
  if (!due.length) return;
  const roles = await discord(env, "GET", `/guilds/${env.GUILD_ID}/roles`), ranks = Object.values(await rankNames(env));
  if (!roles || !ranks.length) return; // try again next time
  const names = new Set([...Object.keys(CLASS_COLOR), ...ranks]);
  for (const { key } of due) {
    const uid = key.slice("drop_roles:".length);
    let ok = true;
    if (!(await env.DB.prepare("SELECT user_id FROM chars WHERE user_id=?").bind(uid).first())) { // linked again since: the sync handles them
      const call = (method, path) => fetch(`${API}/guilds/${env.GUILD_ID}/members/${uid}${path}`, { method, headers: { Authorization: `Bot ${env.DISCORD_BOT_TOKEN}`, "User-Agent": "GuildBot (gifting, 1.0)" } });
      const r = await call("GET", "");
      if (r.ok) { const m = await r.json(); for (const x of roles.filter((x) => names.has(x.name) && (m.roles || []).includes(x.id))) ok = (await call("DELETE", `/roles/${x.id}`)).ok && ok; }
      else ok = r.status === 404; // left the server
    }
    if (ok) await env.DB.prepare("DELETE FROM meta WHERE key=?").bind(key).run();
  }
}
let rankCache = { value: null, exp: 0, db: null };
async function rankNames(env) {
  if (rankCache.db === env.DB && Date.now() < rankCache.exp) return rankCache.value;
  const cfg = await repoFile(env, "characters.json", env.CONFIG_URL).then((r) => (r.ok ? r.json() : null)).catch(() => null);
  if (cfg) rankCache = { value: cfg.guild?.rank_names || {}, exp: Date.now() + 15 * 60000, db: env.DB };
  return cfg?.guild?.rank_names || {};
}
async function onProfessions(i, env) {
  const q = (i.data.options?.find((o) => o.name === "character")?.value || "").trim().toLowerCase();
  const st = await trackerState(env);
  const key = findChar(st, q);
  if (!key) return json({ type: R.MESSAGE, data: { content: S.noSuchChar, flags: FLAGS.EPHEMERAL } });
  const c = st.characters[key], profs = c.professions || {}, recipes = c.recipes || {};
  const lines = [];
  for (const [prof, skill] of Object.entries(profs).sort((a, b) => b[1] - a[1])) {
    if (prof.toLowerCase() === "riding" || !skill) continue;
    const known = (recipes[prof] || []).filter((r) => r.name.toLowerCase() !== prof.toLowerCase());
    lines.push(`**${prof}** ${bar(skill)} ${skill} ${tier(skill)}${known.length ? ` · ${known.length} recipes` : ""}`);
    if (known.length) {
      const names = known.map((r) => r.name).sort();
      lines.push(names.slice(0, 20).join(", ") + (names.length > 20 ? `, +${names.length - 20} more` : ""));
    }
  }
  const content = `**${charLink(key)}** · level ${c.level || "?"} ${c.class || ""}\n\n` + (lines.join("\n") || S.noRecipes);
  return json({ type: R.MESSAGE, data: { content: content.slice(0, 1900), flags: FLAGS.EPHEMERAL, allowed_mentions: { parse: [] } } });
}

async function onWhoCrafts(i, env) {
  const q = (i.data.options?.find((o) => o.name === "recipe")?.value || "").trim();
  const ql = q.toLowerCase();
  const st = await trackerState(env);
  const hits = [];
  for (const [key, c] of Object.entries(st.characters || {})) {
    for (const [prof, known] of Object.entries(c.recipes || {})) {
      const match = (known || []).filter((r) => r.name.toLowerCase().includes(ql));
      if (match.length) hits.push({ key, name: charName(key), prof, skill: (c.professions || {})[prof] || 0, recipes: match.map((r) => r.name).sort(), last: c.last_login || 0 });
    }
  }
  if (!hits.length) return json({ type: R.MESSAGE, data: { content: S.nobodyCrafts(q), flags: FLAGS.EPHEMERAL } });
  hits.sort((a, b) => b.last - a.last || b.skill - a.skill);
  const two = 2 * 24 * 3600 * 1000, week = 7 * two / 2;
  const dot = (ms) => (Date.now() - ms < two ? "🟢" : Date.now() - ms < week ? "🟡" : "⚫");
  const lines = hits.slice(0, 12).map((h) => `${dot(h.last)} **${charLink(h.key, h.name)}** · ${h.prof} ${h.skill} · ${h.recipes.slice(0, 4).join(", ")}${h.recipes.length > 4 ? ` +${h.recipes.length - 4}` : ""}`);
  return json({ type: R.MESSAGE, data: { content: (`**${S.whoCraftsTitle(q)}**\n` + lines.join("\n")).slice(0, 1900), flags: FLAGS.EPHEMERAL, allowed_mentions: { parse: [] } } });
}

async function onCharAutocomplete(i, env) {
  const q = (i.data.options?.find((o) => o.focused)?.value || "").trim().toLowerCase();
  const st = await trackerState(env);
  const names = Object.keys(st.characters || {}).map(charName).filter((n) => n.toLowerCase().includes(q)).sort().slice(0, 25);
  return json({ type: R.AUTOCOMPLETE, data: { choices: names.map((n) => ({ name: n, value: n })) } });
}

// ---------------------------------------------------------------- /need: a craft request card that pings the people who can make it
async function recipeInfo(env, id) {
  const r = await bnet(env, `/data/wow/recipe/${id}`);
  if (!r) return { mats: [], icon: null };
  const mats = (r.reagents || []).map((x) => ({ name: x.reagent?.name?.en_US || x.reagent?.name, qty: x.quantity || 1 })).filter((m) => m.name);
  const itemId = r.crafted_item?.id || r.alliance_crafted_item?.id || r.horde_crafted_item?.id;
  const media = itemId ? await bnet(env, `/data/wow/media/item/${itemId}`) : null;
  return { mats, icon: media?.assets?.[0]?.value || null };
}
function guildRecipes(st) {
  // { lower name: { name, id, prof, crafters: [{ key, name, skill, last }] } }
  const out = {};
  for (const [key, c] of Object.entries(st.characters || {})) {
    for (const [prof, known] of Object.entries(c.recipes || {})) {
      for (const r of known || []) {
        if (!r.name || r.name.toLowerCase() === prof.toLowerCase()) continue;
        const e = (out[r.name.toLowerCase()] ||= { name: r.name, id: r.id, prof, crafters: [] });
        e.crafters.push({ key, name: charName(key), skill: (c.professions || {})[prof] || 0, last: c.last_login || 0 });
      }
    }
  }
  return out;
}
// A Section needs an accessory, so with no icon the text stands alone.
const textBlock = (content, icon) => (icon ? { type: 9, components: [{ type: 10, content }], accessory: { type: 11, media: { url: icon } } } : { type: 10, content });
const activityDot = (ms) => (Date.now() - ms < 2 * 86400000 ? "🟢" : Date.now() - ms < 7 * 86400000 ? "🟡" : "⚫");
export function requestCard(q, state = "open") {
  const mats = q.mats ? JSON.parse(q.mats) : [];
  const crafters = q.crafters ? JSON.parse(q.crafters) : [];
  const lines = [S.needTitle(q.user_name, q.recipe_name, q.profession), S.needMats(mats)];
  if (crafters.length) lines.push(S.needCrafters(crafters.map((c) => `${activityDot(c.last)} **${charLink(c.key, c.name)}** (${c.skill})${c.user ? ` <@${c.user}>` : ""}`).join(" · ")));
  if (state === "open") lines.push(S.needOpen);
  if (state === "claimed") lines.push(S.needClaimed(q.maker_name));
  if (state === "done") lines.push(S.needDone(q.maker_name));
  if (state === "cancelled") lines.push(S.needCancelled);
  if (state === "expired") lines.push(S.needExpired);
  const section = textBlock(lines.join("\n"), q.icon);
  const container = { type: 17, accent_color: 0x9b59b6, components: [section] };
  const buttons = [];
  if (state === "open") buttons.push({ type: 2, style: 1, label: S.makeBtn, custom_id: `make:${q.id}` });
  if (state === "claimed") buttons.push({ type: 2, style: 3, label: S.doneBtn, custom_id: `done:${q.id}` });
  if (state === "open" || state === "claimed") buttons.push({ type: 2, style: 2, label: S.cancelBtn, custom_id: `cancel:${q.id}` });
  if (buttons.length) container.components.push({ type: 14, divider: true, spacing: 1 }, { type: 1, components: buttons });
  const users = crafters.map((c) => c.user).filter(Boolean);
  return { flags: FLAGS.V2, components: [container], allowed_mentions: { users } };
}
async function onNeed(i, env, ctx) {
  const qtext = (i.data.options?.find((o) => o.name === "recipe")?.value || "").trim();
  const st = await trackerState(env);
  const all = guildRecipes(st);
  const ql = qtext.toLowerCase();
  const hit = ql ? all[ql] || Object.values(all).find((e) => e.name.toLowerCase().includes(ql)) : null;
  if (!hit) return json({ type: R.MESSAGE, data: { content: S.needNobody(qtext), flags: FLAGS.EPHEMERAL } });
  const top = hit.crafters.sort((a, b) => b.last - a.last || b.skill - a.skill).slice(0, 6);
  const keys = top.map((c) => c.key);
  const ph = keys.map(() => "?").join(",");
  const linked = keys.length ? await confirmedRows(env) : [];
  const crafters = top.map((c) => ({ ...c, user: linked.find((l) => l.surname === c.key || l.alt === c.key)?.user_id || null }));
  const u = who(i), uname = display(i), t = now();
  // Each request pings people, so a member can have three open at a time and one per recipe.
  const open = (await env.DB.prepare("SELECT recipe_id FROM requests WHERE user_id=? AND status IN ('open','claimed')").bind(u.id).all()).results;
  const hour = await env.DB.prepare("SELECT COUNT(*) AS n FROM requests WHERE user_id=? AND created_at>?").bind(u.id, t - 3600).first();
  if (open.length >= 3 || (hour?.n || 0) >= 4 || open.some((o) => o.recipe_id === hit.id)) return json({ type: R.MESSAGE, data: { content: S.needTooMany, flags: FLAGS.EPHEMERAL } });
  const info = await recipeInfo(env, hit.id);
  const row = await env.DB.prepare(`INSERT INTO requests (user_id,user_name,recipe_id,recipe_name,profession,icon,mats,crafters,channel_id,token,created_at)
    VALUES (?,?,?,?,?,?,?,?,?,?,?) RETURNING id`).bind(u.id, uname, hit.id, hit.name, hit.prof, info.icon, JSON.stringify(info.mats), JSON.stringify(crafters), i.channel_id, i.token, t).first();
  const q = { id: row.id, user_id: u.id, user_name: uname, recipe_name: hit.name, profession: hit.prof, icon: info.icon, mats: JSON.stringify(info.mats), crafters: JSON.stringify(crafters) };
  ctx.waitUntil((async () => {
    for (let attempt = 0; attempt < 4; attempt++) {
      await new Promise((r) => setTimeout(r, 1500 * (attempt + 1)));
      const m = await fetch(`${API}/webhooks/${env.DISCORD_APP_ID}/${i.token}/messages/@original`).then((r) => (r.ok ? r.json() : null)).catch(() => null);
      if (m?.id) { await env.DB.prepare("UPDATE requests SET message_id=? WHERE id=?").bind(m.id, q.id).run(); return; }
    }
  })());
  return json({ type: R.MESSAGE, data: requestCard(q) });
}
async function onRecipeAutocomplete(i, env) {
  const ql = (i.data.options?.find((o) => o.focused)?.value || "").trim().toLowerCase();
  const st = await trackerState(env);
  const names = Object.values(guildRecipes(st)).map((e) => e.name).filter((n) => n.toLowerCase().includes(ql)).sort().slice(0, 25);
  return json({ type: R.AUTOCOMPLETE, data: { choices: names.map((n) => ({ name: n, value: n })) } });
}
async function onRequestButton(i, env, action, id) {
  const q = await env.DB.prepare("SELECT * FROM requests WHERE id=?").bind(id).first();
  const u = who(i), uname = display(i);
  const eph = (content) => json({ type: R.MESSAGE, data: { content, flags: FLAGS.EPHEMERAL } });
  if (!q) return eph(S.needClosed);
  if (action === "make") {
    if (q.status !== "open") return eph(S.needNotOpen);
    const res = await env.DB.prepare("UPDATE requests SET status='claimed', maker_id=?, maker_name=?, updated_at=? WHERE id=? AND status='open'").bind(u.id, uname, now(), id).run();
    if (!res.meta.changes) return eph(S.needNotOpen);
    return json({ type: R.UPDATE, data: requestCard({ ...q, maker_id: u.id, maker_name: uname }, "claimed") });
  }
  if (action === "done") {
    if (q.status !== "claimed") return eph(S.needClosed);
    if (u.id !== q.user_id && u.id !== q.maker_id && !isOfficer(i)) return eph(S.needNotYours);
    const res = await env.DB.prepare("UPDATE requests SET status='done', updated_at=? WHERE id=? AND status='claimed'").bind(now(), id).run();
    if (!res.meta.changes) return eph(S.needClosed);
    return json({ type: R.UPDATE, data: requestCard(q, "done") });
  }
  if (action === "cancel") {
    if (q.status === "done" || q.status === "cancelled") return eph(S.needClosed);
    if (u.id !== q.user_id && u.id !== q.maker_id && !isOfficer(i)) return eph(S.needNotYours);
    const res = await env.DB.prepare("UPDATE requests SET status='cancelled', updated_at=? WHERE id=? AND status IN ('open','claimed')").bind(now(), id).run();
    if (!res.meta.changes) return eph(S.needClosed);
    return json({ type: R.UPDATE, data: requestCard(q, "cancelled") });
  }
  return eph(S.needClosed);
}

// ---------------------------------------------------------------- Card (Components V2)
export function card(g, counts, state = "open") {
  const meta = S.giveMeta([g.item_level ? `ilvl ${g.item_level}` : null, g.slot, g.armor, g.quality ? g.quality[0] + g.quality.slice(1).toLowerCase() : null,
    g.req_level ? `req ${g.req_level}` : null]);
  const lines = [S.giveTitle(g.item_name), meta, state === "open" ? S.giveFrom(g.giver_name, g.expires_at) : S.giveFromClosed(g.giver_name)];
  if (state === "open") lines.push(S.counts(counts.need, counts.greed));
  if (state === "awarded") lines.push(S.awarded(g.item_name, g.winner_name));
  if (state === "expired") lines.push(S.noTakers(g.item_name));
  if (state === "received") lines.push(`**${g.item_name}** → **${g.winner_name}** · received`);
  const section = textBlock(lines.join("\n"), g.item_icon);
  const container = { type: 17, accent_color: QUALITY_COLOR[g.quality] ?? 0x5865f2, components: [section] };
  if (state === "open") container.components.push({ type: 14, divider: true, spacing: 1 }, { type: 1, components: [
    { type: 2, style: 1, label: S.needBtn, custom_id: `need:${g.id}` },
    { type: 2, style: 2, label: S.greedBtn, custom_id: `greed:${g.id}` },
    { type: 2, style: 4, label: S.closeBtn, custom_id: `close:${g.id}` },
  ] });
  if (state === "awarded") container.components.push({ type: 14, divider: true, spacing: 1 }, { type: 1, components: [
    { type: 2, style: 3, label: S.receivedBtn, custom_id: `got:${g.id}` },
  ] });
  return { flags: FLAGS.V2, components: [container], allowed_mentions: { parse: [] } };
}

// ---------------------------------------------------------------- DB helpers
const now = () => Math.floor(Date.now() / 1000);
async function counts(env, giftId) {
  const r = await env.DB.prepare("SELECT kind, COUNT(*) n FROM claims WHERE gift_id=? GROUP BY kind").bind(giftId).all();
  const c = { need: 0, greed: 0 }; for (const row of r.results) c[row.kind] = row.n; return c;
}
async function pickWinner(env, giftId) {
  const r = await env.DB.prepare("SELECT user_id, user_name FROM claims WHERE gift_id=? ORDER BY CASE kind WHEN 'need' THEN 0 ELSE 1 END, at ASC LIMIT 1").bind(giftId).first();
  return r || null;
}
async function settle(env, g, { edit = true } = {}) {
  // Atomic: only the row still 'open' moves on; a second runner sees 0 changes and stops.
  const w = await pickWinner(env, g.id);
  const next = w ? "awarded" : "expired";
  const res = await env.DB.prepare("UPDATE gifts SET status=?, winner_id=?, winner_name=?, awarded_at=? WHERE id=? AND status='open'")
    .bind(next, w?.user_id || null, w?.user_name || null, now(), g.id).run();
  if (!res.meta.changes) return null;
  const g2 = { ...g, status: next, winner_id: w?.user_id, winner_name: w?.user_name };
  return { g2, notify: async () => {
    if (edit && g.channel_id && g.message_id) await discord(env, "PATCH", `/channels/${g.channel_id}/messages/${g.message_id}`, card(g2, { need: 0, greed: 0 }, next));
    await notifyWinner(env, g, w);
  } };
}
async function settleNow(env, g) { const s = await settle(env, g); if (s) await s.notify(); }
async function notifyWinner(env, g, w) {
  // One reply under the card that pings both people. No DMs: in context, visible to all, nothing in anyone's inbox.
  if (!w || !g.channel_id) return;
  const body = { content: S.handoff(g.item_name, `<@${w.user_id}>`, `<@${g.giver_id}>`), allowed_mentions: { users: [w.user_id, g.giver_id] } };
  if (g.message_id) body.message_reference = { message_id: g.message_id, fail_if_not_exists: false };
  await discord(env, "POST", `/channels/${g.channel_id}/messages`, body);
}

// ---------------------------------------------------------------- Handlers
async function onGive(i, env, ctx) {
  const opt = i.data.options?.find((o) => o.name === "item");
  const idOrName = opt?.value || "";
  const giver = who(i), giverName = display(i);
  let item = /^\d+$/.test(idOrName) ? await itemDetails(env, Number(idOrName)) : null;
  if (!item) {
    const hits = await searchItems(env, idOrName);
    const exact = hits.find((h) => h.name.toLowerCase() === idOrName.toLowerCase()) || hits[0];
    item = exact ? await itemDetails(env, Number(exact.value)) : null;
  }
  if (!item) return json({ type: R.MESSAGE, data: { content: S.itemNotFound, flags: FLAGS.EPHEMERAL } });
  const hours = Number(i.data.options?.find((o) => o.name === "closes")?.value) || Number(env.CLAIM_HOURS || 3);
  const t = now(), exp = t + hours * 3600;
  const row = await env.DB.prepare(`INSERT INTO gifts (giver_id,giver_name,item_id,item_name,item_icon,item_level,slot,armor,quality,req_level,classes,channel_id,token,created_at,expires_at)
    VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?) RETURNING id`).bind(giver.id, giverName, item.id, item.name, item.icon, item.level, item.slot, item.armor, item.quality, item.req_level,
    item.classes ? JSON.stringify(item.classes) : null, i.channel_id, i.token, t, exp).first();
  const g = { ...item, id: row.id, item_id: item.id, giver_id: giver.id, giver_name: giverName, item_name: item.name, item_icon: item.icon, item_level: item.level, expires_at: exp };
  // After we answer, fetch the id of the message we just posted so expiry can edit it. Discord needs a moment.
  ctx.waitUntil((async () => {
    for (let attempt = 0; attempt < 4; attempt++) {
      await new Promise((r) => setTimeout(r, 1500 * (attempt + 1)));
      const m = await fetch(`${API}/webhooks/${env.DISCORD_APP_ID}/${i.token}/messages/@original`).then((r) => (r.ok ? r.json() : null)).catch(() => null);
      if (m?.id) { await env.DB.prepare("UPDATE gifts SET message_id=? WHERE id=?").bind(m.id, g.id).run(); return; }
    }
    console.log(`[give] no message id for gift ${g.id}`);
  })());
  return json({ type: R.MESSAGE, data: card(g, { need: 0, greed: 0 }) });
}

async function onAutocomplete(i, env) {
  const q = (i.data.options?.find((o) => o.focused)?.value || "").trim();
  const choices = q.length >= 2 ? await searchItems(env, q) : [];
  return json({ type: R.AUTOCOMPLETE, data: { choices } });
}

async function onButton(i, env, ctx) {
  const [action, idStr] = i.data.custom_id.split(":"); const id = Number(idStr);
  console.log(`[button] ${i.data.custom_id} by ${who(i)?.id}`);
  if (["make", "done", "cancel"].includes(action)) return onRequestButton(i, env, action, id);
  if (action === "role") return onRoleToggle(i, env, idStr);
  if (action === "spec") return onSpecToggle(i, env, idStr);
  if (["pvote", "pclose", "pick"].includes(action)) return onPollComponent(i, env, ctx, action, i.data.custom_id.split(":"));
  const g = await env.DB.prepare("SELECT * FROM gifts WHERE id=?").bind(id).first();
  const u = who(i), uname = display(i);
  const eph = (content) => json({ type: R.MESSAGE, data: { content, flags: FLAGS.EPHEMERAL } });
  if (!g) return eph(S.closed);
  if (action === "need" || action === "greed") {
    if (g.status !== "open" || g.expires_at <= now()) return eph(S.closed);
    if (u.id === g.giver_id) return eph(S.ownGift);
    const allowed = needClasses(g);
    if (action === "need" && allowed) {
      // Need is for the classes the item is meant for; everyone else can Greed.
      const me = await env.DB.prepare("SELECT class, alt_class FROM chars WHERE user_id=?").bind(u.id).first();
      if (!me?.class) return eph(S.linkFirst);
      // Only a confirmed character's class counts, or anyone could link a warrior to win a plate item.
      const ok = (await confirmedRows(env)).find((r) => r.user_id === u.id) || {};
      if (!ok.surname) me.class = null;
      if (!ok.alt) me.alt_class = null;
      if (!me.class && !me.alt_class) return eph(S.wrongClass(allowed));
      if (!allowed.includes(me.class) && !(me.alt_class && allowed.includes(me.alt_class))) return eph(S.wrongClass(allowed));
    }
    const before = await env.DB.prepare("SELECT kind FROM claims WHERE gift_id=? AND user_id=?").bind(id, u.id).first();
    if (before?.kind === action) return eph(S.alreadyIn(action));
    await env.DB.prepare("INSERT INTO claims (gift_id,user_id,user_name,kind,at) VALUES (?,?,?,?,?) ON CONFLICT(gift_id,user_id) DO UPDATE SET kind=excluded.kind, user_name=excluded.user_name, at=excluded.at")
      .bind(id, u.id, uname, action, now()).run();
    // If the gift settled while we were writing, do not paint the open card over the awarded one.
    const still = await env.DB.prepare("SELECT status FROM gifts WHERE id=?").bind(id).first();
    if (still?.status !== "open") return eph(S.closed);
    const fresh = card(g, await counts(env, id));
    if (g.channel_id && g.message_id) {
      // Tell the presser privately; refresh the card's counts in the background.
      ctx.waitUntil(discord(env, "PATCH", `/channels/${g.channel_id}/messages/${g.message_id}`, fresh));
      return eph(before ? S.youSwitched(action) : S.youIn(action));
    }
    return json({ type: R.UPDATE, data: fresh });
  }
  if (action === "close") {
    if (u.id !== g.giver_id && !isOfficer(i)) return eph(S.notYours);
    if (g.status !== "open") return eph(S.closed);
    const s = await settle(env, g, { edit: false }); // this response is the edit; DMs go out after it
    if (!s) return eph(S.closed);
    ctx.waitUntil(s.notify());
    return json({ type: R.UPDATE, data: card(s.g2, { need: 0, greed: 0 }, s.g2.status) });
  }
  if (action === "got") {
    if (g.status !== "awarded") return eph(S.closed);
    if (u.id !== g.winner_id && !isOfficer(i)) return eph(S.notWinner);
    await env.DB.prepare("UPDATE gifts SET status='received', received_at=? WHERE id=? AND status='awarded'").bind(now(), id).run();
    return json({ type: R.UPDATE, data: card({ ...g, status: "received" }, { need: 0, greed: 0 }, "received") });
  }
  return eph(S.closed);
}
// Loot etiquette: Need goes to the classes an armor type is made for. Below 40, hunters and shamans
// are still in leather and warriors and paladins still in mail, so those tiers include them.
const ARMOR_CLASSES = { Cloth: ["Mage", "Priest", "Warlock"], Leather: ["Rogue", "Druid"], Mail: ["Hunter", "Shaman"], Plate: ["Warrior", "Paladin"] };
export function needClasses(g) {
  if (g.classes) return JSON.parse(g.classes);
  if (["Back", "Neck", "Ring", "Trinket", "Shield", "Off hand", "Bag"].includes(g.slot)) return null; // cloaks are "Cloth" in the data but for everyone
  const base = ARMOR_CLASSES[g.armor];
  if (!base) return null; // weapons, trinkets, bags: anyone may Need
  const low = (g.req_level || 0) < 40;
  if (g.armor === "Leather" && low) return [...base, "Hunter", "Shaman"];
  if (g.armor === "Mail" && low) return [...base, "Warrior", "Paladin"];
  return base;
}
const isOfficer = (i) => (BigInt(i.member?.permissions || "0") & (1n << 13n)) !== 0n; // MANAGE_MESSAGES as the officer test

// Officers only: nobody in the guild used the member commands, so there are none (Joe, 27 Dec).
const COMMANDS = [
  { name: "link", description: "Officers: link a character to the member who plays it", default_member_permissions: "8192", options: [
    { type: 3, name: "character", description: "Character, full name as in game", required: true },
    { type: 6, name: "member", description: "The Discord member who plays it", required: true },
    { type: 3, name: "as", description: "Main (default) or alt", required: false, choices: [{ name: "main", value: "main" }, { name: "alt", value: "alt" }] } ] },
  { name: "unlink", description: "Officers: remove a character's link", default_member_permissions: "8192", options: [
    { type: 3, name: "character", description: "Character, full name", required: true },
    { type: 6, name: "member", description: "Whose link to remove (only needed if there are several)", required: false } ] },
  { name: "post-welcome", description: "Officers: post the How this works card with the role buttons here", default_member_permissions: "8192" },
  { name: "status", description: "Officers: is everything running", default_member_permissions: "8192" },
];
// The command list is sent to Discord by the bot itself, once, whenever it changes (no public page does it any more).
async function registerCommands(env) {
  const h = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(JSON.stringify(COMMANDS)));
  const sig = [...new Uint8Array(h)].slice(0, 8).map((b) => b.toString(16).padStart(2, "0")).join("");
  const last = await env.DB.prepare("SELECT value FROM meta WHERE key='cmd_sig'").first();
  if (last?.value === sig) return "unchanged";
  const note = (v) => env.DB.prepare("INSERT OR REPLACE INTO meta (key,value) VALUES ('cmd_fail',?)").bind(v).run();
  const fail = (await env.DB.prepare("SELECT value FROM meta WHERE key='cmd_fail'").first())?.value || "";
  if (fail.startsWith(sig) && now() - Number(fail.split(" ")[1]) < 3600) return "unchanged"; // refused within the hour
  const r = await fetch(`${API}/applications/${env.DISCORD_APP_ID}/guilds/${env.GUILD_ID}/commands`, { method: "PUT",
    headers: { Authorization: `Bot ${env.DISCORD_BOT_TOKEN}`, "content-type": "application/json", "User-Agent": "GuildBot (gifting, 1.0)" }, body: JSON.stringify(COMMANDS) });
  if (!r.ok) { await note(`${sig} ${now()} ${r.status}`); return `failed ${r.status}`; }
  await note("");
  await env.DB.prepare("INSERT INTO meta (key,value) VALUES ('cmd_sig',?) ON CONFLICT(key) DO UPDATE SET value=excluded.value").bind(sig).run();
  return `sent ${COMMANDS.length} commands`;
}

// ---------------------------------------------------------------- Rank roles: Discord role = in-game guild rank of a member's linked characters
const rankKey = (m) => `${m.region || "us"}:` + [m.name, m.surname].filter(Boolean).map((p) => encodeURIComponent(String(p).trim().toLowerCase())).join("-");
export function rankPlan(members, rows, names) {
  // -> [[user_id, rank name or null]]; a member with two linked characters gets the higher rank (lower number).
  const rankOf = {};
  for (const m of members || []) if (Number.isInteger(m.rank)) rankOf[rankKey(m)] = m.rank;
  return (rows || []).map((r) => {
    const rs = [rankOf[r.surname], rankOf[r.alt]].filter((x) => Number.isInteger(x));
    const name = rs.length ? names[String(Math.min(...rs))] : null;
    return [r.user_id, name || null];
  }).sort((a, b) => (a[0] < b[0] ? -1 : 1));
}
// Rank roles sit above the class roles so the member list groups by rank; class roles keep the name color (ranks have none).
// -> [{ id, position }] for every role under the bot's top role, or null when the order is already right.
export function rankOrder(roles, botTop, rankNames) {
  const below = roles.filter((r) => r.position > 0 && r.position < botTop).sort((a, b) => b.position - a.position);
  const ranks = rankNames.map((n) => below.find((r) => r.name === n)).filter(Boolean);
  const classes = below.filter((r) => CLASS_COLOR[r.name]);
  if (!ranks.length || !classes.length) return null;
  const topClass = Math.max(...classes.map((r) => r.position));
  const inOrder = ranks.every((r, i) => i === 0 || ranks[i - 1].position > r.position);
  if (inOrder && Math.min(...ranks.map((r) => r.position)) > topClass) return null;
  const rest = below.filter((r) => !ranks.includes(r));
  const order = [...rest.filter((r) => r.position > topClass), ...ranks, ...rest.filter((r) => r.position <= topClass)];
  return order.map((r, i) => ({ id: r.id, position: order.length - i }));
}
async function syncRankRoles(env, t, force) {
  const st = await trackerState(env);
  const members = st.roster?.members_full || [];
  if (!members.length) return "no roster";
  const names = await rankNames(env);
  const all = [...new Set(Object.values(names).filter(Boolean))];
  if (!all.length) return "no rank names";
  const rows = await confirmedRows(env);
  const plan = rankPlan(members, rows, names);
  const sig = JSON.stringify([2, plan, all, Math.floor(t / 21600)]); // unchanged plan is re-checked every 6 h
  const last = await env.DB.prepare("SELECT value FROM meta WHERE key='rank_sig'").first().catch(() => null);
  if (!force && last?.value === sig) return "unchanged";
  let roles = await discord(env, "GET", `/guilds/${env.GUILD_ID}/roles`);
  if (!roles) return "no roles";
  for (const n of all) {
    if (roles.find((r) => r.name === n)) continue;
    const made = await discord(env, "POST", `/guilds/${env.GUILD_ID}/roles`, { name: n, permissions: "0", hoist: true, mentionable: false });
    if (!made) return "could not create role";
    roles.push(made);
  }
  const rankIds = Object.fromEntries(all.map((n) => [n, roles.find((r) => r.name === n).id]));
  let ok = true, changed = 0;
  const me = await discord(env, "GET", `/guilds/${env.GUILD_ID}/members/${env.DISCORD_APP_ID}`);
  const botTop = Math.max(0, ...roles.filter((r) => (me?.roles || []).includes(r.id)).map((r) => r.position));
  const ordered = Object.keys(names).sort((a, b) => Number(a) - Number(b)).map((k) => names[k]).filter((n, i, a) => n && a.indexOf(n) === i);
  const moves = rankOrder(roles, botTop, ordered);
  if (moves) { const moved = await discord(env, "PATCH", `/guilds/${env.GUILD_ID}/roles`, moves); ok = ok && !!moved; if (moved) changed++; }
  for (const [uid, name] of plan) {
    const member = await discord(env, "GET", `/guilds/${env.GUILD_ID}/members/${uid}`);
    if (!member) continue; // left the server
    for (const [n, id] of Object.entries(rankIds)) {
      const has = member.roles.includes(id);
      if (n === name && !has) { const r = await fetch(`${API}/guilds/${env.GUILD_ID}/members/${uid}/roles/${id}`, { method: "PUT", headers: { Authorization: `Bot ${env.DISCORD_BOT_TOKEN}`, "User-Agent": "GuildBot (gifting, 1.0)" } }); ok = ok && r.ok; changed++; if (!r.ok) console.log(`[rank] add ${n} -> ${r.status}`); }
      if (n !== name && has) { await discord(env, "DELETE", `/guilds/${env.GUILD_ID}/members/${uid}/roles/${id}`); changed++; }
    }
  }
  if (ok) await env.DB.prepare("INSERT INTO meta (key,value) VALUES ('rank_sig',?) ON CONFLICT(key) DO UPDATE SET value=excluded.value").bind(sig).run();
  const res = `${plan.filter((p) => p[1]).length} ranked, ${changed} change${changed === 1 ? "" : "s"}${ok ? "" : ", some failed"} · <t:${t}:R>`;
  await env.DB.prepare("INSERT INTO meta (key,value) VALUES ('rank_last',?) ON CONFLICT(key) DO UPDATE SET value=excluded.value").bind(res).run();
  return res;
}

// ---------------------------------------------------------------- Weekly Workshop report (Sunday evening, local time)
const topOf = (rows, k) => { const c = {}; for (const r of rows) if (r[k]) c[r[k]] = (c[r[k]] || 0) + 1; return Object.entries(c).sort((a, b) => b[1] - a[1])[0]?.[0]; };
async function weeklyReport(env, t) {
  const fmt = new Intl.DateTimeFormat("en-US", { timeZone: env.TIMEZONE || "America/Chicago", weekday: "short", hour: "numeric", minute: "numeric", hour12: false });
  const p = Object.fromEntries(fmt.formatToParts(new Date(t * 1000)).map((x) => [x.type, x.value]));
  if (p.weekday !== (env.REPORT_DAY || "Sun") || Number(p.hour) % 24 !== Number(env.REPORT_HOUR || 19) || Number(p.minute) >= 10) return;
  const weekKey = String(Math.floor((t + 4 * 86400) / (7 * 86400)));
  const last = await env.DB.prepare("SELECT value FROM meta WHERE key='last_report'").first().catch(() => null);
  if (last?.value === weekKey) return;
  await env.DB.prepare("INSERT INTO meta (key,value) VALUES ('last_report',?) ON CONFLICT(key) DO UPDATE SET value=excluded.value").bind(weekKey).run();
  const since = t - 7 * 86400;
  const gifts = (await env.DB.prepare("SELECT giver_name, winner_name, item_name FROM gifts WHERE created_at>=? AND status IN ('awarded','received')").bind(since).all()).results;
  const made = (await env.DB.prepare("SELECT maker_name, user_name, recipe_name FROM requests WHERE created_at>=? AND status='done'").bind(since).all()).results;
  if (!gifts.length && !made.length) return; // a quiet week gets no card
  const openG = (await env.DB.prepare("SELECT COUNT(*) n FROM gifts WHERE status='open'").first())?.n || 0;
  const openR = (await env.DB.prepare("SELECT COUNT(*) n FROM requests WHERE status IN ('open','claimed')").first())?.n || 0;
  await discord(env, "POST", `/channels/${env.REPORT_CHANNEL_ID || env.GENERAL_CHANNEL_ID}/messages`, { embeds: [reportEmbed(gifts, made, openG, openR)], allowed_mentions: { parse: [] } });
}
export function reportEmbed(gifts, made, openG, openR) {
  const lines = [S.reportGifts(gifts.length, topOf(gifts, "giver_name")), S.reportCrafts(made.length, topOf(made, "maker_name"))];
  const items = [...gifts.map((g) => `${g.item_name} → ${g.winner_name}`), ...made.map((m) => `${m.recipe_name} for ${m.user_name}`)].slice(0, 8);
  if (items.length) lines.push("", ...items.map((x) => `• ${x}`));
  lines.push("", S.reportOpen(openG, openR));
  return { title: S.reportTitle, description: lines.join("\n"), color: 0x9b59b6 };
}

// ---------------------------------------------------------------- /workshop: what is open right now
async function onWorkshop(i, env) {
  const gifts = (await env.DB.prepare("SELECT item_name, giver_name, expires_at FROM gifts WHERE status='open' ORDER BY expires_at LIMIT 10").all()).results;
  const reqs = (await env.DB.prepare("SELECT recipe_name, user_name, maker_name FROM requests WHERE status IN ('open','claimed') ORDER BY created_at LIMIT 10").all()).results;
  const lines = [...gifts.map((g) => S.workshopGift(g.item_name, g.giver_name, g.expires_at)), ...reqs.map((q) => S.workshopReq(q.recipe_name, q.user_name, q.maker_name))];
  const content = `**${S.workshopTitle}**\n` + (lines.join("\n") || S.workshopEmpty);
  return json({ type: R.MESSAGE, data: { content, flags: FLAGS.EPHEMERAL, allowed_mentions: { parse: [] } } });
}

// ---------------------------------------------------------------- Welcome card with the Dings toggle (officers post it, members press it)
// ---------------------------------------------------------------- Ranked polls
// /poll-create (officers) posts a card. Vote opens a private 3-step ballot (1st, 2nd, 3rd choice).
// Scoring: 3/2/1 points, ties broken by first-choice count. Results show only when an officer closes it.
const PICKS = 4; // choices per ballot; 1st gets PICKS points, last gets 1
let pollTablesReady = false;
async function ensurePollTables(env) {
  if (pollTablesReady) return;
  await env.DB.prepare("CREATE TABLE IF NOT EXISTS polls (id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL, options TEXT NOT NULL, channel_id TEXT, message_id TEXT, token TEXT, status TEXT NOT NULL DEFAULT 'open', created_by TEXT, created_at INTEGER, capped TEXT)").run();
  try { await env.DB.prepare("ALTER TABLE polls ADD COLUMN capped TEXT").run(); } catch (e) { /* already there */ }
  await env.DB.prepare("CREATE TABLE IF NOT EXISTS poll_votes (poll_id INTEGER NOT NULL, user_id TEXT NOT NULL, r1 INTEGER, r2 INTEGER, r3 INTEGER, r4 INTEGER, at INTEGER, PRIMARY KEY (poll_id, user_id))").run();
  try { await env.DB.prepare("ALTER TABLE poll_votes ADD COLUMN r4 INTEGER").run(); } catch (e) { /* already there */ }
  pollTablesReady = true;
}
export function parseOptions(raw) {
  const seen = new Set(), opts = [], capped = [];
  for (let s of String(raw || "").split(/[;\n|]+/)) {
    s = s.trim();
    const cap = s.startsWith("!");
    if (cap) s = s.slice(1).trim();
    if (!s || seen.has(s.toLowerCase()) || opts.length >= 50) continue;
    seen.add(s.toLowerCase());
    if (cap) capped.push(opts.length);
    opts.push(s.slice(0, 80));
  }
  return { opts, capped };
}
export function tally(options, votes, capped = []) {
  const rows = options.map((name, idx) => ({ name, idx, points: 0, firsts: 0, mentions: 0 }));
  for (const v of votes) {
    [v.r1, v.r2, v.r3, v.r4].forEach((o, k) => { if (o != null && rows[o]) { rows[o].points += PICKS - k; rows[o].mentions += 1; if (k === 0) rows[o].firsts += 1; } });
  }
  const order = (a, b) => b.points - a.points || b.firsts - a.firsts || a.name.localeCompare(b.name);
  const ranked = rows.sort(order);
  // House rule (officers only): a capped name can finish 2nd at best. The best normal name goes
  // first and anything capped that beat it follows directly, in its real order.
  const cap = new Set(capped);
  const best = ranked.find((r) => !cap.has(r.idx));
  if (!best || !cap.size) return ranked;
  const ahead = ranked.slice(0, ranked.indexOf(best));
  return [best, ...ahead, ...ranked.slice(ranked.indexOf(best) + 1)];
}
function pollCard(p, ballots, results) {
  const opts = JSON.parse(p.options);
  const lines = [`**${p.title}**`, S.pollHow];
  if (results) {
    const top = results.filter((r, n) => r.points > 0 || (n === 0 && results.some((x) => x.points > 0))).slice(0, 5);
    lines.push("", top.length ? S.pollWinner(top[0].name) : S.pollNoVotes);
    top.forEach((r, n) => lines.push(`${n + 1}. **${r.name}**`));
    lines.push("", S.pollClosed(ballots));
  } else {
    lines.push("", opts.map((o) => `• ${o}`).join("\n"), "", S.pollBallots(ballots));
  }
  const container = { type: 17, accent_color: 0x5865f2, components: [{ type: 10, content: lines.join("\n").slice(0, 3900) }] };
  if (!results) container.components.push({ type: 14, divider: true, spacing: 1 }, { type: 1, components: [
    { type: 2, style: 1, label: S.pollVoteBtn, custom_id: `pvote:${p.id}` },
    { type: 2, style: 2, label: S.pollCloseBtn, custom_id: `pclose:${p.id}` },
  ] });
  return { flags: FLAGS.V2, components: [container], allowed_mentions: { parse: [] } };
}
function ballotStep(p, step, picked) {
  const opts = JSON.parse(p.options);
  const avail = opts.map((name, idx) => ({ name, idx })).filter((o) => !picked.includes(o.idx));
  const half = Math.ceil(avail.length / 2);
  const groups = avail.length > 25 ? [avail.slice(0, half), avail.slice(half)] : [avail];
  const so = (o) => ({ label: o.name.slice(0, 100), value: String(o.idx) });
  const rows = groups.map((g, n) => ({ type: 1, components: [{ type: 3, custom_id: `pick:${p.id}:${step}:${n}`,
    placeholder: groups.length > 1 ? S.pollPickPart(step, g[0].name, g[g.length - 1].name) : S.pollPick(step), options: g.map(so) }] }));
  const head = picked.length ? S.pollSoFar(picked.map((x) => opts[x])) + "\n" : "";
  return { content: head + S.pollStep(step, groups.length > 1), components: rows, flags: FLAGS.EPHEMERAL, allowed_mentions: { parse: [] } };
}
async function onPollCreate(i, env, ctx) {
  if (!isOfficer(i)) return json({ type: R.MESSAGE, data: { content: S.officersOnly, flags: FLAGS.EPHEMERAL } });
  await ensurePollTables(env);
  const title = (i.data.options?.find((o) => o.name === "title")?.value || "").trim().slice(0, 150);
  const { opts, capped } = parseOptions(i.data.options?.find((o) => o.name === "options")?.value);
  if (opts.length < 3) return json({ type: R.MESSAGE, data: { content: S.pollNeedOptions, flags: FLAGS.EPHEMERAL } });
  const target = i.data.options?.find((o) => o.name === "channel")?.value;
  const row = await env.DB.prepare("INSERT INTO polls (title, options, capped, channel_id, token, created_by, created_at) VALUES (?,?,?,?,?,?,?) RETURNING id")
    .bind(title, JSON.stringify(opts), JSON.stringify(capped), target || i.channel_id, i.token, who(i).id, now()).first();
  const p = { id: row.id, title, options: JSON.stringify(opts) };
  if (target) {
    // Posted by the bot itself, so the channel shows no "used /poll-create" line.
    const m = await discord(env, "POST", `/channels/${target}/messages`, pollCard(p, 0, null));
    if (m?.id) await env.DB.prepare("UPDATE polls SET message_id=? WHERE id=?").bind(m.id, p.id).run();
    return json({ type: R.MESSAGE, data: { content: m?.id ? S.pollPosted(target) : S.postFailed, flags: FLAGS.EPHEMERAL } });
  }
  ctx.waitUntil((async () => {
    for (let attempt = 0; attempt < 4; attempt++) {
      await new Promise((r) => setTimeout(r, 1500 * (attempt + 1)));
      const m = await fetch(`${API}/webhooks/${env.DISCORD_APP_ID}/${i.token}/messages/@original`).then((r) => (r.ok ? r.json() : null)).catch(() => null);
      if (m?.id) { await env.DB.prepare("UPDATE polls SET message_id=? WHERE id=?").bind(m.id, p.id).run(); return; }
    }
  })());
  return json({ type: R.MESSAGE, data: pollCard(p, 0, null) });
}
async function ballotCount(env, id) {
  return (await env.DB.prepare("SELECT COUNT(*) n FROM poll_votes WHERE poll_id=? AND r1 IS NOT NULL").bind(id).first())?.n || 0;
}
async function onPollComponent(i, env, ctx, action, parts) {
  await ensurePollTables(env);
  const id = Number(parts[1]);
  const p = await env.DB.prepare("SELECT * FROM polls WHERE id=?").bind(id).first();
  const eph = (content) => json({ type: R.MESSAGE, data: { content, flags: FLAGS.EPHEMERAL } });
  if (!p) return eph(S.pollGone);
  if (p.status !== "open") return eph(S.pollIsClosed);
  const u = who(i);
  if (action === "pvote") return json({ type: R.MESSAGE, data: ballotStep(p, 1, []) });
  if (action === "pclose") {
    if (!isOfficer(i)) return eph(S.officersOnly);
    const res = await env.DB.prepare("UPDATE polls SET status='closed' WHERE id=? AND status='open'").bind(id).run();
    if (!res.meta.changes) return eph(S.pollIsClosed);
    const votes = (await env.DB.prepare("SELECT r1, r2, r3, r4 FROM poll_votes WHERE poll_id=?").bind(id).all()).results;
    return json({ type: R.UPDATE, data: pollCard(p, votes.filter((v) => v.r1 != null).length, tally(JSON.parse(p.options), votes, JSON.parse(p.capped || "[]"))) });
  }
  if (action === "pick") {
    const step = Number(parts[2]), choice = Number(i.data.values?.[0]);
    const opts = JSON.parse(p.options);
    if (!(choice >= 0 && choice < opts.length)) return eph(S.pollGone);
    const cur = await env.DB.prepare("SELECT r1, r2, r3, r4 FROM poll_votes WHERE poll_id=? AND user_id=?").bind(id, u.id).first();
    const picked = [cur?.r1, cur?.r2, cur?.r3].slice(0, step - 1).filter((x) => x != null);
    if (picked.length !== step - 1 || picked.includes(choice)) return eph(S.pollGone); // an old ballot, or the same pick twice
    if (step === 1) await env.DB.prepare("INSERT INTO poll_votes (poll_id,user_id,r1,r2,r3,r4,at) VALUES (?,?,?,NULL,NULL,NULL,?) ON CONFLICT(poll_id,user_id) DO UPDATE SET r1=excluded.r1, r2=NULL, r3=NULL, r4=NULL, at=excluded.at").bind(id, u.id, choice, now()).run();
    else await env.DB.prepare(`UPDATE poll_votes SET r${step}=?, at=? WHERE poll_id=? AND user_id=?`).bind(choice, now(), id, u.id).run();
    const chosen = [...picked, choice];
    if (step === 1 && p.channel_id && p.message_id) {
      ctx.waitUntil((async () => discord(env, "PATCH", `/channels/${p.channel_id}/messages/${p.message_id}`, pollCard(p, await ballotCount(env, id), null)))());
    }
    if (step < PICKS && chosen.length < opts.length) return json({ type: R.UPDATE, data: ballotStep(p, step + 1, chosen) });
    return json({ type: R.UPDATE, data: { content: S.pollDone(chosen.map((x) => opts[x])), components: [] } });
  }
  return eph(S.pollGone);
}

export function parseCharName(raw) {
  const words = String(raw || "").trim().replace(/\s+/g, " ").split(" ").filter(Boolean)
    .map((w) => w[0].toUpperCase() + w.slice(1).toLowerCase());
  if (!words.length) return null;
  const slug = words.map((w) => encodeURIComponent(w.toLowerCase())).join("-");
  return { display: words.join(" "), name: words[0], surname: words.slice(1).join(" ") || null, slug };
}
let ownerColumnReady = false;
async function ensureOwnerColumn(env) {
  if (ownerColumnReady) return;
  try { await env.DB.prepare("ALTER TABLE chars ADD COLUMN owner TEXT").run(); }
  catch (e) { if (!/duplicate column/i.test(String(e))) console.log(`[link] owner column: ${e}`); }
  ownerColumnReady = true;
}
// Only our own tracker and AH site may read /linked (27 Dec). They prove it with a code made from the Blizzard client
// secret, which all three already hold, so there is no extra password to keep. The secret itself is never sent.
export async function ownCode(secret, what) {
  const enc = new TextEncoder(), key = await crypto.subtle.importKey("raw", enc.encode(secret), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  return [...new Uint8Array(await crypto.subtle.sign("HMAC", key, enc.encode("guild-bot:" + what)))].map((b) => b.toString(16).padStart(2, "0")).join("");
}
async function ownCaller(req, env, what) {
  const got = req.headers.get("x-guild-code") || "";
  if (!env.BLIZZARD_CLIENT_SECRET || got.length !== 64) return false;
  const want = await ownCode(env.BLIZZARD_CLIENT_SECRET, what);
  let diff = 0;
  for (let i = 0; i < 64; i++) diff |= got.charCodeAt(i) ^ want.charCodeAt(i);
  return diff === 0;
}
// For the trackers: confirmed characters only. The Discord account is never sent; "discord" is a
// scrambled stand-in, the same for one member's characters, so the tracker can still group a main with its alt.
async function memberTag(env, userId) {
  const enc = new TextEncoder(), key = await crypto.subtle.importKey("raw", enc.encode("linked:" + env.DISCORD_BOT_TOKEN), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  return "m" + [...new Uint8Array(await crypto.subtle.sign("HMAC", key, enc.encode(userId)))].slice(0, 8).map((b) => b.toString(16).padStart(2, "0")).join("");
}
let linkedCache = { value: null, exp: 0, db: null };
export async function linkedList(env) {
  if (linkedCache.db === env.DB && Date.now() < linkedCache.exp) return linkedCache.value;
  await ensureOwnerColumn(env);
  const out = [];
  for (const r of await confirmedRows(env)) for (const key of [r.surname, r.alt]) {
    if (!key || !key.includes(":")) continue;
    const [region, slug] = key.split(":"), words = slug.split("-").map(dec);
    out.push({ region, name: words[0], surname: words.slice(1).join(" ") || undefined, discord: await memberTag(env, r.user_id) });
  }
  linkedCache = { value: out, exp: Date.now() + 60000, db: env.DB };
  return out;
}

function welcomeCard(env) {
  const container = { type: 17, accent_color: 0xf1c40f, components: [{ type: 12, items: [{ media: { url: "https://raw.githubusercontent.com/Jcenno/wowforever-guild-bot/main/art/welcome-banner.jpg" } }] }, { type: 10, content: S.welcome }, { type: 14, divider: true, spacing: 1 },
    { type: 1, components: [
      ...SPEC_ROLES.map((r) => ({ type: 2, style: 2, label: r, custom_id: `spec:${r}` })),
      { type: 2, style: 1, label: S.dingsBtn, custom_id: `role:${env.DINGS_ROLE_ID}` }] }] };
  return { flags: FLAGS.V2, components: [container], allowed_mentions: { parse: [] } };
}
// Keeps the pinned welcome card in the general channel up to date: when its text or buttons change, the bot edits its own
// pinned card in place, once.
export async function refreshWelcome(env) {
  if (!env.DINGS_ROLE_ID) return "no dings role";
  const body = welcomeCard(env), h = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(JSON.stringify(body)));
  const sig = [...new Uint8Array(h)].slice(0, 8).map((b) => b.toString(16).padStart(2, "0")).join("");
  const last = (await env.DB.prepare("SELECT value FROM meta WHERE key='welcome_sig'").first())?.value || "";
  const [seen, at] = last.split(" ");
  if (seen === sig || (last.startsWith("retry:" + sig) && now() - Number(at) < 3600)) return "unchanged";
  const note = (v) => env.DB.prepare("INSERT OR REPLACE INTO meta (key,value) VALUES ('welcome_sig',?)").bind(v).run();
  const ch = env.GENERAL_CHANNEL_ID, got = await discord(env, "GET", `/channels/${ch}/messages/pins`);
  const pins = Array.isArray(got) ? got : (got?.items || []).map((x) => x.message);
  const card = pins.find((m) => m?.author?.id === env.DISCORD_APP_ID && JSON.stringify(m.components || []).includes("spec:Tank"));
  const ok = card && (await discord(env, "PATCH", `/channels/${ch}/messages/${card.id}`, body));
  await note(ok ? sig : `retry:${sig} ${now()}`);
  return ok ? "edited" : card ? "edit refused" : "no pinned card found";
}
async function onPostWelcome(i, env) {
  if (!isOfficer(i)) return json({ type: R.MESSAGE, data: { content: S.officersOnly, flags: FLAGS.EPHEMERAL } });
  if (!env.DINGS_ROLE_ID) return json({ type: R.MESSAGE, data: { content: S.dingsNotSet, flags: FLAGS.EPHEMERAL } });
  const ok = await discord(env, "POST", `/channels/${i.channel_id}/messages`, welcomeCard(env));
  return json({ type: R.MESSAGE, data: { content: ok ? S.welcomePosted : S.postFailed, flags: FLAGS.EPHEMERAL } });
}
const SPEC_ROLES = ["Tank", "Healer", "DPS"];
let specRoleCache = { value: null, exp: 0 };
async function onSpecToggle(i, env, name) {
  if (!SPEC_ROLES.includes(name)) return json({ type: R.MESSAGE, data: { content: S.unknownCommand, flags: FLAGS.EPHEMERAL } });
  if (!specRoleCache.value || Date.now() > specRoleCache.exp) {
    const roles = await discord(env, "GET", `/guilds/${env.GUILD_ID}/roles`);
    if (roles) specRoleCache = { value: Object.fromEntries(roles.filter((r) => SPEC_ROLES.includes(r.name)).map((r) => [r.name, r.id])), exp: Date.now() + 10 * 60 * 1000 };
  }
  const roleId = specRoleCache.value?.[name];
  if (!roleId) return json({ type: R.MESSAGE, data: { content: S.specMissing(name), flags: FLAGS.EPHEMERAL } });
  const u = who(i), has = (i.member?.roles || []).includes(roleId);
  const r = await fetch(`${API}/guilds/${env.GUILD_ID}/members/${u.id}/roles/${roleId}`, { method: has ? "DELETE" : "PUT", headers: { Authorization: `Bot ${env.DISCORD_BOT_TOKEN}`, "User-Agent": "GuildBot (roles)" } });
  if (!r.ok) { console.log(`[spec] toggle -> ${r.status} ${await r.text()}`); return json({ type: R.MESSAGE, data: { content: S.dingsNoRole, flags: FLAGS.EPHEMERAL } }); }
  return json({ type: R.MESSAGE, data: { content: has ? S.specOff(name) : S.specOn(name), flags: FLAGS.EPHEMERAL } });
}

async function onRoleToggle(i, env, roleId) {
  const u = who(i);
  if (!env.DINGS_ROLE_ID || roleId !== env.DINGS_ROLE_ID) return json({ type: R.MESSAGE, data: { content: S.dingsNotSet, flags: FLAGS.EPHEMERAL } });
  const has = (i.member?.roles || []).includes(roleId);
  const r = await fetch(`${API}/guilds/${env.GUILD_ID}/members/${u.id}/roles/${roleId}`, { method: has ? "DELETE" : "PUT", headers: { Authorization: `Bot ${env.DISCORD_BOT_TOKEN}`, "User-Agent": "GuildBot (roles)" } });
  if (!r.ok) { console.log(`[role] toggle -> ${r.status} ${await r.text()}`); return json({ type: R.MESSAGE, data: { content: S.dingsNoRole, flags: FLAGS.EPHEMERAL } }); }
  return json({ type: R.MESSAGE, data: { content: has ? S.dingsOff : S.dingsOn, flags: FLAGS.EPHEMERAL } });
}

// ---------------------------------------------------------------- /stock: spare mats people are willing to hand over (manual, the API has no bag data)
async function onStockSet(i, env) {
  const name = (i.data.options?.find((o) => o.name === "item")?.value || "").trim();
  const qty = Math.max(0, Math.floor(Number(i.data.options?.find((o) => o.name === "qty")?.value || 0)));
  let item = /^\d+$/.test(name) ? await itemDetails(env, Number(name)) : null;
  if (!item) { const hits = await searchItems(env, name); const h = hits.find((x) => x.name.toLowerCase() === name.toLowerCase()) || hits[0]; item = h ? { id: Number(h.value), name: h.name } : null; }
  if (!item) return json({ type: R.MESSAGE, data: { content: S.itemNotFound, flags: FLAGS.EPHEMERAL } });
  const u = who(i);
  if (qty > 0) await env.DB.prepare("INSERT INTO stock (user_id,user_name,item_id,item_name,qty,updated_at) VALUES (?,?,?,?,?,?) ON CONFLICT(user_id,item_id) DO UPDATE SET qty=excluded.qty, user_name=excluded.user_name, updated_at=excluded.updated_at")
    .bind(u.id, display(i), item.id, item.name, qty, now()).run();
  else await env.DB.prepare("DELETE FROM stock WHERE user_id=? AND item_id=?").bind(u.id, item.id).run();
  return json({ type: R.MESSAGE, data: { content: S.stockSet(item.name, qty), flags: FLAGS.EPHEMERAL } });
}
async function onStock(i, env) {
  const rows = (await env.DB.prepare("SELECT item_name, user_name, qty FROM stock WHERE qty>0 ORDER BY item_name, qty DESC LIMIT 60").all()).results;
  const byItem = {};
  for (const r of rows) (byItem[r.item_name] ||= []).push(r);
  const lines = Object.entries(byItem).map(([item, entries]) => S.stockLine(item, entries));
  return json({ type: R.MESSAGE, data: { content: (`**${S.stockTitle}**\n` + (lines.join("\n") || S.stockEmpty)).slice(0, 1900), flags: FLAGS.EPHEMERAL, allowed_mentions: { parse: [] } } });
}

// ---------------------------------------------------------------- /status: officers' health check, nothing members need
async function onStatus(i, env) {
  if (!isOfficer(i)) return json({ type: R.MESSAGE, data: { content: S.officersOnly, flags: FLAGS.EPHEMERAL } });
  const repo = env.GITHUB_REPO || "Jcenno/wowforever-guild-bot";
  const [st, commits, me, roles, openG, openR, linked, useG, useR, useS, rankRes] = await Promise.all([
    trackerState(env),
    fetch(`https://api.github.com/repos/${repo}/commits?path=state.json&per_page=1`, { headers: { "User-Agent": "GuildBot (status)", Accept: "application/vnd.github+json", ...(env.GITHUB_TOKEN ? { Authorization: `Bearer ${env.GITHUB_TOKEN}` } : {}) } }).then((r) => (r.ok ? r.json() : null)).catch(() => null),
    discord(env, "GET", `/guilds/${env.GUILD_ID}/members/${env.DISCORD_APP_ID}`),
    discord(env, "GET", `/guilds/${env.GUILD_ID}/roles`),
    env.DB.prepare("SELECT COUNT(*) n FROM gifts WHERE status='open'").first(),
    env.DB.prepare("SELECT COUNT(*) n FROM requests WHERE status IN ('open','claimed')").first(),
    env.DB.prepare("SELECT COUNT(*) n FROM chars").first(),
    env.DB.prepare("SELECT COUNT(*) n, COUNT(DISTINCT giver_id) people, SUM(status='received') received, MIN(created_at) first FROM gifts").first().catch(() => null),
    env.DB.prepare("SELECT COUNT(*) n, COUNT(DISTINCT user_id) people, SUM(status='done') done FROM requests").first().catch(() => null),
    env.DB.prepare("SELECT COUNT(*) n, COUNT(DISTINCT user_id) people FROM stock WHERE qty>0").first().catch(() => null),
    env.DB.prepare("SELECT value FROM meta WHERE key='rank_last'").first().then((r) => r?.value || "not run yet").catch(() => "unknown"),
  ]);
  const cmdFail = (await env.DB.prepare("SELECT value FROM meta WHERE key='cmd_fail'").first().catch(() => null))?.value || "";
  const lastRun = st.saved_at || (commits?.[0]?.commit?.committer?.date ? Math.floor(Date.parse(commits[0].commit.committer.date) / 1000) : null);
  const myRoles = (roles || []).filter((r) => (me?.roles || []).includes(r.id));
  const canManageRoles = myRoles.some((r) => (BigInt(r.permissions || "0") & ((1n << 28n) | (1n << 3n))) !== 0n); // Manage Roles or Administrator
  const topClassPos = Math.max(0, ...(roles || []).filter((r) => CLASS_COLOR[r.name]).map((r) => r.position));
  const myTopPos = Math.max(0, ...myRoles.map((r) => r.position));
  const chars = Object.keys(st.characters || {}).length;
  const lines = [
    `Tracker last saved: ${lastRun ? `<t:${lastRun}:R>` : "unknown"} · ${chars} character${chars === 1 ? "" : "s"} tracked`,
    `Tracker files: ${await repoFile(env, "characters.json", env.CONFIG_URL).then((r) => (r.ok ? (/api\.github\.com/.test(r.url || "") ? "private access works" : "read from the public address (token lacks Contents: read)") : `cannot read (${r.status})`)).catch(() => "cannot read")}`,
    `Heartbeat token: ${env.GITHUB_TOKEN ? "set" : "missing (tracker runs only when GitHub feels like it)"}`,
    `Manage Roles: ${canManageRoles ? "yes" : "no (class colors and the Dings button are off)"} · bot role ${myTopPos > topClassPos ? "above" : "below"} the class roles`,
    `Open: ${openG?.n || 0} gift${openG?.n === 1 ? "" : "s"}, ${openR?.n || 0} request${openR?.n === 1 ? "" : "s"} · ${linked?.n || 0} member${linked?.n === 1 ? "" : "s"} linked with /iam`,
    `All time: ${useG?.n || 0} gift${useG?.n === 1 ? "" : "s"} from ${useG?.people || 0} ${useG?.people === 1 ? "person" : "people"} (${useG?.received || 0} received)${useG?.first ? `, first <t:${useG.first}:d>` : ""} · ${useR?.n || 0} craft request${useR?.n === 1 ? "" : "s"} from ${useR?.people || 0} ${useR?.people === 1 ? "person" : "people"} (${useR?.done || 0} done) · ${useS?.n || 0} stock line${useS?.n === 1 ? "" : "s"} from ${useS?.people || 0} ${useS?.people === 1 ? "person" : "people"}`,
    `Rank roles: ${rankRes}`,
    ...(cmdFail ? [`Commands: Discord refused the new list (${cmdFail.split(" ")[2]}), trying again hourly`] : []),
    `Weekly report: ${env.REPORT_DAY || "Sun"} ${env.REPORT_HOUR || 19}:00 ${env.TIMEZONE || "America/Chicago"} → <#${env.REPORT_CHANNEL_ID || env.GENERAL_CHANNEL_ID}>`,
  ];
  return json({ type: R.MESSAGE, data: { content: `**${S.statusTitle}**\n` + lines.join("\n"), flags: FLAGS.EPHEMERAL, allowed_mentions: { parse: [] } } });
}

// ---------------------------------------------------------------- Tracker heartbeat
// GitHub's own schedule fires the tracker only every few hours in practice. Every 15 minutes this
// cron asks GitHub to run it (workflow_dispatch); the workflow's concurrency group stops overlaps.
async function kickTracker(env, t) {
  if (!env.GITHUB_TOKEN) return;
  if (Math.floor(t / 60) % 15 >= 5) return; // one tick per quarter hour (cron runs every 5 min)
  const repo = env.GITHUB_REPO || "Jcenno/wowforever-guild-bot";
  const r = await fetch(`https://api.github.com/repos/${repo}/actions/workflows/tracker.yml/dispatches`, {
    method: "POST", headers: { Authorization: `Bearer ${env.GITHUB_TOKEN}`, Accept: "application/vnd.github+json", "User-Agent": "GuildBot (heartbeat)", "content-type": "application/json" },
    body: JSON.stringify({ ref: "main" }) });
  if (!r.ok) console.log(`[tracker] dispatch -> ${r.status} ${await r.text()}`);
}

export default {
  async fetch(req, env, ctx) {
    const url = new URL(req.url);
    if (req.method === "GET" && url.pathname === "/linked") {
      if (!(await ownCaller(req, env, "linked"))) return new Response("forbidden", { status: 403 });
      return json(await linkedList(env));
    }
    if (req.method !== "POST") return new Response("Guild Bot", { status: 200 });
    const body = await req.text();
    if (!(await verify(req, body, env.DISCORD_PUBLIC_KEY))) return new Response("bad signature", { status: 401 });
    const i = JSON.parse(body);
    if (i.type === T.PING) return json({ type: R.PONG });
    if (i.guild_id !== env.GUILD_ID) return i.type === T.AUTOCOMPLETE ? json({ type: 8, data: { choices: [] } }) : json({ type: R.MESSAGE, data: { content: S.unknownCommand, flags: FLAGS.EPHEMERAL } });
    if (i.type === T.AUTOCOMPLETE) return json({ type: R.AUTOCOMPLETE, data: { choices: [] } });
    if (i.type === T.COMMAND && i.data.name === "link") return onLink(i, env, ctx);
    if (i.type === T.COMMAND && i.data.name === "unlink") return onUnlink(i, env, ctx);
    if (i.type === T.COMMAND && i.data.name === "status") return onStatus(i, env);
    if (i.type === T.COMMAND && i.data.name === "post-welcome") return onPostWelcome(i, env);
    // Of the buttons, only the role toggles still work; old gift, request, poll and link buttons say so.
    if (i.type === T.COMPONENT && /^(role|spec):/.test(i.data.custom_id)) return onButton(i, env, ctx);
    return json({ type: R.MESSAGE, data: { content: S.unknownCommand, flags: FLAGS.EPHEMERAL } });
  },
  async scheduled(_ev, env, ctx) {
    const t = now();
    ctx.waitUntil(weeklyReport(env, t).catch((e) => console.log(`[report] ${e}`)));
    ctx.waitUntil(registerCommands(env).then((r) => r !== "unchanged" && console.log(`[commands] ${r}`)).catch((e) => console.log(`[commands] ${e}`)));
    ctx.waitUntil(dropLinkRoles(env).catch((e) => console.log(`[unlink] ${e}`)));
    ctx.waitUntil(refreshWelcome(env).then((r) => r !== "unchanged" && console.log(`[welcome] ${r}`)).catch((e) => console.log(`[welcome] ${e}`)));
    ctx.waitUntil(kickTracker(env, t).catch((e) => console.log(`[tracker] ${e}`)));
    ctx.waitUntil(syncRankRoles(env, t).then((r) => r !== "unchanged" && console.log(`[rank] ${r}`)).catch((e) => console.log(`[rank] ${e}`)));
    const due = await env.DB.prepare("SELECT * FROM gifts WHERE status='open' AND expires_at<=? LIMIT 20").bind(t).all();
    for (const g of due.results) ctx.waitUntil(settleNow(env, g).catch((e) => console.log(`[settle] ${e}`)));
    // One reminder to a winner who has not pressed Received two days after the award.
    const quiet = await env.DB.prepare("SELECT * FROM gifts WHERE status='awarded' AND nudged_at IS NULL AND awarded_at<=? LIMIT 10").bind(t - 2 * 86400).all();
    for (const g of quiet.results) ctx.waitUntil((async () => {
      await env.DB.prepare("UPDATE gifts SET nudged_at=? WHERE id=?").bind(t, g.id).run();
      if (!g.channel_id) return;
      const body = { content: S.nudge(g.item_name, `<@${g.winner_id}>`), allowed_mentions: { users: [g.winner_id] } };
      if (g.message_id) body.message_reference = { message_id: g.message_id, fail_if_not_exists: false };
      await discord(env, "POST", `/channels/${g.channel_id}/messages`, body);
    })());
    // Craft requests nobody took in a week close quietly.
    const stale = await env.DB.prepare("SELECT * FROM requests WHERE status='open' AND created_at<=? LIMIT 10").bind(t - 7 * 86400).all();
    for (const q of stale.results) ctx.waitUntil((async () => {
      const res = await env.DB.prepare("UPDATE requests SET status='cancelled', updated_at=? WHERE id=? AND status='open'").bind(t, q.id).run();
      if (res.meta.changes && q.channel_id && q.message_id) await discord(env, "PATCH", `/channels/${q.channel_id}/messages/${q.message_id}`, requestCard(q, "expired"));
    })());
  },
};
