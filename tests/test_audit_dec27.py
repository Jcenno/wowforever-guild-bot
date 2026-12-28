import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import tracker, news


def item(title, desc):
    return {"title": title, "description": desc, "creator": "@K Kaivax", "link": "", "pubDate": ""}


def test_alt_achievements_not_repeated():
    lines = ["🎖️ Novice Priest", "🎖️ Explore Felwood"]
    snap = {"achievements": {"1": "Novice Priest", "2": "Explore Felwood"}}
    assert tracker.drop_known_achievements(lines, {"achievements": {}}, snap, {"1"}) == ["🎖️ Explore Felwood"]
    assert tracker.drop_known_achievements(lines, {"achievements": {}}, snap, set()) == lines


def test_hotfix_thread_uses_the_right_day():
    posts = [item("x", "<p>December 18, 2026</p>new"), item("x", "<p>December 7, 2026</p>old")]
    assert "new" in news.pick_forum_post(posts, "WoW: Forever Hotfixes - December 18, 2026")["description"]
    assert "old" in news.pick_forum_post(posts, "WoW: Forever Hotfixes - December 7, 2026")["description"]
    assert "new" in news.pick_forum_post(posts, "Some thread")["description"]


def test_consecutive_hotfix_days_both_post_and_category_skipped():
    boiler = "Here you will find a list of hotfixes that address various issues related to World of Warcraft: Forever. This list will be updated as additional hotfixes are applied. " * 2
    def rss(*items):
        return "".join(f"<item><title>{t}</title><link>{l}</link><description>{d}</description><pubDate>Fri, 18 Dec 2026 0{i}:00:00 +0000</pubDate></item>" for i, (t, l, d) in enumerate(items))
    feed = rss(("WoW: Forever Hotfixes - December 17, 2026", "https://www.wowhead.com/blue-tracker/news/us/1", boiler),
               ("WoW: Forever Hotfixes - December 18, 2026", "https://www.wowhead.com/blue-tracker/news/us/2", boiler),
               ("About the WoW Forever Patch 1.60.2 PTR category", "https://www.wowhead.com/blue-tracker/topic/us/3", "Replace this patch " * 30))
    st = {"news_started": True, "news_seen": {"x": 10**10}}
    out, _ = news.build_news(st, fetcher=lambda u: feed if "wowhead" in u else "")
    assert [e["title"][-17:] for e in out] == ["December 17, 2026", "December 18, 2026"]


def test_same_reply_with_lead_in():
    a = "yes we ve been working on updates to pvp items the summary of that work is adjusting epic pvp armor to be ilvl 68 adjusting epic pvp chests and legs"
    assert news.same_body(a, a[4:])


def test_group_run_survives_late_logouts():
    log = [[0, "Gnomeregan", k, 1] for k in "ab"] + [[1800, "Gnomeregan", "c", 1], [5400, "Gnomeregan", "d", 1], [6300, "Gnomeregan", "e", 1]]
    assert len(tracker.group_runs(log)) == 1
    assert len(tracker.group_runs(log + [[6400, "Gnomeregan", "f", 1]])) == 2


def test_versus_last_week():
    assert tracker.versus_last_week({"levels": 30, "mobs": 5, "dungeons": 3}, {"levels": 26, "mobs": 5}) == "+4 levels"


def test_hidden_all_time_floor_and_order():
    st = {"characters": {"a": {"stats": {"mobs": 9000, "deaths": 30}}, "b": {"stats": {"mobs": 5000, "deaths": 10}}, "c": {"stats": {"mobs": 400, "deaths": 1}}}}
    out = tracker.hidden_all_time([({"name": n}, k) for n, k in (("A", "a"), ("B", "b"), ("C", "c"))], st)
    assert out == "\n-# ||B · 5,000 mobs · 10 deaths · 500 per death||\n-# ||A · 9,000 mobs · 30 deaths · 300 per death||"
