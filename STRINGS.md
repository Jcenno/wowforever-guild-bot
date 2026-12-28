# Member-facing strings

113 strings from `tracker.py`. Regenerate with `python3 tools/extract_strings.py`.

Rules: one verb per line, no tool names (Jeeves, Blizzard, GitHub, tracker), no AI or admin wording, 'about every 15 minutes' not 'every 15 minutes'.

| Line | Text |
| --- | --- |
| 236 | `name` |
| 310 | `name \| name` |
| 380 | `name \| name \| an item` |
| 404 | `_rank \| item \| name \| name \| an item` |
| 616 | `{faction name: { \| : n,  \| }}. Higher tier = better standing.` |
| 624 | `tier \| tier \| name \| name` |
| 761 | `First in the guild to **{max_level}**` |
| 764 | `Reached **{max_level}**` |
| 770 | `Reached **{big}** \|  (now {level})` |
| 783 | `Epic riding ({skill})` |
| 786 | `Learned riding ({skill})` |
| 789 | `📜 Learned **{prof}**` |
| 792 | `Epic riding ({skill})` |
| 797 | `Learned riding ({skill})` |
| 802 | `🛠️ **{prof}** reached {max(crossed)} skill` |
| 822 | `Item level **{max(crossed)}**` |
| 834 | `🗝️ Cleared **{inst}** for the first time` |
| 843 | `🐉 Full clear of **{inst}**!` |
| 848 | `⚔️ First kill: **{boss}** ({inst})` |
| 867 | `🗝️ Cleared **{dungeon}** for the first time` |
| 874 | `⚔️ First kill: **{new_k[sid]['boss']}** ({new_k[sid]['instance']})` |
| 887 | `{icon} Reached **{now['name']}** with {faction}` |
| 894 | `🎖️ {name}` |
| 908 | `{icon} Equipped **{it['name']}**{slot}` |
| 910 | `🔵 First blue: **{it['name']}**{slot}` |
| 925 | `name \| name \| quality \| quality` |
| 965 | `name \| url` |
| 971 | `description` |
| 973 | `footer \| text` |
| 989 | `name \| {name} ({i + 1}) \| value \| inline` |
| 1007 | `name \| value \| inline` |
| 1016 | `title \| Progress \| Progress ({i + 1} of {len(cards)})` |
| 1019 | `footer \| text \| {n} update{'s' if n != 1 else ''} · {len(items)} character{'s' if len(items) != 1 else ''}` |
| 1062 | `name \| level \| prev` |
| 1083 | `name \| Class \| value \|  · plays {role} \| inline` |
| 1088 | `name \| Best gear \| value \| inline` |
| 1090 | `name \| Last explored \| value \| last_explored \| inline` |
| 1119 | `{link} reached level **{level}**.` |
| 1120 | `name \| Guild \| value \| {ordinal(place)} to get there \| inline` |
| 1130 | `name \| Time \| value \| {human_duration(now_ts - since_ts)} {since_label} \| inline` |
| 1138 | `{link} has an epic mount. \|  {detail['mount']}. \| mount` |
| 1140 | `name \| Riding \| value \| riding \| inline` |
| 1141 | `name \| Level \| value \| level \| inline` |
| 1144 | `{link} learned to ride.` |
| 1149 | `name \| Guild \| value \| {ordinal(order.index(key) + 1)} to get there \| inline` |
| 1150 | `name \| Level \| value \| level \| inline` |
| 1157 | `{link} is the first in the guild to reach **{cap} {prof}**.` |
| 1164 | `{link} maxed **{prof}** at **{cap}**.` |
| 1166 | `name \| Guild \| value \| {ordinal(place)} to max it \| inline` |
| 1167 | `name \| Skill \| value \| skill \| inline` |
| 1168 | `name \| Level \| value \| level \| inline` |
| 1177 | `{who} {'are' if len(names) > 1 else 'is'} the first in the guild recorded to have {verb} **{detail['what']}**.` |
| 1179 | `Milestone \| {link}: {detail}` |
| 1181 | `title` |
| 1182 | `description` |
| 1185 | `footer \| text` |
| 1193 | `author \| name \| url` |
| 1263 | `last_login` |
| 1266 | `title \| Roster` |
| 1267 | `description \|  · ` |
| 1296 | `{PROF_ICON.get(prof, '')} **{prof}** · {who}` |
| 1300 | `title \| Professions` |
| 1301 | `description \| Recipes, mat costs and what sells: open the [AH tracker](https://ah-watcher.jcenno.workers.dev/?tab=craft) and look under **Crafting**.` |
| 1303 | `fields \| name \| Nothing yet \| value \| Professions appear here as people learn them. \| inline` |
| 1357 | `level \| level \| name \| cls` |
| 1363 | `name \| rank \| sort \| level` |
| 1416 | `{icon} **{ch['level'] or '?'} {who}**{mark}` |
| 1417 | `-# {' '.join(p for p in (ch['spec'], ch['cls']) if p)}` |
| 1419 | `{icon} {ch['level'] or '?'} {who}{mark}` |
| 1424 | `name \| \u200b \| value \| \u200b \| inline` |
| 1425 | `name \| value \| inline` |
| 1433 | `**{stats['miners']}** miners · **{stats['players']}** players · average level **{stats['avg level']}**\n` |
| 1436 | `title \| 📋 Crew Roster` |
| 1437 | `description` |
| 1440 | `footer \| text \| Main first, alts below · 🪖 tank · 💚 healer · 💤 away a week or more \|  · +{len(crews) - 25} more crews` |
| 1456 | `{PROF_ICON.get(prof, '')} {prof}: {who}` |
| 1460 | `title \| ⚒️ Workshop` |
| 1461 | `description \| -# Recipes, mat costs and what sells: [AH tracker](https://ah-watcher.jcenno.workers.dev/?tab=craft), under **Crafting**.` |
| 1463 | `fields \| name \| Nothing yet \| value \| Professions appear here as people learn them. \| inline` |
| 1464 | `footer \| text \| Highest skill first` |
| 1777 | `The guild gained **{plural(total('levels'), 'level')}**, {cleared}, ` |
| 1800 | `{mark} {a[1]}**[{a[0]}]({a[5]})** Lv {a[3]['level']}{gain} \|  · {spec}` |
| 1802 | `…and {len(leveling) - 15} more` |
| 1805 | `⭐ **At {max_level}:** {shown}` |
| 1808 | `title \| 📅 Weekly Recap · {week_start.strftime('%b %-d')} to {week_end.strftime('%b %-d')}` |
| 1809 | `description \| {headline}\n\n**🏆 Leaderboard**\n` |
| 1816 | `title \| 🏁 Race to {max_level} \| color \| description` |
| 1829 | `name \| 🎉 Milestones this week \| inline \| value` |
| 1832 | `name \| 🥇 Guild firsts this week \| inline \| value` |
| 1848 | `name \| 🟣 Epics this week` |
| 1849 | `value \| **{name}** · [{a[0]}]({a[5]}) \| inline` |
| 1859 | `title \| ✨ Highlights \| color \| fields` |
| 1866 | `name \| inline \| value` |
| 1871 | `name \| 🪨 Hardest to kill \| inline` |
| 1872 | `value \| {who(a)} · **{a[4]['mobs']:,}** mobs, **{plural(a[4]['deaths'], 'death')}**` |
| 1875 | `title \| 📊 Scoreboard \| color \| fields` |
| 1892 | `title \| 🏅 Awards \| color \| fields` |
| 1893 | `name \| value \| {who(winner)}\n{top:,} {unit[0] if top == 1 else unit[1]} \| inline` |
| 1898 | `footer \| text \| Launch week · counted from level 1` |
| 1943 | `title \| Quiet for {days}+ days` |
| 1944 | `description` |
| 1946 | `footer \| text \| Officers only · based on last login · posted with the weekly recap` |
| 2091 | `friends \| owner \| Tim \| characters \| name \| ... \| surname \| ...` |
| 2093 | `characters \| owner \| Tim \| name \| ... \| surname \| ...` |
| 2164 | `title \| The Canary connected` |
| 2165 | `description \| Milestones and progress will post here.` |
| 2274 | `🛡️ {linked_slug(slug, name)} joined the guild` |
| 2277 | `👋 {linked_slug(slug, name)} left the guild` |
| 2280 | `title \| Guild roster \| description \| 🛡️ ` |
| 2340 | `Now tracked at level **{snap.get('level') or '?'}**` |
| 2344 | ` · ` |
| 2380 | `Epic mount: **{mname}**` |
| 2382 | `New mount: **{mname}**` |
