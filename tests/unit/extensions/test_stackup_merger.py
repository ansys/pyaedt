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

import os
from pathlib import Path
from unittest.mock import MagicMock
from unittest.mock import patch

import pytest

from ansys.aedt.core.extensions.hfss3dlayout import stackup_merger as sm
from ansys.aedt.core.extensions.hfss3dlayout.stackup_merger import EXTENSION_TITLE
from ansys.aedt.core.extensions.hfss3dlayout.stackup_merger import FILL_TXT
from ansys.aedt.core.extensions.hfss3dlayout.stackup_merger import PLACEMENT_TXT
from ansys.aedt.core.extensions.hfss3dlayout.stackup_merger import EncryptedTechError
from ansys.aedt.core.extensions.hfss3dlayout.stackup_merger import MergeError
from ansys.aedt.core.extensions.hfss3dlayout.stackup_merger import MergeOptions
from ansys.aedt.core.extensions.hfss3dlayout.stackup_merger import Stackup
from ansys.aedt.core.extensions.hfss3dlayout.stackup_merger import StackupMergerExtension
from ansys.aedt.core.extensions.hfss3dlayout.stackup_merger import StackupMergerExtensionData
from ansys.aedt.core.extensions.hfss3dlayout.stackup_merger import build_options
from ansys.aedt.core.extensions.hfss3dlayout.stackup_merger import find_layer
from ansys.aedt.core.extensions.hfss3dlayout.stackup_merger import merge_stackups

CU = '<Material Name="cu"><Conductivity><Double>58000000</Double></Conductivity></Material>'


def _material(name: str, permittivity: float) -> str:
    return f'<Material Name="{name}"><Permittivity><Double>{permittivity}</Double></Permittivity></Material>'


def _control_xml(materials: str, dielectrics: str, layers: str, vias: str = "", unit: str = "um") -> str:
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<c:Control xmlns:c="http://www.ansys.com/control" schemaVersion="1.0">'
        f'<Stackup schemaVersion="1.0"><Materials>{materials}</Materials>'
        f'<ELayers LengthUnit="{unit}"><Dielectrics>{dielectrics}</Dielectrics>'
        f"<Layers>{layers}</Layers><Vias>{vias}</Vias></ELayers></Stackup>"
        '<Boundaries LengthUnit="um"><TerminalPortPt Name="P1" Layer="m3"/></Boundaries>'
        "</c:Control>"
    )


# Reference stack-up (um): D3 [20..30], D2 [10..20], D1 [0..10]; m1 @0, m2 [10..12], m3 @30.
BASE_XML = _control_xml(
    materials=_material("diel_base", 4.0) + CU,
    dielectrics=(
        '<Layer Material="diel_base" Name="D3" Thickness="10"/>'
        '<Layer Material="diel_base" Name="D2" Thickness="10"/>'
        '<Layer Material="diel_base" Name="D1" Thickness="10"/>'
    ),
    layers=(
        '<Layer Elevation="30" Material="cu" Name="3" GDSDataType="0" TargetLayer="m3" Thickness="0"/>'
        '<Layer Elevation="10" Material="cu" Name="2" GDSDataType="0" TargetLayer="m2" Thickness="2"/>'
        '<Layer Elevation="0" Material="cu" Name="1" GDSDataType="0" TargetLayer="m1" Thickness="0"/>'
    ),
    vias=(
        '<Layer Material="cu" Name="12" GDSDataType="0" TargetLayer="v23" StartLayer="m3" StopLayer="m2"/>'
        '<Layer Material="cu" Name="11" GDSDataType="0" TargetLayer="v12" StartLayer="m2" StopLayer="m1"/>'
    ),
)

# Stack-up to insert (um): ID [0..4]; im1 [0..1], im2 [3..4].
INSERT_XML = _control_xml(
    materials=_material("diel_ins", 3.0) + CU,
    dielectrics='<Layer Material="diel_ins" Name="ID" Thickness="4"/>',
    layers=(
        '<Layer Elevation="3" Material="cu" Name="21" GDSDataType="0" TargetLayer="im2" Thickness="1"/>'
        '<Layer Elevation="0" Material="cu" Name="20" GDSDataType="0" TargetLayer="im1" Thickness="1"/>'
    ),
    vias='<Layer Material="cu" Name="22" GDSDataType="0" TargetLayer="iv" StartLayer="im2" StopLayer="im1"/>',
)

# Stack-up to insert with names and a material clashing with the reference stack-up.
CONFLICT_XML = _control_xml(
    materials='<Material Name="cu"><Conductivity><Double>1000000</Double></Conductivity></Material>'
    + _material("diel_base", 4.0),
    dielectrics='<Layer Material="diel_base" Name="D1" Thickness="4"/>',
    layers='<Layer Elevation="0" Material="cu" Name="2" GDSDataType="0" TargetLayer="m2" Thickness="1"/>',
)

# Stack-up converted from an encrypted technology file: layer names only.
ENCRYPTED_XML = _control_xml(
    materials=CU,
    dielectrics='<Layer Material="cu" Name="D"/>',
    layers='<Layer Material="cu" Name="m"/>',
)


def _write(path: Path, text: str) -> str:
    path.write_text(text, encoding="utf-8")
    return str(path)


@pytest.fixture
def base_file(tmp_path) -> str:
    return _write(tmp_path / "base.xml", BASE_XML)


@pytest.fixture
def insert_file(tmp_path) -> str:
    return _write(tmp_path / "insert.xml", INSERT_XML)


@pytest.fixture
def base(base_file) -> Stackup:
    return Stackup.load(base_file)


@pytest.fixture
def ins(insert_file) -> Stackup:
    return Stackup.load(insert_file)


def _targets(st: Stackup) -> dict:
    return {c.target: (c.elevation, c.top) for c in st.conductors}


def _dielectrics(st: Stackup) -> dict:
    return {d.name: (d.elevation, d.top) for d in st.dielectrics}


# --------------------------------------------------------------------------- #
# Stack-up model and helpers
# --------------------------------------------------------------------------- #
def test_helpers() -> None:
    """Test number formatting and unit conversion helpers."""
    assert "1.5" == sm.fmt(1.5)
    assert "0" == sm.fmt(-0.0)
    assert 5 == sm.to_float("abc", 5)
    assert pytest.approx(1e-3) == sm.unit_factor("um", "mm")
    assert pytest.approx(25.4) == sm.unit_factor("mil", "um")
    with pytest.raises(MergeError):
        sm.unit_factor("um", "parsec")


def test_stackup_load(base) -> None:
    """Test parsing of a control file stack-up."""
    assert "um" == base.unit
    assert 30 == pytest.approx(base.height)
    assert {"D3": (20, 30), "D2": (10, 20), "D1": (0, 10)} == _dielectrics(base)
    assert {"m3": (30, 30), "m2": (10, 12), "m1": (0, 0)} == _targets(base)
    vias = {v.target: (v.elevation, v.top) for v in base.vias}
    assert {"v23": (12, 30), "v12": (0, 10)} == vias
    assert not any(c.diel_like for c in base.conductors)
    assert "3 dielectrics, 3 conductor entries, 2 vias" in base.summary()
    assert "Conductor  m2" in next(c for c in base.conductors if c.target == "m2").describe()


def test_stackup_invalid_xml(tmp_path) -> None:
    """Test that an XML file without a stack-up raises an error."""
    path = _write(tmp_path / "bad.xml", "<Control><Other/></Control>")
    with pytest.raises(ValueError, match="No <Stackup>"):
        Stackup.load(path)


def test_find_layer(base) -> None:
    """Test the reference layer lookup."""
    kind, items = find_layer(base, "conductor:m2")
    assert "conductor" == kind
    assert "m2" == items[0].target
    assert "via" == find_layer(base, "v12")[0]
    with pytest.raises(MergeError, match="Available: D1, D2, D3"):
        find_layer(base, "unknown")


def test_build_options(base) -> None:
    """Test the conversion of the user input into merge options."""
    opt = build_options({"mode": "layer", "side": "above", "layer": "conductor:m2"}, base)
    assert 12 == pytest.approx(opt.z_start)
    assert ("m2",) == opt.keep_down
    opt = build_options({"mode": "layer", "side": "below", "layer": "dielectric:D2"}, base)
    assert 10 == pytest.approx(opt.z_start)
    opt = build_options({"mode": "elev", "elevation": "5,5", "placement": "overlay"}, base)
    assert 5.5 == pytest.approx(opt.z_start)
    assert "embed" == opt.placement


@pytest.mark.parametrize(
    "cfg, message",
    [
        ({"mode": "elev", "elevation": 0, "placement": "wrong"}, "Unknown placement"),
        ({"mode": "wrong"}, "mode must be"),
        ({"mode": "layer", "side": "above"}, "needs 'side'"),
        ({"mode": "elev", "elevation": "abc"}, "numeric 'elevation'"),
        ({"mode": "elev", "elevation": 0, "sections": "wrong"}, "sections must be"),
        ({"mode": "elev", "elevation": 0, "fill": "wrong"}, "fill must be"),
    ],
)
def test_build_options_errors(base, cfg, message) -> None:
    """Test invalid merge options."""
    with pytest.raises(MergeError, match=message):
        build_options(cfg, base)


# --------------------------------------------------------------------------- #
# Merge engine
# --------------------------------------------------------------------------- #
def test_merge_insert(base, ins) -> None:
    """Test inserting a stack-up at a dielectric boundary, pushing base layers up."""
    opt = MergeOptions(z_start=20, placement="insert", convert_dielectrics=False)
    res = merge_stackups(base, ins, opt)
    merged = res.stackup

    assert (20, 24) == (res.z_start, res.z_end)
    assert 34 == pytest.approx(merged.height)
    assert {"D3": (24, 34), "ID": (20, 24), "D2": (10, 20), "D1": (0, 10)} == _dielectrics(merged)
    targets = _targets(merged)
    assert (34, 34) == targets["m3"]
    assert (20, 21) == targets["im1"]
    assert (23, 24) == targets["im2"]
    assert any("Base via 'v23' now spans the inserted stack-up" in line for line in res.report)
    assert any("Material 'cu' identical in both files - shared" in line for line in res.report)
    assert res.report[-1].startswith("RESULT")


def test_merge_insert_splits_dielectric(base, ins) -> None:
    """Test inserting inside a dielectric splits it."""
    res = merge_stackups(base, ins, MergeOptions(z_start=15, placement="insert", convert_dielectrics=False))
    dielectrics = _dielectrics(res.stackup)
    assert (10, 15) == dielectrics["D2_bot"]
    assert (19, 24) == dielectrics["D2_top"]


def test_merge_insert_through_conductor(base, ins) -> None:
    """Test that inserting through a thick conductor layer is rejected."""
    with pytest.raises(MergeError, match="cuts through base conductor layer"):
        merge_stackups(base, ins, MergeOptions(z_start=11, placement="insert"))


@pytest.mark.parametrize("z_start", [-1, 31])
def test_merge_out_of_range(base, ins, z_start) -> None:
    """Test insertion elevations outside of the reference stack-up."""
    with pytest.raises(MergeError, match="Insertion elevation"):
        merge_stackups(base, ins, MergeOptions(z_start=z_start))


def test_merge_insert_convert_with_filler(base, ins) -> None:
    """Test dielectric conversion with the filler taken from the dielectric above."""
    res = merge_stackups(base, ins, MergeOptions(z_start=20, placement="insert", fill="above"))
    merged = res.stackup
    assert "ID" not in _dielectrics(merged)
    converted = next(c for c in merged.conductors if c.target == "ID")
    assert (20, 24) == (converted.elevation, converted.top)
    filler = next(d for d in merged.dielectrics if d.name.endswith("_fill"))
    assert "diel_base" == filler.material
    assert (20, 24) == (filler.elevation, filler.top)


def test_merge_insert_convert_with_filler_material(base, ins) -> None:
    """Test dielectric conversion with an explicit filler material from the inserted file."""
    opt = MergeOptions(z_start=20, placement="insert", fill="material", fill_material="diel_ins", fill_from="inserted")
    res = merge_stackups(base, ins, opt)
    assert "diel_ins_fill" in _dielectrics(res.stackup)


def test_merge_overlay_convert(base, ins) -> None:
    """Test overlay placement: no height is added and base dielectrics are untouched."""
    res = merge_stackups(base, ins, MergeOptions(z_start=20, placement="embed"))
    merged = res.stackup
    assert 30 == pytest.approx(merged.height)
    assert {"D3": (20, 30), "D2": (10, 20), "D1": (0, 10)} == _dielectrics(merged)
    assert "ID" in _targets(merged)
    assert "as an overlay (no shift)" in res.report[0]


def test_merge_on_top_keeps_dielectrics(base, ins) -> None:
    """Test that dielectrics inserted on top of the reference stack-up are not converted."""
    res = merge_stackups(base, ins, MergeOptions(z_start=30, placement="insert"))
    assert (30, 34) == _dielectrics(res.stackup)["ID"]
    assert any("kept as dielectrics" in line for line in res.report)


def test_merge_replace(base, ins) -> None:
    """Test replace placement: base layers in the range are removed and vias re-linked."""
    res = merge_stackups(base, ins, MergeOptions(z_start=10, placement="replace"))
    merged = res.stackup
    assert "m2" not in _targets(merged)
    vias = {v.target: (v.elem.get("StartLayer"), v.elem.get("StopLayer")) for v in merged.vias}
    assert ("m3", "im2") == vias["v23"]
    assert ("im1", "m1") == vias["v12"]
    assert any("Base layer(s) replaced: m2" in line for line in res.report)


def test_merge_flip(base, ins) -> None:
    """Test flipping the inserted stack-up upside down."""
    res = merge_stackups(base, ins, MergeOptions(z_start=20, placement="insert", flip=True, convert_dielectrics=False))
    targets = _targets(res.stackup)
    assert (23, 24) == targets["im1"]
    assert (20, 21) == targets["im2"]
    via = next(v for v in res.stackup.vias if v.target == "iv")
    assert ("im1", "im2") == (via.elem.get("StartLayer"), via.elem.get("StopLayer"))


def test_merge_name_conflicts(base, tmp_path) -> None:
    """Test renaming of conflicting materials, dielectrics and layers."""
    ins = Stackup.load(_write(tmp_path / "conflict.xml", CONFLICT_XML))
    opt = MergeOptions(z_start=20, placement="insert", suffix="_X", convert_dielectrics=False)
    res = merge_stackups(base, ins, opt)
    merged = res.stackup
    assert "D1_X" in _dielectrics(merged)
    assert "m2_X" in _targets(merged)
    assert "cu_X" in [m.get("Name") for m in merged.material_elems()]
    assert "cu_X" == next(c for c in merged.conductors if c.target == "m2_X").material


def test_merge_unit_conversion(base, tmp_path) -> None:
    """Test that the inserted stack-up is converted to the reference length unit."""
    ins = Stackup.load(
        _write(tmp_path / "mm.xml", INSERT_XML.replace('LengthUnit="um"><Diel', 'LengthUnit="mm"><Diel'))
    )
    assert "mm" == ins.unit
    res = merge_stackups(base, ins, MergeOptions(z_start=20, placement="insert", convert_dielectrics=False))
    assert (20, 4020) == _dielectrics(res.stackup)["ID"]
    assert any("converted from mm to um" in line for line in res.report)


@pytest.mark.parametrize("sections, has_boundaries", [("base", True), ("inserted", True), ("none", False)])
def test_merge_sections(base, ins, sections, has_boundaries) -> None:
    """Test which other control-file sections are kept."""
    res = merge_stackups(base, ins, MergeOptions(z_start=20, sections=sections))
    assert ("<Boundaries" in res.stackup.to_string()) is has_boundaries


# --------------------------------------------------------------------------- #
# Backend
# --------------------------------------------------------------------------- #
def test_main(base_file, insert_file, tmp_path) -> None:
    """Test the backend writes the merged stack-up."""
    output = tmp_path / "merged.xml"
    data = StackupMergerExtensionData(
        left_path=insert_file,
        right_path=base_file,
        mode="layer",
        side="above",
        layer="dielectric:D2",
        placement="insert",
        convert_dielectrics=False,
        output_path=str(output),
    )
    log = MagicMock()
    assert sm.main(data, log=log)
    merged = Stackup.load(str(output))
    assert (20, 24) == _dielectrics(merged)["ID"]
    log.assert_any_call(f"Merged stack-up written to: {output}")


@pytest.mark.parametrize(
    "kwargs, message",
    [
        ({"left_path": "", "right_path": "b.xml", "output_path": "o.xml"}, "Both the left and the right"),
        ({"left_path": "a.xml", "right_path": "b.xml", "output_path": ""}, "No output file"),
    ],
)
def test_main_missing_input(kwargs, message) -> None:
    """Test the backend input validation."""
    with pytest.raises(MergeError, match=message):
        sm.main(StackupMergerExtensionData(**kwargs))


def test_load_stackup_technology_file(base_file, tmp_path) -> None:
    """Test that technology files are converted before being loaded."""
    with patch.object(sm, "convert_tech_to_xml", return_value=base_file) as mock_convert:
        st = sm.load_stackup(str(tmp_path / "tech.itf"), layer_map="a.map", layer_filter="f.txt")
    mock_convert.assert_called_once_with(str(tmp_path / "tech.itf"), None, "a.map", "f.txt")
    assert 3 == len(st.dielectrics)


def test_load_stackup_encrypted_technology_file(tmp_path) -> None:
    """Test that encrypted technology files are rejected."""
    xml = _write(tmp_path / "encrypted.xml", ENCRYPTED_XML)
    with patch.object(sm, "convert_tech_to_xml", return_value=xml):
        with pytest.raises(EncryptedTechError):
            sm.load_stackup(str(tmp_path / "tech.ircx"))


def test_convert_tech_to_xml(tmp_path) -> None:
    """Test the anstranslator command line."""

    def fake_run(cmd, **_kwargs):
        Path(cmd[2]).write_text(BASE_XML, encoding="utf-8")
        return MagicMock(returncode=0)

    with (
        patch.object(sm, "find_anstranslator", return_value="anstranslator"),
        patch.object(sm.tempfile, "gettempdir", return_value=str(tmp_path)),
        patch.object(sm.subprocess, "run", side_effect=fake_run) as mock_run,
    ):
        out = sm.convert_tech_to_xml("C:/tech/my.itf", layer_map="l.map", layer_filter="f.txt")

    assert os.path.join(str(tmp_path), "stackup_merger", "my_itf.xml") == out
    cmd = mock_run.call_args[0][0]
    assert ["anstranslator", "-t=C:/tech/my.itf", out, "-o=ControlFile", "-g=l.map", "-f=f.txt"] == cmd


def test_convert_tech_to_xml_failure(tmp_path) -> None:
    """Test that a failing anstranslator raises an error."""
    with (
        patch.object(sm, "find_anstranslator", return_value="anstranslator"),
        patch.object(sm.tempfile, "gettempdir", return_value=str(tmp_path)),
        patch.object(sm.subprocess, "run", return_value=MagicMock(returncode=1, stderr="boom", stdout="")),
    ):
        with pytest.raises(MergeError, match="boom"):
            sm.convert_tech_to_xml("my.ict")


def test_find_anstranslator(tmp_path) -> None:
    """Test the anstranslator lookup through the ANSYSEM_ROOT environment variables."""
    exe = tmp_path / ("anstranslator.exe" if os.name == "nt" else "anstranslator")
    exe.write_text("")
    with patch.dict(os.environ, {"ANSYSEM_ROOT999": str(tmp_path)}):
        assert str(exe) == sm.find_anstranslator()


def test_find_anstranslator_not_found() -> None:
    """Test the error raised when anstranslator is not installed."""
    with patch.object(sm.os.path, "isfile", return_value=False):
        with pytest.raises(MergeError, match="anstranslator was not found"):
            sm.find_anstranslator()


# --------------------------------------------------------------------------- #
# UI
# --------------------------------------------------------------------------- #
@pytest.fixture
def extension(mock_hfss_3d_layout_app):
    """Fixture creating the extension UI without loaded stack-ups."""
    ext = StackupMergerExtension(withdraw=True)
    yield ext
    ext.root.destroy()


@pytest.fixture
def loaded_extension(extension, base_file, insert_file):
    """Fixture creating the extension UI with both stack-ups loaded."""
    extension.left = Stackup.load(insert_file)
    extension.right = Stackup.load(base_file)
    extension.v_left.set(insert_file)
    extension.v_right.set(base_file)
    extension.lview.set_stackup(extension.left)
    extension.rview.set_stackup(extension.right)
    extension._options_changed()
    return extension


def _select(extension, target: str) -> None:
    viewer = extension.rview
    iid = next(i for i, it in viewer._iid_item.items() if it.label == target)
    viewer.tree.selection_set(iid)
    viewer._tree_select()


def test_extension_default(extension) -> None:
    """Test instantiation of the Stack-up Merger extension."""
    assert EXTENSION_TITLE == extension.root.title()
    assert "Load both stack-ups first." == extension.summary.cget("text")
    assert "disabled" == extension.nb.tab(1, "state")
    with pytest.raises(MergeError, match="Load both stack-ups first"):
        extension._collect_data()


def test_extension_collect_data(loaded_extension) -> None:
    """Test the user input collected from the UI."""
    ext = loaded_extension
    with pytest.raises(MergeError, match="Select a layer"):
        ext._collect_data()

    _select(ext, "m2")
    ext.v_place.set(PLACEMENT_TXT["replace"])
    ext.v_flip.set(1)
    data = ext._collect_data()
    assert "conductor:m2" == data.layer
    assert "replace" == data.placement
    assert data.flip
    assert "z = 12 -> 16 um" in ext.summary.cget("text")

    ext.v_mode.set("elev")
    ext.v_elev.set("abc")
    assert "Enter a numeric elevation." == ext.summary.cget("text")
    ext.v_elev.set("5,5")
    assert 5.5 == ext._collect_data().elevation

    ext.v_place.set(PLACEMENT_TXT["insert"])
    ext.v_fill.set(FILL_TXT["material"])
    with pytest.raises(MergeError, match="Choose a filler material"):
        ext._collect_data()
    assert "readonly" == str(ext.fill_mat_cb.cget("state"))
    assert "left: diel_ins" in ext.fill_mat_cb.cget("values")
    ext.v_fill_mat.set("left: diel_ins")
    data = ext._collect_data()
    assert ("diel_ins", "inserted") == (data.fill_material, data.fill_from)


def test_extension_preview_and_show_xml(loaded_extension) -> None:
    """Test the merged preview, the report and the XML window."""
    ext = loaded_extension
    _select(ext, "D2")
    ext.preview_btn.invoke()

    assert ext.result is not None
    assert "normal" == ext.nb.tab(1, "state")
    assert "RESULT" in ext._log_text.get("1.0", "end")
    assert ext.mview.stackup is ext.result.stackup

    ext.xml_btn.invoke()
    assert "Merged XML" == ext.xml_window.title()
    ext.xml_window.destroy()


def test_extension_preview_error(loaded_extension) -> None:
    """Test that merge errors are reported to the user."""
    with patch.object(sm.messagebox, "showerror") as mock_error:
        loaded_extension.preview_btn.invoke()
    mock_error.assert_called_once()
    assert loaded_extension.result is None


def test_extension_export(loaded_extension, tmp_path) -> None:
    """Test merging and exporting the merged stack-up."""
    ext = loaded_extension
    _select(ext, "D2")
    output = tmp_path / "merged.xml"
    with patch.object(sm.filedialog, "asksaveasfilename", return_value=str(output)):
        ext.export_btn.invoke()
    assert output.is_file()
    assert f"Merged stack-up written to: {output}" in ext._log_text.get("1.0", "end")

    with patch.object(sm.filedialog, "asksaveasfilename", return_value=""):
        ext.export_btn.invoke()
    assert "Export cancelled" in ext._log_text.get("1.0", "end")


def test_extension_swap(loaded_extension, base_file, insert_file) -> None:
    """Test swapping the left and right stack-ups."""
    ext = loaded_extension
    left, right = ext.left, ext.right
    ext._swap()
    assert (right, left) == (ext.left, ext.right)
    assert (base_file, insert_file) == (ext.v_left.get(), ext.v_right.get())
    assert ext.rview.stackup is left


def test_extension_read_encrypted(extension) -> None:
    """Test that loading an encrypted technology file is reported."""
    with (
        patch.object(sm, "load_stackup", side_effect=EncryptedTechError("encrypted")),
        patch.object(sm.messagebox, "showerror") as mock_error,
    ):
        assert extension._read("tech.ircx") is None
    assert extension._encrypted
    assert "Encrypted technology file" == mock_error.call_args[0][0]


def test_extension_load_left(extension, insert_file) -> None:
    """Test loading the left stack-up through the Load Tech dialog."""
    dialog = MagicMock(result=(insert_file, "", ""))
    with (
        patch.object(sm, "_LoadTechDialog", return_value=dialog),
        patch.object(extension.root, "wait_window"),
    ):
        extension._load_left()
    assert insert_file == extension.v_left.get()
    assert extension.lview.stackup is extension.left


def test_load_tech_dialog(extension, insert_file) -> None:
    """Test the Load Tech dialog."""
    with patch.object(sm._LoadTechDialog, "grab_set"):
        dialog = sm._LoadTechDialog(extension.root, extension.theme.dark)
    assert "disabled" == str(dialog.ok_btn.cget("state"))

    dialog.v_tech.set("my.itf")
    assert "normal" == str(dialog.filter_entry.cget("state"))
    with patch.object(sm.messagebox, "showerror") as mock_error:
        dialog._ok()
    mock_error.assert_called_once()
    assert dialog.result is None

    dialog.v_tech.set(insert_file)
    dialog.v_filter.set("ignored.txt")
    assert "disabled" == str(dialog.filter_entry.cget("state"))
    dialog._ok()
    assert (insert_file, "", "") == dialog.result


def test_viewer_zoom_and_normalize(loaded_extension) -> None:
    """Test the stack-up viewer zoom and normalized drawing."""
    viewer = loaded_extension.rview
    viewer.set_zoom(100)
    assert 20.0 == viewer.zoom
    viewer.set_zoom(0)
    assert 0.25 == viewer.zoom
    viewer.normalize.set(1)
    viewer.set_marker(10)
    viewer.set_band(10, 14)
    assert viewer.canvas.find_withtag("item")
