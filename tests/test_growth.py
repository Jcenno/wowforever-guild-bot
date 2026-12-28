"""27 Dec: strangers join the guild. The roster card stays inside Discord's limits and the linked list is not trusted."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import tracker as t


def ent(name, sur, owner=None, tag=None, lvl=30):
    c = {"name": name, "surname": sur, "region": "us"}
    if owner: c["owner"] = owner
    if tag: c["discord"] = tag
    return c, {"level": lvl, "class": "Warrior", "spec": "Arms"}


def size(card):
    return sum(len(f["name"]) + len(f["value"]) for f in card["fields"]) + len(card["title"]) + len(card["description"]) + len(card["footer"]["text"])


def ok(card):
    assert len(card["fields"]) <= 25 and size(card) <= 6000
    assert all(len(f["value"]) <= 1024 and f["value"].count("[") == f["value"].count("](") for f in card["fields"])


def test_twenty_unclaimed_members_all_show():
    card = t.build_crew_board([ent(f"Newbie{i}", "Longsurname") for i in range(20)], {}, {}, {})
    ok(card)
    assert all(f"Newbie{i} Longsurname" in card["fields"][0]["value"] for i in range(20))


def test_big_guild_fits():
    rows = [ent(f"Player{i}x{j}", "Longsurname", owner=f"Owner{i}") for i in range(24) for j in range(4)]
    card = t.build_crew_board(rows, {}, {}, {})
    ok(card)
    assert len(card["fields"]) == 24


def test_linked_member_without_a_name_is_one_crew_named_after_the_main():
    crews = t.build_crews([ent("Low", "Alt", tag="mabc", lvl=5), ent("High", "Main", tag="mabc", lvl=40), ent("Some", "One")], {})
    assert [c["name"] for c in crews] == ["High Main", t.NEW_HIRES]
    assert len(crews[0]["chars"]) == 2


def test_linked_list_is_not_trusted():
    got = t.merge_linked([], [{"name": "Ok", "region": "us"}, {"name": "Bad", "region": "evil.example/x?"}, {"name": 5}, "x", {"name": "No", "surname": {"a": 1}}])
    assert [c["name"] for c in got] == ["Ok"]


def test_mass_join_card_fits():
    assert len(t.field_lines(["[Somebody Longsurname](https://worldofwarcraft.blizzard.com/en-us/forever/us/armory/character/somebody-longsurname) joined the guild"] * 60, 4000)) <= 4000


def _posts(monkeypatch, answers):
    calls = []
    def http(method, url, headers=None, data=None, timeout=20):
        calls.append((method, url)); return answers[min(len(calls), len(answers)) - 1], {"id": "1"}
    monkeypatch.setattr(t, "http", http)
    return calls


def test_cards_that_went_out_are_reported_before_a_failure(monkeypatch):
    import pytest
    _posts(monkeypatch, [200, 503]); sent = []
    with pytest.raises(RuntimeError):
        t.post_to_discord("http://x", [{"description": "a" * 5000}, {"description": "b" * 5000}], on_sent=sent.append)
    assert sent == [1]


def test_a_discord_hiccup_never_posts_a_second_board(monkeypatch):
    import pytest
    calls = _posts(monkeypatch, [503])
    state = {"roster": {"message_ids": ["7"], "hashes": ["old"]}}
    with pytest.raises(RuntimeError):
        t.upsert_roster_board("http://x", [{"title": "x"}], state)
    assert [c[0] for c in calls] == ["PATCH"] and state["roster"]["message_ids"] == ["7"]
