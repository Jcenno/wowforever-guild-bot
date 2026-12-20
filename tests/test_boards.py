import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import tracker


def test_short_spec_role_wins():
    assert tracker.short_spec("Druid", "Feral Combat", "Healer") == "Restoration"
    assert tracker.short_spec("Shaman", "Elemental Combat", "DPS") == "Elemental"
    assert tracker.short_spec("Priest", "Discipline", "Healer") == "Discipline"


def test_crews_main_first_and_new_hires_last():
    now = int(time.time() * 1000)
    e = [({"name": "Alt", "owner": "Joe"}, {"level": 50, "class": "Mage", "last_login": now}),
         ({"name": "Main", "owner": "Joe", "discord": "1"}, {"level": 40, "class": "Warrior", "spec": "Protection", "last_login": now}),
         ({"name": "Solo"}, {"level": 60, "class": "Rogue", "last_login": now})]
    crews = tracker.build_crews(e, {"main": (0, "The Big Shaft")})
    assert [c["name"] for c in crews] == ["Joe", tracker.NEW_HIRES]
    assert crews[0]["chars"][0]["name"] == "Main" and crews[0]["chars"][0]["role"] == "TANK"
    assert crews[0]["rank"] == "The Big Shaft"


def test_crew_board_shape():
    now = int(time.time() * 1000)
    tracker.DISCORD_OWNER.clear()
    e = [({"name": "Steel", "surname": "Appeal", "owner": "Joe", "discord": "1"}, {"level": 46, "class": "Warrior", "spec": "Protection", "last_login": now}),
         ({"name": "Psalm", "surname": "Witch", "owner": "Joe"}, {"level": 12, "class": "Priest", "spec": "Shadow Magic", "last_login": now - 9 * 86400000})]
    card = tracker.build_crew_board(e, {}, {}, {})
    f = card["fields"][0]
    assert f["inline"] and f["name"].startswith("⛏️ Joe")
    assert "**46 [Steel Appeal]" in f["value"] and "🪖" in f["value"] and "💤" in f["value"]
