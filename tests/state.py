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
COUNT, EARTH = 22, 3
DAY = 86400


def utc(month, day, hour):
    return int(datetime(2026, month, day, hour, tzinfo=timezone.utc).timestamp())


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
        add(("select", i), now, render="screen", tap=4 + i)
        add(("view", i), now, render="screen", frames=15)
    for i in range(12):
        add(("log", i), now, render="screen", tap=2)
        add(("simulate", i), now, render="screen", tap=4 + i)
        add(("observe", i), now, render="screen", frames=20)
    # Trigger each natural sighting twice after the simulation. Only the first counts.
    for i in range(12):
        add(("natural", i), now, render="screen", frames=2, set={"kind": i, "phase": .2, "fake": False})
    add("full log", now, render="screen", set={"panel": 2})


def check_ui(states, names, language):
    sky = states["sky"]
    assert sky["taps"] == 5 and sky["panel"] == 0 and sky["calls"][0]["method"] == "screen", sky
    assert sky["tempLabel"] == "19°" and sky["timeLabel"] == "05:00", sky
    assert "04 / 22" in sky["texts"][0], sky
    for key in ("clock", "weather", "calendar", "alarm"):
        assert states[key]["calls"] == [{"method": "androidApp", "args": ["key." + key]}], states[key]
    offline = states["offline"]
    assert offline["panel"] == 3 and offline["tempLabel"] == "--°", offline
    assert offline["calls"][0]["method"] == "screen", offline
    assert any("--°" in s for s in states["settings"]["texts"]), states["settings"]
    assert states["counter"]["panel"] == 1 and states["counter"]["calls"][0]["method"] == "screen"
    assert states["atlas"]["texts"][-COUNT:] == names, states["atlas"]
    assert states["atlas"]["taps"] == COUNT + 4
    for i, name in enumerate(names):
        picked = states["select", i]
        assert picked["panel"] == 0 and picked["picked"] == picked["id"] == i, picked
        assert name in states["view", i]["texts"], states["view", i]
    data = json.loads((HERE.parent / "src/data.json").read_text("utf8"))
    labels = data[language if language == "es" else "en"]["labels"]
    for i, label in enumerate(labels):
        sim, observed = states["simulate", i], states["observe", i]
        assert sim["kind"] == i and sim["fake"] and sim["panel"] == 0, sim
        assert not observed["seenEvents"] and any(label in t for t in observed["texts"]), observed
        assert states["natural", i]["seenEvents"] == list(range(i + 1)), states["natural", i]
    log = states["full log"]
    assert set(names + labels) <= set(log["texts"]), log
    assert all(any(count in t for t in log["texts"]) for count in ("22/22", "12/12")), log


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
    check_ui(states, names, language)
    print(f"{language} / {zone} passed {len(states)} samples, including 3 cycles and all panels")


def main():
    if len(sys.argv) != 2 or not __debug__:
        raise SystemExit(__doc__)
    jar = str(Path(sys.argv[1]).resolve(strict=True))
    if not WIDGET.is_file():
        raise SystemExit(f"Build the widget first. Missing {WIDGET}")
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
