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


def test_pictures_render():
    import boards
    if not boards.available():
        return
    png = boards.render_roster([{"name": "Joe", "rank": "", "chars": [{"level": 5, "name": "A", "cls": "Mage"}]}], [(1, "miners")])
    assert png[:4] == b"\x89PNG"
