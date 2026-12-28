// 27 Dec: linking a character is a claim; only a confirmed one gives a rank, crafter pings, a roster place or a /linked entry.
import { test, before, after } from "node:test"; import assert from "node:assert/strict";
import { DatabaseSync } from "node:sqlite"; import { readFileSync } from "node:fs"; import { webcrypto } from "node:crypto";
import worker, { confirmedRows, linkedList, onConfirm, onUnlink, rankPlan, plainName } from "../src/index.js";
const G = "1", OFF = "8192", schema = readFileSync(new URL("../schema.sql", import.meta.url), "utf8");
const kp = await webcrypto.subtle.generateKey({ name: "Ed25519" }, true, ["sign", "verify"]);
const pub = Buffer.from(await webcrypto.subtle.exportKey("raw", kp.publicKey)).toString("hex");
function mk() {
  const s = new DatabaseSync(":memory:"); s.exec(schema);
  const prep = (q) => { let a = []; const o = { bind: (...x) => ((a = x), o), run: async () => ({ meta: { changes: Number(s.prepare(q).run(...a).changes) } }), first: async () => s.prepare(q).get(...a) ?? null, all: async () => ({ results: s.prepare(q).all(...a) }) }; return o; };
  return { DB: { prepare: prep }, GUILD_ID: G, DISCORD_BOT_TOKEN: "t", DISCORD_APP_ID: "9", DISCORD_PUBLIC_KEY: pub, s };
}
const prof = { "steel-appeal": "Warrior", "jetcar-stormblessed": "Mage", "new-guy": "Rogue" };
let calls = [], real;
before(() => { real = globalThis.fetch; globalThis.fetch = async (u, o = {}) => { u = String(u); calls.push([o.method || "GET", u, o.body]);
  const J = (x, status = 200) => new Response(JSON.stringify(x), { status });
  if (u.includes("state.json")) return J({ characters: { "us:jetcar-stormblessed": { class: "Mage" }, "us:steel-appeal": { class: "Warrior" } } });
  if (u.includes("oauth")) return J({ access_token: "x", expires_in: 999 });
  const m = u.match(/profile\/wow\/character\/([^?/]+)/); if (m) return prof[m[1]] ? J({ name: m[1].split("-")[0], surname: m[1].split("-")[1], character_class: { name: prof[m[1]] }, level: 20 }) : J({}, 404);
  if (u.endsWith("/commands")) return J([]); if (u.endsWith("/roles")) return J([]); return J({ roles: [] }); }; });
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
const iam = (env, id, character, perms, alt) => send(env, { type: 2, member: mem(id, perms), data: { name: "iam", options: [{ name: "character", value: character }, ...(alt ? [{ name: "alt", value: alt }] : [])] } });
const modal = (env, id, name) => send(env, { type: 5, member: mem(id), data: { custom_id: "linkmodal", components: [{ components: [{ value: name }] }] } });
const cmd = (env, id, perms, name, options) => send(env, { type: 2, member: mem(id, perms), data: { name, options } });
const opt = (character, member) => [{ name: "character", value: character }, ...(member ? [{ name: "member", value: member }] : [])];
const names = { 0: "GM", 1: "Master", 3: "Spare" }, roster = [{ name: "Steel", surname: "Appeal", rank: 0 }, { name: "Jetcar", surname: "Stormblessed", rank: 1 }, { name: "New", surname: "Guy", rank: 3 }];
const plan = async (env) => Object.fromEntries(rankPlan(roster, await confirmedRows(env), names));

test("links from before the rule stay confirmed", async () => {
  const env = mk(); env.s.exec("INSERT INTO chars (user_id,name,surname,class,updated_at) VALUES ('100','Steel Appeal','us:steel-appeal','Warrior',1)");
  assert.deepEqual(await plan(env), { 100: "GM" });
  assert.match(await iam(env, "200", "Steel Appeal"), /already linked/);
  assert.match(await modal(env, "200", "Steel Appeal"), /already linked/);
});
test("a stranger's claim gives no rank and no public entry, and does not lock out the owner", async () => {
  const env = mk();
  assert.match(await iam(env, "666", "Jetcar Stormblessed"), /officer still has to confirm/);
  assert.deepEqual(await plan(env), { 666: null }); assert.deepEqual(await linkedList(env), []);
  assert.match(await iam(env, "300", "Jetcar Stormblessed"), /officer still has to confirm/);
  assert.match(await cmd(env, "666", "0", "confirm", opt("Jetcar Stormblessed", "666")), /Officers only/);
  assert.match(await cmd(env, "1", OFF, "confirm", opt("Jetcar Stormblessed", "300")), /Confirmed/);
  assert.deepEqual(await plan(env), { 300: "Master", 666: null });
  const l = await linkedList({ ...env, DB: { ...env.DB } }); assert.equal(l.length, 1); assert.equal(l[0].name, "jetcar");
  assert.ok(!JSON.stringify(l).includes("300")); assert.match(l[0].discord, /^m[0-9a-f]{16}$/); assert.equal(l[0].owner, undefined);
});
test("the Add my character button cannot take someone's confirmed alt", async () => {
  const env = mk(); await iam(env, "100", "Steel Appeal", OFF, "Jetcar Stormblessed");
  assert.match(await modal(env, "666", "Jetcar Stormblessed"), /already linked/);
});
test("unlink frees the name, also after a main was swapped; members cannot use it", async () => {
  const env = mk(); await iam(env, "100", "Jetcar Stormblessed", OFF); await iam(env, "100", "Steel Appeal", OFF);
  assert.match(await cmd(env, "5", "0", "unlink", opt("Jetcar Stormblessed")), /Officers only/);
  assert.match(await cmd(env, "1", OFF, "unlink", opt("Jetcar Stormblessed")), /no longer linked/);
  assert.match(await iam(env, "300", "Jetcar Stormblessed"), /confirm/);
  assert.match(await cmd(env, "1", OFF, "unlink", opt("Nobody Here")), /Nobody has linked/);
});
test("another server is refused; /register is gone; command list is sent once", async () => {
  const env = mk();
  assert.match(await send(env, { guild_id: "2", type: 2, member: mem("1", OFF), data: { name: "status" } }), /./); assert.equal(calls.length, 0);
  calls = []; assert.equal(await (await worker.fetch(new Request("https://b.test/register"), env, {})).text(), "Guild Bot"); assert.equal(calls.length, 0);
  for (const n of [1, 0]) { const w = []; calls = []; await worker.scheduled({}, env, { waitUntil: (p) => w.push(p) }); await Promise.all(w); assert.equal(calls.filter((c) => c[1].endsWith("/commands")).length, n); }
});
test("a nickname cannot carry a link or formatting into a bot card", () => {
  assert.equal(plainName("[Loot](https://x.co) **hi** <@1>"), "Loothttps://x.co hi 1"); assert.equal(plainName("***"), "Member"); assert.equal(plainName("tx.tan"), "tx.tan");
});
