#!/usr/bin/env python3
"""Turn a Rive project written in .rml into a .riv a web page can play, with no Rive account.

    python3 rml2riv.py <project folder> <output.riv>

The Rive tool is only used for the two things it does signed out: checking the project
(`rive --verify`) and describing each element (`rive schema`). This script writes the file itself.
It stops with a message at anything it does not know how to write, rather than guessing.
"""

import struct
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rivfile import RIVE, UINTS, VERSION_FILE, kinds as kinds_of, link_space, schema, stop, varuint  # noqa: E402

# Only the editor reads these. Files published by Rive leave them out.
EDITOR_ONLY = {("ViewModel", "defaultInstanceId"), ("ViewModelInstance", "exports"),
               ("Artboard", "viewModelInstanceId")}
# Settings the Rive tool fills in when they are left out, and without which a file will not load.
FILLED_IN = {
    "TrimPath": {"modeValue": "sequential"},
    # without these the player ignores gaps, padding and margins
    "LayoutComponentStyle": {f"{side}UnitsValue": "points" for side in (
        "gapHorizontal", "gapVertical", "marginLeft", "marginRight", "marginTop", "marginBottom",
        "paddingLeft", "paddingRight", "paddingTop", "paddingBottom")},
}
# What has been tried in a browser. Anything else in a state machine stops the export.
STATE_MACHINE_PARTS = {
    "StateMachineBool", "StateMachineNumber", "StateMachineTrigger", "StateMachineLayer",
    "AnimationState", "AnyState", "EntryState", "ExitState", "StateTransition",
    "TransitionBoolCondition", "TransitionNumberCondition", "TransitionTriggerCondition",
    "TransitionViewModelCondition", "TransitionPropertyViewModelComparator",
    "TransitionValueNumberComparator", "TransitionValueBooleanComparator",
    "StateMachineListenerSingle", "ListenerBoolChange", "ListenerNumberChange", "ListenerTriggerChange",
    "ListenerViewModelChange", "ListenerAlignTarget", "ListenerFireEvent", "StateMachineFireEvent",
    "TransitionValueTriggerComparator", "TransitionSelfComparator", "BlendState1DInput", "BlendState1DViewModel", "BlendStateDirect",
    "BlendAnimation1D", "BlendAnimationDirect", "BlendStateTransition",
}


def kinds(element):
    """The element's type and everything it is built on."""
    return kinds_of(element.tag)


def is_a(element, kind):
    return kind in kinds(element)


def numbered(elements):
    """id to position, which is how a .riv refers to things."""
    return {e.get("id"): n for n, e in enumerate(elements) if e.get("id")}


class Project:
    def __init__(self, root, folder):
        self.records = []          # (type key, [(property key, kind, encoded value)])
        self.folder = folder
        self.assets = [e for e in root if is_a(e, "FileAsset")]
        self.view_models = [e for e in root if e.tag == "ViewModel"]
        self.converters = [e for e in root if is_a(e, "DataConverter")]
        self.artboards = [e for e in root if e.tag == "Artboard"]
        # ComponentAsset only lists reusable artboards for the editor: it is not part of the file
        known = self.assets + self.view_models + self.converters + self.artboards
        others = [e.tag for e in root if e not in known and e.tag != "ComponentAsset"]
        if others:
            stop(f"not supported yet at the top level: {', '.join(sorted(set(others)))}")
        if not self.artboards:
            stop("the project has no artboard")
        # what a reference may point at, for the whole file
        self.tables = {"asset": numbered(self.assets), "view model": numbered(self.view_models),
                       "artboard": numbered(self.artboards), "converter": numbered(self.converters)}

    # ------------------------------------------------------------ references
    def view_model_index(self, ref):
        if ref not in self.tables["view model"]:
            stop(f"no view model with id {ref}")
        return self.tables["view model"][ref]

    def property_index(self, view_model, ref):
        properties = [c for c in view_model if c.tag != "ViewModelInstance"]
        for index, item in enumerate(properties):
            if item.get("id") == ref:
                return index
        stop(f"view model {view_model.get('name')} has no property with id {ref}")

    def converter_index(self, ref):
        for index, converter in enumerate(self.converters):
            if converter.get("id") == ref:
                return index
        stop(f"no converter with id {ref}")

    def links(self, element, tables):
        """The numbers that stand in for every id this element points at."""
        found = {}
        every = {p["name"]: p for p in schema(element.tag, True)["properties"]}
        for name, text in element.attrib.items():
            prop = every.get(name)
            if prop is None or (element.tag, name) in EDITOR_ONLY:
                continue
            if prop["type"] != "Id" and (element.tag, name) != ("KeyFrameId", "value"):
                continue
            space = link_space(element.tag, name)
            if space is None or space not in tables:
                stop(f"<{element.tag}> {name}=\"{text}\" is a link this script does not follow yet")
            if text not in tables[space]:
                stop(f"<{element.tag}> {name}: no {space} with id {text}")
            found[name] = tables[space][text]
        return found

    # ------------------------------------------------------------ writing one element
    def add(self, element, references=None):
        """Write one element. `references` supplies the numbers that stand in for ids."""
        info = schema(element.tag)
        visible = {p["name"]: p for p in info["properties"]}
        every = {p["name"]: p for p in schema(element.tag, True)["properties"]}
        bit_names = {bit: (p["name"], n) for p in every.values() for n, bit in enumerate(p.get("bits", []))}
        values = {}
        for name, text in {**FILLED_IN.get(element.tag, {}), **element.attrib}.items():
            if name == "id" or (element.tag, name) in EDITOR_ONLY:
                continue
            if name in every:
                if name in visible:
                    values[name] = text
            elif name in bit_names:          # written in .rml as its own true/false attribute
                target, position = bit_names[name]
                if text == "true":
                    values[target] = int(values.get(target, 0)) | (1 << position)
            else:
                stop(f"<{element.tag}> has an unknown attribute {name}")
        values.update(references or {})

        fields = []
        for name, value in values.items():
            prop = every[name]
            kind, key = prop["type"], prop["key"]
            if kind in UINTS:
                if isinstance(value, str):
                    named = {v["name"]: v["value"] for v in prop.get("values", [])}
                    if value in named:
                        value = named[value]
                    elif kind != "Id" and value.lstrip("-").isdigit():
                        value = int(value)
                    elif value in ("true", "false"):
                        value = int(value == "true")
                    else:
                        stop(f"<{element.tag}> {name}=\"{value}\" is a link this script does not follow yet")
                fields.append((key, 0, varuint(value)))
            elif kind == "double":
                fields.append((key, 2, struct.pack("<f", float(value))))
            elif kind == "bool":
                fields.append((key, 0, bytes([value in (True, "true", "1")])))
            elif kind == "Color":
                fields.append((key, 3, struct.pack("<I", int(str(value).lstrip("#"), 16))))
            elif kind in ("String", "Bytes", "List<Id>"):
                blob = value.encode() if isinstance(value, str) else value
                fields.append((key, 1, varuint(len(blob)) + blob))
            else:
                stop(f"<{element.tag}> {name} is a kind of value ({kind}) not supported yet")
        self.records.append((info["typeKey"], fields))

    def add_bind(self, bind):
        """A link from a view model value to the element written just before it."""
        if bind.tag != "DataBindContext":
            stop(f"<{bind.tag}> is not supported yet")
        model_ref, *path = bind.get("sourcePathIds", "").split("-")
        if len(path) != 1:
            stop("only links to a value directly on the view model are supported")
        if model_ref == "91:128" and model_ref not in self.tables["view model"] and path[0].startswith("9327:"):
            # riv2rml's spelling of a link a published file left pointing at view model 127,
            # which it does not have. Keep it as it was.
            source = varuint(127) + varuint(int(path[0].split(":")[1]) - 1)
        else:
            model = self.view_model_index(model_ref)
            source = varuint(model) + varuint(self.property_index(self.view_models[model], path[0]))
        references = {"sourcePathIds": source}
        if bind.get("converterId"):
            references["converterId"] = self.converter_index(bind.get("converterId"))
        self.add(bind, references)

    # ------------------------------------------------------------ file-wide parts
    def write_shared(self):
        self.add(ET.Element("Backboard"))
        # each picture or font is followed by the bytes of its file; others refer to it by its order
        for number, asset in enumerate(self.assets, 1):
            name = asset.get("file")
            source = self.folder / (name or "")
            if not name or not source.is_file():
                stop(f"{asset.tag} {asset.get('name')} needs file=\"...\" naming a file in the project")
            record = ET.Element(asset.tag, {k: v for k, v in asset.attrib.items() if k != "file"})
            self.add(record, {"assetId": number})
            self.add(ET.Element("FileAssetContents"), {"bytes": source.read_bytes()})
        # easing curves used by converters come first, numbered in order; identical ones are shared
        curve_number, curve_of = {}, {}
        for converter in self.converters:
            for curve in (c for c in converter if is_a(c, "KeyFrameInterpolator")):
                same = (curve.tag, tuple(sorted((k, v) for k, v in curve.attrib.items() if k != "id")))
                if same not in curve_number:
                    curve_number[same] = len(curve_number)
                    self.add(curve)
                curve_of[converter] = curve_number[same]
        for converter in self.converters:
            references = {}
            if converter in curve_of:
                references["interpolatorId"] = curve_of[converter]
            self.add(converter, references)
            for child in converter:
                if child.tag == "DataConverterGroupItem":
                    self.add(child, {"converterId": self.converter_index(child.get("converterId"))})
                elif is_a(child, "DataBind"):
                    self.add_bind(child)
                elif not is_a(child, "KeyFrameInterpolator"):
                    stop(f"<{child.tag}> inside a converter is not supported yet")
        for number, view_model in enumerate(self.view_models):
            self.add(view_model)
            instances = []
            for child in view_model:
                if child.tag == "ViewModelInstance":
                    instances.append(child)
                else:
                    self.add(child)
            for instance in instances:
                self.add(instance, {"viewModelId": number})
                for value in instance:
                    prop = self.property_index(view_model, value.get("viewModelPropertyId"))
                    self.add(value, {"parentId": 0, "viewModelPropertyId": prop})

    # ------------------------------------------------------------ one artboard
    def inside_artboard(self, board):
        """The artboard's components in file order, with what each sits in."""
        components = []            # (element, parent element); the artboard itself is number 0

        def collect(parent):
            for child in parent:
                if child.tag in ("LinearAnimation", "StateMachine") or is_a(child, "DataBind"):
                    continue
                if not is_a(child, "Component"):
                    stop(f"<{child.tag}> is not supported yet")
                if any(word in child.tag for word in ("Script", "Shader")):
                    stop(f"<{child.tag}>: scripts and shaders need Rive's signing, which needs an account")
                components.append((child, parent))
                collect(child)

        collect(board)
        return components

    def component_numbers(self, board):
        """id to position for an artboard's components, counting the artboard as 0."""
        components = self.inside_artboard(board)
        return {board.get("id"): 0, **{e.get("id"): n for n, (e, _) in enumerate(components, 1) if e.get("id")}}

    def nested_tables(self, element, parent):
        """For settings of a nested artboard, which point at things inside that other artboard."""
        by_id = {b.get("id"): b for b in self.artboards}
        tables = {}
        if element.tag.startswith("Nested") and parent.tag == "NestedArtboard":
            inner = by_id.get(parent.get("artboardId"))
            if inner is not None:
                tables["nested machine"] = numbered(inner.findall("StateMachine"))
                tables["nested animation"] = numbered(inner.findall("LinearAnimation"))
        elif element.tag.startswith("Nested") and parent.tag == "NestedStateMachine":
            for machine in (m for b in self.artboards for m in b.findall("StateMachine")):
                if machine.get("id") == parent.get("animationId"):
                    tables["nested input"] = numbered(c for c in machine if is_a(c, "StateMachineInput"))
        return tables

    def write_artboard(self, board):
        components = self.inside_artboard(board)
        animations = board.findall("LinearAnimation")
        machines = board.findall("StateMachine")

        component_number = self.component_numbers(board)

        # an easing curve written inside a keyframe or transition becomes a component of its own
        curves, curve_number, curve_of = [], {}, {}
        users = [f for a in animations for keyed in a for prop in keyed for f in prop]
        users += [t for m in machines for t in m.iter() if t.tag in ("StateTransition", "BlendStateTransition")]
        for user in users:
            for curve in (c for c in user if is_a(c, "KeyFrameInterpolator")):
                same = (curve.tag, tuple(sorted((k, v) for k, v in curve.attrib.items() if k != "id")))
                if same not in curve_number:
                    curves.append(curve)
                    curve_number[same] = len(components) + len(curves)
                curve_of[user] = curve_number[same]
                if curve.get("id"):
                    component_number[curve.get("id")] = curve_number[same]

        tables = {**self.tables, "component": component_number, "event": component_number,
                  "animation": numbered(animations), "machine": numbered(machines)}

        def write(element, inside=tables, references=None):
            self.add(element, {**self.links(element, inside), **(references or {})})

        def with_binds(element):
            for bind in (c for c in element if is_a(c, "DataBind")):
                self.add_bind(bind)

        position = {board: 0, **{e: n for n, (e, _) in enumerate(components, 1)}}
        write(board)
        with_binds(board)
        for element, parent in components:
            inside = {**tables, **self.nested_tables(element, parent)}
            write(element, inside, {"parentId": position[parent]})
            with_binds(element)
        for curve in curves:
            write(curve)

        for animation in animations:
            write(animation)
            for keyed in animation:
                write(keyed)
                for prop in keyed:
                    write(prop)
                    for frame in prop:
                        write(frame, references={"interpolatorId": curve_of[frame]} if frame in curve_of else None)

        for machine in machines:
            write(machine)
            inputs = [c for c in machine if is_a(c, "StateMachineInput")]
            inside = {**tables, "input": numbered(inputs)}

            def part(element):
                if element.tag not in STATE_MACHINE_PARTS:
                    stop(f"<{element.tag}> in a state machine is not supported yet")
                # a bound value comes before the element that reads or changes it
                bound = [c for c in element if is_a(c, "BindableProperty")]
                for bindable in bound:
                    self.add(bindable)
                    with_binds(bindable)
                # a listener aimed at a nested artboard names an event inside that artboard
                seen = inside
                if is_a(element, "StateMachineListener") and element.get("eventId"):
                    for target, _ in components:
                        if target.get("id") == element.get("targetId") and is_a(target, "NestedArtboard"):
                            inner = {b.get("id"): b for b in self.artboards}.get(target.get("artboardId"))
                            if inner is not None:
                                seen = {**inside, "event": self.component_numbers(inner)}
                write(element, seen, {"interpolatorId": curve_of[element]} if element in curve_of else None)
                children = [c for c in element if c not in bound and not is_a(c, "KeyFrameInterpolator")]
                if element.tag == "StateMachineLayer":
                    inside["state"] = numbered(children)
                if is_a(element, "LayerState"):
                    inside["blend animation"] = numbered(c for c in children if is_a(c, "BlendAnimation"))
                for child in children:
                    part(child)

            for group in (inputs, machine.findall("StateMachineLayer"),
                          [c for c in machine if c not in inputs and c.tag != "StateMachineLayer"]):
                for element in group:
                    part(element)

    # ------------------------------------------------------------ the file
    def bytes(self, minor=0):
        field_types = {}
        for _, fields in self.records:
            for key, field_type, _value in fields:
                field_types[key] = field_type
        out = bytearray(b"RIVE" + varuint(7) + varuint(minor) + varuint(1))
        # the list of properties used, so a player can step over any it does not know
        keys = sorted(field_types)
        for key in keys:
            out += varuint(key)
        out += varuint(0)
        for start in range(0, len(keys), 4):
            packed = 0
            for position, key in enumerate(keys[start:start + 4]):
                packed |= field_types[key] << (2 * position)
            out += struct.pack("<I", packed)
        for type_key, fields in self.records:
            out += varuint(type_key)
            for key, _field_type, value in fields:
                out += varuint(key) + value
            out += varuint(0)
        return bytes(out)


def main():
    if len(sys.argv) != 3:
        stop("usage: rml2riv.py <project folder> <output.riv>")
    folder, output = Path(sys.argv[1]), Path(sys.argv[2])
    if not Path(RIVE).exists():
        stop("the rive command was not found")
    scripts = [p.name for ending in ("*.luau", "*.wgsl") for p in folder.rglob(ending) if "build" not in p.parts]
    if scripts:
        stop(f"scripts and shaders need Rive's signing, which needs an account: {', '.join(scripts)}")
    check = subprocess.run([RIVE, str(folder), "--verify"], capture_output=True, text=True, stdin=subprocess.DEVNULL)
    if check.returncode:
        stop("the project has errors:\n" + (check.stdout + check.stderr)[-3000:])

    root = ET.Element("Rive")
    for source in sorted(p for p in folder.rglob("*.rml") if "build" not in p.parts):
        root.extend(list(ET.parse(source).getroot()))
    project = Project(root, folder)
    project.write_shared()
    for board in project.artboards:
        project.write_artboard(board)
    version = folder / VERSION_FILE
    major, _, minor = (version.read_text().strip() if version.exists() else "7.3").partition(".")
    if major != "7" or not minor.isdigit():
        stop(f"{VERSION_FILE} must hold a version such as 7.3")
    data = project.bytes(int(minor))
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(data)
    print(f"{output}: {len(data) / 1024:.1f} KB, {len(project.records)} entries")


if __name__ == "__main__":
    main()
