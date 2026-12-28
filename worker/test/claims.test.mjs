// 27 Dec: linking a character is a claim; only a confirmed one gives a rank, crafter pings, a roster place or a /linked entry.
import { test, before, after } from "node:test"; import assert from "node:assert/strict";
import { DatabaseSync } from "node:sqlite"; import { readFileSync } from "node:fs"; import { webcrypto } from "node:crypto";
import worker, { ownCode, confirmedRows, linkedList, rankPlan, plainName, repoFile, refreshWelcome } from "../src/index.js";
const G = "1", OFF = "8192", schema = readFileSync(new URL("../schema.sql", import.meta.url), "utf8");
const kp = await webcrypto.subtle.generateKey({ name: "Ed25519" }, true, ["sign", "verify"]);
const pub = Buffer.from(await webcrypto.subtle.exportKey("raw", kp.publicKey)).toString("hex");
function mk() {
  const s = new DatabaseSync(":memory:"); s.exec(schema);
  const prep = (q) => { let a = []; const o = { bind: (...x) => ((a = x), o), run: async () => ({ meta: { changes: Number(s.prepare(q).run(...a).changes) } }), first: async () => s.prepare(q).get(...a) ?? null, all: async () => ({ results: s.prepare(q).all(...a) }) }; return o; };
  return { DB: { prepare: prep }, GUILD_ID: G, DISCORD_BOT_TOKEN: "t", DISCORD_APP_ID: "9", DISCORD_PUBLIC_KEY: pub, s };
}
const prof = { "steel-appeal": "Warrior", "jetcar-stormblessed": "Mage", "new-guy": "Rogue" };
let calls = [], real, dead = false, pinned = [];
before(() => { real = globalThis.fetch; globalThis.fetch = async (u, o = {}) => { u = String(u); calls.push([o.method || "GET", u, o.body]);
  const J = (x, status = 200) => new Response(JSON.stringify(x), { status });
  if (dead && u.includes("discord.com") && !u.includes("@original")) return J({}, 429);
  if (u.includes("characters.json")) return J({ guild: { rank_names: names } });
  if (u.includes("state.json")) return J({ roster: { members_full: roster }, characters: { "us:jetcar-stormblessed": { class: "Mage" }, "us:steel-appeal": { class: "Warrior" } } });
  if (u.includes("oauth")) return J({ access_token: "x", expires_in: 999 });
  const m = u.match(/profile\/wow\/character\/([^?/]+)/); if (m) return prof[m[1]] ? J({ name: m[1].split("-")[0], surname: m[1].split("-")[1], character_class: { name: prof[m[1]] }, level: 20 }) : J({}, 404);
  if (u.endsWith("/messages/pins")) return J({ items: pinned.map((message) => ({ message })) });
  if (u.endsWith("/commands")) return J([]); if (u.endsWith("/roles")) return J([{ id: "r0", name: "Master" }, { id: "r1", name: "Mage" }, { id: "r2", name: "Dings" }]); return J({ roles: ["r0", "r1", "r2"] }); }; });
after(() => { globalThis.fetch = real; });
async function send(env, body) {
  const raw = JSON.stringify({ guild_id: G, token: "tok", ...body }), ts = "1", w = [];
  const sig = Buffer.from(await webcrypto.subtle.sign("Ed25519", kp.privateKey, new TextEncoder().encode(ts + raw))).toString("hex");
  calls = [];
  const r = await worker.fetch(new Request("https://b.test/", { method: "POST", body: raw, headers: { "x-signature-ed25519": sig, "x-signature-timestamp": ts } }), env, { waitUntil: (p) => w.push(p) });
  await Promise.all(w);
  const edit = calls.find((c) => c[0] === "PATCH" && c[1].includes("@original"));
  return edit ? JSON.parse(edit[2]).content : (await r.json()).data?.content;
}
const mem = (id, perms = "0") => ({ user: { id, username: "u" + id }, permissions: perms });
const cmd = (env, id, perms, name, options) => send(env, { type: 2, member: mem(id, perms), data: { name, options } });
const opt = (character, member, as) => [{ name: "character", value: character }, ...(member ? [{ name: "member", value: member }] : []), ...(as ? [{ name: "as", value: as }] : [])];
const link = (env, by, perms, c, m, as) => cmd(env, by, perms, "link", opt(c, m, as));
const ADM = "8200";
const names = { 0: "GM", 1: "Master", 3: "Spare" }, roster = [{ name: "Steel", surname: "Appeal", rank: 0 }, { name: "Jetcar", surname: "Stormblessed", rank: 1 }, { name: "New", surname: "Guy", rank: 3 }];
const plan = async (env) => Object.fromEntries(rankPlan(roster, await confirmedRows(env), names));

test("links from before the rule stay", async () => {
  const env = mk(); env.s.exec("INSERT INTO chars (user_id,name,surname,class,updated_at) VALUES ('100','Steel Appeal','us:steel-appeal','Warrior',1)");
  assert.deepEqual(await plan(env), { 100: "GM" });
  assert.match(await link(env, "1", OFF, "Steel Appeal", "200"), /already linked to <@100>/);
});
test("members have no commands and no link button; officers link, and the officers channel hears about it", async () => {
  const env = mk();
  for (const n of ["iam", "give", "need", "stock-set", "poll-create", "professions"]) assert.match(await cmd(env, "666", "0", n, opt("Jetcar Stormblessed")), /isn't used/);
  assert.match(await link(env, "666", "0", "Jetcar Stormblessed", "666"), /Officers only/);
  for (const id of ["link", "need:1", "make:1", "pvote:1"]) assert.match(await send(env, { type: 3, member: mem("666"), data: { custom_id: id } }), /isn't used/);
  assert.match(await send(env, { type: 5, member: mem("666"), data: { custom_id: "linkmodal", components: [] } }), /isn't used/);
  assert.deepEqual(await plan(env), {});
  assert.match(await link(env, "1", OFF, "Jetcar Stormblessed", "300"), /is linked to <@300>/);
  assert.ok(calls.some((c) => c[1].endsWith("/channels/1571567545826287736/messages") && /<@1> linked \*\*Jetcar Stormblessed\*\* to <@300>/.test(c[2])));
  assert.deepEqual(await plan(env), { 300: "Master" });
  const l = await linkedList(env); assert.equal(l.length, 1); assert.ok(!JSON.stringify(l).includes("300")); assert.match(l[0].discord, /^m[0-9a-f]{16}$/);
});
test("alts: main first, an alt cannot be someone else's, and a swapped main is freed", async () => {
  const env = mk();
  assert.match(await link(env, "1", OFF, "New Guy", "300", "alt"), /main first/);
  await link(env, "1", OFF, "Jetcar Stormblessed", "300"); await link(env, "1", OFF, "New Guy", "300", "alt");
  assert.match(await link(env, "1", OFF, "New Guy", "400"), /already linked/);
  await link(env, "1", OFF, "New Guy", "300"); // the alt becomes the main
  assert.deepEqual(env.s.prepare("SELECT surname, alt FROM chars").all().map((r) => ({ ...r })), [{ surname: "us:new-guy", alt: null }]);
  assert.match(await link(env, "1", OFF, "Jetcar Stormblessed", "400"), /is linked to <@400>/);
});
test("unlink: the alt becomes the main, roles come off even if Discord is down at first", async () => {
  const env = mk(); await link(env, "1", OFF, "New Guy", "300"); await link(env, "1", OFF, "Steel Appeal", "300", "alt");
  assert.match(await cmd(env, "5", "0", "unlink", opt("New Guy")), /Officers only/);
  await cmd(env, "1", OFF, "unlink", opt("New Guy"));
  assert.deepEqual(env.s.prepare("SELECT surname, alt FROM chars").all().map((r) => ({ ...r })), [{ surname: "us:steel-appeal", alt: null }]);
  const e = mk(); await link(e, "1", OFF, "New Guy", "300"); dead = true;
  await cmd(e, "1", OFF, "unlink", opt("New Guy")); dead = false;
  assert.equal(e.s.prepare("SELECT COUNT(*) n FROM meta WHERE key LIKE 'drop_roles:%'").get().n, 1, "remembered");
  const w = []; calls = []; await worker.scheduled({}, e, { waitUntil: (p) => w.push(p) }); await Promise.all(w);
  assert.deepEqual(calls.filter((c) => c[0] === "DELETE").map((c) => c[1].split("/").pop()).sort(), ["r0", "r1"], "rank and class roles only");
  assert.equal(e.s.prepare("SELECT COUNT(*) n FROM meta WHERE key LIKE 'drop_roles:%'").get().n, 0);
  assert.match(await cmd(e, "1", OFF, "unlink", opt("Nobody Here")), /Nobody has linked/);
});
test("one officer cannot take over a top rank; that player or an administrator can unlink it", async () => {
  const env = mk(); await link(env, "1", ADM, "Steel Appeal", "100");
  assert.match(await cmd(env, "7", OFF, "unlink", opt("Steel Appeal")), /top guild ranks/);
  assert.deepEqual(await plan(env), { 100: "GM" });
  assert.match(await cmd(env, "1", ADM, "unlink", opt("Steel Appeal")), /no longer linked/);
});
test("another server is refused; /register is gone; the command list goes out once and backs off when refused", async () => {
  const env = mk();
  assert.match(await send(env, { guild_id: "2", type: 2, member: mem("1", OFF), data: { name: "status" } }), /./); assert.equal(calls.length, 0);
  calls = []; assert.equal(await (await worker.fetch(new Request("https://b.test/register"), env, {})).text(), "Guild Bot"); assert.equal(calls.length, 0);
  const puts = async (e) => { const w = []; calls = []; await worker.scheduled({}, e, { waitUntil: (p) => w.push(p) }); await Promise.all(w); return calls.filter((c) => c[1].endsWith("/commands")); };
  const first = await puts(env); assert.equal(first.length, 1); assert.equal((await puts(env)).length, 0);
  for (const c of JSON.parse(first[0][2])) assert.equal(c.default_member_permissions, "8192", c.name + " is officers only");
  const e = mk(); dead = true; assert.equal((await puts(e)).length, 1); assert.equal((await puts(e)).length, 0); dead = false;
});
test("a nickname cannot carry a link or formatting", () => {
  assert.equal(plainName("[Loot](https://x.co) **hi** <@1>"), "Lootx.co hi 1"); assert.equal(plainName("https://evil.co/nitro"), "evil.conitro"); assert.equal(plainName("***"), "Member"); assert.equal(plainName("tx.tan"), "tx.tan");
});
test("the tracker's files: private access first, the public address as a fallback", async () => {
  calls = []; await repoFile({ GITHUB_TOKEN: "g" }, "characters.json"); assert.match(calls[0][1], /api\.github\.com.*contents\/characters\.json/); assert.equal(calls.length, 1);
  calls = []; await repoFile({}, "characters.json"); assert.match(calls[0][1], /raw\.githubusercontent/);
});
test("only a caller with our code can read /linked", async () => {
  const env = { ...mk(), BLIZZARD_CLIENT_SECRET: "s3" }, get = (h) => worker.fetch(new Request("https://b.test/linked", { headers: h }), env, {}).then((r) => r.status);
  assert.equal(await get({}), 403); assert.equal(await get({ "x-guild-code": "0".repeat(64) }), 403);
  assert.equal(await get({ "x-guild-code": await ownCode("s3", "linked") }), 200);
  assert.equal(await ownCode("s3", "linked"), "f69355ff77f27ee8e5f793d5eda80a71d476fc7080be0f957d936b3bd279927c");
  assert.equal((await worker.fetch(new Request("https://b.test/linked", { headers: { "x-guild-code": await ownCode("", "linked").catch(() => "") } }), mk(), {})).status, 403, "no secret set: closed");
});
test("the bot edits its own pinned welcome card once, and leaves other pins alone", async () => {
  const env = { ...mk(), DINGS_ROLE_ID: "5", GENERAL_CHANNEL_ID: "77" };
  pinned = [{ id: "a", author: { id: "123" }, components: [{ custom_id: "spec:Tank" }] }]; calls = [];
  assert.equal(await refreshWelcome(env), "no pinned card found"); assert.ok(!calls.some((c) => c[0] === "PATCH")); assert.equal(await refreshWelcome(env), "unchanged");
  env.s.exec("DELETE FROM meta WHERE key='welcome_sig'"); pinned.push({ id: "b", author: { id: "9" }, components: [{ custom_id: "spec:Tank" }] }); calls = [];
  assert.equal(await refreshWelcome(env), "edited");
  const p = calls.filter((c) => c[0] === "PATCH"); assert.equal(p.length, 1); assert.ok(p[0][1].endsWith("/channels/77/messages/b"));
  assert.ok(!/custom_id":"link"|\/give|\/need|Add my character/.test(p[0][2]));
  assert.equal(await refreshWelcome(env), "unchanged");
});
