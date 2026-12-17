# -*- coding: utf-8 -*-
#
# Copyright (C) 2021 - 2026 Synopsys, Inc. and ANSYS, Inc. All rights reserved.
# SPDX-License-Identifier: MIT
#
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in all
# copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.

"""Stack-up Merger - PyAEDT extension.

Merges two Ansys control-file (technology XML) stack-ups into one XML file. The left
stack-up is inserted into the right (reference / base) stack-up, either above / below a
selected layer or at a given elevation, using the *insert*, *overlay* or *replace*
placement. The module is self-contained: the stack-up model, the merge engine and the option
resolution are included below.

The extension follows the standard PyAEDT three-layer pattern:

* ``StackupMergerExtensionData`` - typed :class:`ExtensionCommonData` dataclass,
* ``StackupMergerExtension`` - themed Tkinter UI (project-level extension),
* ``main`` - backend that loads, merges and writes the stack-ups (also used in batch mode).
"""

from __future__ import annotations

import copy
from dataclasses import dataclass
from dataclasses import field
import os
import subprocess  # nosec
import tempfile
import tkinter
from tkinter import filedialog
from tkinter import messagebox
from tkinter import ttk
import xml.etree.ElementTree as ET  # nosec

from defusedxml.ElementTree import DefusedXMLParser
from defusedxml.ElementTree import parse as defused_parse

from ansys.aedt.core.extensions.misc import ExtensionCommonData
from ansys.aedt.core.extensions.misc import ExtensionProjectCommon
from ansys.aedt.core.extensions.misc import get_arguments

# =========================================================================== #
# Stack-up model and merge engine
#
# Conventions (as used by AEDT / HFSS 3D Layout GDS import control files):
#   * Dielectrics are listed top -> bottom; the bottom of the lowest dielectric is z = 0.
#   * Conductor layers carry an absolute Elevation (bottom) and a Thickness.
#   * Vias connect a StartLayer and a StopLayer (conductor TargetLayer names).
# =========================================================================== #
CONTROL_NS = "http://www.ansys.com/control"
ET.register_namespace("c", CONTROL_NS)

UNIT_TO_M = {
    "m": 1.0,
    "meter": 1.0,
    "cm": 1e-2,
    "mm": 1e-3,
    "um": 1e-6,
    "micron": 1e-6,
    "nm": 1e-9,
    "mil": 25.4e-6,
    "in": 0.0254,
    "inch": 0.0254,
}


class MergeError(Exception):
    """Raised when two stack-ups cannot be merged with the requested options."""


def local(tag) -> str:
    return tag.rsplit("}", 1)[-1] if isinstance(tag, str) else ""


def child(parent, name):
    if parent is None:
        return None
    for c in parent:
        if local(c.tag) == name:
            return c
    return None


def to_float(value, default=None):
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def fmt(value: float) -> str:
    s = f"{value:.9f}".rstrip("0").rstrip(".")
    return "0" if s in ("", "-0") else s


def unit_factor(src: str, dst: str) -> float:
    s, d = (src or "um").lower(), (dst or "um").lower()
    if s not in UNIT_TO_M or d not in UNIT_TO_M:
        raise MergeError(f"Unsupported length unit conversion '{src}' -> '{dst}'.")
    return UNIT_TO_M[s] / UNIT_TO_M[d]


def _canon(elem) -> str:
    """Canonical string of an element (for material equality checks)."""
    parts = [local(elem.tag), repr(sorted(elem.attrib.items())), (elem.text or "").strip()]
    parts += [_canon(c) for c in elem if isinstance(c.tag, str)]
    return "|".join(parts)


def _tname(elem) -> str:
    """Layer name of a conductor / via element.

    Control files written by the GDS importer carry ``TargetLayer`` (``Name`` is then the GDS layer);
    files converted from technology files only carry ``Name``.
    """
    return elem.get("TargetLayer") or elem.get("Name", "")


def _unique(name: str, taken: set) -> str:
    if name not in taken:
        return name
    i = 2
    while f"{name}{i}" in taken:
        i += 1
    return f"{name}{i}"


@dataclass(eq=False)
class Item:
    kind: str  # "dielectric" | "conductor" | "via"
    elem: ET.Element
    elevation: float = 0.0  # bottom elevation (stack-up length unit)
    thickness: float = 0.0
    origin: str = ""  # filled for merged stack-ups
    note: str = ""
    diel_like: bool = False  # conductor layer whose material is a dielectric

    @property
    def name(self) -> str:
        return self.elem.get("Name", "")

    @property
    def target(self) -> str:
        return _tname(self.elem)

    @property
    def material(self) -> str:
        return self.elem.get("Material", "")

    @property
    def color(self) -> str:
        c = self.elem.get("Color")
        if c:
            return c
        return {"dielectric": "#3b5d46", "conductor": "#c8a040"}.get(self.kind, "#8888cc")

    @property
    def top(self) -> float:
        return self.elevation + self.thickness

    @property
    def label(self) -> str:
        if self.kind == "dielectric":
            return self.name
        return self.target or self.name

    def describe(self) -> str:
        if self.kind == "dielectric":
            what = f"Dielectric  {self.name}"
        elif self.kind == "conductor" and self.diel_like:
            what = f"Dielectric-as-conductor  {self.target}"
        elif self.kind == "conductor":
            gds = f"  (GDS {self.name}:{self.elem.get('GDSDataType', '-')})" if self.elem.get("TargetLayer") else ""
            what = f"Conductor  {self.target}{gds}"
        else:
            what = f"Via  {self.target}"
        return f"{what}   [{fmt(self.elevation)} .. {fmt(self.top)}]"


class Stackup:
    def __init__(self, root: ET.Element, path: str | None = None):
        self.root = root
        self.path = path
        stackup_elem = next((e for e in root.iter() if local(e.tag) == "Stackup"), None)
        if stackup_elem is None:
            raise ValueError("No <Stackup> section found in the XML file.")
        elayers = child(stackup_elem, "ELayers")
        if elayers is None:
            raise ValueError("No <ELayers> section found inside <Stackup>.")
        self.stackup_elem: ET.Element = stackup_elem
        self.elayers: ET.Element = elayers
        self.unit = self.elayers.get("LengthUnit", "um")
        self.dielectrics: list[Item] = []
        self.conductors: list[Item] = []
        self.vias: list[Item] = []
        self.warnings: list[str] = []
        self._parse()

    # ------------------------------------------------------------------ parsing
    @classmethod
    def load(cls, path: str) -> Stackup:
        parser = DefusedXMLParser(target=ET.TreeBuilder(insert_comments=True))
        tree = defused_parse(path, parser=parser)
        return cls(tree.getroot(), path)

    @staticmethod
    def _layers(section):
        return [e for e in section if local(e.tag) == "Layer"] if section is not None else []

    def _parse(self):
        self.mat_sigma = {}
        for m in self.material_elems():
            c = child(m, "Conductivity")
            d = child(c, "Double")
            raw = d.text if d is not None else (c.text if c is not None else None)
            self.mat_sigma[m.get("Name")] = to_float(raw)

        d_sec = child(self.elayers, "Dielectrics")
        # elevations in the file are absolute; internally z = 0 is the bottom of the dielectric stack
        self.z_offset = to_float(d_sec.get("BaseElevation"), 0.0) if d_sec is not None else 0.0
        d_elems = self._layers(d_sec)
        z = sum(to_float(e.get("Thickness"), 0.0) for e in d_elems)
        for e in d_elems:
            t = to_float(e.get("Thickness"), 0.0)
            z -= t
            self.dielectrics.append(Item("dielectric", e, z, t))

        c_elems = self._layers(child(self.elayers, "Layers"))
        known = {}
        for e in c_elems:
            el = to_float(e.get("Elevation"))
            if el is not None:
                known.setdefault(_tname(e), (el - self.z_offset, to_float(e.get("Thickness"))))
        for e in c_elems:
            ref = known.get(_tname(e))
            el = to_float(e.get("Elevation"))
            th = to_float(e.get("Thickness"))
            note = ""
            if el is not None:
                el -= self.z_offset
            else:
                el = ref[0] if ref else 0.0
                note = "elevation inherited" if ref else "no elevation (assumed 0)"
            if th is None:
                th = ref[1] if ref and ref[1] is not None else 0.0
            it = Item("conductor", e, el, th, note=note)
            mat = e.get("Material", "")
            if mat in self.mat_sigma:
                s = self.mat_sigma[mat]
                it.diel_like = s is None or s < 1e4
            self.conductors.append(it)

        levels = self.levels()
        for e in self._layers(child(self.elayers, "Vias")):
            a, b = levels.get(e.get("StartLayer")), levels.get(e.get("StopLayer"))
            if a and b:
                lo, hi = sorted((a, b))
                self.vias.append(Item("via", e, lo[1], max(0.0, hi[0] - lo[1])))
            else:
                self.vias.append(Item("via", e, 0.0, 0.0, note="start/stop layer not found"))
                self.warnings.append(f"Via '{_tname(e)}' references an unknown layer.")

    # ------------------------------------------------------------------ queries
    def levels(self) -> dict:
        """TargetLayer -> (bottom, top) over all conductor entries."""
        out = {}
        for c in self.conductors:
            b, t = out.get(c.target, (c.elevation, c.top))
            out[c.target] = (min(b, c.elevation), max(t, c.top))
        return out

    @property
    def dielectric_height(self) -> float:
        return sum(d.thickness for d in self.dielectrics)

    @property
    def height(self) -> float:
        tops = [c.top for c in self.conductors] + [self.dielectric_height]
        return max(tops) if tops else 0.0

    def material_elems(self) -> list:
        mats = child(self.stackup_elem, "Materials")
        return [m for m in mats if local(m.tag) == "Material"] if mats is not None else []

    def all_items(self) -> list[Item]:
        order = {"conductor": 0, "via": 1, "dielectric": 2}
        return sorted(
            self.dielectrics + self.conductors + self.vias, key=lambda i: (-i.top, -i.elevation, order[i.kind])
        )

    def summary(self) -> str:
        return (
            f"{len(self.dielectrics)} dielectrics, {len(self.conductors)} conductor entries, "
            f"{len(self.vias)} vias - height {fmt(self.height)} {self.unit}"
        )

    # ------------------------------------------------------------------ output
    def to_string(self) -> str:
        root = copy.deepcopy(self.root)
        ET.indent(root, space="  ")
        return ET.tostring(root, encoding="unicode")

    def write(self, path: str):
        tree = ET.ElementTree(copy.deepcopy(self.root))
        ET.indent(tree, space="  ")
        tree.write(path, encoding="UTF-8", xml_declaration=True)


@dataclass
class MergeOptions:
    z_start: float  # bottom of the inserted stack-up (base length unit)
    placement: str = "insert"  # "insert": push base layers up | "embed": overlay, no shift |
    # "replace": overlay, base layers/vias in the range are cut or removed
    tie_shift: bool = True  # insert: zero-thickness base layers exactly at z_start move up
    keep_down: tuple = ()  # base TargetLayers that never move (e.g. "above selected layer")
    flip: bool = False  # flip the inserted stack-up upside down
    suffix: str = "_A"  # suffix for conflicting names coming from the inserted file
    sections: str = "base"  # other control-file sections: "base" | "inserted" | "none"
    convert_dielectrics: bool = True  # inserted dielectrics -> conductor layers (materials kept)
    fill: str = "above"  # insert+convert gap filler: "above" | "below" | "material"
    fill_material: str = ""  # material for fill == "material"
    fill_from: str = "base"  # file defining fill_material: "base" | "inserted"


@dataclass
class MergeResult:
    stackup: Stackup
    z_start: float
    z_end: float
    report: list = field(default_factory=list)


def inserted_height(base: Stackup, ins: Stackup) -> float:
    """Height the inserted stack-up occupies, expressed in the base length unit."""
    f = unit_factor(ins.unit, base.unit)
    h = ins.dielectric_height if ins.dielectric_height > 0 else ins.height
    return h * f


def converts_dielectrics(base: Stackup, opt: MergeOptions) -> bool:
    """Dielectrics are converted only when the inserted stack-up lands inside the base dielectric
    stack; above the topmost / below the bottommost dielectric they stay dielectrics.
    """
    if not opt.convert_dielectrics or opt.placement == "replace":
        return False
    eps = 1e-9 * max(1.0, base.height)
    above_top = opt.z_start >= base.dielectric_height - eps
    below_bottom = opt.placement == "insert" and opt.z_start <= eps
    return not (above_top or below_bottom)


def merge_stackups(base: Stackup, ins: Stackup, opt: MergeOptions) -> MergeResult:
    rep: list[str] = []
    f = unit_factor(ins.unit, base.unit)
    if f != 1.0:
        rep.append(f"INFO  Inserted stack-up converted from {ins.unit} to {base.unit} (x{f:g}).")
    H = inserted_height(base, ins)
    if H <= 0:
        raise MergeError("The inserted stack-up has zero height.")
    zs = float(opt.z_start)
    ze = zs + H
    eps = 1e-9 * max(1.0, base.height, H)
    base_top = base.dielectric_height
    if zs < -eps:
        raise MergeError(f"Insertion elevation {fmt(zs)} is below the bottom of the base stack-up (0).")
    if zs > base_top + eps:
        raise MergeError(
            f"Insertion elevation {fmt(zs)} is above the top of the base dielectric "
            f"stack ({fmt(base_top)} {base.unit})."
        )
    insert = opt.placement == "insert"
    replace = opt.placement == "replace"
    suffix = opt.suffix or "_A"
    origin: dict[int, str] = {}
    note: dict[int, str] = {}

    # ---------------------------------------------------------- materials
    base_mats = {m.get("Name"): m for m in base.material_elems()}
    taken = set(base_mats)
    new_mats, mat_map = [], {}
    for m in ins.material_elems():
        nm = m.get("Name")
        if nm in base_mats:
            if _canon(base_mats[nm]) == _canon(m):
                rep.append(f"INFO  Material '{nm}' identical in both files - shared.")
                continue
            new = _unique(nm + suffix, taken)
            mat_map[nm] = new
            rep.append(f"WARN  Material '{nm}' differs between files - inserted copy renamed '{new}'.")
            nm = new
        mc = copy.deepcopy(m)
        mc.set("Name", nm)
        taken.add(nm)
        new_mats.append(mc)

    # ---------------------------------------------------------- inserted items (copied)
    def flip_z(b, t):
        return (H / f - (b + t), t) if opt.flip else (b, t)

    ins_d: list[tuple[ET.Element, float, float]] = []
    src_d = list(reversed(ins.dielectrics)) if opt.flip else ins.dielectrics
    for it in src_d:
        b, t = flip_z(it.elevation, it.thickness)
        ins_d.append((copy.deepcopy(it.elem), zs + b * f, t * f))
    ins_c: list[tuple[ET.Element, float, float]] = []
    dlike_ids: set = set()
    for it in ins.conductors:
        b, t = flip_z(it.elevation, it.thickness)
        if b < -1e-9 or b + t > H / f + 1e-9:
            rep.append(f"WARN  Inserted conductor '{it.target}' extends outside the inserted dielectric stack.")
        ins_c.append((copy.deepcopy(it.elem), zs + b * f, t * f))
        if it.diel_like:
            dlike_ids.add(id(ins_c[-1][0]))
    ins_v = [copy.deepcopy(it.elem) for it in ins.vias]
    if opt.flip:
        for v in ins_v:
            s, p = v.get("StartLayer"), v.get("StopLayer")
            v.set("StartLayer", p or "")
            v.set("StopLayer", s or "")
        rep.append("INFO  Inserted stack-up flipped upside down (via start/stop layers swapped).")

    all_ins_elems = [e for e, _, _ in ins_d] + [e for e, _, _ in ins_c] + ins_v
    if mat_map:
        for e in all_ins_elems:
            for sub in e.iter():
                m = sub.get("Material")
                if m in mat_map:
                    sub.set("Material", mat_map[m])

    # inserted dielectrics -> conductor layers (material definition kept)
    conv_ids: set = set()
    if opt.convert_dielectrics and ins_d and not replace and not converts_dielectrics(base, opt):
        rep.append(
            "INFO  Inserted above the topmost / below the bottommost dielectric - "
            "inserted dielectrics are kept as dielectrics."
        )
    if converts_dielectrics(base, opt) and ins_d:
        conv: list[tuple[ET.Element, float, float]] = []
        for e, b, t in ins_d:
            ce = ET.Element(e.tag)
            ce.set("Color", e.get("Color", "#3b5d46"))
            ce.set("Elevation", fmt(b))
            ce.set("Material", e.get("Material", ""))
            ce.set("Name", e.get("Name", ""))
            ce.set("TargetLayer", e.get("Name", ""))
            ce.set("Thickness", fmt(t))
            ce.set("Type", "conductor")
            conv.append((ce, b, t))
            conv_ids.add(id(ce))
        rep.append(
            f"INFO  {len(conv)} inserted dielectric(s) converted to conductor layers "
            f"(materials kept). Assign GDS layer numbers (Name/GDSDataType) if geometry "
            f"should be drawn on them."
        )
        ins_c = conv + ins_c
        ins_d = []

    # dielectric names
    d_taken = {d.name for d in base.dielectrics}
    for e, _, _ in ins_d:
        nm = e.get("Name", "")
        if nm in d_taken:
            new = _unique(nm + suffix, d_taken)
            e.set("Name", new)
            rep.append(f"WARN  Dielectric name '{nm}' already used - inserted layer renamed '{new}'.")
            nm = new
        d_taken.add(nm)

    # target layer names (shared by conductors and vias)
    t_taken = {c.target for c in base.conductors} | {v.target for v in base.vias}
    tl_map, seen = {}, set()
    for name in [_tname(e) for e, _, _ in ins_c] + [_tname(v) for v in ins_v]:
        if name in seen or not name:
            continue
        seen.add(name)
        if name in t_taken:
            tl_map[name] = _unique(name + suffix, t_taken | set(tl_map.values()))
            rep.append(f"WARN  Layer name '{name}' already used - inserted layer renamed '{tl_map[name]}'.")
        t_taken.add(tl_map.get(name, name))
    if tl_map:
        for e in [e for e, _, _ in ins_c] + ins_v:
            for attr in ("TargetLayer", "StartLayer", "StopLayer"):
                if e.get(attr) in tl_map:
                    e.set(attr, tl_map[e.get(attr)])
            if e.get("TargetLayer") is None and e.get("Name") in tl_map:
                e.set("Name", tl_map[e.get("Name")])

    # GDS layer/datatype collisions
    gds_base = {(c.name, c.elem.get("GDSDataType")): c.target for c in base.conductors + base.vias}
    for e in [e for e, _, _ in ins_c] + ins_v:
        if e.get("GDSDataType") is None:
            continue
        name = e.get("Name")
        if not name:
            continue
        key = (name, e.get("GDSDataType"))
        if key in gds_base and gds_base[key] != e.get("TargetLayer"):
            rep.append(
                f"WARN  GDS layer {key[0]}:{key[1]} used by '{gds_base[key]}' (base) and "
                f"'{e.get('TargetLayer')}' (inserted)."
            )

    # ---------------------------------------------------------- dielectrics
    out_d: list[tuple[ET.Element, float, float]] = []  # [elem, bottom, thickness]

    def part(it: Item, b: float, t: float, tag: str):
        e = copy.deepcopy(it.elem)
        e.set("Thickness", fmt(t))
        if tag:
            e.set("Name", _unique(f"{it.name}{tag}", d_taken))
            d_taken.add(e.get("Name", ""))
        origin[id(e)] = "B (split)" if tag else "B (trimmed)"
        out_d.append((e, b, t))

    for it in base.dielectrics:
        b, t = it.elevation, it.top
        if t <= zs + eps:
            e = copy.deepcopy(it.elem)
            out_d.append((e, b, it.thickness))
            origin[id(e)] = "B"
        elif not insert and conv_ids:
            # overlay + converted dielectrics: base dielectrics stay untouched so the
            # converted layers coexist with them at the same elevations
            e = copy.deepcopy(it.elem)
            out_d.append((e, b, it.thickness))
            origin[id(e)] = "B"
        elif insert:
            if b >= zs - eps:
                e = copy.deepcopy(it.elem)
                out_d.append((e, b + H, it.thickness))
                origin[id(e)] = f"B (shifted +{fmt(H)})"
            else:
                part(it, b, zs - b, "_bot")
                part(it, ze, t - zs, "_top")
                rep.append(
                    f"INFO  Dielectric '{it.name}' split at z={fmt(zs)} into '{it.name}_bot' and '{it.name}_top'."
                )
        else:  # embed
            if b >= ze - eps:
                e = copy.deepcopy(it.elem)
                out_d.append((e, b, it.thickness))
                origin[id(e)] = "B"
                continue
            low, high = b < zs - eps, t > ze + eps
            if low:
                part(it, b, zs - b, "_bot" if high else "")
            if high:
                part(it, ze, t - ze, "_top" if low else "")
            if low or high:
                rep.append(f"INFO  Dielectric '{it.name}' trimmed to make room for the inserted stack-up.")
            else:
                rep.append(f"INFO  Dielectric '{it.name}' replaced by the inserted stack-up.")
    if insert and conv_ids:
        # the inserted range has no dielectric any more -> background filler layer
        below = [x for x in out_d if abs(x[1] + x[2] - zs) <= eps]
        above = [x for x in out_d if abs(x[1] - ze) <= eps]
        if opt.fill == "material" and opt.fill_material:
            mat = opt.fill_material
            if opt.fill_from == "inserted":
                mat = mat_map.get(mat, mat)
            src = None
        else:
            pick = (above or below) if opt.fill == "above" else (below or above)
            src = pick[0][0] if pick else None
            mat = src.get("Material", "") if src is not None else ""
        if not mat:
            raise MergeError("No material available for the filler dielectric - choose one explicitly.")
        fe = ET.Element(src.tag if src is not None else "Layer")
        fe.set("Color", src.get("Color", "#3b5d46") if src is not None else "#3b5d46")
        fe.set("Material", mat)
        fe.set("Name", _unique(f"{mat}_fill", d_taken))
        fe.set("Thickness", fmt(H))
        d_taken.add(fe.get("Name", ""))
        origin[id(fe)] = "filler"
        out_d.append((fe, zs, H))
        rep.append(
            f"INFO  Filler dielectric '{fe.get('Name')}' ({mat}) added between z={fmt(zs)} "
            f"and z={fmt(ze)} behind the converted layers."
        )
    for e, b, t in ins_d:
        if f != 1.0:
            e.set("Thickness", fmt(t))
        origin[id(e)] = "A (inserted)"
        out_d.append((e, b, t))
    out_d.sort(key=lambda x: -x[1])
    for upper, lower in zip(out_d, out_d[1:]):
        if abs(lower[1] + lower[2] - upper[1]) > eps:
            rep.append(f"WARN  Gap/overlap between dielectrics '{lower[0].get('Name')}' and '{upper[0].get('Name')}'.")

    # ---------------------------------------------------------- conductors
    out_c: list[tuple[ET.Element, float]] = []  # [elem, bottom]
    straddle, embedded = [], []
    removed_c: set = set()  # replace: ids of base conductor entries that disappear
    for it in base.conductors:
        e = copy.deepcopy(it.elem)
        b = it.elevation
        origin[id(e)] = "B"
        if replace:
            th, tp = it.thickness, it.top
            if (th > eps and b >= zs - eps and tp <= ze + eps) or (th <= eps and zs + eps < b < ze - eps):
                removed_c.add(id(it))
                continue
            if th > eps and b < ze - eps and tp > zs + eps:
                low = zs - b if b < zs - eps else 0.0
                high = tp - ze if tp > ze + eps else 0.0
                if low and high:
                    rep.append(
                        f"WARN  Base layer '{it.target}' spans the whole replaced range - only its larger part is kept."
                    )
                if low >= high:
                    nb, nt = b, low
                else:
                    nb, nt = ze, high
                e.set("Elevation", fmt(nb))
                e.set("Thickness", fmt(nt))
                origin[id(e)] = "B (trimmed)"
                rep.append(f"INFO  Base layer '{it.target}' trimmed: thickness {fmt(th)} -> {fmt(nt)}.")
                b = nb
            out_c.append((e, b))
            continue
        if b < zs - eps and it.top > zs + eps and insert:
            straddle.append(it.target)
        if insert:
            at_z = abs(b - zs) <= eps
            moves = b > zs + eps or (at_z and (it.thickness > eps or opt.tie_shift))
            if moves and it.target in opt.keep_down and it.top <= zs + eps:
                moves = False
            if moves:
                b += H
                if e.get("Elevation") is not None:
                    e.set("Elevation", fmt(b))
                origin[id(e)] = f"B (shifted +{fmt(H)})"
        elif zs + eps < it.top and b < ze - eps:
            embedded.append(it.target)
        out_c.append((e, b))
    if straddle:
        raise MergeError(
            "The insertion elevation cuts through base conductor layer(s): "
            + ", ".join(sorted(set(straddle)))
            + ". Choose another elevation/layer."
        )
    if embedded:
        rep.append(
            "INFO  Base conductor(s) now located inside the inserted dielectric range: "
            + ", ".join(sorted(set(embedded)))
            + "."
        )
    for e, b, t in ins_c:
        if e.get("Elevation") is not None:
            e.set("Elevation", fmt(b))
        if f != 1.0 and e.get("Thickness") is not None:
            e.set("Thickness", fmt(t))
        origin[id(e)] = "A (dielectric → conductor)" if id(e) in conv_ids else "A (inserted)"
        out_c.append((e, b))
    out_c.sort(key=lambda x: -x[1])
    for e, b in out_c:  # write absolute elevations (the file's BaseElevation offset is kept)
        if e.get("Elevation") is not None:
            e.set("Elevation", fmt(b + base.z_offset))

    # ---------------------------------------------------------- vias
    out_v: list[ET.Element] = []
    if replace:
        by_t: dict[str, list[Item]] = {}
        for c in base.conductors:
            by_t.setdefault(c.target, []).append(c)
        gone = {t for t, cs in by_t.items() if all(id(c) in removed_c for c in cs)}
        if gone:
            rep.append("INFO  Base layer(s) replaced: " + ", ".join(sorted(gone)) + ".")
        lv_base = base.levels()
        metals: dict[str, tuple[float, float]] = {}
        for e, b, t in ins_c:
            if id(e) in conv_ids or id(e) in dlike_ids:
                continue
            tg = _tname(e)
            lo_, hi_ = metals.get(tg, (b, b + t))
            metals[tg] = (min(lo_, b), max(hi_, b + t))
        ins_bot = min(metals, key=lambda k: metals[k][0], default=None)
        ins_top = max(metals, key=lambda k: metals[k][1], default=None)
        for it in base.vias:
            e = copy.deepcopy(it.elem)
            sa, sb = e.get("StartLayer"), e.get("StopLayer")
            if sa not in lv_base or sb not in lv_base:
                origin[id(e)] = "B"
                out_v.append(e)
                continue
            lo_n, hi_n = sorted((sa, sb), key=lambda n: lv_base[n][0])
            vb, vt = it.elevation, it.top
            if not (lo_n in gone or hi_n in gone or (vb < ze - eps and vt > zs + eps)):
                origin[id(e)] = "B"
                out_v.append(e)
                continue

            def piece(src, lo_new, hi_new, tag):
                p = copy.deepcopy(src)
                for attr, old in (("StartLayer", sa), ("StopLayer", sb)):
                    if old == lo_n and lo_new:
                        p.set(attr, lo_new)
                    elif old == hi_n and hi_new:
                        p.set(attr, hi_new)
                if tag:
                    nm = _unique(it.target + tag, t_taken)
                    t_taken.add(nm)
                    p.set("TargetLayer" if p.get("TargetLayer") is not None else "Name", nm)
                origin[id(p)] = "B (re-linked)"
                out_v.append(p)
                rep.append(
                    f"INFO  Via '{it.target}' {p.get('StartLayer')} > {p.get('StopLayer')} "
                    f"({'as ' + _tname(p) if tag else 'end moved to inserted metal'})."
                )

            bottom = vb < zs - eps and lo_n not in gone
            top = vt > ze + eps and hi_n not in gone
            if (bottom or top) and (ins_bot is None):
                rep.append(f"WARN  Via '{it.target}' dropped: inserted stack-up has no metal layer to link to.")
                continue
            if bottom:
                piece(it.elem, None, ins_bot, "")
            if top:
                piece(it.elem, ins_top, None, "_top" if bottom else "")
            if not (bottom or top):
                rep.append(f"INFO  Via '{it.target}' removed (inside the replaced range).")
    else:
        for it in base.vias:
            e = copy.deepcopy(it.elem)
            origin[id(e)] = "B"
            out_v.append(e)
    for e in ins_v:
        origin[id(e)] = "A (inserted)"
        out_v.append(e)

    # ---------------------------------------------------------- assemble document
    if opt.sections == "none":
        root = ET.Element(base.root.tag, dict(base.root.attrib))
        stack: ET.Element = copy.deepcopy(base.stackup_elem)
        root.append(stack)
    else:
        host = ins if opt.sections == "inserted" else base
        root = copy.deepcopy(host.root)
        old = next((e for e in root.iter() if local(e.tag) == "Stackup"), None)
        if old is None:
            raise MergeError("No <Stackup> section found in the host XML.")
        parent = next((p for p in root.iter() if old in list(p)), None)
        if parent is None:
            raise MergeError("No parent element found for <Stackup> in the host XML.")
        stack = copy.deepcopy(base.stackup_elem)
        parent.insert(list(parent).index(old), stack)
        parent.remove(old)
        if opt.sections == "inserted" and tl_map:
            n = 0
            for e in root.iter():
                if e.get("Layer") in tl_map:
                    e.set("Layer", tl_map[e.get("Layer")])
                    n += 1
            if n:
                rep.append(f"INFO  {n} layer reference(s) in non-stack-up sections renamed.")

    mats = child(stack, "Materials")
    if mats is None:
        mats = ET.SubElement(stack, "Materials")
        stack.remove(mats)
        stack.insert(0, mats)
    for m in new_mats:
        mats.append(m)
    el = child(stack, "ELayers")
    if el is None:
        el = ET.SubElement(stack, "ELayers")
    el.set("LengthUnit", base.unit)
    for sec_name, elems in (("Dielectrics", [x[0] for x in out_d]), ("Layers", [x[0] for x in out_c]), ("Vias", out_v)):
        sec = child(el, sec_name)
        if sec is None:
            sec = ET.SubElement(el, sec_name)
        for c in list(sec):
            sec.remove(c)
        sec.extend(elems)

    merged = Stackup(root)
    # sort vias top -> bottom
    lv = merged.levels()
    vsec = child(merged.elayers, "Vias")
    if vsec is None:
        vsec = ET.SubElement(merged.elayers, "Vias")
    ordered = sorted(
        out_v, key=lambda v: -max(lv.get(v.get("StartLayer"), (0, 0))[1], lv.get(v.get("StopLayer"), (0, 0))[1])
    )
    for c in list(vsec):
        vsec.remove(c)
    vsec.extend(ordered)
    merged = Stackup(root)
    base_len = {v.target: v.thickness for v in base.vias}
    for it in merged.all_items():
        it.origin = origin.get(id(it.elem), "")
        it.note = note.get(id(it.elem), it.note)
        if (
            it.kind == "via"
            and it.origin == "B"
            and it.target in base_len
            and abs(it.thickness - base_len[it.target]) > eps
        ):
            it.note = f"length changed {fmt(base_len[it.target])} -> {fmt(it.thickness)}"
            rep.append(
                f"WARN  Base via '{it.target}' now spans the inserted stack-up "
                f"(length {fmt(base_len[it.target])} -> {fmt(it.thickness)} {base.unit})."
            )
    rep.extend(f"WARN  {w}" for w in merged.warnings)
    if insert:
        how = "by pushing up base layers"
    elif replace:
        how = "replacing the base layers in the range"
    else:
        how = "as an overlay (no shift)"
    head = (
        f"Inserted '{ins.path or 'stack-up A'}' ({fmt(H)} {base.unit}) {how} "
        f"between z={fmt(zs)} and z={fmt(ze)} {base.unit}."
    )
    rep.insert(0, head)
    rep.append(f"RESULT  {merged.summary()}")
    return MergeResult(merged, zs, ze, rep)


# =========================================================================== #
# Option building (layer / elevation resolution)
# =========================================================================== #
PLACEMENTS = {"insert": "insert", "overlay": "embed", "parallel": "embed", "embed": "embed", "replace": "replace"}
SECTIONS = ("base", "inserted", "none")
FILLS = ("above", "below", "material")


def find_layer(st: Stackup, name: str):
    """Return (kind, item list) for a dielectric name / conductor or via TargetLayer.

    A "dielectric:", "conductor:" or "via:" prefix disambiguates identical names.
    """
    kind = None
    if ":" in name and name.split(":", 1)[0] in ("dielectric", "conductor", "via"):
        kind, name = name.split(":", 1)
    pools = {
        "dielectric": [d for d in st.dielectrics if d.name == name],
        "conductor": [c for c in st.conductors if c.target == name],
        "via": [v for v in st.vias if v.target == name],
    }
    for k in [kind] if kind else ["dielectric", "conductor", "via"]:
        if pools[k]:
            return k, pools[k]
    names = sorted({d.name for d in st.dielectrics} | {c.target for c in st.conductors} | {v.target for v in st.vias})
    raise MergeError(f"Layer '{name}' not found in the reference stack-up. Available: " + ", ".join(names))


def build_options(cfg: dict, right: Stackup) -> MergeOptions:
    placement = PLACEMENTS.get(str(cfg.get("placement", "insert")).lower())
    if placement is None:
        raise MergeError(f"Unknown placement '{cfg.get('placement')}' (use insert, overlay or replace).")
    sections = cfg.get("sections", "base")
    fill = cfg.get("fill", "above")
    if sections not in SECTIONS:
        raise MergeError(f"sections must be one of {SECTIONS}.")
    if fill not in FILLS:
        raise MergeError(f"fill must be one of {FILLS}.")
    opt = MergeOptions(
        z_start=0.0,
        placement=placement,
        flip=bool(cfg.get("flip", False)),
        suffix=cfg.get("suffix") or "_A",
        sections=sections,
        convert_dielectrics=bool(cfg.get("convert_dielectrics", True)),
        fill=fill,
        fill_material=cfg.get("fill_material", "") or "",
        fill_from=cfg.get("fill_from", "base"),
    )
    mode = str(cfg.get("mode", "")).lower()
    if mode == "elev":
        try:
            opt.z_start = float(str(cfg["elevation"]).replace(",", "."))
        except (KeyError, ValueError) as exc:
            raise MergeError("Mode 'elev' needs a numeric 'elevation'.") from exc
    elif mode == "layer":
        side = str(cfg.get("side", "")).lower()
        if side not in ("above", "below") or not cfg.get("layer"):
            raise MergeError("Mode 'layer' needs 'side' (above|below) and 'layer'.")
        kind, items = find_layer(right, cfg["layer"])
        if kind == "conductor":  # whole layer = all its GDS entries
            bottom = min(i.elevation for i in items)
            top = max(i.top for i in items)
            target = items[0].target
        else:
            bottom, top, target = items[0].elevation, items[0].top, items[0].target
        if side == "above":
            opt.z_start = top
            if kind != "dielectric":
                opt.keep_down = (target,)
        else:
            opt.z_start = bottom
            opt.tie_shift = True
    else:
        raise MergeError("mode must be 'layer' or 'elev'.")
    return opt


EXTENSION_TITLE = "Stack-up Merger"
EXTENSION_DEFAULT_ARGUMENTS = {
    "left_path": "",
    "right_path": "",
    "mode": "layer",
    "side": "above",
    "layer": "",
    "elevation": 0.0,
    "placement": "overlay",
    "output_path": "",
    "flip": False,
    "suffix": "_A",
    "sections": "base",
    "convert_dielectrics": True,
    "fill": "above",
    "fill_material": "",
    "fill_from": "base",
    "left_layer_map": "",
    "left_layer_filter": "",
    "right_layer_map": "",
    "right_layer_filter": "",
}

PLACEMENT_TXT = {
    "insert": "Insert - push base layers above the insertion point up",
    "overlay": "Parallel (overlay) - keep base elevations, no height added",
    "replace": "Replace - left layers replace conflicting base layers (cut layers/vias)",
}
SECTIONS_TXT = {
    "base": "Keep from right (reference) file",
    "inserted": "Keep from left (inserted) file",
    "none": "Stack-up only",
}
FILL_TXT = {
    "above": "Material of the reference dielectric above",
    "below": "Material of the reference dielectric below",
    "material": "Choose material...",
}
KIND_TXT = {"dielectric": "Dielectric", "conductor": "Conductor", "via": "Via"}
MIN_PX = 14


@dataclass
class StackupMergerExtensionData(ExtensionCommonData):
    """Typed user input for the Stack-up Merger extension."""

    left_path: str = EXTENSION_DEFAULT_ARGUMENTS["left_path"]
    """Stack-up XML to insert (left)."""
    right_path: str = EXTENSION_DEFAULT_ARGUMENTS["right_path"]
    """Reference (base) stack-up XML (right)."""
    mode: str = EXTENSION_DEFAULT_ARGUMENTS["mode"]
    """``layer`` (above / below a layer) or ``elev`` (specific elevation)."""
    side: str = EXTENSION_DEFAULT_ARGUMENTS["side"]
    """``above`` or ``below`` the reference layer (layer mode)."""
    layer: str = EXTENSION_DEFAULT_ARGUMENTS["layer"]
    """Reference layer: dielectric name or conductor / via TargetLayer (``via:tiv`` form allowed)."""
    elevation: float = EXTENSION_DEFAULT_ARGUMENTS["elevation"]
    """Elevation of the bottom of the inserted stack-up (elev mode, right length unit)."""
    placement: str = EXTENSION_DEFAULT_ARGUMENTS["placement"]
    """``insert``, ``overlay`` or ``replace``."""
    output_path: str = EXTENSION_DEFAULT_ARGUMENTS["output_path"]
    """Merged XML file to write."""
    flip: bool = EXTENSION_DEFAULT_ARGUMENTS["flip"]
    """Flip the inserted stack-up upside down."""
    suffix: str = EXTENSION_DEFAULT_ARGUMENTS["suffix"]
    """Suffix for name conflicts."""
    sections: str = EXTENSION_DEFAULT_ARGUMENTS["sections"]
    """Other control-file sections to keep: ``base``, ``inserted`` or ``none``."""
    convert_dielectrics: bool = EXTENSION_DEFAULT_ARGUMENTS["convert_dielectrics"]
    """Convert left dielectrics to conductor layers (only when inserted inside the base)."""
    fill: str = EXTENSION_DEFAULT_ARGUMENTS["fill"]
    """Filler dielectric source for insert + conversion: ``above``, ``below`` or ``material``."""
    fill_material: str = EXTENSION_DEFAULT_ARGUMENTS["fill_material"]
    """Filler material name (``fill == material``)."""
    fill_from: str = EXTENSION_DEFAULT_ARGUMENTS["fill_from"]
    """File defining ``fill_material``: ``base`` or ``inserted``."""
    left_layer_map: str = EXTENSION_DEFAULT_ARGUMENTS["left_layer_map"]
    """Layer map file (``-g``) used when the left file is a technology file."""
    left_layer_filter: str = EXTENSION_DEFAULT_ARGUMENTS["left_layer_filter"]
    """Layer filter file (``-f``) used when the left file is a technology file."""
    right_layer_map: str = EXTENSION_DEFAULT_ARGUMENTS["right_layer_map"]
    """Layer map file (``-g``) used when the right file is a technology file."""
    right_layer_filter: str = EXTENSION_DEFAULT_ARGUMENTS["right_layer_filter"]
    """Layer filter file (``-f``) used when the right file is a technology file."""


# --------------------------------------------------------------------------- #
# Backend
# --------------------------------------------------------------------------- #
TECH_EXTENSIONS = (".ircx", ".itf", ".ict")
DEFAULT_AEDT_INSTALL = r"C:\Program Files\ANSYS Inc\v261\AnsysEM"


def find_anstranslator() -> str:
    """Locate ``anstranslator`` in the newest installed AEDT (env vars, pyaedt, default path)."""
    exe_name = "anstranslator.exe" if os.name == "nt" else "anstranslator"
    roots = [os.environ[k] for k in sorted((k for k in os.environ if k.startswith("ANSYSEM_ROOT")), reverse=True)]
    try:
        from ansys.aedt.core.internal.aedt_versions import aedt_versions
    except ImportError:  # pragma: no cover
        # Optional import, fallback to environment variables and default install path.
        found = {}
    else:
        found = dict(getattr(aedt_versions, "installed_versions", {}))
    roots += [found[v] for v in sorted(found, reverse=True) if not v.endswith(("AWP", "CL"))]
    roots.append(DEFAULT_AEDT_INSTALL)
    for root in roots:
        exe = os.path.join(root, exe_name)
        if root and os.path.isfile(exe):
            return exe
    raise MergeError("anstranslator was not found. Install AEDT or set the ANSYSEM_ROOT<version> environment variable.")


def convert_tech_to_xml(tech_path: str, log=None, layer_map: str = "", layer_filter: str = "") -> str:
    """Convert a technology file (``.ircx``, ``.itf``, ``.ict``) to a control XML via anstranslator."""
    exe = find_anstranslator()
    out_dir = os.path.join(tempfile.gettempdir(), "stackup_merger")
    os.makedirs(out_dir, exist_ok=True)
    stem, ext = os.path.splitext(os.path.basename(tech_path))
    out_xml = os.path.join(out_dir, "{}_{}.xml".format(stem, ext.lstrip(".").lower()))
    if os.path.exists(out_xml):
        os.remove(out_xml)
    cmd = [exe, "-t={}".format(tech_path), out_xml, "-o=ControlFile"]
    if layer_map:
        cmd.append("-g={}".format(layer_map))
    if layer_filter:
        cmd.append("-f={}".format(layer_filter))
    if log:
        log("Running: {}".format(" ".join('"{}"'.format(c) if " " in c else c for c in cmd)))
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    proc = subprocess.run(cmd, capture_output=True, text=True, creationflags=flags)  # nosec
    if proc.returncode != 0 or not os.path.isfile(out_xml):
        raise MergeError(
            "anstranslator failed (exit code {}) converting:\n{}\n\n{}".format(
                proc.returncode, tech_path, (proc.stderr or proc.stdout or "").strip()
            )
        )
    return out_xml


class EncryptedTechError(MergeError):
    """Raised when a converted technology file carries no layer thickness / elevation data."""


def load_stackup(path: str, log=None, layer_map: str = "", layer_filter: str = "") -> Stackup:
    """Load a stack-up from a control XML, or convert a technology file first."""
    if os.path.splitext(path)[1].lower() in TECH_EXTENSIONS:
        xml_path = convert_tech_to_xml(path, log, layer_map, layer_filter)
        if log:
            log("Converted to: {}".format(xml_path))
        st = Stackup.load(xml_path)
        # encrypted technology files convert to layer names only, without Thickness / Elevation
        no_thickness = st.dielectrics and all(d.elem.get("Thickness") is None for d in st.dielectrics)
        no_geometry = st.conductors and all(
            c.elem.get("Elevation") is None and c.elem.get("Thickness") is None for c in st.conductors
        )
        if no_thickness or no_geometry:
            raise EncryptedTechError("Encrypted technology files are not yet supported.")
        return st
    return Stackup.load(path)


def merge_from_data(data: StackupMergerExtensionData, left: Stackup | None = None, right: Stackup | None = None):
    """Merge the stack-ups described by ``data``. Returns ``(options, result)``."""
    right = right or load_stackup(data.right_path, layer_map=data.right_layer_map, layer_filter=data.right_layer_filter)
    left = left or load_stackup(data.left_path, layer_map=data.left_layer_map, layer_filter=data.left_layer_filter)
    cfg = {k: getattr(data, k) for k in EXTENSION_DEFAULT_ARGUMENTS}
    opt = build_options(cfg, right)
    return opt, merge_stackups(right, left, opt)


def main(data: StackupMergerExtensionData, log=None) -> bool:
    """Load -> merge -> write the merged XML (``data.output_path``)."""
    log = log or print
    if not data.left_path or not data.right_path:
        raise MergeError("Both the left and the right stack-up XML files are required.")
    if not data.output_path:
        raise MergeError("No output file given.")
    _, res = merge_from_data(data)
    for line in res.report:
        log(line)
    res.stackup.write(data.output_path)
    log("Merged stack-up written to: {}".format(data.output_path))
    return True


# --------------------------------------------------------------------------- #
# Stack-up viewer (cross-section + table)
# --------------------------------------------------------------------------- #
class _Viewer(ttk.Frame):
    """Scaled cross-section canvas with zoom / normalize and a layer table."""

    def __init__(self, master, title: str, on_select=None, **kw):
        super().__init__(master, style="PyAEDT.TFrame", **kw)
        self.stackup: Stackup | None = None
        self.items: list[Item] = []
        self.on_select = on_select
        self.selected: Item | None = None
        self.marker: float | None = None
        self.band: tuple[float | None, float | None] | None = None
        self.zoom = 1.0
        self.normalize = tkinter.IntVar(self, value=0)
        self._iid_item: dict[str, Item] = {}
        self._item_iid: dict[int, str] = {}

        head = ttk.Frame(self, style="PyAEDT.TFrame")
        head.pack(fill="x")
        ttk.Label(head, text=title, style="PyAEDT.TLabel", font=("Segoe UI", 10, "bold")).pack(side="left")
        self.info_label = ttk.Label(head, text="no file loaded", style="PyAEDT.TLabel")
        self.info_label.pack(side="right")

        tools = ttk.Frame(self, style="PyAEDT.TFrame")
        tools.pack(fill="x", pady=2)
        ttk.Button(
            tools, text="-", width=3, style="PyAEDT.TButton", command=lambda: self.set_zoom(self.zoom / 1.25)
        ).pack(side="left")
        self.zoom_lbl = ttk.Label(tools, text="100%", width=6, anchor="center", style="PyAEDT.TLabel")
        self.zoom_lbl.pack(side="left")
        ttk.Button(
            tools, text="+", width=3, style="PyAEDT.TButton", command=lambda: self.set_zoom(self.zoom * 1.25)
        ).pack(side="left")
        ttk.Button(tools, text="Reset", width=6, style="PyAEDT.TButton", command=lambda: self.set_zoom(1.0)).pack(
            side="left", padx=4
        )
        ttk.Checkbutton(
            tools,
            text="Normalize layer thickness",
            variable=self.normalize,
            style="PyAEDT.TCheckbutton",
            command=self.redraw,
        ).pack(side="left", padx=8)

        pw = ttk.PanedWindow(self, orient="vertical")
        pw.pack(fill="both", expand=True)
        cf = ttk.Frame(pw)
        self.canvas = tkinter.Canvas(cf, highlightthickness=0, height=260, width=420)
        vs = ttk.Scrollbar(cf, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=vs.set)
        vs.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)
        pw.add(cf, weight=3)

        tf = ttk.Frame(pw)
        cols = ("kind", "name", "material", "bottom", "thick", "top")
        self.tree = ttk.Treeview(tf, columns=cols, show="headings", selectmode="browse", height=7)
        for c, (txt, w) in zip(
            cols, (("Type", 80), ("Layer", 150), ("Material", 120), ("Elevation", 70), ("Thick.", 65), ("Top", 70))
        ):
            self.tree.heading(c, text=txt)
            self.tree.column(c, width=w, minwidth=45, anchor="e" if c in ("bottom", "thick", "top") else "w")
        ts = ttk.Scrollbar(tf, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=ts.set)
        ts.pack(side="right", fill="y")
        self.tree.pack(side="left", fill="both", expand=True)
        pw.add(tf, weight=2)

        self.tree.bind("<<TreeviewSelect>>", self._tree_select)
        self.canvas.bind("<Configure>", lambda e: self.redraw())
        self.canvas.bind("<MouseWheel>", self._wheel)
        self.canvas.bind("<Control-MouseWheel>", self._wheel)

    # -- public API -----------------------------------------------------------
    def set_stackup(self, st: Stackup | None):
        self.stackup = st
        self.selected = None
        self.items = st.all_items() if st else []
        self.info_label.configure(text=st.summary() if st else "no file loaded")
        self.tree.delete(*self.tree.get_children())
        self._iid_item.clear()
        self._item_iid.clear()
        for it in self.items:
            kind = "Cond. (diel.)" if it.kind == "conductor" and it.diel_like else KIND_TXT[it.kind]
            name = it.name if it.kind == "dielectric" else it.target
            if it.kind == "conductor" and not it.diel_like and it.elem.get("TargetLayer"):
                name = "{}  [{}:{}]".format(it.target, it.name, it.elem.get("GDSDataType", "-"))
            iid = self.tree.insert(
                "", "end", values=(kind, name, it.material, fmt(it.elevation), fmt(it.thickness), fmt(it.top))
            )
            self._iid_item[iid] = it
            self._item_iid[id(it)] = iid
        self.redraw()

    def set_marker(self, z):
        self.marker = z
        self.redraw()

    def set_band(self, z0, z1=None):
        self.band = None if z0 is None else (z0, z1)
        self.redraw()

    def set_zoom(self, z: float):
        self.zoom = min(20.0, max(0.25, z))
        self.zoom_lbl.configure(text="{}%".format(round(self.zoom * 100)))
        self.redraw()

    # -- events ---------------------------------------------------------------
    def _wheel(self, event):
        if event.state & 0x4:
            self.set_zoom(self.zoom * (1.15 if event.delta > 0 else 1 / 1.15))
            return "break"
        self.canvas.yview_scroll(int(-event.delta / 120), "units")

    def _tree_select(self, _e=None):
        sel = self.tree.selection()
        it = self._iid_item.get(sel[0]) if sel else None
        if it is not self.selected:
            self.selected = it
            self.redraw()
            if self.on_select:
                self.on_select(it)

    def _canvas_click(self, _e):
        cur = self.canvas.find_withtag("current")
        if not cur:
            return
        tags = self.canvas.gettags(cur[0])
        for it in self.items:
            if "i{}".format(id(it)) in tags:
                iid = self._item_iid.get(id(it))
                if iid:
                    self.tree.selection_set(iid)
                    self.tree.see(iid)
                return

    # -- drawing --------------------------------------------------------------
    def _zmap(self, height_px: int):
        st = self.stackup
        if st is None:
            raise MergeError("No stack-up loaded.")
        pts = {0.0, st.height}
        for it in self.items:
            pts.add(round(it.elevation, 9))
            pts.add(round(it.top, 9))
        if self.marker is not None:
            pts.add(round(self.marker, 9))
        for z in self.band or ():
            if z is not None:
                pts.add(round(z, 9))
        pts = sorted(pts)
        avail = max(height_px, 150) * self.zoom
        if self.normalize.get():
            step = max(MIN_PX, avail / max(1, len(pts) - 1))
            ys = [i * step for i in range(len(pts))]
        else:
            scale = avail / max(pts[-1] - pts[0], 1e-12)
            for _ in range(3):
                small = sum(1 for a, b in zip(pts, pts[1:]) if (b - a) * scale < MIN_PX)
                big = sum(b - a for a, b in zip(pts, pts[1:]) if (b - a) * scale >= MIN_PX)
                rest = avail - small * MIN_PX
                if big <= 0 or rest <= 0:
                    break
                scale = rest / big
            ys, y = [0.0], 0.0
            for a, b in zip(pts, pts[1:]):
                y += max(MIN_PX, (b - a) * scale)
                ys.append(y)
        total = ys[-1]

        def zy(z):
            if z <= pts[0]:
                return total
            for i in range(len(pts) - 1):
                if pts[i] <= z <= pts[i + 1]:
                    a, b = pts[i], pts[i + 1]
                    frac = 0 if b == a else (z - a) / (b - a)
                    return total - (ys[i] + frac * (ys[i + 1] - ys[i]))
            return 0.0

        return zy, total

    def redraw(self):
        cv = self.canvas
        cv.delete("all")
        try:
            bg = ttk.Style().lookup("PyAEDT.TFrame", "background") or "#ffffff"
            fg = ttk.Style().lookup("PyAEDT.TLabel", "foreground") or "#000000"
        except Exception:
            bg, fg = "#ffffff", "#000000"
        cv.configure(background=bg)
        if not self.stackup:
            return
        W = max(cv.winfo_width(), 380)
        pad = 16
        zy0, total = self._zmap(max(cv.winfo_height() - 2 * pad, 150))

        def zy(z):
            return zy0(z) + pad

        x_axis, x0 = 58, 66
        x1 = x0 + int((W - x0) * 0.55)
        xl = x1 + 8
        font = ("Segoe UI", 8)
        r_used = []

        def label(y, text, color, tags=()):
            while any(abs(y - u) < 11 for u in r_used):
                y += 11
            r_used.append(y)
            cv.create_text(xl, y, text=text, anchor="w", fill=color, font=font, tags=tags)

        for it in self.items:
            if it.kind == "dielectric":
                ya, yb = zy(it.top), zy(it.elevation)
                tags = ("item", "i{}".format(id(it)))
                cv.create_rectangle(x0, ya, x1, yb, fill=it.color, outline="#555555", tags=tags)
                label((ya + yb) / 2, "{} ({})".format(it.name, fmt(it.thickness)), fg, tags)
        for it in self.items:
            if it.kind == "conductor" and it.diel_like:
                ya, yb = zy(it.top), zy(it.elevation)
                tags = ("item", "i{}".format(id(it)))
                cv.create_rectangle(
                    x0 + 1, ya, x1 - 1, yb, fill=it.color, outline="#2aa7c9", stipple="gray50", tags=tags
                )
        band = self.band
        if band is not None:
            z0, z1 = band
            if z0 is not None and z1 is not None:
                ya, yb = zy(max(z0, z1)), zy(min(z0, z1))
                cv.create_rectangle(x0 - 4, ya, x1 + 4, yb, outline="#2aa7c9", width=2, dash=(6, 3))

        groups = {}
        for it in self.items:
            if it.kind == "conductor" and not it.diel_like:
                groups.setdefault(it.target, []).append(it)
        metals = {t: (min(i.elevation for i in its), max(i.top for i in its)) for t, its in groups.items()}
        eps = 1e-9 * max(1.0, self.stackup.height)

        # vias sit between the metal layers they connect (centre lane); a via crossing other metal
        # layers or overlapping another via moves to an outer lane and its end metals are extended
        vias = sorted([i for i in self.items if i.kind == "via"], key=lambda i: -i.top)
        crossing = {}
        for v in vias:
            ends = {v.elem.get("StartLayer"), v.elem.get("StopLayer")}
            crossing[id(v)] = [
                t for t, (b, tp) in metals.items() if t not in ends and b < v.top - eps and tp > v.elevation + eps
            ]
        lanes, occupied = {}, {}
        for v in sorted(vias, key=lambda i: (bool(crossing[id(i)]), -(i.top - i.elevation))):
            lane = 1 if crossing[id(v)] else 0
            while any(v.elevation < b_top - eps and v.top > b_bot + eps for b_bot, b_top in occupied.get(lane, [])):
                lane += 1
            lanes[id(v)] = lane
            occupied.setdefault(lane, []).append((v.elevation, v.top))
        n_lanes = max(lanes.values(), default=0)

        span = x1 - x0
        xm0 = x0 + int(span * 0.08)
        lane_w = max(14, min(26, int(span * 0.42 / max(1, n_lanes)))) if n_lanes else 0
        xm1 = x1 - int(span * 0.06) - n_lanes * lane_w
        via_w = max(6, min(18, int((xm1 - xm0) * 0.08)))
        xc = (xm0 + xm1) / 2

        def lane_x(k):
            return xc if k == 0 else xm1 + (k - 0.5) * lane_w

        ext = {t: xm1 for t in metals}
        for v in vias:
            k = lanes[id(v)]
            if k:
                for t in (v.elem.get("StartLayer"), v.elem.get("StopLayer")):
                    if t in ext:
                        ext[t] = max(ext[t], lane_x(k) + via_w / 2 + 4)

        for tgt in sorted(metals, key=lambda t: -metals[t][1]):
            its = groups[tgt]
            b, t = metals[tgt]
            ya, yb = zy(t), zy(b)
            tags = ("item",) + tuple("i{}".format(id(i)) for i in its)
            xr = ext[tgt]
            if yb - ya < 4:
                cv.create_rectangle(xm0, ya - 2, xr, ya + 2, fill=its[0].color, outline=its[0].color, tags=tags)
                ty = ya - 7
            else:
                cv.create_rectangle(xm0, ya, xr, yb, fill=its[0].color, outline="#111111", tags=tags)
                ty = (ya + yb) / 2
            cv.create_text(
                xm0 + 4,
                ty,
                text="{} ({})".format(tgt, fmt(t - b)),
                anchor="w",
                fill="#000000",
                font=("Segoe UI", 8, "bold"),
                tags=tags,
            )
        for v in vias:
            x = lane_x(lanes[id(v)])
            ya, yb = zy(v.top), zy(v.elevation)
            tags = ("item", "i{}".format(id(v)))
            cv.create_rectangle(x - via_w / 2, ya, x + via_w / 2, yb, fill=v.color, outline="#111111", tags=tags)
            if yb - ya > 34 and lanes[id(v)]:
                cv.create_text(
                    x, (ya + yb) / 2, text=v.target, angle=90, fill="#ffffff", font=("Segoe UI", 7, "bold"), tags=tags
                )

        cv.create_line(x_axis, zy(self.stackup.height), x_axis, zy(0), fill="#888888")
        last = None
        for z in sorted(
            {round(i.elevation, 6) for i in self.items} | {round(i.top, 6) for i in self.items}, reverse=True
        ):
            y = zy(z)
            if last is not None and abs(y - last) < 11:
                continue
            last = y
            cv.create_line(x_axis - 4, y, x_axis, y, fill="#888888")
            cv.create_text(x_axis - 6, y, text=fmt(z), anchor="e", fill="#888888", font=font)
        cv.create_text(x_axis - 6, 5, text=self.stackup.unit, anchor="e", fill="#888888", font=font)

        if self.selected is not None:
            for obj in cv.find_withtag("i{}".format(id(self.selected))):
                if cv.type(obj) == "rectangle":
                    xa, ya, xb, yb = cv.coords(obj)
                    cv.create_rectangle(xa - 2, ya - 2, xb + 2, yb + 2, outline="#dc3545", width=2)
        if self.marker is not None:
            y = zy(self.marker)
            cv.create_line(x0 - 10, y, W - 4, y, fill="#dc3545", width=2, dash=(8, 4))
        cv.tag_bind("item", "<Button-1>", self._canvas_click)
        cv.configure(scrollregion=(0, 0, W, total + 2 * pad))


# --------------------------------------------------------------------------- #
# UI
# --------------------------------------------------------------------------- #
class _LoadTechDialog(tkinter.Toplevel):
    """Modal "Load Tech" dialog: technology file, layer map and layer filter.

    ``result`` is ``(tech_file, layer_map, layer_filter)`` after OK, ``None`` after Cancel.
    """

    TECH_TYPES = (
        ("Stack-up files", "*.xml *.ircx *.itf *.ict"),
        ("Control XML", "*.xml"),
        ("IRCX", "*.ircx"),
        ("ITF", "*.itf"),
        ("ICT", "*.ict"),
        ("All files", "*.*"),
    )

    def __init__(self, master, colors: dict, tech: str = "", layer_map: str = "", layer_filter: str = ""):
        super().__init__(master)
        self.result = None
        self.title("Load Tech")
        self.configure(background=colors["widget_bg"])
        self.resizable(False, False)
        self.transient(master)
        self.v_tech = tkinter.StringVar(self, value=tech)
        self.v_map = tkinter.StringVar(self, value=layer_map)
        self.v_filter = tkinter.StringVar(self, value=layer_filter)

        body = ttk.Frame(self, style="PyAEDT.TFrame")
        body.pack(fill="both", expand=True, padx=15, pady=12)
        body.grid_columnconfigure(1, weight=1)

        ttk.Label(body, text="Technology File:", style="PyAEDT.TLabel").grid(row=0, column=0, sticky="w", pady=4)
        ttk.Entry(body, textvariable=self.v_tech, width=60).grid(row=0, column=1, padx=6, sticky="ew")
        ttk.Button(body, text="...", width=3, style="PyAEDT.TButton", command=self._browse_tech).grid(row=0, column=2)
        ttk.Label(body, text="Layer Map:", style="PyAEDT.TLabel").grid(row=1, column=0, sticky="w", pady=4)
        ttk.Entry(body, textvariable=self.v_map, width=60).grid(row=1, column=1, padx=6, sticky="ew")
        ttk.Button(body, text="...", width=3, style="PyAEDT.TButton", command=self._browse_map).grid(row=1, column=2)
        ttk.Label(body, text="Layer Filter:", style="PyAEDT.TLabel").grid(row=2, column=0, sticky="w", pady=4)
        self.filter_entry = ttk.Entry(body, textvariable=self.v_filter, width=60)
        self.filter_entry.grid(row=2, column=1, padx=6, sticky="ew")
        self.filter_btn = ttk.Button(body, text="...", width=3, style="PyAEDT.TButton", command=self._browse_filter)
        self.filter_btn.grid(row=2, column=2)

        btns = ttk.Frame(body, style="PyAEDT.TFrame")
        btns.grid(row=3, column=0, columnspan=3, sticky="e", pady=(14, 0))
        self.ok_btn = ttk.Button(btns, text="OK", width=10, style="PyAEDT.TButton", command=self._ok)
        self.ok_btn.pack(side="left", padx=4)
        ttk.Button(btns, text="Cancel", width=10, style="PyAEDT.TButton", command=self.destroy).pack(side="left")

        self.v_tech.trace_add("write", lambda *_: self._update_state())
        self.bind("<Escape>", lambda _e: self.destroy())
        self.bind("<Return>", lambda _e: self._ok())
        self._update_state()
        self.update_idletasks()
        self.geometry("+{}+{}".format(master.winfo_rootx() + 80, master.winfo_rooty() + 80))
        self.grab_set()
        self.focus_set()

    def _is_tech(self) -> bool:
        return os.path.splitext(self.v_tech.get().strip())[1].lower() in TECH_EXTENSIONS

    def _update_state(self) -> None:
        # the layer filter only applies when the technology file has to be converted
        state = "normal" if self._is_tech() else "disabled"
        self.filter_entry.configure(state=state)
        self.filter_btn.configure(state=state)
        self.ok_btn.configure(state="normal" if self.v_tech.get().strip() else "disabled")

    def _browse_tech(self) -> None:
        path = filedialog.askopenfilename(
            parent=self, title="Select a technology / stack-up file", filetypes=self.TECH_TYPES
        )
        if path:
            self.v_tech.set(path)

    def _browse_map(self) -> None:
        path = filedialog.askopenfilename(
            parent=self,
            title="Select a layer map file",
            filetypes=(("Layer map files", "*.map *.layermap"), ("All files", "*.*")),
        )
        if path:
            self.v_map.set(path)

    def _browse_filter(self) -> None:
        path = filedialog.askopenfilename(
            parent=self, title="Select a layer filter file", filetypes=(("Text files", "*.txt"), ("All files", "*.*"))
        )
        if path:
            self.v_filter.set(path)

    def _ok(self) -> None:
        tech, lmap, lfilter = (v.get().strip() for v in (self.v_tech, self.v_map, self.v_filter))
        if not tech:
            return
        if not self._is_tech():
            lfilter = ""
        for label, path in (("technology", tech), ("layer map", lmap), ("layer filter", lfilter)):
            if path and not os.path.isfile(path):
                messagebox.showerror("Load Tech", "The {} file does not exist:\n{}".format(label, path), parent=self)
                return
        self.result = (tech, lmap, lfilter)
        self.destroy()


class StackupMergerExtension(ExtensionProjectCommon):
    """Themed Tkinter UI for the Stack-up Merger extension."""

    def __init__(self, withdraw: bool = False) -> None:
        super().__init__(
            EXTENSION_TITLE,
            withdraw=withdraw,
            add_custom_content=False,
            toggle_row=0,
            toggle_column=2,
            theme_color="dark",
        )
        self.left: Stackup | None = None
        self.right: Stackup | None = None
        self._tech_opts = {"left": ("", ""), "right": ("", "")}
        self.result = None
        self._log_text: tkinter.Text | None = None
        self.add_extension_content()

    # -- content -------------------------------------------------------------
    def add_extension_content(self) -> None:
        root = self.root
        self.v_left = tkinter.StringVar(root)
        self.v_right = tkinter.StringVar(root)
        self.v_mode = tkinter.StringVar(root, value="layer")
        self.v_side = tkinter.StringVar(root, value="above")
        self.v_elev = tkinter.StringVar(root, value="0")
        self.v_place = tkinter.StringVar(root, value=PLACEMENT_TXT["overlay"])
        self.v_flip = tkinter.IntVar(root, value=0)
        self.v_convert = tkinter.IntVar(root, value=1)
        self.v_fill = tkinter.StringVar(root, value=FILL_TXT["above"])
        self.v_fill_mat = tkinter.StringVar(root)
        self.v_suffix = tkinter.StringVar(root, value="_A")
        self.v_sections = tkinter.StringVar(root, value=SECTIONS_TXT["base"])

        # Row 1: file rows
        files = ttk.Frame(root, style="PyAEDT.TFrame")
        files.grid(row=1, column=0, columnspan=3, sticky="ew", padx=15, pady=(10, 5))
        files.grid_columnconfigure(1, weight=1)
        for r, (text, var, cmd) in enumerate(
            (
                ("Left - stack-up to insert:", self.v_left, self._load_left),
                ("Right - reference stack-up:", self.v_right, self._load_right),
            )
        ):
            ttk.Label(files, text=text, style="PyAEDT.TLabel").grid(row=r, column=0, sticky="w", pady=2)
            ttk.Entry(files, textvariable=var, state="readonly", width=70).grid(row=r, column=1, sticky="ew", padx=5)
            ttk.Button(files, text="Load Tech...", width=12, style="PyAEDT.TButton", command=cmd).grid(row=r, column=2)
        ttk.Button(files, text="Swap", width=8, style="PyAEDT.TButton", command=self._swap).grid(
            row=0, column=3, rowspan=2, padx=(8, 0), sticky="ns"
        )

        # Row 2: notebook (sources / merged preview)
        self.nb = ttk.Notebook(root)
        self.nb.grid(row=2, column=0, columnspan=3, sticky="nsew", padx=15, pady=5)
        src = ttk.Frame(self.nb, style="PyAEDT.TFrame")
        self.nb.add(src, text="  1 - Source stack-ups  ")
        src.grid_columnconfigure((0, 1), weight=1, uniform="v")
        src.grid_rowconfigure(0, weight=1)
        self.lview = _Viewer(src, "Stack-up to insert (left)")
        self.lview.grid(row=0, column=0, sticky="nsew", padx=(0, 4))
        self.rview = _Viewer(src, "Reference stack-up (right)", on_select=lambda _it: self._options_changed())
        self.rview.grid(row=0, column=1, sticky="nsew", padx=(4, 0))
        self._build_options(src)

        prev = ttk.Frame(self.nb, style="PyAEDT.TFrame")
        self.nb.add(prev, text="  2 - Merged preview  ", state="disabled")
        prev.grid_columnconfigure(0, weight=3)
        prev.grid_columnconfigure(1, weight=2)
        prev.grid_rowconfigure(0, weight=1)
        self.mview = _Viewer(prev, "Merged stack-up")
        self.mview.grid(row=0, column=0, sticky="nsew")
        rf = ttk.LabelFrame(prev, text="Merge report", style="PyAEDT.TLabelframe")
        rf.grid(row=0, column=1, sticky="nsew", padx=(6, 0))
        rf.grid_columnconfigure(0, weight=1)
        rf.grid_rowconfigure(0, weight=1)
        self._log_text = tkinter.Text(rf, width=50, height=20, wrap="word", name="log_text")
        self._log_text.grid(row=0, column=0, sticky="nsew")
        sb = ttk.Scrollbar(rf, orient="vertical", command=self._log_text.yview)
        sb.grid(row=0, column=1, sticky="ns")
        self._log_text.configure(yscrollcommand=sb.set, state="disabled")
        actions = ttk.Frame(prev, style="PyAEDT.TFrame")
        actions.grid(row=1, column=0, columnspan=2, pady=(8, 4))
        self.export_btn = ttk.Button(
            actions, text="Merge and export XML", width=26, style="PyAEDT.TButton", command=self._export
        )
        self.export_btn.grid(row=0, column=0, padx=5)
        self.xml_btn = ttk.Button(actions, text="Show XML", width=16, style="PyAEDT.TButton", command=self._show_xml)
        self.xml_btn.grid(row=0, column=1, padx=5)

        root.grid_columnconfigure(1, weight=1)
        root.grid_rowconfigure(2, weight=1)
        for var in (
            self.v_mode,
            self.v_side,
            self.v_elev,
            self.v_place,
            self.v_flip,
            self.v_convert,
            self.v_fill,
            self.v_fill_mat,
            self.v_suffix,
            self.v_sections,
        ):
            var.trace_add("write", lambda *_: self._options_changed())
        self._options_changed()
        self.apply_theme(self._get_root_theme())

    def apply_theme(self, theme_color: str) -> None:
        """Apply the theme to the base widgets and refresh the stack-up drawings."""
        super().apply_theme(theme_color)
        for name in ("lview", "rview", "mview"):
            if hasattr(self, name):
                getattr(self, name).redraw()

    def _build_options(self, parent) -> None:
        box = ttk.LabelFrame(parent, text="Merge options", style="PyAEDT.TLabelframe")
        box.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(6, 0))
        box.grid_columnconfigure(1, weight=1)

        # Column 0: merge method
        c0 = ttk.Frame(box, style="PyAEDT.TFrame")
        c0.grid(row=0, column=0, sticky="nw", padx=8, pady=4)
        ttk.Label(c0, text="Merge method", style="PyAEDT.TLabel", font=("Segoe UI", 9, "bold")).pack(anchor="w")
        ttk.Radiobutton(
            c0,
            text="1  Above / below selected layer of right stack-up",
            value="layer",
            variable=self.v_mode,
            style="PyAEDT.TRadiobutton",
        ).pack(anchor="w", pady=2)
        ttk.Radiobutton(
            c0, text="2  At a specific elevation", value="elev", variable=self.v_mode, style="PyAEDT.TRadiobutton"
        ).pack(anchor="w", pady=2)

        # Column 1: position, conversion, filler, placement
        c1 = ttk.Frame(box, style="PyAEDT.TFrame")
        c1.grid(row=0, column=1, sticky="nw", padx=8, pady=4)
        pos = ttk.Frame(c1, style="PyAEDT.TFrame")
        pos.grid(row=0, column=0, columnspan=3, sticky="w")
        self.layer_frame = ttk.Frame(pos, style="PyAEDT.TFrame")
        self.layer_frame.grid(row=0, column=0, sticky="w")
        ttk.Label(self.layer_frame, text="Position:", style="PyAEDT.TLabel").pack(side="left")
        ttk.Radiobutton(
            self.layer_frame, text="Above", value="above", variable=self.v_side, style="PyAEDT.TRadiobutton"
        ).pack(side="left", padx=6)
        ttk.Radiobutton(
            self.layer_frame, text="Below", value="below", variable=self.v_side, style="PyAEDT.TRadiobutton"
        ).pack(side="left", padx=6)
        self.sel_lbl = ttk.Label(self.layer_frame, text="", style="PyAEDT.TLabel")
        self.sel_lbl.pack(side="left", padx=8)

        self.elev_frame = ttk.Frame(pos, style="PyAEDT.TFrame")
        self.elev_frame.grid(row=0, column=0, sticky="w")
        ttk.Label(self.elev_frame, text="Bottom of inserted stack-up at:", style="PyAEDT.TLabel").pack(side="left")
        ttk.Entry(self.elev_frame, textvariable=self.v_elev, width=10).pack(side="left", padx=4)
        self.elev_unit = ttk.Label(self.elev_frame, text="um", style="PyAEDT.TLabel")
        self.elev_unit.pack(side="left")
        self.snap_cb = ttk.Combobox(self.elev_frame, state="readonly", width=26)
        self.snap_cb.pack(side="left", padx=8)
        self.snap_cb.set("snap to a layer boundary...")
        self.snap_cb.bind("<<ComboboxSelected>>", self._snap)

        ttk.Checkbutton(
            c1,
            text="Convert left dielectrics to conductor layers (keep materials)",
            variable=self.v_convert,
            style="PyAEDT.TCheckbutton",
        ).grid(row=1, column=0, columnspan=3, sticky="w", pady=4)
        ttk.Label(c1, text="Filler dielectric for the inserted range:", style="PyAEDT.TLabel").grid(
            row=2, column=0, sticky="w"
        )
        self.fill_cb = ttk.Combobox(
            c1, state="readonly", width=34, textvariable=self.v_fill, values=list(FILL_TXT.values())
        )
        self.fill_cb.grid(row=2, column=1, padx=6, pady=2)
        self.fill_mat_cb = ttk.Combobox(c1, state="readonly", width=24, textvariable=self.v_fill_mat)
        self.fill_mat_cb.grid(row=2, column=2)
        ttk.Label(c1, text="Placement:", style="PyAEDT.TLabel").grid(row=3, column=0, sticky="w", pady=4)
        ttk.Combobox(
            c1, state="readonly", width=58, textvariable=self.v_place, values=list(PLACEMENT_TXT.values())
        ).grid(row=3, column=1, columnspan=2, sticky="w", padx=6)

        # Column 2: flip, suffix, other sections
        c2 = ttk.Frame(box, style="PyAEDT.TFrame")
        c2.grid(row=0, column=2, sticky="ne", padx=8, pady=4)
        ttk.Checkbutton(
            c2, text="Flip inserted stack-up (upside down)", variable=self.v_flip, style="PyAEDT.TCheckbutton"
        ).grid(row=0, column=0, columnspan=2, sticky="w")
        ttk.Label(c2, text="Suffix for name conflicts:", style="PyAEDT.TLabel").grid(
            row=1, column=0, sticky="w", pady=4
        )
        ttk.Entry(c2, textvariable=self.v_suffix, width=8).grid(row=1, column=1, sticky="w", padx=6)
        ttk.Label(c2, text="Other sections:", style="PyAEDT.TLabel").grid(row=2, column=0, sticky="w")
        ttk.Combobox(
            c2, state="readonly", width=30, textvariable=self.v_sections, values=list(SECTIONS_TXT.values())
        ).grid(row=2, column=1, sticky="w", padx=6)

        # Bottom row: summary (left) and preview button (bottom right)
        self.summary = ttk.Label(box, text="Load the two stack-up XML files to start.", style="PyAEDT.TLabel")
        self.summary.grid(row=1, column=0, columnspan=2, sticky="w", padx=8, pady=(4, 6))
        self.preview_btn = ttk.Button(
            box, text="Preview merged stack-up", width=26, style="PyAEDT.TButton", command=self._preview
        )
        self.preview_btn.grid(row=1, column=2, sticky="e", padx=8, pady=(4, 6))

    # -- helpers -------------------------------------------------------------
    def _append_log(self, message: str) -> None:
        if self._log_text is None:
            print(message)
            return
        self._log_text.configure(state="normal")
        self._log_text.insert(tkinter.END, str(message) + "\n")
        self._log_text.see(tkinter.END)
        self._log_text.configure(state="disabled")
        self.root.update_idletasks()

    @staticmethod
    def _key(table: dict, text: str) -> str:
        return next(k for k, v in table.items() if v == text)

    def _collect_data(self) -> StackupMergerExtensionData:
        if not (self.left and self.right):
            raise MergeError("Load both stack-ups first.")
        mode = self.v_mode.get()
        layer = ""
        if mode == "layer":
            it = self.rview.selected
            if it is None:
                raise MergeError("Select a layer in the right stack-up (table or drawing).")
            layer = "{}:{}".format(it.kind, it.name if it.kind == "dielectric" else it.target)
        try:
            elevation = float(self.v_elev.get().replace(",", ".")) if mode == "elev" else 0.0
        except ValueError as exc:
            raise MergeError("Enter a numeric elevation.") from exc
        fill = self._key(FILL_TXT, self.v_fill.get())
        fill_from, fill_material = "base", ""
        if fill == "material":
            raw = self.v_fill_mat.get()
            if not raw:
                raise MergeError("Choose a filler material.")
            src, _, fill_material = raw.partition(": ")
            fill_from = "inserted" if src.startswith("left") else "base"
        return StackupMergerExtensionData(
            left_path=self.v_left.get(),
            right_path=self.v_right.get(),
            mode=mode,
            side=self.v_side.get(),
            layer=layer,
            elevation=elevation,
            placement=self._key(PLACEMENT_TXT, self.v_place.get()),
            output_path="",
            flip=self.v_flip.get() == 1,
            suffix=self.v_suffix.get().strip() or "_A",
            sections=self._key(SECTIONS_TXT, self.v_sections.get()),
            convert_dielectrics=self.v_convert.get() == 1,
            fill=fill,
            fill_material=fill_material,
            fill_from=fill_from,
            left_layer_map=self._tech_opts["left"][0],
            left_layer_filter=self._tech_opts["left"][1],
            right_layer_map=self._tech_opts["right"][0],
            right_layer_filter=self._tech_opts["right"][1],
        )

    # -- callbacks -----------------------------------------------------------
    def _read(self, path, layer_map="", layer_filter=""):
        self._encrypted = False
        try:
            if os.path.splitext(path)[1].lower() in TECH_EXTENSIONS:
                self.root.config(cursor="watch")
                self.root.update_idletasks()
            return load_stackup(path, log=self._append_log, layer_map=layer_map, layer_filter=layer_filter)
        except EncryptedTechError:
            self._encrypted = True
            messagebox.showerror(
                "Encrypted technology file",
                "The selected technology file is encrypted:\n{}\n\n"
                "Encrypted technology files are not yet supported. "
                "Please select a new file.".format(path),
            )
            return None
        except Exception as error:
            messagebox.showerror("Load error", "Could not read the stack-up from:\n{}\n\n{}".format(path, error))
            return None
        finally:
            self.root.config(cursor="")

    def _pick(self, side: str):
        """Open the Load Tech dialog until the file loads; an encrypted tech file re-opens it."""
        tech = self.v_left.get() if side == "left" else self.v_right.get()
        layer_map, layer_filter = self._tech_opts[side]
        while True:
            dialog = _LoadTechDialog(
                self.root,
                self.theme.light if self._get_root_theme() == "light" else self.theme.dark,
                tech,
                layer_map,
                layer_filter,
            )
            self.root.wait_window(dialog)
            if dialog.result is None:
                return None
            tech, layer_map, layer_filter = dialog.result
            st = self._read(tech, layer_map, layer_filter)
            if st:
                return tech, st, layer_map, layer_filter
            if not self._encrypted:
                return None

    def _load_left(self):
        picked = self._pick("left")
        if picked:
            path, st, *opts = picked
            self.left = st
            self._tech_opts["left"] = tuple(opts)
            self.v_left.set(path)
            self.lview.set_stackup(st)
            self._options_changed()

    def _load_right(self):
        picked = self._pick("right")
        if picked:
            path, st, *opts = picked
            self.right = st
            self._tech_opts["right"] = tuple(opts)
            self.v_right.set(path)
            self.rview.set_stackup(st)
            self._options_changed()

    def _swap(self):
        self.left, self.right = self.right, self.left
        self._tech_opts["left"], self._tech_opts["right"] = self._tech_opts["right"], self._tech_opts["left"]
        lp, rp = self.v_left.get(), self.v_right.get()
        self.v_left.set(rp)
        self.v_right.set(lp)
        self.lview.set_stackup(self.left)
        self.rview.set_stackup(self.right)
        self._options_changed()

    def _show_xml(self) -> None:
        if self.result is None:
            return
        text_xml = '<?xml version="1.0" encoding="UTF-8"?>\n' + self.result.stackup.to_string()
        win = tkinter.Toplevel(self.root)
        win.title("Merged XML")
        win.geometry("1000x700")
        win.grid_columnconfigure(0, weight=1)
        win.grid_rowconfigure(1, weight=1)

        bar = ttk.Frame(win)
        bar.grid(row=0, column=0, columnspan=2, sticky="ew", padx=8, pady=6)
        ttk.Label(bar, text="Find:").pack(side="left")
        query = tkinter.StringVar(win)
        entry = ttk.Entry(bar, textvariable=query, width=40)
        entry.pack(side="left", padx=6)
        case = tkinter.IntVar(win, value=0)
        ttk.Checkbutton(bar, text="Match case", variable=case).pack(side="left", padx=4)
        count = ttk.Label(bar, text="")

        txt = tkinter.Text(win, wrap="none", undo=False)
        colors = self.theme.light if self._get_root_theme() == "light" else self.theme.dark
        txt.configure(
            background=colors["pane_bg"],
            foreground=colors["text"],
            insertbackground=colors["text"],
            font=self.theme.default_font,
        )
        txt.grid(row=1, column=0, sticky="nsew", padx=(8, 0))
        vs = ttk.Scrollbar(win, orient="vertical", command=txt.yview)
        vs.grid(row=1, column=1, sticky="ns", padx=(0, 8))
        hs = ttk.Scrollbar(win, orient="horizontal", command=txt.xview)
        hs.grid(row=2, column=0, sticky="ew", padx=(8, 0), pady=(0, 8))
        txt.configure(yscrollcommand=vs.set, xscrollcommand=hs.set)
        txt.insert("1.0", text_xml)
        txt.configure(state="disabled")
        txt.tag_configure("match", background="#ffe066", foreground="#000000")
        txt.tag_configure("current", background="#ff9f1c", foreground="#000000")

        state = {"pos": "1.0"}

        def highlight() -> int:
            txt.tag_remove("match", "1.0", tkinter.END)
            txt.tag_remove("current", "1.0", tkinter.END)
            needle = query.get()
            if not needle:
                count.configure(text="")
                return 0
            start, n = "1.0", 0
            while True:
                idx = txt.search(needle, start, stopindex=tkinter.END, nocase=not case.get())
                if not idx:
                    break
                end = "{}+{}c".format(idx, len(needle))
                txt.tag_add("match", idx, end)
                start, n = end, n + 1
            count.configure(text="{} match(es)".format(n) if n else "not found")
            return n

        def find(backwards: bool = False) -> None:
            needle = query.get()
            if not needle or not highlight():
                return
            txt.tag_remove("current", "1.0", tkinter.END)
            if backwards:
                idx = txt.search(needle, state["pos"], stopindex="1.0", backwards=True, nocase=not case.get())
                if not idx:
                    idx = txt.search(needle, tkinter.END, stopindex="1.0", backwards=True, nocase=not case.get())
            else:
                idx = txt.search(needle, state["pos"], stopindex=tkinter.END, nocase=not case.get())
                if not idx:
                    idx = txt.search(needle, "1.0", stopindex=tkinter.END, nocase=not case.get())
            if not idx:
                return
            end = "{}+{}c".format(idx, len(needle))
            txt.tag_add("current", idx, end)
            txt.see(idx)
            state["pos"] = idx if backwards else end

        ttk.Button(bar, text="Next", width=8, style="PyAEDT.TButton", command=find).pack(side="left", padx=2)
        ttk.Button(bar, text="Previous", width=8, style="PyAEDT.TButton", command=lambda: find(True)).pack(
            side="left", padx=2
        )
        count.pack(side="left", padx=8)
        entry.bind("<Return>", lambda _e: find())
        entry.bind("<Shift-Return>", lambda _e: find(True))
        query.trace_add("write", lambda *_: (state.update(pos="1.0"), highlight()))
        win.bind("<Control-f>", lambda _e: (entry.focus_set(), entry.select_range(0, tkinter.END)))
        win.bind("<Escape>", lambda _e: win.destroy())
        entry.focus_set()
        self.xml_window = win

    def _snap(self, _e=None):
        self.v_elev.set(self.snap_cb.get().split()[0])

    def _options_changed(self) -> None:
        if not hasattr(self, "fill_cb"):
            return
        layer_mode = self.v_mode.get() == "layer"
        (self.elev_frame.grid_remove if layer_mode else self.layer_frame.grid_remove)()
        (self.layer_frame.grid if layer_mode else self.elev_frame.grid)()
        right = self.right
        left = self.left
        if right:
            self.elev_unit.configure(text=right.unit)
            pts = {}
            for d in right.dielectrics:
                pts.setdefault(round(d.top, 6), "top of " + d.name)
                pts.setdefault(round(d.elevation, 6), "bottom of " + d.name)
            self.snap_cb.configure(values=["{}  -  {}".format(fmt(z), t) for z, t in sorted(pts.items(), reverse=True)])
        sel = self.rview.selected
        self.sel_lbl.configure(
            text="selected: {}".format(sel.describe()) if sel else "<- select a layer in the right stack-up"
        )
        place = self._key(PLACEMENT_TXT, self.v_place.get())
        need_fill = self.v_convert.get() == 1 and place == "insert"
        self.fill_cb.configure(state="readonly" if need_fill else "disabled")
        self.fill_mat_cb.configure(
            state="readonly" if need_fill and self.v_fill.get() == FILL_TXT["material"] else "disabled"
        )
        mats = []
        for tag, st in (("right", right), ("left", left)):
            if st:
                mats += [
                    "{}: {}".format(tag, m.get("Name"))
                    for m in st.material_elems()
                    if (st.mat_sigma.get(m.get("Name")) or 0) < 1e4
                ]
        self.fill_mat_cb.configure(values=mats)

        self.result = None
        self.nb.tab(1, state="disabled")
        self.mview.set_stackup(None)
        try:
            if right is None or left is None:
                raise MergeError("Load both stack-ups first.")
            data = self._collect_data()
            opt = build_options({k: getattr(data, k) for k in EXTENSION_DEFAULT_ARGUMENTS}, right)
            height = inserted_height(right, left)
            self.rview.set_marker(opt.z_start)
            factor = unit_factor(left.unit, right.unit)
            self.summary.configure(
                text="Left stack-up ({} {}{}) goes to z = {} -> {} {}".format(
                    fmt(height),
                    right.unit,
                    " converted from " + left.unit if factor != 1 else "",
                    fmt(opt.z_start),
                    fmt(opt.z_start + height),
                    right.unit,
                )
            )
        except MergeError as error:
            self.rview.set_marker(None)
            self.summary.configure(text=str(error))

    def _merge(self):
        data = self._collect_data()
        _, res = merge_from_data(data, self.left, self.right)
        return data, res

    def _clear_report(self) -> None:
        if self._log_text is None:
            return
        self._log_text.configure(state="normal")
        self._log_text.delete("1.0", tkinter.END)
        self._log_text.configure(state="disabled")

    def _show_result(self, res) -> None:
        self.result = res
        self.mview.set_stackup(res.stackup)
        self.mview.set_band(res.z_start, res.z_end)
        self.nb.tab(1, state="normal")
        self.nb.select(self.nb.tabs()[1])
        self._clear_report()
        for line in res.report:
            self._append_log(line)

    def _preview(self) -> None:
        try:
            _, res = self._merge()
        except MergeError as error:
            messagebox.showerror("Merge error", str(error))
            return
        self._show_result(res)

    def _export(self) -> None:
        try:
            _, res = self._merge()
        except MergeError as error:
            messagebox.showerror("Merge error", str(error))
            return
        self._show_result(res)
        path = filedialog.asksaveasfilename(
            title="Save merged stack-up XML",
            defaultextension=".xml",
            filetypes=(("XML files", "*.xml"), ("All files", "*.*")),
        )
        if not path:
            self._append_log("Export cancelled - the merged stack-up was not saved.")
            return
        try:
            res.stackup.write(path)
        except OSError as error:
            messagebox.showerror("Export error", str(error))
            return
        self._append_log("Merged stack-up written to: {}".format(path))

    def open_all_logs_window(self) -> None:  # pragma: no cover - base-class hook
        """No dedicated log window; logging is shown in the in-UI log box."""
        pass


if __name__ == "__main__":  # pragma: no cover
    arguments = get_arguments(EXTENSION_DEFAULT_ARGUMENTS, EXTENSION_TITLE)

    if not arguments["is_batch"]:
        extension = StackupMergerExtension(withdraw=False)
        tkinter.mainloop()
    else:
        batch_data = StackupMergerExtensionData()
        for key, value in arguments.items():
            if hasattr(batch_data, key):
                setattr(batch_data, key, value)
        main(batch_data, log=print)
