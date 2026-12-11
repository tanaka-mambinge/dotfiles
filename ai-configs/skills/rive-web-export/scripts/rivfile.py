"""What rml2riv.py and riv2rml.py both need to know about Rive files."""

import json
import os
import shutil
import struct
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache

RIVE = shutil.which("rive") or os.path.expanduser("~/.rive/bin/rive")
UINTS = {"uint", "uint8", "uint16", "int", "Id"}
# A project file naming the format version to export. The player lays some things out differently by version.
VERSION_FILE = "riv-version.txt"
# How the file says a value is stored, for properties a player does not know.
UINT, BLOB, DOUBLE, COLOUR = 0, 1, 2, 3


def stop(message):
    sys.exit(f"{os.path.basename(sys.argv[0])}: {message}")


def ask_rive(*arguments):
    command = [RIVE, "schema", *arguments, "--json"]
    result = subprocess.run(command, capture_output=True, text=True, stdin=subprocess.DEVNULL)
    try:
        return json.loads(result.stdout)
    except json.JSONDecodeError:
        stop(f"rive schema {' '.join(arguments)}: {(result.stderr or result.stdout).strip()[:200]}")


@lru_cache(maxsize=None)
def schema(type_name, everything=False):
    return ask_rive(type_name, *(["--all"] if everything else []))


def kinds(tag):
    """The type and everything it is built on."""
    return {tag, *schema(tag)["extends"]}


@lru_cache(maxsize=None)
def type_names():
    """Type number (as written in a .riv) to type name."""
    names = ask_rive("--list")
    with ThreadPoolExecutor(16) as pool:
        found = pool.map(lambda name: (schema(name, True).get("typeKey"), name), names)
        return {number: name for number, name in found if number is not None}


@lru_cache(maxsize=None)
def properties_by_key(type_name):
    return {p["key"]: p for p in schema(type_name, True)["properties"]}


def link_space(tag, name):
    """Which numbered list a reference attribute points into. In a .riv a reference is a position."""
    if name == "stateToId":
        return "state"
    if name == "inputId":
        return "nested input" if tag.startswith("Nested") else "input"
    if name == "animationId":
        return {"NestedStateMachine": "nested machine", "NestedSimpleAnimation": "nested animation",
                "NestedRemapAnimation": "nested animation"}.get(tag, "animation")
    if name in ("xId", "yId"):
        return "animation"
    if name == "defaultStateMachineId":
        return "machine"
    if name == "artboardId":
        return "artboard"
    if name == "fontAssetId" or (name == "assetId" and tag in ("Image", "AudioEvent")):
        return "asset"
    if name == "exitBlendAnimationId":
        return "blend animation"
    if name == "eventId":
        return "event"          # a component: of a nested artboard, for a listener aimed at one
    if name == "converterId":
        return "converter"
    if name == "viewModelId":
        return "view model"
    if tag == "KeyFrameId" and name == "value":
        return "component"
    if name in ("parentId", "styleId", "targetId", "sourceId", "objectId", "activeComponentId",
                "handleSourceId", "interpolatorId", "nestedInputId", "boneId", "drawTargetId", "drawableId"):
        return "component"
    return None


def varuint(number):
    out = bytearray()
    while True:
        byte = number & 0x7F
        number >>= 7
        out.append(byte | (0x80 if number else 0))
        if not number:
            return bytes(out)


def read_riv(data):
    """A .riv as a list of (type name, {property name: value}). Stops at anything unknown."""
    if data[:4] != b"RIVE":
        stop("this is not a .riv file")
    position = 4

    def number():
        nonlocal position
        value = shift = 0
        while True:
            byte = data[position]
            position += 1
            value |= (byte & 127) << shift
            shift += 7
            if byte < 128:
                return value

    major, _minor, _file_id = number(), number(), number()
    if major != 7:
        stop(f"file format {major} is not supported")
    keys = []
    while key := number():
        keys.append(key)
    position += 4 * ((len(keys) + 3) // 4)
    names = type_names()
    records = []
    while position < len(data):
        type_key = number()
        if type_key not in names:
            stop(f"record {len(records)} has a type this Rive version does not describe ({type_key})")
        tag = names[type_key]
        values = {}
        while key := number():
            prop = properties_by_key(tag).get(key)
            if prop is None:
                stop(f"<{tag}> has a property this Rive version does not describe ({key})")
            kind = prop["type"]
            if kind == "double":
                value = struct.unpack_from("<f", data, position)[0]
                position += 4
            elif kind == "Color":
                value = struct.unpack_from("<I", data, position)[0]
                position += 4
            elif kind == "bool":
                value = bool(data[position])
                position += 1
            elif kind in UINTS:
                value = number()
            elif kind in ("String", "Bytes", "List<Id>", "FractionalIndex"):
                length = number()
                value = data[position:position + length]
                position += length
                if kind == "String":
                    value = value.decode("utf-8")
            else:
                stop(f"<{tag}> {prop['name']} is a kind of value ({kind}) not supported yet")
            values[prop["name"]] = value
        records.append((tag, values))
    return records
