#!/usr/bin/env python3
"""
WoW: Forever guild bot v1.12 (fork of tsc862-prog/wow-forever-tracker, MIT-style use).

Guild additions over the upstream tracker:
  - the character list comes from the in-game guild roster
    (/data/wow/guild/{slug}/roster in profile-forever-{region}); members who
    join or leave the guild are announced, and characters.json "friends" is
    still honored for non-guild alts
  - big-ding milestones (30/40/50/60 by default) and the epic mount
    (Riding skill crossing epic_riding_skill, or a mount on the epic list)
    post as hype cards and can ping a Discord role; everything else stays
    silent as upstream
  - a living roster board: one webhook message, edited every run, that lists
    every tracked character by class with level, spec, professions and rank

Every run checks each character against Blizzard's Profile API, compares
with the last check (state.json), and posts one Discord message with
everything that changed since then:

  - level-ups (and who was first to max level)
  - professions learned, and profession skill milestones
  - dungeons cleared for the first time
  - dungeons cleared for the first time (final boss killed, see dungeons.json)
  - raid bosses killed for the first time (from boss-kill statistics)
  - achievements earned
  - reputation milestones (Honored, Revered, Exalted)
  - gear: every new epic/legendary equipped, and a character's first blue
  - mounts: new mounts (mounts are account-wide, so posted once per friend)

Once a week (Sunday evening by default) the first run after the recap time
also posts a weekly recap as its own message: a leaderboard of characters who
played, highlights (dungeon clears, epics, profession gains), a top-3
scoreboard (mobs, quests, deaths) and six rotating awards.

Anything a character already had when it was first tracked is recorded
quietly, so only new progress gets posted. All posts are silent (no
notifications). Uses only the Python standard library.

Environment variables:
  BLIZZARD_CLIENT_ID      Battle.net API client ID
  BLIZZARD_CLIENT_SECRET  Battle.net API client secret
  DISCORD_WEBHOOK_URL         Discord webhook for the #dings channel
  DISCORD_ROSTER_WEBHOOK_URL  optional second webhook for the roster board (#roster);
                              defaults to DISCORD_WEBHOOK_URL
  DISCORD_PROGRESS_WEBHOOK_URL optional webhook for the quiet Progress digest (#progress);
                              defaults to the roster webhook
  DISCORD_NEWS_WEBHOOK_URL    optional webhook for #announcements; official Forever posts only
  DISCORD_STAFF_WEBHOOK_URL   optional webhook for the officers-only channel
  PROFILE_NAMESPACE           optional override, default profile-forever-{region}

Usage:
  python3 tracker.py                 normal run
  python3 tracker.py --dry-run       print what would be posted, save nothing
  python3 tracker.py --test-webhook  send a test message to Discord and exit
  python3 tracker.py --recap-now     post the weekly recap now (from saved data)
"""

import argparse
import base64
import hashlib
import hmac
import json
import time
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONFIG_PATH = ROOT / "characters.json"
STATE_PATH = ROOT / "state.json"
DUNGEONS_PATH = ROOT / "dungeons.json"
USER_AGENT = "WoWForeverGuildBot/1.0"
DEFAULT_COLOR = 0x5865F2
RECAP_COLOR = 0xF1C40F
HYPE_COLOR = 0xFFD700
ROSTER_COLOR = 0x2ECC71

CLASS_COLORS = {
    "Druid": 0xFF7C0A,
    "Hunter": 0xAAD372,
    "Mage": 0x3FC7EB,
    "Paladin": 0xF48CBA,
    "Priest": 0xFFFFFF,
    "Rogue": 0xFFF468,
    "Shaman": 0x0070DD,
    "Warlock": 0x8788EE,
    "Warrior": 0xC69B6D,
}

QUALITY_RANK = {"POOR": 0, "COMMON": 1, "UNCOMMON": 2, "RARE": 3, "EPIC": 4, "LEGENDARY": 5, "ARTIFACT": 6}
DAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]

ART_BASE = "https://raw.githubusercontent.com/Jcenno/wowforever-guild-bot/main/art/"
ART_GUILD_FIRST = ART_BASE + "guild-first.png"
ART_PROF_BADGE = ART_BASE + "profession-badge.png"
CANARY_AVATAR = "https://raw.githubusercontent.com/Jcenno/wowforever-guild-bot/main/art/canary-256.png"

DEFAULT_SETTINGS = {
    "news_feed": True,  # official Blizzard posts about Forever to DISCORD_NEWS_WEBHOOK_URL
    "max_level": 60,
    "track_levels": True,
    "track_professions": True,
    "profession_milestones": [75, 150, 225, 300],
    "profession_first_skill": 225,     # card for the first in the guild to reach this in each crafting/gathering profession
    "profession_max_skill": 300,       # card for anyone who reaches this in a crafting/gathering profession
    "track_dungeons": True,
    "track_raids": True,
    "track_achievements": True,
    "track_gear": True,
    "track_mounts": True,
    "track_reputation": True,
    "reputation_milestones": ["Honored", "Revered", "Exalted"],
    "weekly_recap": True,
    "recap_day": "sunday",
    "recap_hour": 19,
    "timezone": "America/Los_Angeles",
    "class_emojis": {},
    # --- guild bot additions
    "milestone_levels": [10, 20, 30, 40, 50, 60],
    "dungeon_min_level": 30,           # dungeon clears below this level are recorded quietly, not announced
    "epic_riding_skill": 150,          # Classic: 75 = 60% mount, 150 = epic (100%) mount
    "first_riding_skill": 75,          # first mount
    "ilvl_milestones": [40, 50, 60, 70],
    "inactive_days": 7,                # officers-only nudge list threshold
    "epic_mount_names": ["Swift "],    # substrings that mark a mount as epic, in addition to Riding
    "hype_ping_role_id": "",           # Discord role id to ping on hype posts; blank = no ping
    "hype_events": ["milestone", "max_level", "epic_mount", "first_mount", "guild_first", "guild_join", "prof_first", "prof_max"],
    "guild_first_min_tracked": 3,
    # Guild-first cards wait for the next morning so everyone in the group shows up:
    # Blizzard only refreshes a profile when that character logs out.
    "guild_first_post_hour": 9,        # local hour (settings.timezone) the held cards post
    "guild_first_min_wait_hours": 6,   # never post sooner than this after the first clear is seen
    "guild_first_repost": [],          # one-time: [["dungeon", "Wailing Caverns"], ...] re-held with everyone who has it
    "roster_board": True,
    "announce_guild_changes": True,
}

GUILD_DEFAULTS = {"slug": "", "region": "us", "min_level": 1, "ranks": None}


# ---------------------------------------------------------------- HTTP

def http(method, url, headers=None, data=None, timeout=20):
    """Return (status, parsed JSON or None). Network failures raise."""
    req = urllib.request.Request(
        url,
        data=data,
        method=method,
        headers={"User-Agent": USER_AGENT, **(headers or {})},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read()
            return resp.status, (json.loads(body) if body else None)
    except urllib.error.HTTPError as err:
        body = err.read()
        try:
            parsed = json.loads(body) if body else None
        except ValueError:
            parsed = None
        return err.code, parsed


# ---------------------------------------------------------------- Blizzard

def get_token(client_id, client_secret):
    auth = base64.b64encode(f"{client_id}:{client_secret}".encode()).decode()
    status, body = http(
        "POST",
        "https://oauth.battle.net/token",
        {
            "Authorization": f"Basic {auth}",
            "Content-Type": "application/x-www-form-urlencoded",
        },
        b"grant_type=client_credentials",
    )
    if status != 200 or not body or "access_token" not in body:
        sys.exit(f"Could not get a Battle.net token (HTTP {status}). "
                 "Check BLIZZARD_CLIENT_ID and BLIZZARD_CLIENT_SECRET.")
    return body["access_token"]


def api_get(region, path, token, namespace):
    query = urllib.parse.urlencode({"namespace": namespace, "locale": "en_US"})
    url = f"https://{region}.api.blizzard.com{path}?{query}"
    return http("GET", url, {"Authorization": f"Bearer {token}"})


def guild_slug(name):
    """'WoW Forever' -> 'wow-forever'. A ready-made slug passes through unchanged."""
    s = re.sub(r"[^a-z0-9]+", "-", (name or "").strip().lower()).strip("-")
    return s


def fetch_guild_roster(guild, token):
    """
    Characters in the guild from Blizzard's roster endpoint, as
    [{"name", "surname", "rank", "level", "class", "guild": True}], or None
    if the roster isn't available (wrong slug, API down).
    Forever guilds are realmless: /data/wow/guild/{slug}/roster.
    """
    slug = guild_slug(guild.get("slug") or guild.get("name"))
    if not slug:
        return None
    region = (guild.get("region") or "us").lower()
    namespace = os.environ.get("PROFILE_NAMESPACE") or f"profile-forever-{region}"
    status, body = api_get(region, f"/data/wow/guild/{slug}/roster", token, namespace)
    if status != 200 or not isinstance(body, dict):
        print(f"[warn] guild roster {slug}: HTTP {status}")
        return None
    wanted_ranks = guild.get("ranks")
    min_level = int(guild.get("min_level") or 1)
    out = []
    for m in body.get("members") or []:
        ch = m.get("character") or {}
        name = ch.get("name")
        if not name:
            continue
        rank = m.get("rank")
        if wanted_ranks is not None and rank not in wanted_ranks:
            continue
        if (ch.get("level") or 0) < min_level:
            continue
        # Forever rosters carry "surname" (and sometimes a ready slug); keep both.
        surname = ch.get("surname")
        if not surname and ch.get("slug") and "-" in ch["slug"]:
            surname = ch["slug"].split("-", 1)[1].replace("-", " ").title()
        out.append({
            "name": name,
            "surname": surname,
            "rank": rank,
            "level": ch.get("level"),
            "class": name_of(ch.get("playable_class")),
            "region": region,
            "guild": True,
        })
    return out


def name_of(obj):
    """Blizzard objects carry a name that is a string, or a locale map."""
    if not isinstance(obj, dict):
        return None
    name = obj.get("name")
    if isinstance(name, dict):
        return name.get("en_US") or next(iter(name.values()), None)
    return name


def char_slug(c):
    parts = [c["name"]] + ([c["surname"]] if c.get("surname") else [])
    return "-".join(urllib.parse.quote(p.strip().lower(), safe="") for p in parts)


def candidate_paths(c):
    """Paths to try, most likely first. 'api_path' in the config overrides."""
    if c.get("api_path"):
        return [c["api_path"]]
    slug = char_slug(c)
    paths = [f"/profile/wow/character/{slug}"]  # Forever's realmless form
    if c.get("realm"):
        realm = c["realm"].strip().lower().replace("'", "").replace(" ", "-")
        paths.append(f"/profile/wow/character/{realm}/{slug}")
    return paths


# ---------------------------------------------------------------- Parsing
# Each parser turns an API response into a plain dict that is saved in
# state.json and compared run to run. A parser returns None when the data
# isn't available, so that feature is skipped rather than misreported.

def parse_professions(body):
    """{profession name: highest skill} for primary and secondary professions."""
    if not isinstance(body, dict):
        return None
    out = {}
    for group in ("primaries", "secondaries"):
        for item in body.get(group) or []:
            name = name_of(item.get("profession"))
            if not name:
                continue
            skills = [item.get("skill_points")]  # flat (Classic-style) shape
            skills += [t.get("skill_points") for t in item.get("tiers") or []]  # tiered shape
            skills = [s for s in skills if isinstance(s, int)]
            out[name] = max(skills) if skills else 0
    return out


def parse_recipes(body):
    """{profession name: [{"id", "name"}, ...]} of known recipes, when the API lists them."""
    if not isinstance(body, dict):
        return None
    out = {}
    for group in ("primaries", "secondaries"):
        for item in body.get(group) or []:
            name = name_of(item.get("profession"))
            if not name:
                continue
            known = []
            for t in item.get("tiers") or []:
                for r in t.get("known_recipes") or []:
                    if r.get("id") and r.get("name"):
                        known.append({"id": r["id"], "name": r["name"]})
            out[name] = known
    return out


PROF_ICON = {"Alchemy": "⚗️", "Blacksmithing": "⚒️", "Enchanting": "🔮", "Engineering": "⚙️", "Leatherworking": "🧤",
             "Tailoring": "🧵", "Mining": "⛏️", "Herbalism": "🌿", "Skinning": "🔪", "Cooking": "🍖", "First Aid": "🩹", "Fishing": "🎣"}
GATHERING = {"mining", "herbalism", "skinning"}


def skill_tier(skill):
    return "Artisan" if skill >= 225 else "Expert" if skill >= 150 else "Journeyman" if skill >= 75 else "Apprentice"


def skill_bar(skill, cap=300, width=6):
    filled = max(0, min(width, round(skill / cap * width)))
    return "▰" * filled + "▱" * (width - filled)


def parse_encounters(body):
    """
    {instance name: {"cleared": bool, "bosses": [names killed]}} from an
    encounters response. Modes (normal/heroic) are merged: an instance counts
    as cleared if any mode is fully done, and a boss counts if killed in any mode.
    """
    if not isinstance(body, dict):
        return None
    out = {}
    for exp in body.get("expansions") or []:
        for inst in exp.get("instances") or []:
            name = name_of(inst.get("instance"))
            if not name:
                continue
            entry = out.setdefault(name, {"cleared": False, "bosses": set()})
            for mode in inst.get("modes") or []:
                progress = mode.get("progress") or {}
                done, total = progress.get("completed_count"), progress.get("total_count")
                status = ((mode.get("status") or {}).get("type") or "").upper()
                if status == "COMPLETE" or (isinstance(done, int) and isinstance(total, int) and total > 0 and done >= total):
                    entry["cleared"] = True
                for enc in progress.get("encounters") or []:
                    if (enc.get("completed_count") or 0) > 0:
                        boss = name_of(enc.get("encounter"))
                        if boss:
                            entry["bosses"].add(boss)
    return {k: {"cleared": v["cleared"], "bosses": sorted(v["bosses"])} for k, v in out.items()}


def parse_achievements(body):
    """{achievement id: name} for completed achievements."""
    if not isinstance(body, dict):
        return None
    done = {}
    for item in body.get("achievements") or []:
        if item.get("completed_timestamp"):
            done[str(item.get("id"))] = name_of(item.get("achievement")) or "an achievement"
    return done


def parse_equipment(body):
    """{item id: {"name", "quality", "slot"}} for blue-or-better items currently equipped."""
    if not isinstance(body, dict):
        return None
    out = {}
    for it in body.get("equipped_items") or []:
        quality = ((it.get("quality") or {}).get("type") or "").upper()
        if QUALITY_RANK.get(quality, 0) < QUALITY_RANK["RARE"]:
            continue
        item_id = str((it.get("item") or {}).get("id") or it.get("name"))
        out[item_id] = {
            "name": it.get("name") or name_of(it) or "an item",
            "quality": quality,
            "slot": (it.get("slot") or {}).get("name") or "",
        }
    return out


SKIP_BEST_SLOTS = {"SHIRT", "TABARD", "BODY"}


def parse_best_item(body):
    """The highest item-level piece equipped (ties: better quality), for ding cards."""
    if not isinstance(body, dict):
        return None
    best = None
    for it in body.get("equipped_items") or []:
        slot = ((it.get("slot") or {}).get("type") or "").upper()
        if slot in SKIP_BEST_SLOTS:
            continue
        lvl = (it.get("level") or {}).get("value") if isinstance(it.get("level"), dict) else it.get("level")
        lvl = lvl if isinstance(lvl, int) else 0
        quality = ((it.get("quality") or {}).get("type") or "").upper()
        rank = (lvl, QUALITY_RANK.get(quality, 0))
        if best is None or rank > best["_rank"]:
            best = {"_rank": rank, "id": (it.get("item") or {}).get("id"), "name": it.get("name") or name_of(it) or "an item",
                    "ilvl": lvl or None, "quality": quality, "slot": (it.get("slot") or {}).get("name") or ""}
    if best:
        best.pop("_rank")
    return best


EXPLORE = re.compile(r"^Explore (.+)$", re.I)


def parse_last_explored(body):
    """Zone of the most recently completed 'Explore <zone>' achievement. The API has no live location."""
    if not isinstance(body, dict):
        return None
    latest = None
    for item in body.get("achievements") or []:
        ts = item.get("completed_timestamp")
        m = EXPLORE.match(name_of(item.get("achievement")) or "")
        if ts and m and (latest is None or ts > latest[0]):
            latest = (ts, m.group(1).strip())
    return latest[1] if latest else None


def parse_mounts(body):
    """{mount id: name} for mounts the account has collected."""
    if not isinstance(body, dict):
        return None
    out = {}
    for m in body.get("mounts") or []:
        mount = m.get("mount") or {}
        if mount.get("id") is not None:
            out[str(mount["id"])] = name_of(mount) or "a mount"
    return out


BOSS_KILL_STAT = re.compile(r"^(?P<boss>.+?)\s+kills\s*\((?P<instance>.+)\)\s*$", re.IGNORECASE)


def parse_boss_kills(body):
    """
    {statistic id: {"boss", "instance", "count"}} for every boss the character
    has killed at least once, read from the "Boss Kills" statistics
    (e.g. "Bazzalan kills (Ragefire Chasm)"). Forever doesn't fill in the
    dungeon/raid encounter data, but it does keep these kill counts.
    """
    if not isinstance(body, dict):
        return None
    out = {}

    def walk(categories, in_boss_kills=False):
        for cat in categories or []:
            boss_cat = in_boss_kills or "boss kills" in (name_of(cat) or "").lower()
            for stat in cat.get("statistics") or []:
                qty = stat.get("quantity") or 0
                match = BOSS_KILL_STAT.match(name_of(stat) or "")
                if qty > 0 and match and (boss_cat or "kills (" in (name_of(stat) or "").lower()):
                    out[str(stat.get("id"))] = {
                        "boss": match.group("boss").strip(),
                        "instance": match.group("instance").strip(),
                        "count": int(qty),
                    }
            walk(cat.get("sub_categories"), boss_cat)

    walk(body.get("categories"))
    return out


def norm(text):
    return re.sub(r"[^a-z0-9]", "", (text or "").lower())


class Dungeons:
    """Final bosses from dungeons.json: a final-boss kill counts as a dungeon clear."""

    def __init__(self, data=None):
        data = data or {}
        self.final = {}      # normalized final boss name -> dungeon name
        self.unknown = set()  # normalized dungeon names whose final boss isn't known yet
        self.known = set()   # normalized names of every listed dungeon
        for d in data.get("dungeons") or []:
            self.known.add(norm(d["name"]))
            if d.get("final_boss"):
                self.final[norm(d["final_boss"])] = d["name"]
            else:
                self.unknown.add(norm(d["name"]))
        self.ignore = {str(i) for i in data.get("ignore_stat_ids") or []}

    def classify(self, kill):
        """('clear', dungeon) | ('boss', None) to post a boss kill | (None, None) to stay quiet."""
        dungeon = self.final.get(norm(kill["boss"]))
        if dungeon:
            return "clear", dungeon
        instance = norm(kill["instance"])
        if instance in self.unknown or any(instance and (instance in k or k in instance) for k in self.unknown):
            return "boss", None   # new dungeon with an unknown final boss: show every boss
        if instance in self.known or any(instance and (instance in k or k in instance) for k in self.known):
            return None, None     # a known dungeon's earlier boss: not reliable in Forever, skip
        return "boss", None       # raids and anything unlisted


DUNGEONS = Dungeons()


def cleared_dungeons(snap):
    """Names of dungeons this character has cleared (killed the final boss)."""
    out = set()
    for sid, kill in (snap.get("boss_kills") or {}).items():
        kind, dungeon = DUNGEONS.classify(kill)
        if kind == "clear" and sid not in DUNGEONS.ignore:
            out.add(dungeon)
    return sorted(out)


# Statistics the weekly recap compares (Blizzard statistic id -> our name).
RECAP_STATS = {
    "60": "deaths", "98": "quests", "107": "mobs", "108": "critters",
    "1487": "killing_blows", "353": "hearths", "349": "flights",
    "345": "health_potions", "922": "mana_potions", "346": "drinks", "347": "food",
    "1044": "need_rolls", "588": "honorable_kills",
}


def parse_statistics(body):
    """
    ({recap stat name: value}, {boss kills}) from one statistics response.
    Blizzard leaves out statistics that are still zero.
    """
    if not isinstance(body, dict):
        return None, None
    stats = {}

    def walk(categories):
        for cat in categories or []:
            for stat in cat.get("statistics") or []:
                name = RECAP_STATS.get(str(stat.get("id")))
                if name and isinstance(stat.get("quantity"), (int, float)):
                    stats[name] = int(stat["quantity"])
            walk(cat.get("sub_categories"))

    walk(body.get("categories"))
    return stats, parse_boss_kills(body)


def parse_avatar(body):
    """Portrait URL from /character-media (assets key 'avatar', else the old avatar_url)."""
    if not isinstance(body, dict):
        return None
    for a in body.get("assets") or []:
        if a.get("key") == "avatar" and a.get("value"):
            return a["value"]
    return body.get("avatar_url")


# Classic spec -> raid role. Anything not listed is DPS.
TANK_SPECS = {("Warrior", "Protection"), ("Paladin", "Protection"), ("Druid", "Feral Combat"), ("Druid", "Feral"), ("Druid", "Guardian")}
HEAL_SPECS = {("Priest", "Holy"), ("Priest", "Discipline"), ("Paladin", "Holy"), ("Shaman", "Restoration"), ("Druid", "Restoration")}
CLASS_ICON = {"Warrior": "⚔️", "Paladin": "🛡️", "Hunter": "🏹", "Rogue": "🗡️", "Priest": "✨",
              "Shaman": "⚡", "Mage": "🔮", "Warlock": "💀", "Druid": "🐻"}


def raid_role(snap):
    # characters.json "role" (Tank/Healer/DPS) wins over the talent guess: people level as one spec and raid as another.
    fixed = str(snap.get("role") or "").strip().lower()
    if fixed in ("tank", "healer", "heal", "dps"):
        return {"heal": "Healer"}.get(fixed, fixed.capitalize() if fixed != "dps" else "DPS")
    key = (snap.get("class"), snap.get("spec"))
    if key in TANK_SPECS:
        return "Tank"
    if key in HEAL_SPECS:
        return "Healer"
    return "DPS"


def ordinal(n):
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def human_duration(seconds):
    seconds = int(seconds)
    d, rem = divmod(seconds, 86400)
    h, rem = divmod(rem, 3600)
    m = rem // 60
    if d:
        return f"{d}d {h}h"
    if h:
        return f"{h}h {m}m"
    return f"{m}m"


def parse_spec(body):
    """Name of the active talent specialization, e.g. "Protection"."""
    if not isinstance(body, dict):
        return None
    groups = body.get("specialization_groups") or []
    active = [g for g in groups if g.get("is_active")] or groups[:1]
    best, best_pts = None, -1
    for group in active:
        # Each group lists all three talent trees; the spec is the tree with the most points in it,
        # not the first one listed.
        for spec in group.get("specializations") or []:
            name = spec.get("specialization_name") or name_of(spec.get("specialization"))
            pts = spec.get("spent_points")
            if pts is None:
                pts = sum(int((t or {}).get("rank") or (t or {}).get("talent_rank") or 1) for t in spec.get("talents") or [])
            if name and pts > best_pts:
                best, best_pts = name, pts
    if best is None and isinstance(body.get("active_specialization"), dict):
        best = name_of(body["active_specialization"])
    return best


def parse_reputations(body):
    """{faction name: {"tier": n, "name": "Honored"}}. Higher tier = better standing."""
    if not isinstance(body, dict):
        return None
    out = {}
    for r in body.get("reputations") or []:
        faction = name_of(r.get("faction"))
        standing = r.get("standing") or {}
        if faction and isinstance(standing.get("tier"), int):
            out[faction] = {"tier": standing["tier"], "name": standing.get("name") or "",
                            "raw": standing.get("raw") if isinstance(standing.get("raw"), int) else None}
    return out


def fetch_snapshot(c, region, token, namespace, settings):
    """Return the character's current snapshot, or None if Blizzard has no data."""
    for path in candidate_paths(c):
        status, body = api_get(region, path, token, namespace)
        if status in (401, 403):
            raise RuntimeError(
                f"Blizzard refused the request (HTTP {status}) for {path} in "
                f"namespace {namespace}. The namespace may be wrong or not public yet."
            )
        if status != 200 or not isinstance(body, dict):
            continue

        snap = {
            "level": body.get("level"),
            "class": name_of(body.get("character_class")),
            "race": name_of(body.get("race")),
            "xp": body.get("experience") if isinstance(body.get("experience"), int) else 0,
            "last_login": body.get("last_login_timestamp"),
            "ilvl": body.get("average_item_level") or body.get("equipped_item_level"),
        }

        def sub(suffix, parser):
            s, b = api_get(region, f"{path}{suffix}", token, namespace)
            return parser(b) if s == 200 else None

        snap["avatar"] = sub("/character-media", parse_avatar)

        if settings["track_professions"]:
            ps, pb = api_get(region, f"{path}/professions", token, namespace)
            snap["professions"] = parse_professions(pb) if ps == 200 else None
            snap["recipes"] = parse_recipes(pb) if ps == 200 else None
        if settings["track_dungeons"]:
            snap["dungeons"] = sub("/encounters/dungeons", parse_encounters)
        if settings["track_raids"]:
            snap["raids"] = sub("/encounters/raids", parse_encounters)
        if settings["track_achievements"]:
            a_status, a_body = api_get(region, f"{path}/achievements", token, namespace)
            snap["achievements"] = parse_achievements(a_body) if a_status == 200 else None
            snap["last_explored"] = parse_last_explored(a_body) if a_status == 200 else None
        s_status, s_body = api_get(region, f"{path}/achievements/statistics", token, namespace)
        stats, kills = parse_statistics(s_body) if s_status == 200 else (None, None)
        snap["stats"] = stats
        if settings["track_dungeons"] or settings["track_raids"]:
            snap["boss_kills"] = kills
        snap["spec"] = sub("/specializations", parse_spec)
        e_status, e_body = api_get(region, f"{path}/equipment", token, namespace)
        snap["best_item"] = parse_best_item(e_body) if e_status == 200 else None
        if settings["track_gear"]:
            snap["_equipped"] = parse_equipment(e_body) if e_status == 200 else None
        if settings["track_mounts"]:
            snap["_mounts"] = sub("/collections/mounts", parse_mounts)
        if settings["track_reputation"]:
            snap["reputations"] = sub("/reputations", parse_reputations)
        return snap
    return None


# ---------------------------------------------------------------- Changes

def armory_url(c, region="us"):
    """The character's page on Blizzard's WoW: Forever Armory."""
    region = (c.get("region") or region).lower()
    return f"https://worldofwarcraft.blizzard.com/en-us/forever/{region}/armory/character/{char_slug(c)}"


def display_name(c):
    """Full character name, e.g. "Hefe Weizenson"."""
    return " ".join(p for p in (c["name"], c.get("surname")) if p)


DISCORD_OWNER = {}  # Discord user id -> owner name from characters.json, filled in main()


def account_key(c, key):
    """One key per player: the owner name from characters.json, found through their Discord user when the
    character was linked with the bot; else the Discord user; else the character itself."""
    if c.get("discord") and c["discord"] in DISCORD_OWNER:
        return DISCORD_OWNER[c["discord"]].lower()
    if c.get("owner") and not c.get("discord"):
        return c["owner"].lower()
    if c.get("discord"):
        return f"discord:{c['discord']}"
    return key.lower()


def mounts_by_account(characters, state):
    """{account: set of mount ids}, merging every owner key that belongs to the same account."""
    owners = state.get("owners") or {}
    out = {}
    for c, key in characters:
        acc = account_key(c, key)
        for ok in {(c.get("owner") or key).lower(), acc}:
            out.setdefault(acc, set()).update((owners.get(ok) or {}).get("mounts") or {})
    return out


def drop_known_achievements(lines, old, snap, known):
    """Achievements are account-wide: an alt that logs in "earns" everything its other characters already have.
    Drop the lines for the ones another character on the account already showed."""
    had = (old or {}).get("achievements") or {}
    gone = {f"🎖️ {name}" for aid, name in (snap.get("achievements") or {}).items() if aid not in had and aid in known}
    return [l for l in lines if l not in gone]


def linked_name(c, bold=True):
    """The character's name as a link to their Armory page (Discord markdown)."""
    t = f"[{display_name(c)}]({armory_url(c)})"
    return f"**{t}**" if bold else t


def linked_slug(slug, name, bold=True):
    """Armory link from a roster slug, for guild members not in characters.json."""
    t = f"[{name}](https://worldofwarcraft.blizzard.com/en-us/forever/us/armory/character/{slug})"
    return f"**{t}**" if bold else t


def find_changes(key, old, new, settings, group, hype=None):
    """
    Lines describing what changed between two snapshots. `hype`, if given,
    is a list that collects (event, text) for the big moments so the caller
    can post them loud (role ping, gold card) instead of silent.
    """
    lines = []
    hype = hype if hype is not None else []
    max_level = settings["max_level"]
    milestones = set(settings.get("milestone_levels") or [])

    # Levels
    level, old_level = new.get("level") or 0, old.get("level") or 0
    if settings["track_levels"] and level > old_level:
        if level >= max_level > old_level and not group.get("first_to_max"):
            group["first_to_max"] = key
            lines.append(f"First in the guild to **{max_level}**")
            hype.append(("max_level", {"level": max_level, "key": key, "first": True}))
        elif level >= max_level > old_level:
            lines.append(f"Reached **{max_level}**")
            hype.append(("max_level", {"level": max_level, "key": key}))
        else:
            crossed = sorted(m for m in milestones if old_level < m <= level and m < max_level)
            if crossed:
                big = crossed[-1]
                lines.append(f"Reached **{big}**" + (f" (now {level})" if level != big else ""))
                hype.append(("milestone", {"level": big, "key": key}))
            # Ordinary level-ups below the first milestone are not posted; the
            # roster board shows current levels, and the digest stays quiet.

    # Professions
    old_p, new_p = old.get("professions"), new.get("professions")
    if old_p is not None and new_p is not None:
        epic_riding = int(settings.get("epic_riding_skill") or 0)
        for prof, skill in sorted(new_p.items()):
            if prof not in old_p:
                first_riding = int(settings.get("first_riding_skill") or 0)
                if prof.lower() == "riding" and skill >= epic_riding > 0:
                    lines.append(f"Epic riding ({skill})")
                    hype.append(("epic_mount", {"riding": skill}))
                elif prof.lower() == "riding" and first_riding and skill >= first_riding:
                    lines.append(f"Learned riding ({skill})")
                    hype.append(("first_mount", {"riding": skill}))
                else:
                    lines.append(f"📜 Learned **{prof}**")
                continue
            if prof.lower() == "riding" and epic_riding and old_p[prof] < epic_riding <= skill:
                lines.append(f"Epic riding ({skill})")
                hype.append(("epic_mount", {"riding": skill}))
                continue
            first_riding = int(settings.get("first_riding_skill") or 0)
            if prof.lower() == "riding" and first_riding and old_p[prof] < first_riding <= skill:
                lines.append(f"Learned riding ({skill})")
                hype.append(("first_mount", {"riding": skill}))
                continue
            crossed = [m for m in settings["profession_milestones"] if old_p[prof] < m <= skill]
            if crossed:
                lines.append(f"🛠️ **{prof}** reached {max(crossed)} skill")
            # Primary professions only (crafting and gathering): first to 225 in each, and 300 for anyone.
            if prof.lower() not in SECONDARY_PROFS:
                first_cap = int(settings.get("profession_first_skill") or 0)
                max_cap = int(settings.get("profession_max_skill") or 0)
                pf = group.setdefault("prof_first", {})
                if first_cap and old_p[prof] < first_cap <= skill and prof not in pf:
                    pf[prof] = key
                    hype.append(("prof_first", {"prof": prof, "skill": skill, "cap": first_cap, "key": key}))
                if max_cap and old_p[prof] < max_cap <= skill:
                    pm = group.setdefault("prof_max", {})
                    is_first = prof not in pm
                    pm.setdefault(prof, key)
                    hype.append(("prof_max", {"prof": prof, "skill": skill, "cap": max_cap, "key": key, "first": is_first}))

    # Item level
    old_i, new_i = old.get("ilvl") or 0, new.get("ilvl") or 0
    if new_i > old_i:
        crossed = [m for m in (settings.get("ilvl_milestones") or []) if old_i < m <= new_i]
        if crossed:
            lines.append(f"Item level **{max(crossed)}**")

    # Dungeons. Below dungeon_min_level a clear is recorded quietly (no line, no card):
    # low-level clears are routine and would flood #general and #progress.
    quiet_dungeons = level < int(settings.get("dungeon_min_level") or 0)
    old_d, new_d = old.get("dungeons"), new.get("dungeons")
    if old_d is not None and new_d is not None:
        for inst, info in sorted(new_d.items()):
            if info["cleared"] and not (old_d.get(inst) or {}).get("cleared"):
                if quiet_dungeons:
                    hype.append(("clear_quiet", inst))
                    continue
                lines.append(f"🗝️ Cleared **{inst}** for the first time")
                hype.append(("clear", inst))

    # Raids
    old_r, new_r = old.get("raids"), new.get("raids")
    if old_r is not None and new_r is not None:
        for inst, info in sorted(new_r.items()):
            before = old_r.get(inst) or {"cleared": False, "bosses": []}
            if info["cleared"] and not before["cleared"]:
                lines.append(f"🐉 Full clear of **{inst}**!")
                hype.append(("raid_clear", inst))
            else:
                for boss in info["bosses"]:
                    if boss not in before["bosses"]:
                        lines.append(f"⚔️ First kill: **{boss}** ({inst})")
                        hype.append(("boss", f"{boss} ({inst})"))

    # Boss kills, from the boss-kill statistics. A dungeon's final boss posts
    # as a clear; raid bosses (and bosses in new dungeons whose final boss
    # isn't known yet) post as first kills. Mislabeled stats are skipped.
    new_k = new.get("boss_kills")
    if new_k is not None:
        old_k = old.get("boss_kills") or {}
        already = set(cleared_dungeons(old))
        for sid in sorted(new_k, key=lambda k: (new_k[k]["instance"], new_k[k]["boss"])):
            if sid in old_k or sid in DUNGEONS.ignore:
                continue
            kind, dungeon = DUNGEONS.classify(new_k[sid])
            if kind == "clear" and dungeon not in already:
                already.add(dungeon)
                if quiet_dungeons:
                    hype.append(("clear_quiet", dungeon))
                    continue
                lines.append(f"🗝️ Cleared **{dungeon}** for the first time")
                hype.append(("clear", dungeon))
            elif kind == "boss" and quiet_dungeons and new_k[sid]["instance"] not in (new.get("raids") or {}):
                # no line of their own, but they still join a guild-first card for this kill
                hype.append(("boss_quiet", f"{new_k[sid]['boss']} ({new_k[sid]['instance']})"))
                continue
            elif kind == "boss":
                lines.append(f"⚔️ First kill: **{new_k[sid]['boss']}** ({new_k[sid]['instance']})")
                hype.append(("boss", f"{new_k[sid]['boss']} ({new_k[sid]['instance']})"))

    # Reputation: post when a faction reaches a milestone standing (Honored,
    # Revered, Exalted by default). Characters tracked before this feature
    # existed record their current standings quietly.
    old_rep, new_rep = old.get("reputations"), new.get("reputations")
    if old_rep is not None and new_rep is not None:
        wanted = {m.lower() for m in settings["reputation_milestones"]}
        for faction, now in sorted(new_rep.items(), key=lambda kv: (-kv[1]["tier"], kv[0])):
            before = (old_rep.get(faction) or {}).get("tier", 3)  # unseen faction = Neutral
            if now["tier"] > before and now["name"].lower() in wanted:
                icon = "👑" if now["name"].lower() == "exalted" else "🤝"
                lines.append(f"{icon} Reached **{now['name']}** with {faction}")

    # Achievements
    old_a, new_a = old.get("achievements"), new.get("achievements")
    if old_a is not None and new_a is not None:
        for aid, name in sorted(new_a.items(), key=lambda kv: int(kv[0]) if kv[0].isdigit() else 0):
            if aid not in old_a:
                lines.append(f"🎖️ {name}")

    # Gear: every new epic/legendary, and the character's first blue.
    # "gear" in the snapshot is every blue+ item ever seen equipped, so
    # swapping an item off and back on doesn't post it twice.
    old_g, equipped = old.get("gear"), new.get("_equipped")
    if old_g is not None and equipped is not None:
        had_blue = bool(old_g)
        for item_id, it in sorted(equipped.items(), key=lambda kv: -QUALITY_RANK.get(kv[1]["quality"], 0)):
            if item_id in old_g:
                continue
            slot = f" ({it['slot']})" if it["slot"] else ""
            if QUALITY_RANK.get(it["quality"], 0) >= QUALITY_RANK["EPIC"]:
                icon = "🟠" if it["quality"] == "LEGENDARY" else "🟣"
                lines.append(f"{icon} Equipped **{it['name']}**{slot}")
            elif not had_blue:
                lines.append(f"🔵 First blue: **{it['name']}**{slot}")
                had_blue = True

    return lines


def merge_gear(old, new):
    """Fold this run's equipped blue+ items into the character's 'ever seen' list."""
    seen = dict((old or {}).get("gear") or {})
    equipped = new.pop("_equipped", None)
    if equipped is None:
        if old and old.get("gear") is not None:
            new["gear"] = old["gear"]
        return
    for item_id, it in equipped.items():
        seen.setdefault(item_id, {"name": it["name"], "quality": it["quality"]})
    new["gear"] = seen


def keep_baselines(old, new):
    """If a feature failed to load this run, keep last run's data for it."""
    for field in ("professions", "recipes", "dungeons", "raids", "achievements", "boss_kills", "reputations",
                  "stats", "spec", "avatar", "last_login", "ilvl", "level_at", "first_seen"):
        if new.get(field) is None and old and old.get(field) is not None:
            new[field] = old[field]
    # Levels never go down. A lower or missing level is a bad read; keeping the
    # old one stops the next good read from announcing the same ding twice.
    if old and (new.get("level") or 0) < (old.get("level") or 0):
        new["level"] = old["level"]
        new["xp"] = old.get("xp", new.get("xp"))
    return new


def emoji_image_url(snap, settings):
    """Image address of the character's class emoji, e.g. for a card's author icon."""
    code = (settings.get("class_emojis") or {}).get((snap.get("class") or "").lower()) or ""
    match = re.match(r"<a?:\w+:(\d+)>", code)
    return f"https://cdn.discordapp.com/emojis/{match.group(1)}.png" if match else None


def describe_char(c, snap):
    """'Level 41 Night Elf Arms Warrior · Officer'."""
    bits = " ".join(str(x) for x in (snap.get("race"), short_spec(snap.get("class"), snap.get("spec"), raid_role(snap)), snap.get("class")) if x)
    text = f"Level {snap.get('level') or '?'} {bits}".strip()
    if c.get("owner"):
        text += f" · {c['owner']}"
    elif c.get("rank_name"):
        text += f" · {c['rank_name']}"
    return text


def character_embed(c, snap, lines, settings=None, hype=False):
    """Quiet per-character card (used for catch-up posts and the 'now tracked' card)."""
    if len(lines) > 25:  # keep long catch-up posts readable
        lines = lines[:24] + [f"…and {len(lines) - 24} more"]
    author = {"name": display_name(c), "url": armory_url(c)}
    icon = snap.get("avatar") or emoji_image_url(snap, settings or {})
    if icon:
        author["icon_url"] = icon
    return {
        "author": author,
        "description": "\n".join(lines),
        "color": CLASS_COLORS.get(snap.get("class"), DEFAULT_COLOR),
        "footer": {"text": describe_char(c, snap)},
    }


def split_fields(name, lines, limit=1024):
    """Turn a list of lines into one or more embed fields that each stay under Discord's 1,024-char value cap."""
    out, chunk, size = [], [], 0
    for line in lines:
        line = line[:limit]
        if chunk and size + len(line) + 1 > limit:
            out.append(chunk)
            chunk, size = [], 0
        chunk.append(line)
        size += len(line) + 1
    if chunk:
        out.append(chunk)
    return [{"name": name if i == 0 else f"{name} ({i + 1})", "value": "\n".join(c), "inline": False} for i, c in enumerate(out)]


def digest_embeds(items, settings, budget=5000, max_lines=12):
    """
    Everything that is not a milestone, one field per character. Splits into as
    many Progress cards as needed so no card passes Discord's size limits.
    items = [(c, snap, lines)].
    """
    cards, fields, size = [], [], 0
    for c, snap, lines in items:
        icon = CLASS_ICON.get(snap.get("class") or "", "")
        name = f"{icon} {display_name(c)} · {snap.get('level') or '?'}".strip()[:256]
        shown = lines[:max_lines] + ([f"+{len(lines) - max_lines} more"] if len(lines) > max_lines else [])
        value = field_lines(shown)
        if fields and (len(fields) >= 25 or size + len(name) + len(value) > budget):
            cards.append(fields)
            fields, size = [], 0
        fields.append({"name": name, "value": value, "inline": False})
        size += len(name) + len(value)
    if fields:
        cards.append(fields)
    n = sum(len(l) for _, _, l in items)
    stamp = datetime.now(timezone.utc).isoformat()
    out = []
    for i, f in enumerate(cards):
        out.append({
            "title": "Progress" if len(cards) == 1 else f"Progress ({i + 1} of {len(cards)})",
            "color": DEFAULT_COLOR,
            "fields": f,
            "footer": {"text": f"{n} update{'s' if n != 1 else ''} · {len(items)} character{'s' if len(items) != 1 else ''}"},
            "timestamp": stamp,
        })
    return out


WOWHEAD_ITEM = "https://www.wowhead.com/forever/item={id}"

# One line of flavor on every ding card. {name} etc. are filled from the character;
# a line whose fields are missing is skipped. Picked by a seed of character + level,
# so the same ding always gets the same line.
DING_LINES = [
    "Coming for your raid spot.",
    "Still has not read a single quest.",
    "Has died to fall damage more than to mobs. Allegedly.",
    "The innkeeper knows them by name.",
    "Ran past three graveyards to get here.",
    "Logged out in a city like a responsible adult.",
    "Blames lag for everything below level {prev}.",
    "Owes at least one hunter a Wing Clip apology.",
    "Bag space: zero. Gray items: many.",
    "Has strong opinions about need before greed.",
    "Was spotted dancing on a mailbox in {zone}.",
    "Last seen sightseeing in {zone}.",
    "Claims {zone} was on purpose.",
    "The best {prof} this side of the Maelstrom.",
    "Their {prof} skill is the talk of the trade channel.",
    "Swears the {item} was a planned upgrade.",
    "Wearing {item} like it's tier gear.",
    "The {race} {cls} the guild deserves.",
    "Proof that {cls} is the best class. Do not argue.",
    "{level} levels down. Somebody tell the hearthstone.",
    "Hearthed to celebrate. Missed the flight path again.",
    "Already planning the next alt.",
    "Trained every rank of everything. Has zero gold left.",
    "Has been asked to stop pulling extra mobs. Has not stopped.",
]


def ding_line(key, snap):
    level = snap.get("level") or 0
    profs = sorted(((k, v) for k, v in (snap.get("professions") or {}).items() if k.lower() != "riding" and v), key=lambda kv: -kv[1])
    vals = {
        "name": None, "level": level, "prev": max(0, (level // 10) * 10 - 10) or None,
        "zone": snap.get("last_explored"), "prof": profs[0][0].lower() if profs else None,
        "item": (snap.get("best_item") or {}).get("name"), "race": snap.get("race"), "cls": snap.get("class"),
    }
    usable = []
    for line in DING_LINES:
        fields = re.findall(r"{(\w+)}", line)
        if all(vals.get(f) for f in fields):
            usable.append(line.format(**{f: vals[f] for f in fields}))
    if not usable:
        return None
    seed = sum(ord(ch) for ch in f"{key}:{level}")
    return usable[seed % len(usable)]


def ding_fields(snap):
    """Class/spec, best gear (Wowhead link) and last zone explored, when Blizzard has them."""
    out = []
    cls = " ".join(x for x in (snap.get("spec"), snap.get("class")) if x)
    if cls:
        role = snap.get("role")
        out.append({"name": "Class", "value": cls + (f" · plays {role}" if role else ""), "inline": True})
    item = snap.get("best_item") or {}
    if item.get("name"):
        label = item["name"] + (f" ({item['ilvl']})" if item.get("ilvl") else "")
        value = f"[{label}]({WOWHEAD_ITEM.format(id=item['id'])})" if item.get("id") else label
        out.append({"name": "Best gear", "value": value[:1024], "inline": True})
    if snap.get("last_explored"):
        out.append({"name": "Last explored", "value": snap["last_explored"], "inline": True})
    return out


def milestone_embed(c, snap, event, detail, group, state_char, settings, now_ts):
    """
    A single milestone card: Level 40 / Level 60 / First to 60 / Epic Mount.
    Looks like an app notification: portrait, one headline, two facts.
    """
    name = display_name(c)
    link = linked_name(c)
    cls = snap.get("class") or ""
    color = CLASS_COLORS.get(cls, DEFAULT_COLOR)
    fields = []
    badge = None
    if event in ("milestone", "max_level"):
        level = detail["level"]
        order = group.setdefault("milestone_order", {}).setdefault(str(level), [])
        key = detail["key"]
        if key not in order:
            order.append(key)
        place = max(order.index(key) + 1, int(detail.get("ahead") or 0) + 1)
        title = f"Level {level}"
        if detail.get("first") and place == 1:
            title = f"First to {level}"
            color = HYPE_COLOR
            badge = ART_GUILD_FIRST
        elif level >= settings["max_level"]:
            color = HYPE_COLOR
        headline = f"{link} reached level **{level}**."
        fields.append({"name": "Guild", "value": f"{ordinal(place)} to get there", "inline": True})
        # time since the previous milestone we saw; no line when there is none on record
        level_at = state_char.get("level_at") or {}
        prev_levels = sorted(int(k) for k in level_at if int(k) < level)
        since_label, since_ts = None, None
        for pl in reversed(prev_levels):
            if pl in (settings.get("milestone_levels") or []):
                since_label, since_ts = f"since {pl}", level_at[str(pl)]
                break
        if since_ts:
            fields.append({"name": "Time", "value": f"{human_duration(now_ts - since_ts)} {since_label}", "inline": True})
        fields.extend(ding_fields(snap))
        flavor = ding_line(detail["key"], snap)
        if flavor:
            headline += f"\n*{flavor}*"
    elif event == "epic_mount":
        title = "Epic Mount"
        color = HYPE_COLOR
        headline = f"{link} has an epic mount." + (f" {detail['mount']}." if detail.get("mount") else "")
        if detail.get("riding"):
            fields.append({"name": "Riding", "value": str(detail["riding"]), "inline": True})
        fields.append({"name": "Level", "value": str(snap.get("level") or "?"), "inline": True})
    elif event == "first_mount":
        title = "First Mount"
        headline = f"{link} learned to ride."
        order = group.setdefault("milestone_order", {}).setdefault("mount", [])
        key = f"{cls}:{name}"
        if key not in order:
            order.append(key)
        fields.append({"name": "Guild", "value": f"{ordinal(order.index(key) + 1)} to get there", "inline": True})
        fields.append({"name": "Level", "value": str(snap.get("level") or "?"), "inline": True})
    elif event in ("prof_first", "prof_max"):
        prof, cap = detail["prof"], detail["cap"]
        color = HYPE_COLOR
        badge = ART_PROF_BADGE
        if event == "prof_first":
            title = f"First to {cap}: {prof}"
            headline = f"{link} is the first in the guild to reach **{cap} {prof}**."
        else:
            order = group.setdefault("milestone_order", {}).setdefault(f"prof{cap}:{prof}", [])
            if detail["key"] not in order:
                order.append(detail["key"])
            place = order.index(detail["key"]) + 1
            title = f"First to {cap}: {prof}" if detail.get("first") else f"{prof} {cap}"
            headline = f"{link} maxed **{prof}** at **{cap}**."
            if place > 1:
                fields.append({"name": "Guild", "value": f"{ordinal(place)} to max it", "inline": True})
        fields.append({"name": "Skill", "value": str(detail.get("skill") or cap), "inline": True})
        fields.append({"name": "Level", "value": str(snap.get("level") or "?"), "inline": True})
    elif event == "guild_first":
        kind = detail.get("kind", "dungeon")
        title = {"dungeon": "Guild First: Dungeon", "boss": "Guild First: Boss Kill", "raid": "Guild First: Raid Clear"}.get(kind, "Guild First")
        color = HYPE_COLOR
        badge = ART_GUILD_FIRST
        verb = {"dungeon": "cleared", "boss": "killed", "raid": "cleared"}.get(kind, "did")
        names = detail.get("links") or [link]
        who = (", ".join(names[:-1]) + " and " + names[-1]) if len(names) > 1 else names[0]
        headline = f"{who} {'are' if len(names) > 1 else 'is'} the first in the guild recorded to have {verb} **{detail['what']}**."
    else:
        title, headline = "Milestone", f"{link}: {detail}"
    embed = {
        "title": title,
        "description": headline,
        "color": color,
        "fields": fields,
        "footer": {"text": describe_char(c, snap)},
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "url": armory_url(c),
    }
    if badge:
        embed["thumbnail"] = {"url": badge}
        # a shared first names everyone in the headline, so no single portrait on it
        if not (event == "guild_first" and len(detail.get("names") or []) > 1):
            embed["author"] = {"name": name, "url": armory_url(c)}
            if snap.get("avatar"):
                embed["author"]["icon_url"] = snap["avatar"]
    elif snap.get("avatar"):
        embed["thumbnail"] = {"url": snap["avatar"]}
    return embed


# ---------------------------------------------------------------- Roster board

ROSTER_CLASS_ORDER = ["Warrior", "Paladin", "Hunter", "Rogue", "Priest", "Shaman", "Mage", "Warlock", "Druid"]


SECONDARY_PROFS = {"riding", "first aid", "cooking", "fishing"}


def activity_dot(last_login_ms, now_ts):
    """Green: played in the last 2 days. Yellow: last week. Grey: longer or unknown."""
    if not last_login_ms:
        return "⚪"
    age = now_ts - last_login_ms / 1000
    return "🟢" if age < 2 * 86400 else "🟡" if age < 7 * 86400 else "⚫"


def idle_note(last_login_ms, now_ts):
    """'' for anyone seen in the last week, else ' · away 9d'. Only the exceptions get marked."""
    if not last_login_ms:
        return ""
    days = int((now_ts - last_login_ms / 1000) // 86400)
    return f" · away {days}d" if days >= 7 else ""


ROLE_ORDER = [("Tank", "Tanks"), ("Healer", "Healers"), ("DPS", "DPS")]


def build_roster_board(entries, settings, max_level):
    """
    The roster card: one headline line, then Tanks / Healers / DPS, highest
    level first. `entries` is [(character config, snapshot)].
    Edited in place in Discord so #roster always shows the current guild.
    """
    now_ts = time.time()
    levels = [s.get("level") or 0 for _, s in entries]
    total = len(entries)
    capped = sum(1 for l in levels if l >= max_level)
    avg = round(sum(levels) / total) if total else 0
    head = [f"**{total}** {'character' if total == 1 else 'characters'}", f"average level **{avg}**"]
    if capped:
        head.append(f"**{capped}** at {max_level}")

    by_role = {}
    for c, s in entries:
        by_role.setdefault(raid_role(s), []).append((c, s))
    emojis = settings.get("class_emojis") or {}
    fields = []
    for role, label in ROLE_ORDER:
        rows = by_role.get(role)
        if not rows:
            continue
        rows.sort(key=lambda cs: (-(cs[1].get("level") or 0), display_name(cs[0])))
        lines = []
        for c, s in rows:
            cls = s.get("class") or ""
            icon = emojis.get(cls.lower()) or CLASS_ICON.get(cls, "")
            what = " ".join(x for x in (s.get("spec"), cls) if x)
            line = f"{icon} **{s.get('level') or '?'}** [{display_name(c)}]({armory_url(c)})".strip()
            if what:
                line += f" · {what}"
            if c.get("rank_name"):
                line += f" · {c['rank_name']}"
            lines.append(line + idle_note(s.get("last_login"), now_ts))
        fields += split_fields(f"{label} · {len(rows)}", lines)
    return {
        "title": "Roster",
        "description": " · ".join(head),
        "color": ROSTER_COLOR,
        "fields": fields[:25],
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


def build_professions_board(entries, settings):
    """
    Who can make what, as one card: Crafting, Gathering, Secondary.
    One line per profession, highest skill first: icon, profession, then name and skill.
    """
    groups = {"Crafting": {}, "Gathering": {}, "Secondary": {}}
    for c, snap in entries:
        for prof, skill in (snap.get("professions") or {}).items():
            if not skill or skill < 1 or prof.lower() == "riding":
                continue
            group = "Secondary" if prof.lower() in SECONDARY_PROFS else "Gathering" if prof.lower() in GATHERING else "Crafting"
            groups[group].setdefault(prof, []).append((skill, linked_name(c, bold=False)))

    fields = []
    for group, bucket in groups.items():
        lines = []
        for prof in sorted(bucket):
            rows = sorted(bucket[prof], key=lambda r: (-r[0], r[1].lower()))
            cap = 6 if group == "Secondary" else 12
            who = ", ".join(f"{name} **{skill}**" for skill, name in rows[:cap])
            if len(rows) > cap:
                who += f", +{len(rows) - cap} more"
            lines.append(f"{PROF_ICON.get(prof, '')} **{prof}** · {who}".strip())
        if lines:
            fields += split_fields(group, lines)
    return [{
        "title": "Professions",
        "description": "Recipes, mat costs and what sells: open the [AH tracker](https://ah-watcher.jcenno.workers.dev/?tab=craft) and look under **Crafting**.",
        "color": 0x9B59B6,
        "fields": fields[:25] or [{"name": "Nothing yet", "value": "Professions appear here as people learn them.", "inline": False}],
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }]


# ---------------------------------------------------------------- Crew boards (#crew-roster)

ROLE_SPEC = {("Healer", "Druid"): "Restoration", ("Healer", "Shaman"): "Restoration", ("Healer", "Priest"): "Holy",
             ("Healer", "Paladin"): "Holy", ("Tank", "Druid"): "Feral", ("Tank", "Warrior"): "Protection",
             ("Tank", "Paladin"): "Protection"}
NEW_HIRES = "New Hires"


def short_spec(cls, spec, role):
    """Plain spec name for the board: 'Elemental Combat' -> 'Elemental'; a fixed raid role wins over the talent guess."""
    want = ROLE_SPEC.get((role, cls))
    key = (cls, spec)
    if want and not (key in HEAL_SPECS if role == "Healer" else key in TANK_SPECS):
        spec = want
    return {"Elemental Combat": "Elemental", "Shadow Magic": "Shadow", "Feral Combat": "Feral"}.get(spec or "", spec or "")


def guild_ranks(state, guild):
    """{slug: (rank number, rank name)} from the last guild roster."""
    names = {str(k): v for k, v in (guild.get("rank_names") or {}).items()}
    out = {}
    for m in (state.get("roster") or {}).get("members_full") or []:
        if m.get("rank") is not None:
            out[char_slug(m)] = (m["rank"], names.get(str(m["rank"]), ""))
    return out


def build_crews(entries, ranks):
    """
    Group characters by player ("crew"). The main is the highest-level character.
    Crews sort by guild rank, then by their main's level; anyone with no owner goes in New Hires at the end.
    """
    now_ts = time.time()
    crews = {}
    for c, s in entries:
        owner = c.get("owner") or ""
        if c.get("discord") and c["discord"] in DISCORD_OWNER:
            owner = DISCORD_OWNER[c["discord"]]
        # a linked member we have no name for yet is still one player: grouped by their link, named after their main
        crews.setdefault(owner or (("link", c["discord"]) if c.get("discord") else NEW_HIRES), []).append((c, s))
    out = []
    for owner, rows in crews.items():
        rows.sort(key=lambda cs: (-(cs[1].get("level") or 0), display_name(cs[0])))
        best = min((ranks.get(char_slug(c), (99, ""))) for c, _ in rows)
        chars = []
        for c, s in rows:
            role = raid_role(s)
            cls = s.get("class") or ""
            days = int((now_ts - s["last_login"] / 1000) // 86400) if s.get("last_login") else 0
            chars.append({"level": s.get("level"), "name": display_name(c), "cls": cls,
                          "spec": short_spec(cls, s.get("spec"), role),
                          "role": {"Tank": "TANK", "Healer": "HEAL"}.get(role, ""),
                          "away": days if days >= 7 else 0, "url": armory_url(c)})
        if isinstance(owner, tuple):
            owner = chars[0]["name"]
        out.append({"name": owner, "rank": "" if owner == NEW_HIRES else best[1], "sort": (owner == NEW_HIRES, best[0], -(chars[0]["level"] or 0)),
                    "chars": chars})
    out.sort(key=lambda cr: cr["sort"])
    return out


def roster_stats(entries, crews):
    levels = [s.get("level") or 0 for _, s in entries]
    roles = [raid_role(s) for _, s in entries]
    players = sum(1 for cr in crews if cr["name"] != NEW_HIRES) + sum(len(cr["chars"]) for cr in crews if cr["name"] == NEW_HIRES)
    return [(len(entries), "miners"), (players, "players"), (round(sum(levels) / len(levels)) if levels else 0, "avg level"),
            (roles.count("Tank"), "tanks"), (roles.count("Healer"), "healers"), (roles.count("DPS"), "dps")]


def profession_groups(entries):
    groups = {"Crafting": {}, "Gathering": {}, "Secondary": {}}
    for c, snap in entries:
        for prof, skill in (snap.get("professions") or {}).items():
            if not skill or skill < 5 or prof.lower() == "riding":
                continue
            group = "Secondary" if prof.lower() in SECONDARY_PROFS else "Gathering" if prof.lower() in GATHERING else "Crafting"
            groups[group].setdefault(prof, []).append((c["name"], skill))
    out = []
    for g in ("Crafting", "Gathering", "Secondary"):
        profs = [(p, sorted(people, key=lambda r: (-r[1], r[0]))) for p, people in sorted(groups[g].items())]
        out.append((g, profs))
    return out


ROLE_MARK = {"TANK": " 🪖", "HEAL": " 💚"}


def build_crew_board(entries, settings, state, guild):
    """
    The roster card, grouped by player ("crew"): one inline field per crew, main first with its spec,
    alts underneath. Tank and healer marks and an away mark only where they apply.
    """
    crews = build_crews(entries, guild_ranks(state, guild))
    stats = dict((label, val) for val, label in roster_stats(entries, crews))
    emojis = settings.get("class_emojis") or {}

    def render(link_alts, link_mains):
        fields = []
        spaced = len(crews) <= 16  # spacers count toward Discord's 25 fields, so a big guild goes without them
        for cr in crews[:25]:
            lines = []
            many = cr["name"] == NEW_HIRES and len(cr["chars"]) > 6
            for j, ch in enumerate(cr["chars"]):
                icon = emojis.get(ch["cls"].lower()) or CLASS_ICON.get(ch["cls"], "")
                mark = ROLE_MARK.get(ch["role"], "") + (" 💤" if ch["away"] else "")
                linked = not many and (link_mains if j == 0 else link_alts)
                who = f"[{ch['name']}]({ch['url']})" if linked else ch["name"]
                if j == 0 and not many:
                    lines.append(f"{icon} **{ch['level'] or '?'} {who}**{mark}".strip())
                    lines.append(f"-# {' '.join(p for p in (ch['spec'], ch['cls']) if p)}")
                else:
                    lines.append(f"{icon} {ch['level'] or '?'} {who}{mark}".strip())
            name = f"⛏️ {cr['name']}" + (f" · {cr['rank']}" if cr["rank"] else "")
            if spaced and fields and len([f for f in fields if f["inline"]]) % 2 == 0:
                # Discord packs up to 3 inline fields per row; a blank full-width field after every pair keeps it
                # to 2 wider columns, so names and marks stay on one line
                fields.append({"name": "\u200b", "value": "\u200b", "inline": False})
            fields.append({"name": name[:256], "value": field_lines(lines), "inline": True})
        return fields

    # Discord allows 6,000 characters in a card. A growing guild loses the Armory links on alts first, then on mains.
    for links in ((True, True), (False, True), (False, False)):
        fields = render(*links)
        if sum(len(f["name"]) + len(f["value"]) for f in fields) <= 5400:
            break
    desc = (f"**{stats['miners']}** miners · **{stats['players']}** players · average level **{stats['avg level']}**\n"
            f"🪖 **{stats['tanks']}** tanks · 💚 **{stats['healers']}** healers · ⚔️ **{stats['dps']}** dps")
    return {
        "title": "📋 Crew Roster",
        "description": desc,
        "color": ROSTER_COLOR,
        "fields": fields[:25],
        "footer": {"text": "Main first, alts below · 🪖 tank · 💚 healer · 💤 away a week or more" + (f" · +{len(crews) - 25} more crews" if len(crews) > 25 else "")},
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


def build_workshop_board(entries, settings):
    """Who can make what: one line per profession, first names and skill, highest first."""
    caps = {"Crafting": 5, "Gathering": 5, "Secondary": 3}
    fields = []
    for group, profs in profession_groups(entries):
        lines = []
        for prof, people in profs:
            cap = caps[group]
            who = " · ".join(f"{n} **{sk}**" for n, sk in people[:cap])
            if len(people) > cap:
                who += f" · +{len(people) - cap}"
            lines.append(f"{PROF_ICON.get(prof, '')} {prof}: {who}".strip())
        if lines:
            fields += split_fields({"Crafting": "⚒️ Crafting", "Gathering": "⛏️ Gathering", "Secondary": "🍖 Secondary"}[group], lines)
    return {
        "title": "⚒️ Workshop",
        "description": "-# Recipes, mat costs and what sells: [AH tracker](https://ah-watcher.jcenno.workers.dev/?tab=craft), under **Crafting**.",
        "color": 0x9B59B6,
        "fields": fields[:25] or [{"name": "Nothing yet", "value": "Professions appear here as people learn them.", "inline": False}],
        "footer": {"text": "Highest skill first"},
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


def multipart(payload, file):
    """A Discord webhook body with one attached file (payload_json plus files[0])."""
    import uuid
    b = uuid.uuid4().hex
    name, data = file
    parts = [
        f"--{b}\r\nContent-Disposition: form-data; name=\"payload_json\"\r\nContent-Type: application/json\r\n\r\n".encode()
        + json.dumps(payload).encode() + b"\r\n",
        f"--{b}\r\nContent-Disposition: form-data; name=\"files[0]\"; filename=\"{name}\"\r\nContent-Type: image/png\r\n\r\n".encode()
        + data + b"\r\n",
        f"--{b}--\r\n".encode(),
    ]
    return {"Content-Type": f"multipart/form-data; boundary={b}"}, b"".join(parts)


def upsert_roster_board(webhook, embeds_list, state):
    """
    One Discord message per board card (Roster, Crafting, Gathering, Secondary),
    each edited in place, so a growing guild never trips the 6,000-character
    per-message cap. Message ids are kept in order; the first one is the
    original board message, so a pin on it survives.
    """
    base = webhook.split("?")[0]
    roster_state = state.setdefault("roster", {})
    ids = list(roster_state.get("message_ids") or ([roster_state["message_id"]] if roster_state.get("message_id") else []))
    new_ids = []
    hashes = list(roster_state.get("hashes") or [])
    new_hashes = []
    for i, card in enumerate(embeds_list):
        # a card is either one embed (text board) or {"embeds": [...], "file": (name, png)} (picture board)
        if "embeds" in card:
            embeds, file = [fit_embed(e) for e in card["embeds"]], card.get("file")
        else:
            embeds, file = [fit_embed(card)], None
        payload = {"embeds": embeds, "allowed_mentions": {"parse": []}}
        stamp = hashlib.sha1(json.dumps([{k: v for k, v in e.items() if k != "timestamp"} for e in embeds], sort_keys=True).encode()
                             + (file[1] if file else b"")).hexdigest()
        new_hashes.append(stamp)
        msg_id = ids[i] if i < len(ids) else None
        if msg_id and i < len(hashes) and hashes[i] == stamp:
            new_ids.append(msg_id)  # nothing changed: leave the message alone
            continue
        if msg_id:
            edit = {**payload, "attachments": []} if file else payload
            headers, data = multipart(edit, file) if file else ({"Content-Type": "application/json"}, json.dumps(edit).encode())
            status, _ = http("PATCH", f"{base}/messages/{msg_id}", headers, data)
            if status in (200, 204):
                new_ids.append(msg_id)
                continue
            if status != 404:  # Discord hiccup: the message is still there, so try again next run instead of posting a second one
                roster_state["message_ids"] = new_ids + ids[len(new_ids):]  # keep a replacement card posted just before this one
                raise RuntimeError(f"Roster board edit failed (HTTP {status})")
            print(f"[info] board message {msg_id} is gone; posting a new one")
        post = {"username": "The Canary", "avatar_url": CANARY_AVATAR, "flags": 4096, **payload}
        headers, data = multipart(post, file) if file else ({"Content-Type": "application/json"}, json.dumps(post).encode())
        status, body = http("POST", f"{base}?wait=true", headers, data)
        if status not in (200, 204) or not isinstance(body, dict):
            roster_state["message_ids"] = new_ids + ids[len(new_ids):]
            raise RuntimeError(f"Roster board post failed (HTTP {status}): {body}")
        new_ids.append(body.get("id"))
    for old in ids[len(embeds_list):]:  # fewer cards than before: remove the leftovers
        http("DELETE", f"{base}/messages/{old}", {}, None)
    roster_state["message_ids"] = new_ids
    roster_state["hashes"] = new_hashes
    roster_state.pop("message_id", None)
    return new_ids


# ---------------------------------------------------------------- Weekly recap

def local_zone(settings):
    try:
        from zoneinfo import ZoneInfo
        return ZoneInfo(settings["timezone"])
    except Exception:
        print(f"[warn] timezone {settings.get('timezone')!r} not found; using UTC")
        return timezone.utc


def last_recap_time(now, settings):
    """The most recent recap moment (e.g. last Sunday 7 pm local) at or before now."""
    zone = local_zone(settings)
    local = now.astimezone(zone)
    target_day = DAYS.index(settings["recap_day"].strip().lower())
    days_back = (local.weekday() - target_day) % 7
    moment = (local - timedelta(days=days_back)).replace(
        hour=int(settings["recap_hour"]), minute=0, second=0, microsecond=0)
    if moment > local:
        moment -= timedelta(days=7)
    return moment


def first_post_time(since, settings):
    """Unix time a held guild-first card posts: the first post_hour (local) at least min_wait after since."""
    zone = local_zone(settings)
    earliest = datetime.fromtimestamp(since + 3600 * float(settings.get("guild_first_min_wait_hours") or 0), zone)
    moment = earliest.replace(hour=int(settings.get("guild_first_post_hour") or 9), minute=0, second=0, microsecond=0)
    if moment < earliest:
        moment += timedelta(days=1)
    return int(moment.timestamp())


def recap_summary(snap):
    """The numbers a weekly recap compares, saved as last week's baseline."""
    kills = {}
    for sid, kill in (snap.get("boss_kills") or {}).items():
        if sid in DUNGEONS.ignore:
            continue
        kind, dungeon = DUNGEONS.classify(kill)
        if kind == "clear":
            kills[dungeon] = kills.get(dungeon, 0) + int(kill.get("count") or 0)
    return {
        "level": snap.get("level") or 0,
        "xp": snap.get("xp") or 0,
        "stats": dict(snap.get("stats") or {}),
        "professions": dict(snap.get("professions") or {}),
        "clears": kills,
        "epics": sorted(k for k, v in (snap.get("gear") or {}).items()
                        if QUALITY_RANK.get(v.get("quality"), 0) >= QUALITY_RANK["EPIC"]),
        "rep": {f: r.get("raw") or 0 for f, r in (snap.get("reputations") or {}).items()},
        "achievements": len(snap.get("achievements") or {}),
    }


# Where each part of a baseline comes from in a profile.
BASELINE_PARTS = {"stats": "stats", "professions": "professions", "clears": "boss_kills", "rep": "reputations", "achievements": "achievements"}


def first_baseline(snap):
    """Baseline for a character seen for the first time; notes the parts Blizzard has not answered for yet."""
    base = recap_summary(snap)
    missing = [part for part, src in BASELINE_PARTS.items() if snap.get(src) is None]
    if missing:
        base["partial"] = missing
    return base


def fill_partial_baselines(state):
    """A part that was missing at first sight counts from when it first shows up, so a newcomer's lifetime
    totals never look like this week's gains. Runs before the recap is built."""
    for key, base in (state.get("weekly", {}).get("baseline") or {}).items():
        snap = (state.get("characters") or {}).get(key)
        if not base or not base.get("partial") or not snap:
            continue
        whole = recap_summary(snap)
        for part in list(base["partial"]):
            if snap.get(BASELINE_PARTS[part]) is not None:
                base[part] = whole[part]
                base["partial"].remove(part)
        if not base["partial"]:
            base.pop("partial")


NEW_CHARACTER_MAX_LEVEL = 12

LAUNCH_BASELINE = {"level": 1, "xp": 0, "stats": {}, "professions": {}, "clears": {},
                   "epics": [], "rep": {}, "achievements": 0}

# Rotating awards: (key, title, unit, how to compute the week's number from now/base summaries)
AWARDS = [
    ("killing_blows", "🗡️ Most Dangerous", ("killing blow", "killing blows"), None),
    ("crafter", "⚒️ Master Crafter", ("profession skill", "profession skill"), None),
    ("hearths", "🏠 Homebody", ("hearth", "hearths"), None),
    ("potions", "🧪 Potion Addict", ("potion", "potions"), None),
    ("need_rolls", "🎲 Need-Roll Ninja", ("need roll", "need rolls"), None),
    ("flights", "✈️ Frequent Flyer", ("flight", "flights"), None),
    ("snacks", "🍖 Snack Break", ("food & drink", "food & drinks"), None),
    ("critters", "🐿️ Critter Menace", ("critter", "critters"), None),
    ("honorable_kills", "⚔️ Gladiator", ("honorable kill", "honorable kills"), None),
    ("rep", "🤝 Diplomat", ("reputation", "reputation"), None),
    ("achievements", "🎖️ Achiever", ("achievement", "achievements"), None),
    ("clears", "🏰 Dungeon Crawler", ("dungeon clear", "dungeon clears"), None),
]


def week_numbers(now_s, base):
    """Everything this character did this week, as {name: amount}."""
    def stat(name):
        return max(0, (now_s["stats"].get(name) or 0) - (base["stats"].get(name) or 0))
    prof_gains = {p: v - (base["professions"].get(p) or 0) for p, v in now_s["professions"].items()}
    clears = {d: n - (base["clears"].get(d) or 0) for d, n in now_s["clears"].items()}
    out = {name: stat(name) for name in RECAP_STATS.values()}
    out.update({
        "levels": max(0, now_s["level"] - base["level"]),
        "potions": stat("health_potions") + stat("mana_potions"),
        "snacks": stat("food") + stat("drinks"),
        "crafter": sum(g for g in prof_gains.values() if g > 0),
        "rep": sum(max(0, raw - (base["rep"].get(f) or 0)) for f, raw in now_s["rep"].items()),
        "achievements": max(0, now_s["achievements"] - base["achievements"]),
        "clears": sum(n for n in clears.values() if n > 0),
        "_prof_gains": {p: g for p, g in prof_gains.items() if g > 0},
        "_clears": {d: n for d, n in clears.items() if n > 0},
        "_new_epics": [e for e in now_s["epics"] if e not in set(base["epics"])],
    })
    return out


def emoji_for(snap, settings):
    code = (settings.get("class_emojis") or {}).get((snap.get("class") or "").lower())
    return f"{code} " if code else ""


def field_lines(rows, limit=1024):
    """Join lines for an embed field, dropping whole lines (with a +N more note) instead of cutting one in half."""
    out, used = [], 0
    for i, r in enumerate(rows):
        more = f"\n+{len(rows) - i} more"
        if used + len(r) + 1 + len(more) > limit and i < len(rows) - 1 or used + len(r) + 1 > limit:
            out.append(more.strip())
            break
        out.append(r)
        used += len(r) + 1
    return "\n".join(out)


def group_runs(log, window=6 * 3600, party=5):
    """Count group runs from the clear log: the same dungeon finished by up to five different characters is one
    run. The Armory updates a character when they log out, so one group can show up hours apart in an evening."""
    runs = []
    for ts, d, key, n in sorted(log or []):
        for _ in range(int(n or 1)):
            r = next((r for r in runs if r["d"] == d and ts - r["t"] <= window and key not in r["who"] and len(r["who"]) < party), None)
            if r:
                r["who"].add(key)
            else:
                runs.append({"d": d, "t": ts, "who": {key}})
    return runs


def level_bar(level, cap, width=10):
    full = int(width * min(level, cap) / cap)
    return "▰" * full + "▱" * (width - full)


def versus_last_week(now, last):
    """'+4 levels · +200 quests' against last week's totals; only what went up or down, never a zero."""
    out = []
    for key, word in (("levels", "levels"), ("dungeons", "dungeons"), ("mobs", "mobs"), ("quests", "quests"), ("deaths", "deaths")):
        if key in (last or {}) and now.get(key) is not None and now[key] != last[key]:
            out.append(f"{now[key] - last[key]:+,} {word}")
    return " · ".join(out)


def hidden_all_time(characters, state, floor=2000):
    """Small print under "Hardest to kill": all-time mobs per death, blacked out until clicked. Characters under
    `floor` mobs are left out; a level 13 with one death would top the list."""
    rows = []
    for c, key in characters:
        st = (state["characters"].get(key) or {}).get("stats") or {}
        mobs, deaths = st.get("mobs") or 0, st.get("deaths") or 0
        if mobs >= floor:
            rows.append((mobs / max(deaths, 1), display_name(c), mobs, deaths))
    rows.sort(reverse=True)
    if not rows:
        return ""
    return "\n-# ||all time, mobs per death: " + " · ".join(f"{name.split()[0]} {rate:.0f}" for rate, name, _, _ in rows[:3]) + "||"


def build_recap(characters, state, settings, week_end, launch_week, guild_news=None):
    """The weekly recap as a list of Discord embeds, or None if nobody played."""
    weekly = state.setdefault("weekly", {})
    baseline = weekly.setdefault("baseline", {})
    max_level = settings["max_level"]

    active = []  # (name, icon, snap, now_s, week)
    accounts = {}  # account -> [week numbers of its characters]
    for c, key in characters:
        snap = state["characters"].get(key)
        if not snap:
            continue
        now_s = recap_summary(snap)
        base = LAUNCH_BASELINE if launch_week else {**LAUNCH_BASELINE, **(baseline.get(key) or now_s)}
        week = week_numbers(now_s, base)
        played = (week["levels"] or now_s["xp"] != base.get("xp", now_s["xp"]) or week["mobs"]
                  or week["quests"] or week["deaths"] or week["crafter"] or week["clears"])
        if played:
            active.append((display_name(c), emoji_for(snap, settings), snap, now_s, week, armory_url(c)))
            accounts.setdefault(account_key(c, key), []).append(week)
    if not active:
        return None
    # Achievements are account-wide, so they count once: for the account's most played character this week.
    for weeks in accounts.values():
        weeks.sort(key=lambda w: -(w["quests"] * 10 + w["mobs"]))
        for w in weeks[1:]:
            w["achievements"] = 0

    def who(a):  # class icon + name (scoreboard, awards)
        return f"{a[1]}{a[0]}"

    # 1. Headline + leaderboard
    total = lambda k: sum(a[4][k] for a in active)
    plural = lambda n, word: f"{n:,} {word}{'' if n == 1 else 's'}"
    # Mounts earned: new mounts on accounts we already knew at the start of the week. A newly tracked
    # account brings its whole collection (edition bonus mounts included), which is not earned this week.
    bonus = {str(m) for m in (settings.get("bonus_mounts") or [])}
    base_m = weekly.get("mounts_base")
    mounts_gained = 0
    if isinstance(base_m, dict):
        for acc, ids in mounts_by_account(characters, state).items():
            if acc in base_m:
                mounts_gained += len({i for i in ids if i not in bonus} - set(base_m[acc]))
    log = weekly.get("clear_log")
    runs = None
    if log:
        runs = len(group_runs(log))
        cleared = f"ran **{plural(runs, 'dungeon')}**"
    else:
        cleared = f"cleared **{plural(total('clears'), 'dungeon')}**"
    headline = (f"The guild gained **{plural(total('levels'), 'level')}**, {cleared}, "
                f"earned **{plural(mounts_gained, 'mount')}**, killed **{plural(total('mobs'), 'mob')}**, "
                f"finished **{plural(total('quests'), 'quest')}**, and died **{plural(total('deaths'), 'time')}**.")
    totals = {"levels": total("levels"), "mobs": total("mobs"), "quests": total("quests"), "deaths": total("deaths")}
    if runs is not None:
        totals["dungeons"] = runs
    weekly["pending_totals"] = totals
    versus = versus_last_week(totals, weekly.get("last_totals"))
    if versus:
        headline += f"\n📈 **Against last week:** {versus}"
    first_day, last_day = (week_end - timedelta(days=6)).date().isoformat(), week_end.date().isoformat()
    news = [n["text"] for n in guild_news or [] if n.get("text") and first_day <= str(n.get("date")) <= last_day]
    if news:
        headline += "\n\n**📣 Company News**\n" + "\n".join(news)
    leveling = [a for a in active if a[3]["level"] < max_level or a[4]["levels"] > 0]
    capped = [a for a in active if a not in leveling]
    leveling.sort(key=lambda a: (-a[4]["levels"], -a[3]["level"], -a[3]["xp"]))
    medals = ["🥇", "🥈", "🥉"]
    lines = []
    for i, a in enumerate(leveling[:15]):
        mark = medals[i] if i < 3 else f"`{i + 1}.`"
        spec = " ".join(x for x in (short_spec(a[2].get("class"), a[2].get("spec"), raid_role(a[2])), a[2].get("class")) if x)
        gain = f" **+{a[4]['levels']}**" if a[4]["levels"] else ""
        lines.append(f"{mark} {a[1]}**[{a[0]}]({a[5]})** Lv {a[3]['level']}{gain}" + (f" · {spec}" if spec else ""))
    if len(leveling) > 15:
        lines.append(f"…and {len(leveling) - 15} more")
    if capped:
        shown = " · ".join(f"{a[1]}[{a[0]}]({a[5]})" for a in capped[:15]) + (f" · +{len(capped) - 15} more" if len(capped) > 15 else "")
        lines.append(f"⭐ **At {max_level}:** {shown}")
    week_start = week_end - timedelta(days=6)
    embeds = [{
        "title": f"📅 Weekly Recap · {week_start.strftime('%b %-d')} to {week_end.strftime('%b %-d')}",
        "description": f"{headline}\n\n**🏆 Leaderboard**\n" + "\n".join(lines),
        "color": RECAP_COLOR,
    }]

    # Race to the cap: the five closest characters still leveling.
    racers = sorted((a for a in active if 40 <= a[3]["level"] < max_level), key=lambda a: (-a[3]["level"], -a[3]["xp"]))[:5]
    if racers:
        embeds.append({"title": f"🏁 Race to {max_level}", "color": 0x2ECC71, "description": "\n".join(
            f"`{a[3]['level']}` {level_bar(a[3]['level'], max_level)} [{a[0]}]({a[5]}) · {max_level - a[3]['level']} to go"
            for a in racers)})

    # 2. Highlights
    fields = []
    marks = {}
    for a in active:
        before = a[3]["level"] - a[4]["levels"]
        for m in settings.get("milestone_levels") or []:
            if before < m <= a[3]["level"]:
                marks.setdefault(m, []).append(f"[{a[0]}]({a[5]})")
    if marks:
        fields.append({"name": "🎉 Milestones this week", "inline": False, "value": field_lines(
            [f"**Level {m}** · " + ", ".join(marks[m]) for m in sorted(marks, reverse=True)])})
    if weekly.get("guild_firsts"):
        fields.append({"name": "🥇 Guild firsts this week", "inline": False, "value": field_lines(
            [f"**{f['what']}** · {', '.join(f['names'])}" for f in weekly["guild_firsts"]])})
    by_dungeon = {}
    for a in active:
        for d, n in a[4]["_clears"].items():
            by_dungeon.setdefault(d, []).append((a, n))
    if by_dungeon:
        order = sorted(by_dungeon, key=lambda d: (-sum(n for _, n in by_dungeon[d]), d))
        rows = [f"**{d}** · " + ", ".join(a[0] + (f" ×{n}" if n > 1 else "")
                                          for a, n in sorted(by_dungeon[d], key=lambda x: -x[1]))
                for d in order[:6]]
        if len(order) > 6:
            rows.append(f"+{len(order) - 6} more dungeons")
        fields += split_fields("🗝️ Dungeons this week", rows)
    epics = [(a, a[2]["gear"][e]["name"]) for a in active for e in a[4]["_new_epics"] if e in (a[2].get("gear") or {})]
    if epics:
        fields.append({"name": "🟣 Epics this week",
                       "value": field_lines([f"**{name}** · [{a[0]}]({a[5]})" for a, name in epics[:8]]), "inline": False})
    prof_rows = []
    for a in sorted(active, key=lambda a: -a[4]["crafter"]):
        gains = sorted(a[4]["_prof_gains"].items(), key=lambda kv: -kv[1])[:3]
        if gains:
            prof_rows.append(f"**[{a[0]}]({a[5]})**: " + " · ".join(
                f"{p} {a[3]['professions'][p]} **+{g}**" for p, g in gains))
    if prof_rows:
        fields += split_fields("🛠️ Professions this week", prof_rows[:10])
    if fields:
        embeds.append({"title": "✨ Highlights", "color": 0x3498DB, "fields": fields})

    # 3. Scoreboard: top 3 for mobs, quests, deaths
    score_fields = []
    for key, title in (("mobs", "⚔️ Mobs killed"), ("quests", "📜 Quests completed"), ("deaths", "💀 Deaths")):
        ranked = sorted((a for a in active if a[4][key] > 0), key=lambda a: -a[4][key])[:3]
        if ranked:
            score_fields.append({"name": title, "inline": False, "value": "\n".join(
                f"{medals[i]} {who(a)} · **{a[4][key]:,}**" for i, a in enumerate(ranked))})
    tough = [a for a in active if a[4]["mobs"] >= 500]
    if tough:
        a = max(tough, key=lambda a: (a[4]["deaths"] == 0, a[4]["mobs"] / max(a[4]["deaths"], 1)))
        score_fields.append({"name": "🪨 Hardest to kill", "inline": False,
                             "value": f"{who(a)} · **{a[4]['mobs']:,}** mobs, **{plural(a[4]['deaths'], 'death')}**"
                                      + hidden_all_time(characters, state)})
    if score_fields:
        embeds.append({"title": "📊 Scoreboard", "color": 0xE67E22, "fields": score_fields})

    # 4. Awards: the six most lopsided, skipping ties, zeros and last week's picks.
    # Only when at least two characters played; one player winning everything isn't fun.
    last_awards = set(weekly.get("last_awards") or [])
    candidates = []
    for key, title, unit, _ in (AWARDS if len(active) > 1 else []):
        ranked = sorted(active, key=lambda a: -a[4][key])
        top = ranked[0][4][key]
        second = ranked[1][4][key] if len(ranked) > 1 else 0
        if top <= 0 or top == second or (key == "rep" and launch_week):
            continue
        margin = (top - second) / top
        candidates.append((margin - (0.5 if key in last_awards else 0), key, title, unit, ranked[0], top))
    candidates.sort(key=lambda x: -x[0])
    picks = candidates[:6]
    if picks:
        embeds.append({"title": "🏅 Awards", "color": 0x9B59B6, "fields": [
            {"name": title, "value": f"{who(winner)}\n{top:,} {unit[0] if top == 1 else unit[1]}", "inline": True}
            for _, _, title, unit, winner, top in picks]})
    weekly["pending_awards"] = [p[1] for p in picks]

    if launch_week:
        embeds[-1]["footer"] = {"text": "Launch week · counted from level 1"}
    return embeds


def reset_recap_baseline(characters, state, when):
    weekly = state.setdefault("weekly", {})
    weekly["baseline"] = {key: recap_summary(state["characters"][key])
                          for _, key in characters if key in state["characters"]}
    weekly["last_recap"] = when.astimezone(timezone.utc).isoformat()
    weekly["recaps_posted"] = (weekly.get("recaps_posted") or 0) + 1
    weekly["last_awards"] = weekly.pop("pending_awards", [])
    weekly["mounts_base"] = {a: sorted(ids) for a, ids in mounts_by_account(characters, state).items()}
    weekly["clear_log"] = []
    weekly["guild_firsts"] = []
    if weekly.get("pending_totals"):
        weekly["last_totals"] = weekly.pop("pending_totals")


def build_inactive_report(characters, state, settings):
    """
    Officers-only list of characters not seen in `inactive_days`, with the
    last-login date. None when everyone is active or no login data exists.
    """
    days = int(settings.get("inactive_days") or 7)
    cutoff = time.time() - days * 86400
    rows, unknown = [], 0
    newest = {}  # an idle alt is not news while its player is around on another character
    for c, key in characters:
        acc = account_key(c, key)
        newest[acc] = max(newest.get(acc, 0), (state["characters"].get(key) or {}).get("last_login") or 0)
    for c, key in characters:
        snap = state["characters"].get(key)
        if not snap or newest[account_key(c, key)] / 1000 >= cutoff:
            continue
        ll = snap.get("last_login")
        if not ll:
            unknown += 1
            continue
        if ll / 1000 < cutoff:
            ago = int((time.time() - ll / 1000) // 86400)
            rows.append((ago, f"{linked_name(c)} · Lv {snap.get('level') or '?'} {snap.get('class') or ''} · {ago}d"))
    if not rows:
        return None
    rows.sort(key=lambda r: -r[0])
    return {
        "title": f"Quiet for {days}+ days",
        "description": "\n".join(r[1] for r in rows[:30]) + (f"\n…and {len(rows) - 30} more" if len(rows) > 30 else ""),
        "color": 0x95A5A6,
        "footer": {"text": "Officers only · based on last login · posted with the weekly recap"},
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


# ---------------------------------------------------------------- Discord

class DiscordRejected(RuntimeError):
    """Discord refused the message outright (4xx other than 429). Retrying the same payload will never work."""


def post_to_discord(webhook, embeds, content=None, ping_role=None, on_sent=None):
    """
    on_sent(n) is called after each message Discord accepted, with the number of cards in it, so a run
    that fails halfway can resume after the last card that went out.
    Post embeds through the webhook. Silent by default. With ping_role set,
    the first message mentions that role (and only that role) and is not
    silent, so a big ding reaches phones.
    """
    # Discord folds embeds that share a url into one card (the second only adds its image),
    # so two cards for the same character would show as one. Keep each url unique.
    seen_urls, fixed = {}, []
    for e in embeds:
        u = e.get("url")
        if u:
            n = seen_urls.get(u, 0)
            seen_urls[u] = n + 1
            if n:
                e = {**e, "url": f"{u}#{n + 1}"}
        fixed.append(e)
    embeds = fixed
    # Discord allows 10 embeds and 6,000 characters of embed text per message.
    def esize(e):
        return (len(e.get("title") or "") + len(e.get("description") or "") + len((e.get("footer") or {}).get("text") or "")
                + len((e.get("author") or {}).get("name") or "") + sum(len(f.get("name") or "") + len(f.get("value") or "") for f in e.get("fields") or []))
    groups, cur, size = [], [], 0
    for e in embeds:
        n = esize(e)
        if cur and (len(cur) == 10 or size + n > 5800):
            groups.append(cur)
            cur, size = [], 0
        cur.append(e)
        size += n
    if cur:
        groups.append(cur)
    for i, group in enumerate(groups):
        payload = {
            "username": "The Canary",
            "avatar_url": CANARY_AVATAR,
            "embeds": group,
            "flags": 4096,                      # @silent: no push/desktop alerts for anyone
            "allowed_mentions": {"parse": []},  # never ping users, roles or @everyone
        }
        if ping_role and i == 0:
            payload["content"] = f"<@&{ping_role}> " + (content or "")
            payload["allowed_mentions"] = {"roles": [str(ping_role)]}
            payload.pop("flags")
        elif content and i == 0:
            payload["content"] = content
        # wait=true: Discord answers once the message exists. Without it a second message can land above the first.
        status, body = http("POST", webhook.split("?")[0] + "?wait=true", {"Content-Type": "application/json"},
                            json.dumps(payload).encode())
        if status not in (200, 204):
            if 400 <= status < 500 and status != 429:
                err = DiscordRejected(f"Discord rejected the message (HTTP {status}): {str(body)[:300]}")
                err.status, err.cards = status, len(group)
                raise err
            raise RuntimeError(f"Discord webhook failed (HTTP {status}): {body}")
        if on_sent:
            on_sent(len(group))


def fit_embed(embed, budget=5600):
    """
    Keep one embed under Discord's per-message total (6,000 chars across all
    embed text). Fields are trimmed from the bottom, a line at a time, and get
    a "+N more" tail, so a big roster never produces a 400.
    """
    def size(e):
        n = len(e.get("title") or "") + len(e.get("description") or "") + len((e.get("footer") or {}).get("text") or "")
        for f in e.get("fields") or []:
            n += len(f.get("name") or "") + len(f.get("value") or "")
        return n
    fields = embed.get("fields") or []
    while size(embed) > budget and fields:
        f = fields[-1]
        lines = (f.get("value") or "").split("\n")
        kept = [l for l in lines if not l.startswith("+")]
        already = sum(int(l[1:].split()[0]) for l in lines if l.startswith("+") and l[1:].split()[0].isdigit())
        if len(kept) <= 1:
            fields.pop()
            continue
        dropped = already + 1
        f["value"] = "\n".join(kept[:-1] + [f"+{dropped} more"])
    if size(embed) > budget and embed.get("description"):
        embed["description"] = embed["description"][: max(0, budget - size(embed) + len(embed["description"]))]
    return embed


# ---------------------------------------------------------------- Main

def post_queue_item(item, kind, webhook, staff_hook, news_hook, on_sent=None):
    if kind == "hype":
        post_to_discord(webhook, item["embeds"], ping_role=item.get("ping"), on_sent=on_sent)
    elif kind == "inactive":
        if staff_hook:
            post_to_discord(staff_hook, item["embeds"], on_sent=on_sent)
        else:
            print("[info] DISCORD_STAFF_WEBHOOK_URL not set; skipped the officers-only inactive list.")
    elif kind == "updates":
        # Quiet digest goes to #progress so #roster stays board-only; falls back to #roster, then #general.
        hook = (os.environ.get("DISCORD_PROGRESS_WEBHOOK_URL", "").strip()
                or os.environ.get("DISCORD_ROSTER_WEBHOOK_URL", "").strip() or webhook)
        post_to_discord(hook, item["embeds"], on_sent=on_sent)
    elif kind == "recap":
        post_to_discord(webhook, item["embeds"], on_sent=on_sent)
    elif kind == "news":
        if news_hook:
            post_to_discord(news_hook, item["embeds"], on_sent=on_sent)
    elif kind == "staff":
        if staff_hook:
            post_to_discord(staff_hook, item["embeds"], on_sent=on_sent)


def save_state(state):
    """Write state now. Called after every successful Discord post so a crash
    later in the run can't repeat an announcement on the next run."""
    state["saved_at"] = int(time.time())  # the Worker's /status reads this as "tracker last ran"
    tmp = STATE_PATH.with_suffix(".json.tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2, sort_keys=True, ensure_ascii=False)
        f.write("\n")
    os.replace(tmp, STATE_PATH)  # never leave a half-written state.json behind


def load_json(path, default):
    if path.exists():
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    return default


def load_characters(config):
    """
    Characters can be listed grouped by friend:
      "friends": [{"owner": "Tim", "characters": [{"name": "...", "surname": "..."}]}]
    or as a flat list with an "owner" on each:
      "characters": [{"owner": "Tim", "name": "...", "surname": "..."}]
    Both can be used together.
    """
    chars = []
    for friend in config.get("friends") or []:
        for c in friend.get("characters") or []:
            chars.append({"owner": friend.get("owner") or friend.get("name"), **c})
    chars += config.get("characters") or []
    return [c for c in chars if c.get("name")]


LINKED_URL = "https://guild-bot.jcenno.workers.dev/linked"


def merge_linked(chars, linked):
    """Add characters people linked with the Discord bot that characters.json doesn't list yet."""
    have = {char_slug(c) for c in chars}
    out = list(chars)
    for c in linked or []:
        # The list comes from outside: text only, and a region that is really one of Blizzard's (it becomes part of a web address).
        if not isinstance(c, dict) or not c.get("name") or any(not isinstance(c.get(k) or "", str) for k in ("name", "surname", "owner", "region", "discord")):
            continue
        if (c.get("region") or "us").lower() not in ("us", "eu", "kr", "tw"):
            continue
        entry = {k: c[k] for k in ("name", "surname", "owner", "region", "discord") if c.get(k)}
        if c.get("discord"):  # the same Discord user owns this character in characters.json too
            for ex in out:
                if char_slug(ex) == char_slug(entry) and not ex.get("discord"):
                    ex["discord"] = c["discord"]
        if char_slug(entry) not in have:
            have.add(char_slug(entry))
            out.append(entry)
    return out


def fetch_linked():
    """Characters linked through the Discord bot. Any failure means 'none extra', never a crash."""
    url = os.environ.get("LINKED_URL", LINKED_URL).strip()
    if not url:
        return []
    try:
        # Our own bot answers only a caller that holds the same Blizzard client secret; a code made from it is sent, never the secret.
        code = hmac.new(os.environ.get("BLIZZARD_CLIENT_SECRET", "").strip().encode(), b"guild-bot:linked", hashlib.sha256).hexdigest()
        status, body = http("GET", url, {"x-guild-code": code})
    except Exception as err:
        print(f"[warn] linked characters: {err}")
        return []
    if status != 200 or not isinstance(body, list):
        print(f"[warn] linked characters: HTTP {status}")
        return []
    return body


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--dry-run", action="store_true", help="print messages instead of posting; save nothing")
    parser.add_argument("--test-webhook", action="store_true", help="send a test message to Discord and exit")
    parser.add_argument("--recap-now", action="store_true", help="also post the weekly recap on this run")
    parser.add_argument("--preview-ding", action="store_true",
                        help="post a sample ding card per character (live data) to the officers channel and exit")
    parser.add_argument("--preview-board", action="store_true",
                        help="post the roster and professions cards (saved data) to the officers channel and exit")
    parser.add_argument("--preview-recap", action="store_true", help="post this week's recap so far to the officers channel; saves nothing")
    args = parser.parse_args()

    webhook = os.environ.get("DISCORD_WEBHOOK_URL", "").strip()

    if args.test_webhook:
        if not webhook:
            sys.exit("DISCORD_WEBHOOK_URL is not set.")
        post_to_discord(webhook, [{
            "title": "The Canary connected",
            "description": "Milestones and progress will post here.",
            "color": DEFAULT_COLOR,
        }])
        print("Test message sent.")
        return

    client_id = os.environ.get("BLIZZARD_CLIENT_ID", "").strip()
    client_secret = os.environ.get("BLIZZARD_CLIENT_SECRET", "").strip()
    if not client_id or not client_secret:
        sys.exit("BLIZZARD_CLIENT_ID and BLIZZARD_CLIENT_SECRET must be set.")
    if not webhook and not args.dry_run:
        sys.exit("DISCORD_WEBHOOK_URL must be set (or use --dry-run).")

    config = load_json(CONFIG_PATH, None) or {}
    configured = load_characters(config)
    characters = merge_linked(configured, fetch_linked())
    DISCORD_OWNER.update({c["discord"]: c["owner"] for c in configured if c.get("discord") and c.get("owner")})
    settings = {**DEFAULT_SETTINGS, **config.get("settings", {})}
    guild = {**GUILD_DEFAULTS, **(config.get("guild") or {})}
    global DUNGEONS
    DUNGEONS = Dungeons(load_json(DUNGEONS_PATH, {}))
    default_region = config.get("region", "us").lower()

    state = load_json(STATE_PATH, {"characters": {}, "group": {}})
    state.setdefault("characters", {})
    state.setdefault("group", {})
    owners = state.setdefault("owners", {})
    weekly = state.setdefault("weekly", {})
    weekly.setdefault("baseline", {})

    if args.preview_recap:
        hook = os.environ.get("DISCORD_STAFF_WEBHOOK_URL", "").strip()
        have = {char_slug(c) for c in characters}
        everyone = characters + [m for m in (state.get("roster") or {}).get("members_full") or [] if char_slug(m) not in have]
        pairs = [(c, f"{(c.get('region') or default_region).lower()}:{char_slug(c)}") for c in everyone]
        cards = build_recap(pairs, state, settings, datetime.now(local_zone(settings)), launch_week=False, guild_news=config.get("guild_news"))
        if hook and cards:
            post_to_discord(hook, cards, content="Preview of this week's recap")
        print(f"[info] recap preview: {len(cards or [])} cards")
        return

    if args.preview_board:
        hook = os.environ.get("DISCORD_STAFF_WEBHOOK_URL", "").strip()
        entries = []
        for c in characters:
            key = f"{(c.get('region') or default_region).lower()}:{char_slug(c)}"
            if key in state["characters"]:
                snap = dict(state["characters"][key])
                if c.get("role"):
                    snap["role"] = c["role"]
                entries.append((c, snap))
        cards = [build_crew_board(entries, settings, state, guild), build_workshop_board(entries, settings)]
        if hook and cards:
            post_to_discord(hook, cards)
        print(json.dumps(cards, indent=1, ensure_ascii=False))
        return

    token = get_token(client_id, client_secret)
    embeds, hype_embeds, digest_items, unavailable = [], [], [], []
    held_firsts = state["group"].setdefault("firsts_pending", {})  # "kind|what" -> {kind, what, keys, since}
    hype_events = set(settings.get("hype_events") or [])
    for _k, _s in sorted((state.get("characters") or {}).items()):
        for _p, _v in ((_s or {}).get("professions") or {}).items():
            if _p.lower() in SECONDARY_PROFS:
                continue
            if settings.get("profession_first_skill") and _v >= int(settings["profession_first_skill"]):
                state["group"].setdefault("prof_first", {}).setdefault(_p, _k)
            if settings.get("profession_max_skill") and _v >= int(settings["profession_max_skill"]):
                state["group"].setdefault("prof_max", {}).setdefault(_p, _k)
    firsts_will_post = "guild_first" in hype_events and len(state.get("characters") or {}) >= int(settings.get("guild_first_min_tracked") or 0)
    ping_role = str(settings.get("hype_ping_role_id") or "").strip() or None

    # --- Guild roster: auto-discover members, announce joins and leaves.
    guild_members = fetch_guild_roster(guild, token) if (guild.get("slug") or guild.get("name")) else None
    roster_failed = False
    if guild_members == [] and (state.get("roster") or {}).get("members_full"):
        guild_members = None  # an empty answer for a guild that has members is a hiccup, treated like a failed fetch
    if guild_members is None and (guild.get("slug") or guild.get("name")) and (state.get("roster") or {}).get("members_full"):
        # Blizzard hiccup: reuse last run's member list so boards, digest and recap keep everyone.
        print("[warn] guild roster fetch failed; using the last known member list")
        guild_members = [dict(m) for m in state["roster"]["members_full"]]
        roster_failed = True
    if guild_members is not None:
        rank_names = {str(k): v for k, v in (guild.get("rank_names") or {}).items()}
        for m in guild_members:
            m["rank_name"] = rank_names.get(str(m.get("rank")), "")
        manual = {char_slug(c) for c in characters}
        characters += [m for m in guild_members if char_slug(m) not in manual]
    # Family surnames: every "X Latterday" belongs to the same player, including new alts nobody has added yet.
    surname_owners = {k.lower(): v for k, v in (settings.get("surname_owners") or {}).items()}
    for c in characters:
        if not c.get("owner") and (c.get("surname") or "").lower() in surname_owners:
            c["owner"] = surname_owners[c["surname"].lower()]
    if guild_members is not None:
        roster_state = state.setdefault("roster", {})
        seen_before = roster_state.get("members")  # {slug: display name}
        now_members = {char_slug(m): display_name(m) for m in guild_members}
        if seen_before and not now_members:
            # An empty roster from a guild that had members is an API hiccup,
            # not a mass exodus. Keep last run's roster and say nothing.
            print("[warn] guild roster came back empty; keeping the last known roster")
            guild_members = None
            now_members = seen_before
        if not roster_failed and guild_members is not None:
            roster_state["members_full"] = [{k: v for k, v in m.items() if k != "rank_name"} for m in guild_members]
        if guild_members is not None and not roster_failed and seen_before is not None and settings.get("announce_guild_changes"):
            lines = []
            for slug, name in sorted(now_members.items(), key=lambda kv: kv[1]):
                if slug not in seen_before:
                    lines.append(f"🛡️ {linked_slug(slug, name)} joined the guild")
            for slug, name in sorted(seen_before.items(), key=lambda kv: kv[1]):
                if slug not in now_members:
                    lines.append(f"👋 {linked_slug(slug, name)} left the guild")
            if lines:
                joined = [l for l in lines if l.startswith("🛡️")]
                card = {"title": "Guild roster", "description": field_lines([l.replace("🛡️ ", "").replace("👋 ", "") for l in lines], 4000),
                        "color": ROSTER_COLOR, "timestamp": datetime.now(timezone.utc).isoformat()}
                (hype_embeds if "guild_join" in hype_events and joined else embeds).append(card)
        roster_state["members"] = now_members
        print(f"[info] guild roster: {len(now_members)} members")
    if not characters:
        sys.exit("No characters: set guild.slug in characters.json or list friends/characters.")

    def check(c):
        region = (c.get("region") or default_region).lower()
        namespace = os.environ.get("PROFILE_NAMESPACE") or f"profile-forever-{region}"
        try:
            return fetch_snapshot(c, region, token, namespace, settings), None
        except Exception as err:  # one bad character shouldn't stop the rest
            return None, err

    # Fetch in parallel so a run stays well under a minute; results keep config order.
    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(check, characters))

    if args.preview_ding:
        hook = os.environ.get("DISCORD_STAFF_WEBHOOK_URL", "").strip()
        cards = []
        for c, (snap, err) in zip(characters, results):
            if not snap:
                continue
            if c.get("role"):
                snap["role"] = c["role"]
            key = f"{(c.get('region') or default_region).lower()}:{char_slug(c)}"
            lvl = ((snap.get("level") or 10) // 10) * 10 or 10
            card = milestone_embed(c, {**snap, "level": lvl}, "milestone", {"level": lvl, "key": key}, {}, {}, settings, int(time.time()))
            card["title"] = f"Preview: Level {lvl}"
            cards.append(card)
        if hook and cards:
            post_to_discord(hook, cards)
        print(json.dumps(cards, indent=1, ensure_ascii=False))
        return

    keyed = []
    current_keys = {f"{(c.get('region') or default_region).lower()}:{char_slug(c)}" for c in characters}
    account_achievements = {}  # account -> achievement ids any of its characters already had
    for c in characters:
        k = f"{(c.get('region') or default_region).lower()}:{char_slug(c)}"
        account_achievements.setdefault(account_key(c, k), set()).update(
            (state["characters"].get(k) or {}).get("achievements") or {})
    for c, (snap, err) in zip(characters, results):
        key = f"{(c.get('region') or default_region).lower()}:{char_slug(c)}"
        keyed.append((c, key))
        if err:
            print(f"[warn] {display_name(c)}: {err}")
            continue
        if snap is None:
            unavailable.append(display_name(c))
            continue

        if c.get("role"):
            snap["role"] = c["role"]
        old = state["characters"].get(key)
        lines, hype = [], []
        if old is None:
            lines.append(f"Now tracked at level **{snap.get('level') or '?'}**")
            profs = sorted((snap.get("professions") or {}).items(), key=lambda kv: -kv[1])
            profs = [f"{p} {v}" for p, v in profs if v > 1][:4]
            if profs:
                lines.append(" · ".join(profs))
        else:
            lines = find_changes(key, old, snap, settings, state["group"], hype)
            known_ach = account_achievements.setdefault(account_key(c, key), set())
            lines = drop_known_achievements(lines, old, snap, known_ach)
            known_ach.update(snap.get("achievements") or {})
            # Clear log for the recap: several characters finishing the same dungeon together is one group run.
            try:
                before, after = recap_summary(old)["clears"], recap_summary(snap)["clears"]
                log = state.setdefault("weekly", {}).setdefault("clear_log", [])
                for d, n in after.items():
                    if n > before.get(d, 0):
                        log.append([int(time.time()), d, key, n - before.get(d, 0)])
            except Exception as err:  # never let the log stop a run
                print(f"[warn] clear log: {err}")

        # Mounts are account-wide: track them per friend, so a new mount is
        # posted once (on whichever character saw it first), not once per alt.
        mounts = snap.pop("_mounts", None)
        if mounts is not None:
            owner_key = (c.get("owner") or key).lower()
            known = owners.setdefault(owner_key, {}).get("mounts")
            if known is None or old is None or not (c.get("owner") or c.get("discord")):
                # A character nobody has claimed yet may be an alt on someone else's account: its mounts are that
                # account's mounts, so record them quietly instead of calling them new.
                owners[owner_key]["mounts"] = {**(known or {}), **mounts}
            else:
                epic_marks = [s.lower() for s in (settings.get("epic_mount_names") or [])]
                for mid, mname in sorted(mounts.items(), key=lambda kv: kv[1]):
                    if mid not in known:
                        epic_hit = next((d for ev, d in hype if ev == "epic_mount"), None)
                        if any(mark in mname.lower() for mark in epic_marks):
                            if epic_hit is not None:
                                epic_hit["mount"] = mname
                            else:
                                hype.append(("epic_mount", {"mount": mname}))
                            lines.append(f"Epic mount: **{mname}**")
                        else:
                            lines.append(f"New mount: **{mname}**")
                        known[mid] = mname

        # Level timeline for "time since 30" on milestone cards.
        now_ts = int(time.time())
        level_at = dict((old or {}).get("level_at") or {})
        if old is None:
            snap["first_seen"] = now_ts
        else:
            snap["first_seen"] = old.get("first_seen") or now_ts
        if snap.get("level") and (old is None or (old.get("level") or 0) != snap["level"]):
            level_at.setdefault(str(snap["level"]), now_ts)
        snap["level_at"] = level_at

        # Guild firsts: the first character anywhere in the guild to clear a
        # dungeon, kill a raid boss or clear a raid. Characters seen for the
        # first time seed the record quietly so old clears never fire.
        firsts = state["group"].setdefault("firsts", {"dungeon": {}, "boss": {}, "raid": {}})
        if old is None:
            for d in cleared_dungeons(snap):
                firsts["dungeon"].setdefault(d, key)
            for inst, info in (snap.get("dungeons") or {}).items():
                if info.get("cleared"):
                    firsts["dungeon"].setdefault(inst, key)
            for inst, info in (snap.get("raids") or {}).items():
                if info.get("cleared"):
                    firsts["raid"].setdefault(inst, key)
                for boss in info.get("bosses") or []:
                    firsts["boss"].setdefault(f"{boss} ({inst})", key)
        else:
            mine = set()
            for ev, what in list(hype):
                if ev in ("clear_quiet", "boss_quiet"):
                    # Below the dungeon level: never starts a card, but joins one still waiting to post.
                    qkind = "dungeon" if ev == "clear_quiet" else "boss"
                    qpk = f"{qkind}|{what}"
                    if qpk in held_firsts:
                        if key not in held_firsts[qpk]["keys"]:
                            held_firsts[qpk]["keys"].append(key)
                            cur = firsts[qkind].get(what) or []
                            firsts[qkind][what] = (cur if isinstance(cur, list) else [cur]) + [key]
                    else:
                        firsts[qkind].setdefault(what, [key])  # remembered, never announced
                    continue
                kind = {"clear": "dungeon", "boss": "boss", "raid_clear": "raid"}.get(ev)
                if not kind:
                    continue
                pk = f"{kind}|{what}"
                if what not in firsts[kind]:
                    firsts[kind][what] = [key]
                    held_firsts[pk] = {"kind": kind, "what": what, "keys": [key], "since": now_ts}
                    mine.add(what)
                elif pk in held_firsts:
                    # Same first, card not posted yet: add them to it.
                    if key not in held_firsts[pk]["keys"]:
                        held_firsts[pk]["keys"].append(key)
                        cur = firsts[kind][what]
                        firsts[kind][what] = (cur if isinstance(cur, list) else [cur]) + [key]
                    mine.add(what)
            # Lines that will become a guild-first card stay out of this character's digest.
            if firsts_will_post:
                lines = [l for l in lines if not any(f"**{w}**" in l or f"**{w.split(' (')[0]}**" in l for w in mine)]

        loud = [(ev, d) for ev, d in hype if ev in hype_events]
        if old is None:
            embeds.append(character_embed(c, snap, lines, settings))
        elif loud:
            for ev, d in loud:
                if isinstance(d, dict) and d.get("level"):
                    # characters already at or past this level count, even if their own ding was never recorded
                    d["ahead"] = sum(1 for k2, s2 in state["characters"].items()
                                     if k2 != key and k2 in current_keys and int((s2 or {}).get("level") or 0) >= int(d["level"]))
                if ev == "prof_first" or ev == "prof_max" and d.get("first"):
                    weekly.setdefault("guild_firsts", []).append({"what": f"{d['prof']} {d['cap']}", "names": [display_name(c)]})
                hype_embeds.append(milestone_embed(c, snap, ev, d, state["group"], snap, settings, now_ts))
            quiet = [l for l in lines if not l.startswith(("Reached", "First in the guild", "Epic", "Learned riding"))]
            carded = {d["prof"] for ev, d in loud if ev in ("prof_first", "prof_max")}
            quiet = [l for l in quiet if not any(l.startswith(f"🛠️ **{p}** reached") for p in carded)]
            if quiet:
                digest_items.append((c, snap, quiet))
        elif lines:
            digest_items.append((c, snap, lines))
        merge_gear(old, snap)
        state["characters"][key] = keep_baselines(old, snap)
        if key not in weekly["baseline"]:
            # A character first seen at a low level (Blizzard only lists level 10+)
            # is brand new, so the week counts from level 1. Anyone higher, like a
            # friend added later, counts from when the tracker first saw them.
            fresh = (snap.get("level") or 0) <= NEW_CHARACTER_MAX_LEVEL
            weekly["baseline"][key] = dict(LAUNCH_BASELINE) if fresh else first_baseline(state["characters"][key])

    # Guild-first cards are held until the next morning, then post once naming
    # everyone whose clear showed up by then (profiles refresh on logout).
    now_i = int(time.time())
    by_key = {k: c for c, k in keyed}
    done = state["group"].setdefault("firsts_reposted", [])
    for kind, what in settings.get("guild_first_repost") or []:
        pk = f"{kind}|{what}"
        if pk in done or pk in held_firsts:
            continue
        keys = [k for k, sn in state["characters"].items()
                if (kind == "dungeon" and what in cleared_dungeons(sn))
                or (kind == "boss" and any(f"{b.get('boss')} ({b.get('instance')})" == what
                                           for b in (sn.get("boss_kills") or {}).values()))]
        if keys:
            # A correction posts on this run, not the next morning.
            held_firsts[pk] = {"kind": kind, "what": what, "keys": keys, "since": now_i - 3 * 86400}
            state["group"].setdefault("firsts", {}).setdefault(kind, {})[what] = keys
        done.append(pk)
    tracked = len(state["characters"])
    can_post = "guild_first" in hype_events and tracked >= int(settings.get("guild_first_min_tracked") or 0)
    for pk, item in list(held_firsts.items()):
        if now_i < first_post_time(item["since"], settings):
            continue
        members = [(by_key[k], state["characters"][k]) for k in item["keys"] if k in by_key and k in state["characters"]]
        if can_post and members:
            c0, snap0 = members[0]
            detail = {"kind": item["kind"], "what": item["what"], "names": [display_name(cc) for cc, _ in members],
                      "links": [linked_name(cc) for cc, _ in members]}
            weekly.setdefault("guild_firsts", []).append({"what": item["what"], "names": detail["names"]})
            hype_embeds.append(milestone_embed(c0, snap0, "guild_first", detail, state["group"], snap0, settings, now_i))
        elif not can_post:
            print(f"[info] guild first {pk} recorded quietly; {tracked} tracked, need {settings.get('guild_first_min_tracked')}")
        del held_firsts[pk]
    if held_firsts:
        print("[info] guild firsts held for the morning: " + ", ".join(sorted(held_firsts)))

    if unavailable:
        print("[info] No Blizzard data yet for: " + ", ".join(unavailable))
        print("       (They show up after the character logs into the world once.)")

    # Weekly recap: posted by the first run after the recap time, as its own message.
    fill_partial_baselines(state)
    now = datetime.now(timezone.utc)
    recap_due_at = last_recap_time(now, settings)
    last = weekly.get("last_recap")
    recap, inactive = None, None
    if last is None and not args.recap_now:
        # First run with recaps enabled: start counting from now, recap next week.
        weekly["last_recap"] = now.isoformat()
    elif settings["weekly_recap"] and (args.recap_now or datetime.fromisoformat(last) < recap_due_at - timedelta(hours=20)):
        # 20 hours: a recap posted by hand on recap day replaces the scheduled one
        week_end = recap_due_at if not args.recap_now else now.astimezone(local_zone(settings))
        recap = build_recap(keyed, state, settings, week_end, launch_week=not weekly.get("recaps_posted"),
                            guild_news=config.get("guild_news"))
        inactive = build_inactive_report(keyed, state, settings)
        reset_recap_baseline(keyed, state, now)
    # Accounts and characters first seen during the week start counting from what they had when first seen,
    # not from zero (a blank baseline is a character that was not fetched yet at the last reset).
    weekly.setdefault("mounts_base", {})
    for acc, ids in mounts_by_account(keyed, state).items():
        if acc not in weekly["mounts_base"] and ids:
            weekly["mounts_base"][acc] = sorted(ids)
    base_by_key = weekly.setdefault("baseline", {})
    for _, key in keyed:
        snap = state["characters"].get(key)
        b = base_by_key.get(key)
        if snap and (snap.get("level") or 0) > 1 and (not b or ((b.get("level") or 0) <= 1 and not b.get("xp") and not b.get("stats"))):
            base_by_key[key] = recap_summary(snap)

    if digest_items:
        embeds.extend(digest_embeds(digest_items, settings))

    roster_embed = None
    if settings.get("roster_board"):
        entries = [(c, state["characters"][key]) for c, key in keyed if key in state["characters"]]
        if entries:
            if settings.get("crew_board"):
                roster_embed = [build_crew_board(entries, settings, state, guild), build_workshop_board(entries, settings)]
            else:
                roster_embed = [build_roster_board(entries, settings, settings["max_level"])] + build_professions_board(entries, settings)

    if args.dry_run:
        print("== hype ==")
        print(json.dumps(hype_embeds, indent=2, ensure_ascii=False) if hype_embeds else "[dry run] No hype.")
        print("== updates ==")
        print(json.dumps(embeds, indent=2, ensure_ascii=False) if embeds else "[dry run] No updates.")
        print("== recap ==")
        print(json.dumps(recap, indent=2, ensure_ascii=False) if recap else "[dry run] No recap.")
        print("== officers: inactive ==")
        print(json.dumps(inactive, indent=2, ensure_ascii=False) if inactive else "[dry run] Nobody inactive / no recap this run.")
        print("== roster board ==")
        print(json.dumps(roster_embed, indent=2, ensure_ascii=False, default=lambda o: f"<{len(o)} bytes>") if roster_embed else "[dry run] No roster.")
        return

    # Everything to post goes into state["pending"] and is saved to disk
    # BEFORE the first post. Each group is removed and saved again as soon as
    # Discord accepts it. A crash at any point leaves the queue on disk, so
    # the next run posts what is left and never recomputes or repeats what
    # already went out. Webhook URLs are never stored; only the kind is.
    queue = list(state.get("pending") or [])  # anything a failed run left behind
    if queue:
        print(f"[info] {len(queue)} post(s) left over from an earlier run")
    if hype_embeds:
        queue.append({"kind": "hype", "embeds": hype_embeds, "ping": ping_role})
    if embeds:
        queue.append({"kind": "updates", "embeds": embeds})
    if recap:
        # One queue item; post_to_discord splits it at Discord's 6,000-character limit and keeps the order.
        queue.append({"kind": "recap", "embeds": recap})
    if inactive:
        queue.append({"kind": "inactive", "embeds": [inactive]})
    news_hook = os.environ.get("DISCORD_NEWS_WEBHOOK_URL", "").strip()
    if settings.get("news_feed") and news_hook:
        try:
            import news as news_mod
            news_embeds, _ = news_mod.build_news(state)
            for e in news_embeds:  # one card per message so each has its own link preview
                queue.append({"kind": "news", "embeds": [e]})
            pub, prev = news_mod.build_rewards(config.get("rewards"), state)
            for e in pub:
                queue.append({"kind": "news", "embeds": [e]})
            for e in prev:
                queue.append({"kind": "staff", "embeds": [e]})
        except Exception as err:  # news is a nicety; never block guild posts
            print(f"[warn] news: {err}")
    elif settings.get("news_feed"):
        print("[info] DISCORD_NEWS_WEBHOOK_URL not set; skipped the news feed.")
    state["pending"] = queue
    save_state(state)

    staff_hook = os.environ.get("DISCORD_STAFF_WEBHOOK_URL", "").strip()
    posted = {"hype": 0, "updates": 0, "recap": 0, "inactive": 0, "news": 0, "staff": 0}
    waiting = []  # items kept for the next run because their channel's webhook refused us
    while state["pending"]:
        item = state["pending"][0]
        kind = item.get("kind")

        def sent(n, item=item, kind=kind):
            # What went out is never posted again, even if the next message of this item fails.
            item["embeds"] = item["embeds"][n:]
            item.pop("ping", None)
            posted[kind] = posted.get(kind, 0) + n
            save_state({**state, "pending": waiting + state["pending"]})
        try:
            post_queue_item(item, kind, webhook, staff_hook, news_hook, on_sent=sent)
        except DiscordRejected as err:
            if getattr(err, "status", 0) in (401, 403, 404) and item.get("tries", 0) < 200:
                # The webhook itself is refused (deleted or changed), not this post: keep it, about two days, and go on.
                print(f"[warn] kept a {kind} post for later: {err}")
                item["tries"] = item.get("tries", 0) + 1
                waiting.append(state["pending"].pop(0))
            elif getattr(err, "cards", 1) > 1 and len(item["embeds"]) > 1:
                # One bad card in a group: send them one at a time so only that one is lost.
                state["pending"][0:1] = [{**{k: v for k, v in item.items() if k != "ping" or n == 0}, "embeds": [e]}
                                         for n, e in enumerate(item["embeds"])]
            else:
                # A payload Discord will never accept must not block everything behind it.
                print(f"[warn] dropped a {kind} card: {err}")
                item["embeds"] = item["embeds"][1:]
                if not item["embeds"]:
                    state["pending"].pop(0)
                    if item.get("ping") and state["pending"] and state["pending"][0].get("kind") == kind:
                        state["pending"][0]["ping"] = item["ping"]  # the bad card carried the group's one ping
            save_state({**state, "pending": waiting + state["pending"]})
            continue
        state["pending"].pop(0)
        save_state({**state, "pending": waiting + state["pending"]})
    state["pending"] = waiting
    save_state(state)
    if posted["hype"]:
        print(f"Posted {posted['hype']} milestone card(s)" + (" with role ping." if ping_role else "."))
    if posted["updates"]:
        print(f"Posted {posted['updates']} update(s).")
    if posted["recap"]:
        print("Posted the weekly recap.")
    if posted["inactive"] and staff_hook:
        print("Posted the officers-only inactive list.")
    if posted["news"]:
        print(f"Posted {posted['news']} news card(s).")
    if not posted["hype"] and not posted["updates"]:
        print("No changes since the last check.")

    if roster_embed:
        roster_hook = os.environ.get("DISCORD_ROSTER_WEBHOOK_URL", "").strip() or webhook
        try:
            upsert_roster_board(roster_hook, roster_embed, state)
            print("Roster board refreshed.")
        except Exception as err:  # the board is rebuilt every run; never block the rest
            print(f"[warn] roster board: {err}")
        save_state(state)


if __name__ == "__main__":
    main()
