"""Is film.json sound? Finds a mistyped scene, an impossible length or a cut outside its scene before a render does.

usage: python3 scripts/check_config.py        (exits 1 if something is wrong; doctor.py and render_film.sh run it too)
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent


def load():
    """film.json, or one plain line that says where it is broken"""
    try:
        return json.loads((ROOT / "film.json").read_text())
    except ValueError as e:
        sys.exit(f"PROBLEM in film.json: it can't be read: {e}")


def number(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def positive(x):
    return number(x) and x > 0


def problems(film):
    """what is wrong, in words. Later checks need sound tempo and scenes, so those come first"""
    bad = [f"{k} must be a number above 0" for k in ("fps", "bpm") if not positive(film.get(k))]
    if film.get("shape", "wide") not in ("wide", "tall"):
        bad.append(f'shape is "{film["shape"]}", wanted "wide" (16:9) or "tall" (9:16)')
    beats = {}
    for s in film.get("scenes", []):
        if not s.get("id"):
            bad.append(f"a scene has no id: {json.dumps(s)}")
        elif s["id"] in beats:
            bad.append(f'scene "{s["id"]}" is there twice: every scene needs its own id')
        if not positive(s.get("beats")):
            bad.append(f'scene "{s.get("id")}": beats must be a number above 0')
        beats[s.get("id")] = s.get("beats")
    if not beats:
        bad.append("there are no scenes")
    if bad:
        return bad
    beat = 60 / film["bpm"]

    total = 0
    if not film.get("trailer"):  # an empty trailer has no length, and Remotion then refuses the film as well
        bad.append("there is no trailer: list 3 to 5 seconds of scenes. Without it not even the film renders")
    for c in film.get("trailer", []):
        s, at, n = c.get("scene"), c.get("beat", 0), c.get("beats")
        if s not in beats:
            bad.append(f'the trailer uses "{s}", which is not a scene')
        elif not positive(n) or not number(at) or at < 0:
            bad.append(f'trailer cut in "{s}": beat must be 0 or more and beats above 0')
        else:
            total += n * beat
            if at + n > beats[s]:
                bad.append(f'the trailer cut in "{s}" ends after the scene does (beat {at + n} of {beats[s]})')
    if not bad and not 2.99 <= total <= 5.01:
        bad.append(f"the trailer is {total:.2f} s, wanted 3 to 5")

    m = film.get("music", {})
    named = [("groove_from", m.get("groove_from")), ("resolve_at", m.get("resolve_at"))]
    named += [(k, s) for k in ("stop_before", "quiet", "full") for s in m.get(k, [])]
    bad += [f'music.{k} names "{s}", which is not a scene' for k, s in named if s not in beats]

    order, stop = list(beats), m.get("stop_beats")
    if m.get("stop_before") and not positive(stop):
        bad.append("music.stop_beats must be a number above 0: how many beats of silence come before those scenes")
    for s in m.get("stop_before", []) if positive(stop) else []:
        if s == order[0]:
            bad.append(f'music.stop_before names "{s}", the first scene: there is no music before it to stop')
        elif s in beats and stop > beats[order[order.index(s) - 1]]:
            bad.append(f'music.stop_beats is {stop}, longer than the whole scene before "{s}"')
    if not all(isinstance(bar, list) and len(bar) > 2 and all(map(number, bar)) for bar in m.get("chords") or []):
        bad.append("music.chords wants MIDI numbers, one list a bar, the root first: [[48, 60, 64, 67], ...]")

    end, seen = sum(beats.values()) * beat, set()
    for line in film.get("voice", {}).get("lines", []):
        if line.get("id") in seen:
            bad.append(f'voice line "{line["id"]}" is there twice')
        seen.add(line.get("id"))
        if not number(line.get("at")):
            bad.append(f'voice line "{line.get("id")}": at must be a number, the second it starts')
        elif not 0 <= line["at"] < end:
            bad.append(f'voice line "{line.get("id")}" starts at {line.get("at")} s, but the film is {end:.2f} s long')
    return bad


if __name__ == "__main__":
    found = problems(load())
    print("\n".join(f"PROBLEM in film.json: {b}" for b in found) or "film.json is fine")
    sys.exit(bool(found))
