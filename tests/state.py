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
COUNT, EARTH, TYPES, SKIES = 29, 3, 18, 13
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
        17: {14,21},
        16: {22, 23, 24},      # light echoes
    }.items():
        assert {i for i, row in enumerate(EVENTS) if event in row} == hosts, event


def prepare_ui(add, now):
    # Targets use pre-order traversal of onTap handlers on the currently visible page.
    # For the tile these are sky, counter, clock, temperature, date. Screens start with 3 tabs.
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
        add(("choose", i), now, render="screen", tap=3+i)
        add(("body", i), now, render="tile")
    add("drag",now,render="tile",gesture="onDrag",dx=60,dy=10)
    add("hold",now,render="tile",frames=12)
    add("up",now,render="tile",gesture="onDragEnd",vx=0)
    add("center",now,render="tile",tap=0)
    add("switch",now,render="screen",tap=1)
    add("menu",now,render="screen")
    for i in range(SKIES):
        add(("sky",i),now,render="screen",tap=5+i)
    add("restore",now+DAY,restart=True)
    add("random",now+DAY,render="screen",set={"panel":2},tap=3)
    add("next",now+DAY*2,restart=True)
    add("migration",now,fresh=True,set={"mySkies":[2]*25,"pinned":21,"picked":5,"route":6})
    add("migration2",now,render="screen",tap=3+28)
    add("aligned",now,render="tile",set={"picked":21,"kind":17,"phase":.4})
    add("forbidden",now,render="tile",set={"picked":0,"kind":17})
    add("inactive",now,render="tile",set={"quiet":True,"waitFor":0},frames=16)
    add("event",now,render="tile",set={"quiet":False,"waitFor":0})
    add("done",now,frames=82)

def check_ui(states,names,language):
    sky=states["sky"]
    assert sky["taps"]==5 and not sky["calls"] and sky["angle"]==0,sky
    assert sky["tempLabel"]=="19°" and sky["timeLabel"]=="05:00",sky
    assert f"04 / {COUNT}" in sky["texts"][0],sky
    for key in ("clock", "weather", "calendar", "alarm"):
        assert states[key]["calls"] == [{"method": "androidApp", "args": ["key." + key]}], states[key]
    offline = states["offline"]
    assert offline["panel"] == 3 and offline["tempLabel"] == "--°", offline
    assert offline["calls"][0]["method"] == "screen", offline
    assert any("--°" in s for s in states["settings"]["texts"]), states["settings"]
    assert states["counter"]["panel"] == 1 and states["counter"]["calls"][0]["method"] == "screen"
    assert states["atlas"]["texts"][-COUNT:]==names
    for i in range(COUNT):
        assert states["choose",i]["id"]==i and states["body",i]["id"]==i
    drag=states["drag"]
    assert drag["held"] and drag["pitch"]>0 and drag["angle"]>10,drag
    assert states["hold"]["angle"]==drag["angle"]
    assert not states["up"]["held"] and states["up"]["spin"]==0
    assert states["center"]["angle"]==states["center"]["pitch"]==0
    for i in range(SKIES):
        assert states["sky",i]["sky"]==i
    assert states["restore"]["sky"]==12 and states["restore"]["id"]==28
    assert states["random"]["mixSkies"] and states["next"]["sky"]!=states["random"]["sky"]
    assert states["migration"]["id"]==21 and states["migration"]["sky"]==2
    assert states["migration2"]["sky"]==DATA["homeSky"][28]
    assert states["aligned"]["kind"]==17 and states["forbidden"]["kind"]==-1
    assert states["inactive"]["kind"]==-1 and states["event"]["kind"] in EVENTS[0]
    assert states["done"]["kind"]==-1

def check(classpath, zone, language, start, rollover):
    names = [c["es" if language == "es" else "en"] for c in json.loads(CATALOG.read_text("utf8"))]
    assert len(names) == len(set(names)) == COUNT
    requests = {}

    def add(label, now, **options):
        requests[label] = {"now": now, **options}

    add("start",start,fresh=True,set={"picked":27})
    add("rollover",rollover,restart=True)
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
    assert states["rollover"]["id"]==27
    check_ui(states,names,language)
    print(zone,language,len(states),"checks passed")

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
