#!/usr/bin/env python3
"""Check that a rebuilt .riv holds the same things as the one it came from.

    python3 -I compare.py <original.riv> <rebuilt.riv>

Checks the file version, that every entry has the same settings, and that every entry points at
the same things. It does not check the order of entries, so compare the two in a browser as well.
"""

import sys
import tempfile
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rivfile import kinds, link_space, properties_by_key, read_riv, stop, type_names  # noqa: E402
from riv2rml import Writer, parse, respell  # noqa: E402


def settings(records):
    """Every entry without the numbers that only say where other entries are."""
    entries, curves = Counter(), set()
    boards = parse(records)[2]
    respell(boards)
    eased = {id(values) for board in boards for values in board.eased}
    for tag, values in records:
        if id(values) in eased:               # riv2rml writes these as "cubic", which plays the same
            values = {**values, "interpolationType": 2}
        types = {p["name"]: p["type"] for p in properties_by_key(tag).values()}
        kept = []
        for name, value in values.items():
            position = types[name] == "Id" and link_space(tag, name)
            if position or (tag, name) == ("KeyFrameId", "value") or name in (
                    "assetId", "sourcePathIds", "viewModelPropertyId", "viewModelId", "parentId"):
                continue
            kept.append((name, value))
        entry = (tag, tuple(sorted(kept)))
        if "KeyFrameInterpolator" in kinds(tag):
            curves.add(entry)          # identical easing curves may be stored once or many times
        else:
            entries[entry] += 1
    return entries, curves


def wiring(records):
    """The project as text, with ids renamed in the order they appear."""
    with tempfile.TemporaryDirectory() as temporary:
        folder = Path(temporary) / "project"
        folder.mkdir()
        parts = parse(records)
        respell(parts[2])
        Writer(*parts).project(folder)
        root = ET.parse(folder / "scene.rml").getroot()
    names = {}
    for element in root.iter():
        if element.get("id"):
            names[element.get("id")] = f"#{len(names)}"
    lines = []

    def walk(element, depth):
        attributes = []
        for name, value in sorted(element.attrib.items()):
            if name == "sourcePathIds":
                value = "-".join(names.get(part, part) for part in value.split("-"))
            attributes.append(f"{name}={names.get(value, value)}")
        lines.append("  " * depth + " ".join([element.tag, *attributes]))
        for child in element:
            walk(child, depth + 1)

    walk(root, 0)
    return lines


def describe(entry):
    tag, values = entry
    return f"{tag} " + " ".join(f"{n}={v!r}"[:60] for n, v in values)


def main():
    if len(sys.argv) != 3:
        stop("usage: compare.py <original.riv> <rebuilt.riv>")
    data = [Path(p).read_bytes() for p in sys.argv[1:]]
    first, second = (read_riv(d) for d in data)
    problems = []
    if data[0][4:6] != data[1][4:6]:
        problems.append(f"file version differs: original {data[0][4]}.{data[0][5]}, rebuilt {data[1][4]}.{data[1][5]}")
    (entries_a, curves_a), (entries_b, curves_b) = settings(first), settings(second)
    problems += [f"only in the original ({n}x): {describe(e)}" for e, n in (entries_a - entries_b).items()]
    problems += [f"only in the rebuilt ({n}x): {describe(e)}" for e, n in (entries_b - entries_a).items()]
    problems += [f"easing curve missing: {describe(e)}" for e in curves_a - curves_b]
    problems += [f"easing curve added: {describe(e)}" for e in curves_b - curves_a]
    lines_a, lines_b = wiring(first), wiring(second)
    if lines_a != lines_b:
        different = [i for i, (a, b) in enumerate(zip(lines_a, lines_b)) if a != b]
        at = different[0] if different else min(len(lines_a), len(lines_b))
        problems.append(f"structure differs from line {at + 1} ({len(different)} lines):\n"
                        f"  original: {lines_a[at:at + 3]}\n  rebuilt:  {lines_b[at:at + 3]}")
    if problems:
        print("\n".join(problems[:30]))
        sys.exit(f"{len(problems)} difference(s)")
    print(f"same: {len(first)} entries in the original, {len(second)} in the rebuilt file, "
          f"matching settings and structure")


if __name__ == "__main__":
    type_names()
    main()
