#!/usr/bin/env python3
"""Turn a .riv back into a project the Rive tool can preview and rml2riv.py can export.

    python3 -I riv2rml.py <input.riv> <new project folder>

The project holds scene.rml, rive.yaml and the pictures and fonts found in the file.
It stops with a message at anything it cannot put back exactly, rather than dropping it.
"""

import json
import re
import struct
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rivfile import UINTS, VERSION_FILE, kinds, link_space, properties_by_key, read_riv, schema, stop, type_names  # noqa: E402


def decimal(value):
    """The shortest text that reads back as the same 32-bit number."""
    packed = struct.pack("<f", value)
    for digits in range(1, 10):
        text = f"{value:.{digits}g}"
        if struct.pack("<f", float(text)) == packed:
            return text
    return repr(value)


def extension(blob):
    if blob[:4] == b"\x89PNG":
        return "png"
    if blob[:2] == b"\xff\xd8":
        return "jpg"
    if blob[8:12] == b"WEBP":
        return "webp"
    if blob[:4] == b"OTTO":
        return "otf"
    if blob[:4] in (b"\x00\x01\x00\x00", b"true"):
        return "ttf"
    if blob[:4] == b"RIFF" and blob[8:12] == b"WAVE":
        return "wav"
    if blob[:3] == b"ID3" or blob[:2] in (b"\xff\xfb", b"\xff\xf3", b"\xff\xf2"):
        return "mp3"
    if blob[:4] == b"fLaC":
        return "flac"
    return "bin"


class Board:
    def __init__(self, number, values):
        self.number = number
        self.objects = [("Artboard", values, [])]   # (type, values, data binds), by position
        self.animations = []                        # (values, [(tag, values)])
        self.machines = []                          # {"values", "inputs", "layers", "listeners"}
        self.eased = []                             # key frames respelt, as the file had them


def respell(boards):
    """Rewrite two things published files hold that the Rive tool refuses, where the player
    behaves the same either way. Returns what changed, in words."""
    unused = 0
    for board in boards:
        # a key marked "cubicValue" on a plain ease curve: the player eases by the curve
        for _, frames in board.animations:
            for index, (tag, values) in enumerate(frames):
                curve = values.get("interpolatorId")
                if (values.get("interpolationType") == 3 and curve is not None and curve < len(board.objects)
                        and board.objects[curve][0] == "CubicEaseInterpolator"):
                    board.eased.append(values)
                    frames[index] = (tag, {**values, "interpolationType": 2})
        # an action on a reused design's setting can carry a leftover number for an input that
        # does not exist: the player goes by nestedInputId
        for machine in board.machines:
            for listener in machine["listeners"]:
                for index, (tag, values, bound) in enumerate(listener["actions"]):
                    if "nestedInputId" in values and values.get("inputId", 0) >= len(machine["inputs"]):
                        if "inputId" in values:
                            unused += 1
                            kept = {name: value for name, value in values.items() if name != "inputId"}
                            listener["actions"][index] = (tag, kept, bound)
    eased = sum(len(board.eased) for board in boards)
    notes = []
    if eased:
        notes.append(f"{eased} key(s) marked cubicValue on a plain ease curve written as cubic")
    if unused:
        notes.append(f"{unused} leftover input number(s) that match no input left out")
    return notes


def parse(records):
    """Group the flat list of records into assets, converters, view models and artboards."""
    assets, models, boards, curves, converters = [], [], [], [], []
    board = animation = machine = None
    state = transition = condition = listener = None
    owner = None                                    # the latest state or transition
    pending = []                                    # bound values waiting for their owner

    for tag, values in records:
        family = kinds(tag)
        if tag == "Backboard":
            continue
        if tag == "Artboard":
            board = Board(len(boards), values)
            boards.append(board)
            animation = machine = None
        elif board is None:
            if "FileAsset" in family:
                assets.append([tag, values, None])
            elif tag == "FileAssetContents" and assets:
                assets[-1][2] = values.get("bytes")
            elif "KeyFrameInterpolator" in family:
                curves.append((tag, values))
            elif "DataConverter" in family:
                converters.append({"tag": tag, "values": values, "binds": [], "items": []})
            elif tag == "DataConverterGroupItem" and converters:
                converters[-1]["items"].append(values)
            elif "DataBind" in family and converters and not models:
                converters[-1]["binds"].append((tag, values))
            elif tag == "ViewModel":
                models.append({"values": values, "properties": [], "instances": []})
            elif "ViewModelProperty" in family and models:
                models[-1]["properties"].append((tag, values))
            elif "ViewModelInstance" in family and models:
                models[values.get("viewModelId", 0)]["instances"].append((values, []))
                last = models[values.get("viewModelId", 0)]["instances"][-1]
            elif "ViewModelInstanceValue" in family and models:
                last[1].append((tag, values))
            else:
                stop(f"<{tag}> before the first artboard is not supported yet")
        elif tag == "LinearAnimation":
            animation, machine = (values, []), None
            board.animations.append(animation)
        elif tag == "StateMachine":
            machine, animation = {"values": values, "inputs": [], "layers": [], "listeners": []}, None
            board.machines.append(machine)
            state = transition = condition = listener = owner = None
        elif animation:
            if tag not in ("KeyedObject", "KeyedProperty") and "KeyFrame" not in family:
                stop(f"<{tag}> inside an animation is not supported yet")
            animation[1].append((tag, values))
        elif machine:
            if "StateMachineInput" in family:
                machine["inputs"].append((tag, values))
            elif tag == "StateMachineLayer":
                machine["layers"].append({"values": values, "states": []})
                listener = None
            elif "LayerState" in family:
                if pending and "BlendState" not in family:
                    stop(f"<{tag}> has a bound value this script does not follow yet")
                # "children" keeps fired events, transitions and blended animations in file order
                state = owner = {"tag": tag, "values": values, "bound": pending, "children": []}
                pending = []
                machine["layers"][-1]["states"].append(state)
            elif "StateTransition" in family:
                transition = owner = {"tag": tag, "values": values, "fires": [], "conditions": []}
                state["children"].append(("transition", transition))
            elif "BlendAnimation" in family and state:
                state["children"].append(("blend", (tag, values, pending)))
                pending = []
            elif tag == "StateMachineFireEvent" and owner:
                if owner is state:
                    state["children"].append(("fire", values))
                else:
                    owner["fires"].append(values)
            elif "TransitionCondition" in family:
                condition = {"tag": tag, "values": values, "sides": []}
                transition["conditions"].append(condition)
            elif "BindableProperty" in family:
                pending.append((tag, values, []))
            elif "DataBind" in family:
                if not pending:
                    stop("a data link in the state machine has nothing to attach to")
                pending[-1][2].append((tag, values))
            elif "TransitionComparator" in family:
                condition["sides"].append((tag, values, pending))
                pending = []
            elif "StateMachineListener" in family:
                listener = {"tag": tag, "values": values, "actions": []}
                machine["listeners"].append(listener)
            elif "ListenerAction" in family and listener:
                listener["actions"].append((tag, values, pending))
                pending = []
            else:
                stop(f"<{tag}> inside a state machine is not supported yet")
        elif "DataBind" in family:
            board.objects[-1][2].append((tag, values))
        else:
            board.objects.append((tag, values, []))
    if pending:
        stop("a bound value in a state machine has nothing using it")
    return assets, models, boards, curves, converters


class Writer:
    def __init__(self, assets, models, boards, curves, converters):
        self.assets, self.models, self.boards = assets, models, boards
        self.curves, self.converters = curves, converters
        self.states = 0

    # ids are "list:position", so the same file always gives the same text
    def ref(self, space, position, board=None, machine=None, element=None):
        if space in ("component", "event"):
            return f"{100 + board.number}:{position + 1}"
        if space == "animation":
            return f"{1000 + board.number}:{position + 1}"
        if space == "machine":
            return f"{2000 + board.number}:{position + 1}"
        if space == "input":
            return f"{3000 + board.number * 100 + machine}:{position + 1}"
        if space == "artboard":
            return self.ref("component", 0, self.boards[position])
        if space == "asset":
            return f"90:{position + 1}"
        if space == "view model":
            return f"91:{position + 1}"
        if space == "converter":
            return f"92:{position + 1}"
        stop(f"a {space} link on <{element}> is not supported here")

    def element(self, tag, values, skip=(), links=None):
        """One record as an .rml element. `links` turns a reference position into an id."""
        out = ET.Element(tag)
        by_name = {p["name"]: p for p in properties_by_key(tag).values()}
        visible = {p["name"] for p in schema(tag)["properties"]}
        for name, value in values.items():
            if name in skip:
                continue
            prop = by_name[name]
            kind = prop["type"]
            space = link_space(tag, name) if (kind == "Id" or (tag, name) == ("KeyFrameId", "value")) else None
            if space:
                text = links(space, value) if links else None
                if text is None:
                    stop(f"<{tag}> {name} is a link this script does not follow yet")
            elif name not in visible:
                stop(f"<{tag}> {name} is only used by the editor and cannot be written back")
            elif kind == "Id":
                stop(f"<{tag}> {name} is a link this script does not follow yet")
            elif kind == "double":
                text = decimal(value)
            elif kind == "Color":
                text = f"{value:08X}"
            elif kind == "bool":
                text = "true" if value else "false"
            elif kind in UINTS and prop.get("bits"):
                for position, bit in enumerate(prop["bits"]):
                    if value >> position & 1:
                        out.set(bit, "true")
                if value >> len(prop["bits"]):
                    stop(f"<{tag}> {name}={value} uses settings this script does not know")
                continue
            elif kind in UINTS:
                text = str(value)
            elif kind == "String":
                text = value
            else:
                stop(f"<{tag}> {name} is a kind of value ({kind}) not supported yet")
            out.set(name, text)
        return out

    def resolver(self, board, machine=None, extra=None):
        def resolve(space, position):
            if extra and space in extra:
                return extra[space](position)
            if space in ("component", "event", "animation", "machine", "artboard", "asset", "view model",
                         "converter") or (
                    space == "input" and machine is not None):
                return self.ref(space, position, board, machine)
            return None
        return resolve

    def bound(self, parent, bindables):
        for tag, values, binds in bindables:
            holder = self.element(tag, values)
            for bind_tag, bind_values in binds:
                holder.append(self.bind(bind_tag, bind_values))
            parent.append(holder)

    def bind(self, tag, values):
        if tag != "DataBindContext":
            stop(f"<{tag}> is not supported yet")
        path = list(values.get("sourcePathIds", b""))
        if len(path) != 2 or max(path) > 127:
            stop("only links to a value directly on the view model are supported")
        out = self.element(tag, values, skip=("sourcePathIds",), links=self.resolver(None))
        out.set("sourcePathIds", f"91:{path[0] + 1}-{9200 + path[0]}:{path[1] + 1}")
        return out

    # ------------------------------------------------------------ converters
    def converter(self, number):
        entry = self.converters[number]
        out = self.element(entry["tag"], entry["values"], skip=("interpolatorId",))
        out.set("id", self.ref("converter", number))
        if "interpolatorId" in entry["values"]:
            position = entry["values"]["interpolatorId"]
            if position >= len(self.curves):
                stop(f"<{entry['tag']}> uses easing curve {position}, which is missing")
            out.append(self.element(*self.curves[position]))
        for tag, values in entry["binds"]:
            out.append(self.bind(tag, values))
        for values in entry["items"]:
            out.append(self.element("DataConverterGroupItem", values, links=self.resolver(None)))
        return out

    # ------------------------------------------------------------ one artboard
    def artboard(self, board, nested):
        curves = {n for n, (tag, _, _) in enumerate(board.objects) if "KeyFrameInterpolator" in kinds(tag)}
        elements = {}

        def with_curve(tag, values, links):
            """Easing curves sit in a list of their own in a .riv, and inside their user in .rml."""
            out = self.element(tag, values, skip=("interpolatorId",), links=links)
            if "interpolatorId" in values:
                position = values["interpolatorId"]
                if position not in curves:
                    stop(f"<{tag}> uses easing curve {position}, which is missing")
                curve_tag, curve_values, _ = board.objects[position]
                out.insert(0, self.element(curve_tag, curve_values, skip=("parentId",)))
            return out

        def nested_target(position):
            """The artboard a nested animation or input belongs to, found through its parents."""
            values = board.objects[position][1]
            tag = board.objects[position][0]
            while tag != "NestedArtboard":
                position = values.get("parentId", 0)
                tag, values, _ = board.objects[position]
                if position == 0:
                    stop("a nested setting is not inside a nested artboard")
            return self.boards[values["artboardId"]]

        for position, (tag, values, binds) in enumerate(board.objects):
            if position in curves:
                continue
            if "Component" not in kinds(tag) and tag != "Artboard":
                stop(f"<{tag}> on an artboard is not supported yet")
            extra = {
                "nested machine": lambda n, p=position: self.ref("machine", n, nested_target(p)),
                "nested animation": lambda n, p=position: self.ref("animation", n, nested_target(p)),
            }
            if tag.startswith("Nested") and "inputId" in values:
                holder = board.objects[values["parentId"]][1]
                machine = holder["animationId"]
                extra["nested input"] = lambda n, p=position, m=machine: self.ref("input", n, nested_target(p), m)
            out = self.element(tag, values, skip=("parentId",), links=self.resolver(board, extra=extra))
            out.set("id", self.ref("component", position, board))
            for bind_tag, bind_values in binds:
                out.append(self.bind(bind_tag, bind_values))
            elements[position] = out

        root = elements[0]
        for position, out in elements.items():
            if position:
                parent = board.objects[position][1].get("parentId", 0)
                if parent not in elements:
                    stop(f"<{out.tag}> has a missing parent")
                elements[parent].append(out)
        if board.number in nested:
            root.set("isComponent", "true")

        for number, (values, frames) in enumerate(board.animations):
            animation = self.element("LinearAnimation", values)
            animation.set("id", self.ref("animation", number, board))
            keyed = prop = None
            for tag, frame_values in frames:
                if tag == "KeyedObject":
                    keyed = ET.SubElement(animation, tag, self.element(tag, frame_values, links=self.resolver(board)).attrib)
                elif tag == "KeyedProperty":
                    prop = ET.SubElement(keyed, tag, self.element(tag, frame_values).attrib)
                else:
                    prop.append(with_curve(tag, frame_values, self.resolver(board)))
            root.append(animation)

        for number, machine in enumerate(board.machines):
            out = self.element("StateMachine", machine["values"])
            out.set("id", self.ref("machine", number, board))
            links = self.resolver(board, number)
            for position, (tag, values) in enumerate(machine["inputs"]):
                item = self.element(tag, values, links=links)
                item.set("id", self.ref("input", position, board, number))
                out.append(item)
            for layer in machine["layers"]:
                layer_out = self.element("StateMachineLayer", layer["values"])
                first = self.states + 1
                self.states += len(layer["states"])
                state_links = self.resolver(board, number, {"state": lambda n, f=first: f"{10000 + f + n}:1"})
                for position, state in enumerate(layer["states"]):
                    state_out = self.element(state["tag"], state["values"], links=state_links)
                    state_out.set("id", f"{10000 + first + position}:1")
                    self.bound(state_out, state["bound"])
                    blends = f"{20000 + first + position}"
                    inner = self.resolver(board, number, {"state": lambda n, f=first: f"{10000 + f + n}:1",
                                                          "blend animation": lambda n, b=blends: f"{b}:{n + 1}"})
                    blended = 0
                    for kind, item in state["children"]:
                        if kind == "fire":
                            state_out.append(self.element("StateMachineFireEvent", item, links=links))
                            continue
                        if kind == "blend":
                            tag, values, bindables = item
                            blend = self.element(tag, values, links=links)
                            blended += 1
                            blend.set("id", f"{blends}:{blended}")
                            self.bound(blend, bindables)
                            state_out.append(blend)
                            continue
                        transition = item
                        step = with_curve(transition["tag"], transition["values"], inner)
                        for values in transition["fires"]:
                            step.append(self.element("StateMachineFireEvent", values, links=links))
                        for condition in transition["conditions"]:
                            check = self.element(condition["tag"], condition["values"], links=links)
                            for tag, values, bindables in condition["sides"]:
                                side = self.element(tag, values, links=links)
                                self.bound(side, bindables)
                                check.append(side)
                            step.append(check)
                        state_out.append(step)
                    layer_out.append(state_out)
                out.append(layer_out)
            for listener in machine["listeners"]:
                # a listener aimed at a nested artboard names an event inside that artboard
                aimed = {}
                target = listener["values"].get("targetId", 0)
                if "eventId" in listener["values"] and target < len(board.objects) \
                        and "NestedArtboard" in kinds(board.objects[target][0]):
                    inner = self.boards[board.objects[target][1].get("artboardId", 0)]
                    aimed["event"] = lambda n, b=inner: self.ref("component", n, b)
                listener_out = self.element(listener["tag"], listener["values"],
                                            links=self.resolver(board, number, aimed))
                for tag, values, bindables in listener["actions"]:
                    action = self.element(tag, values, links=links)
                    self.bound(action, bindables)
                    listener_out.append(action)
                out.append(listener_out)
            root.append(out)
        return root

    # ------------------------------------------------------------ the project
    def project(self, folder):
        root = ET.Element("Rive", version="1", kind="fragment")
        for number, (tag, values, blob) in enumerate(self.assets):
            out = self.element(tag, values, skip=("assetId",))
            out.set("id", self.ref("asset", number))
            if blob:
                stem = re.sub(r"[^A-Za-z0-9_-]+", "-", values.get("name", tag)).strip("-") or tag
                name = f"{stem}-{number + 1}.{extension(blob)}"
                (folder / name).write_bytes(blob)
                out.set("file", name)
            root.append(out)
        used = {c["values"].get("interpolatorId") for c in self.converters}
        if set(range(len(self.curves))) - used:
            stop("an easing curve outside the artboards has nothing using it")
        for number in range(len(self.converters)):
            root.append(self.converter(number))
        for number, model in enumerate(self.models):
            out = self.element("ViewModel", model["values"])
            out.set("id", self.ref("view model", number))
            for position, (tag, values) in enumerate(model["properties"]):
                item = self.element(tag, values)
                item.set("id", f"{9200 + number}:{position + 1}")
                out.append(item)
            for values, entries in model["instances"]:
                instance = self.element("ViewModelInstance", values, skip=("viewModelId",))
                for tag, entry in entries:
                    prop = entry.get("viewModelPropertyId", 0)
                    item = self.element(tag, entry, skip=("viewModelPropertyId", "parentId"))
                    item.set("viewModelPropertyId", f"{9200 + number}:{prop + 1}")
                    instance.append(item)
                out.append(instance)
            root.append(out)
        nested = {v["artboardId"] for b in self.boards for t, v, _ in b.objects if t == "NestedArtboard"}
        for board in self.boards:
            root.append(self.artboard(board, nested))
        for number in sorted(nested):
            ET.SubElement(root, "ComponentAsset", artboardId=self.ref("artboard", number),
                          name=self.boards[number].objects[0][1].get("name", "Artboard"))
        ET.indent(root, "    ")
        (folder / "scene.rml").write_text(ET.tostring(root, encoding="unicode") + "\n")
        main = self.boards[0].objects[0][1].get("name", "Artboard")
        (folder / "rive.yaml").write_text(f"name: {json.dumps(folder.name)}\nmain: {json.dumps(main)}\n")


def main():
    if len(sys.argv) != 3:
        stop("usage: riv2rml.py <input.riv> <new project folder>")
    source, folder = Path(sys.argv[1]), Path(sys.argv[2])
    if (folder / "scene.rml").exists():
        stop(f"{folder} already holds a project: choose a new folder, so edits are not overwritten")
    records = read_riv(source.read_bytes())
    parts = parse(records)
    assets, boards = parts[0], parts[2]
    notes = respell(boards)
    if not boards:
        stop("the file has no artboard")
    folder.mkdir(parents=True, exist_ok=True)
    Writer(*parts).project(folder)
    (folder / VERSION_FILE).write_text(f"{source.read_bytes()[4]}.{source.read_bytes()[5]}\n")
    print(f"{folder}: {len(records)} entries, {len(boards)} artboard(s), {len(assets)} picture/font file(s)")
    for note in notes:
        print(f"changed, plays the same: {note}")


if __name__ == "__main__":
    type_names()
    main()
