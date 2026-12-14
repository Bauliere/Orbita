"""Compile the generated widget and test its state with Python 3.10+ and JDK 17.

From the repository root, with widget.owl already generated, run:
    python tests/state.py /path/to/owl.jar

Use the OWL compiler from the official omarchy-widgets repository (tools/owl.jar).
Tests run offline and do not launch Android or make weather requests.
To test a smaller instruction budget, set ORBIT_TEST_STEPS=5000 before running.
"""

import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
WIDGET = HERE.parent / "widgets/bauliere/orbita/widget.owl"
CATALOG = HERE.parent / "src/catalog.json"
DATA = json.loads((HERE.parent / "src/data.json").read_text("utf8"))
EVENTS = json.loads((HERE.parent / "src/phenomena.json").read_text("utf8"))
COUNT, EARTH, TYPES, SKIES = 25, 3, 17, 10
DAY = 86400


def utc(month, day, hour):
    return int(datetime(2026, month, day, hour, tzinfo=timezone.utc).timestamp())


def check_catalog():
    assert len(DATA["homeSky"]) == len(EVENTS) == COUNT
    assert all(i in range(SKIES) for i in DATA["homeSky"])
    for language in ("en", "es"):
        assert len(set(DATA[language]["skies"])) == SKIES
        assert len(set(DATA[language]["labels"])) == TYPES
    for row in EVENTS:
        assert 3 <= len(row) == len(set(row)), row
    assert set().union(*EVENTS) == set(range(TYPES))
    # Independent host checks guard against assigning a plausible-looking but incompatible effect.
    for event, hosts in {
        0: {3, 6, 8, 10, 11},  # auroras
        3: {5},                 # Martian dust
        5: {3, 6, 8, 10, 11},  # Voyager
        12: {3, 5, 6, 8, 10, 11, 12, 15},  # bodies with moons
        13: {3, 6, 8, 15},     # atmospheric lightning
        14: {17, 24},          # magnetar and Crab pulsar
        15: {16},              # accretion
        16: {22, 23, 24},      # light echoes
    }.items():
        assert {i for i, row in enumerate(EVENTS) if event in row} == hosts, event


def prepare_ui(add, now):
    # Targets use pre-order traversal of onTap handlers on the currently visible page.
    # For the tile these are sky, counter, clock, temperature, date. Screens start with 4 tabs.
    apps = [{"name": n, "key": "key." + n, "package": "mock." + n, "profile": None}
            for n in [f"other{i}" for i in range(497)] + ["clock", "weather", "calendar"]]
    add("sky", now, fresh=True, render="tile", tap=0,
        sources={"weather": "+19°C", "apps": apps, "alarm": {"app": None}})
    for j, key in enumerate(("clock", "weather", "calendar")):
        add(key, now, render="tile", tap=2 + j)
    add("alarm", now, render="tile", tap=2, sources={"alarm": {"app": "key.alarm"}})
    add("offline", now, render="tile", tap=3, sources={"weather": None, "apps": []})
    add("settings", now, render="screen")
    add("counter", now, render="tile", tap=1)
    add("atlas", now, render="screen")
    for i in range(COUNT):
        if i:
            add(("return", i), now, render="screen", tap=1)
        add(("select", i), now, render="screen", tap=7 + i)
        add(("view", i), now, render="screen", frames=15)
        # Simulate every eligible event on every host before recording the first real event.
        for k, event in enumerate(EVENTS[i]):
            add(("log", i, event), now, render="screen", tap=2)
            add(("simulate", i, event), now, render="screen", tap=4 + k)
            add(("observe", i, event), now, render="screen", frames=20)
    for event in range(TYPES):
        host = next(i for i, row in enumerate(EVENTS) if event in row)
        add(("natural", event), now, render="screen", frames=2,
            set={"picked": host, "kind": event, "phase": .2, "fake": False})
    add("full log", now, render="screen", set={"panel": 2, "picked": EARTH, "kind": -1})
    # Test the spontaneous event picker, separately from the manual simulation handler.
    for host in range(COUNT):
        for draw in range(12):
            add(("draw", host, draw), now, set={"picked": host, "kind": -1, "phase": 0,
                                                "waitFor": 0, "fake": False})
    add("objects", now, fresh=True, render="tile", tap=1)
    add("open skies", now, render="screen", tap=5)
    add("sky menu", now, render="screen")
    for i in range(SKIES):
        add(("choose sky", i), now, render="screen", tap=9 + i, set={"panel": 1, "skyTab": True})
    add("sky restart", now, restart=True, render="tile")
    add("objects again", now, render="screen", set={"panel": 1, "skyTab": True}, tap=4)
    add("other destination", now, render="screen", tap=7)
    add("other sky", now, render="screen", set={"panel": 1, "skyTab": True}, tap=9 + 5)
    add("return earth", now, render="screen", set={"panel": 1, "skyTab": False}, tap=7 + EARTH)
    add("reset sky", now, render="screen", set={"panel": 1, "skyTab": True}, tap=8)
    add("shuffle sky", now, render="screen", set={"panel": 1, "skyTab": True}, tap=7)
    add("shuffle restart", now, restart=True)
    add("shuffle off", now, render="screen", set={"panel": 1, "skyTab": True}, tap=7)
    add("shuffle both", now, render="screen", set={"panel": 1, "skyTab": False}, tap=6)
    add("shuffle same", now + 15, restart=True)
    add("shuffle move", now + 30, set={"picked": EARTH})
    add("shuffle next", now + 2 * DAY, set={"pinned": EARTH})
    add("blocked event", now + 2 * DAY, set={"kind": 15, "phase": .3, "fake": False})


def check_ui(states, names, language):
    sky = states["sky"]
    assert sky["taps"] == 5 and sky["panel"] == 0 and sky["calls"][0]["method"] == "screen", sky
    assert sky["tempLabel"] == "19°" and sky["timeLabel"] == "05:00", sky
    assert f"04 / {COUNT}" in sky["texts"][0], sky
    for key in ("clock", "weather", "calendar", "alarm"):
        assert states[key]["calls"] == [{"method": "androidApp", "args": ["key." + key]}], states[key]
    offline = states["offline"]
    assert offline["panel"] == 3 and offline["tempLabel"] == "--°", offline
    assert offline["calls"][0]["method"] == "screen", offline
    assert any("--°" in s for s in states["settings"]["texts"]), states["settings"]
    assert states["counter"]["panel"] == 1 and states["counter"]["calls"][0]["method"] == "screen"
    assert states["atlas"]["texts"][-COUNT:] == names, states["atlas"]
    assert states["atlas"]["taps"] == COUNT + 7
    strings = DATA[language if language == "es" else "en"]
    labels = strings["labels"]
    for i, name in enumerate(names):
        picked = states["select", i]
        assert picked["panel"] == 0 and picked["picked"] == picked["id"] == i, picked
        assert name in states["view", i]["texts"], states["view", i]
        for event in EVENTS[i]:
            sim, observed = states["simulate", i, event], states["observe", i, event]
            assert sim["taps"] == len(EVENTS[i]) + 4 and sim["id"] == i, sim
            assert sim["kind"] == event and sim["fake"] and sim["panel"] == 0, sim
            assert not observed["seenEvents"] and any(labels[event] in t for t in observed["texts"]), observed
        for draw in range(12):
            sample = states["draw", i, draw]
            assert sample["kind"] in EVENTS[i] and not sample["fake"], sample
    for event in range(TYPES):
        s = states["natural", event]
        assert s["seenEvents"] == list(range(event + 1)), s
    log = states["full log"]
    assert set(names + labels) <= set(log["texts"]), log
    assert all(any(count in t for t in log["texts"]) for count in (f"{COUNT}/{COUNT}", f"{TYPES}/{TYPES}")), log
    assert states["open skies"]["skyTab"] and not states["objects again"]["skyTab"]
    menu = states["sky menu"]
    expected = [("✓ " if i == menu["sky"] else "") + name for i, name in enumerate(strings["skies"])]
    assert menu["taps"] == SKIES + 9 and menu["texts"][-SKIES:] == expected, menu
    for i in range(SKIES):
        s = states["choose sky", i]
        assert s["id"] == EARTH and s["sky"] == i and not s["mixSkies"], s
    for label in ("sky restart", "return earth"):
        s = states[label]
        assert s["id"] == EARTH and s["sky"] == SKIES - 1, s
    assert states["other destination"]["sky"] == DATA["homeSky"][0]
    assert states["other sky"]["sky"] == 5 and states["other sky"]["id"] == 0
    assert states["reset sky"]["sky"] == DATA["homeSky"][EARTH]
    assert states["shuffle sky"]["mixSkies"] and states["shuffle restart"]["mixSkies"]
    assert not states["shuffle off"]["mixSkies"] and states["shuffle both"]["mixSkies"]
    assert states["shuffle sky"]["sky"] == states["shuffle restart"]["sky"] != states["reset sky"]["sky"]
    assert states["shuffle both"]["sky"] == states["shuffle same"]["sky"] != states["shuffle off"]["sky"]
    assert states["shuffle both"]["id"] == states["shuffle same"]["id"] != EARTH
    assert states["shuffle same"]["sky"] != states["shuffle move"]["sky"] != states["shuffle next"]["sky"]
    assert states["shuffle next"]["id"] == states["shuffle move"]["id"] == EARTH
    assert states["shuffle next"]["mySkies"] == [5] + DATA["homeSky"][1:]
    assert states["blocked event"]["kind"] == -1 and not states["blocked event"]["seenEvents"]


def check(classpath, zone, language, start, rollover):
    names = [c["es" if language == "es" else "en"] for c in json.loads(CATALOG.read_text("utf8"))]
    assert len(names) == len(set(names)) == COUNT
    requests = {}

    def add(label, now, **options):
        requests[label] = {"now": now, **options}

    add("start", start, fresh=True)
    add("visible", start, frames=12)
    add("hidden", start + 600, frames=0)
    add("resume", start + 600, frames=1)
    add("finish", start + 615, frames=55)
    add("same date", start + 1800, restart=True)
    # The clock source can update offscreen. Only a visible frame may spend a destination.
    add("before 05", rollover - 15)
    add("still hidden", rollover, frames=0)
    add("at 05", rollover)
    add("after 05", rollover + 15)
    add("manual", start, fresh=True)
    add("picked", start + 30, set={"picked": 16, "seenEvents": [1]})
    add("picked restart", start + 45, restart=True)
    add("picked expired", rollover)
    add("pinned", rollover + 60, set={"pinned": 17})
    add("pinned restart", rollover + 5 * DAY, restart=True)
    # Three decks, including long gaps, tile recreation and the end of a calendar year.
    # Any accidental jump by the number of elapsed days will repeat or omit a destination.
    now = rollover
    for i in range(COUNT * 3):
        if i:
            now += DAY * (5 if i % 7 == 3 else 1)
        add(i, now, fresh=i == 0, restart=i % 5 == 2)

    # Upgrade a partly explored 22-stop route. Preserve its remaining stops after the three new ones.
    add("old install", start, fresh=True)
    add("upgrade", start + 15, set={"edition": 0, "queue": [6, 12]})
    for i in range(5):
        add(("new", i), rollover + i * DAY, restart=True)
    prepare_ui(add, start)
    lines = "".join(json.dumps(r) + "\n" for r in requests.values())
    command = ["java", "-Duser.timezone=" + zone]
    if "ORBIT_TEST_STEPS" in os.environ:
        command.append("-Dorbit.steps=" + str(int(os.environ["ORBIT_TEST_STEPS"])))
    command.extend(["-cp", classpath, "OrbitSmoke", WIDGET, language])
    run = subprocess.run(command, input=lines, stdout=subprocess.PIPE, encoding="utf8",
                         check=True, timeout=60)
    states = dict(zip(requests, map(json.loads, run.stdout.splitlines()), strict=True))
    for label, s in states.items():
        msg = (zone, language, label, s)
        assert s["dayKey"] is not None, msg
        assert s["id"] in range(COUNT) and s["bodyName"] == names[s["id"]], msg
        assert s["allowed"] == EVENTS[s["id"]] and s["sky"] in range(SKIES), msg
        assert 0 <= s["arrival"] <= 5, msg
        for key in ("visited", "seenEvents"):
            assert isinstance(s[key], list) and len(s[key]) == len(set(s[key])), msg
        assert set(s["visited"]) <= set(range(COUNT)), msg

    first = states["start"]
    assert first["id"] == EARTH and first["arrival"] <= 0.1, first
    assert first["picked"] == first["pinned"] == -1, first
    assert abs(states["visible"]["arrival"] - first["arrival"] - 1.2) < 1e-6
    assert states["visible"]["arrival"] == states["hidden"]["arrival"]
    assert abs(states["resume"]["arrival"] - states["hidden"]["arrival"] - 0.1) < 1e-6
    assert states["finish"]["arrival"] == 5
    before, after = states["before 05"], states["at 05"]
    assert states["same date"]["id"] == before["id"] == EARTH, before
    assert first["dayKey"] == before["dayKey"] != after["dayKey"], (zone, before, after)
    assert states["still hidden"]["visited"] == before["visited"]
    assert after["id"] != EARTH and after["arrival"] <= 0.1, after
    assert states["after 05"]["id"] == after["id"]
    for label in ("picked", "picked restart"):
        assert states[label]["id"] == states[label]["picked"] == 16, states[label]
        assert 1 in states[label]["seenEvents"], states[label]
    assert states["picked expired"]["picked"] == -1, states["picked expired"]
    for label in ("pinned", "pinned restart"):
        assert states[label]["id"] == states[label]["pinned"] == 17, states[label]

    route = [states[i]["id"] for i in range(COUNT * 3)]
    assert route[0] == EARTH, route
    for i in range(0, len(route), COUNT):
        assert set(route[i:i + COUNT]) == set(range(COUNT)), route[i:i + COUNT]
    for i in range(len(route)):
        assert set(states[i]["visited"]) == set(route[:i + 1]), (i, states[i])
    assert states["upgrade"]["id"] == EARTH
    migration = [states["new", i]["id"] for i in range(5)]
    assert set(migration[:3]) == {22, 23, 24} and migration[3:] == [6, 12], migration
    check_ui(states, names, language)
    print(f"{language} / {zone} passed {len(states)} samples, including 3 cycles and all panels")


def main():
    if len(sys.argv) != 2 or not __debug__:
        raise SystemExit(__doc__)
    jar = str(Path(sys.argv[1]).resolve(strict=True))
    if not WIDGET.is_file():
        raise SystemExit(f"Build the widget first. Missing {WIDGET}")
    check_catalog()
    with TemporaryDirectory(dir=HERE) as classes:
        subprocess.run(["javac", "-encoding", "UTF-8", "-cp", jar, "-d", classes,
                        HERE / "OrbitSmoke.java"], check=True, timeout=45)
        cp = jar + os.pathsep + classes
        # UTC instants for successive local 05:00 boundaries, including DST in both directions.
        check(cp, "America/Mexico_City", "es", utc(12, 31, 11), utc(12, 31, 11) + DAY)
        check(cp, "America/New_York", "en", utc(3, 7, 10), utc(3, 8, 9))
        check(cp, "America/New_York", "fr", utc(10, 31, 9), utc(11, 1, 10))


if __name__ == "__main__":
    main()
