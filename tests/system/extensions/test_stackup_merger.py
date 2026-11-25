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

import pytest

from ansys.aedt.core.extensions.hfss3dlayout.stackup_merger import MergeError
from ansys.aedt.core.extensions.hfss3dlayout.stackup_merger import Stackup
from ansys.aedt.core.extensions.hfss3dlayout.stackup_merger import StackupMergerExtensionData
from ansys.aedt.core.extensions.hfss3dlayout.stackup_merger import find_anstranslator
from ansys.aedt.core.extensions.hfss3dlayout.stackup_merger import load_stackup
from ansys.aedt.core.extensions.hfss3dlayout.stackup_merger import main
from tests import TESTS_EXTENSIONS_PATH
from tests import TESTS_GENERAL_PATH

TECH_DIR = TESTS_EXTENSIONS_PATH / "example_models" / "stackup_merger"
ITF_FILE = TECH_DIR / "hfss_demo.itf"
LAYER_MAP = TECH_DIR / "hfss_demo.map"
LAYER_FILTER = TECH_DIR / "hfss_demo_layer_filter.txt"
BASE_XML = TESTS_GENERAL_PATH / "example_models" / "cad" / "GDS" / "sky130_fictitious_dtc_example_control.xml"

# Dielectric height of hfss_demo.itf in um (substrate 700 + IMD layers 8).
INSERTED_HEIGHT = 708.0


def _has_anstranslator() -> bool:
    try:
        find_anstranslator()
    except MergeError:
        return False
    return True


pytestmark = pytest.mark.skipif(not _has_anstranslator(), reason="anstranslator from AEDT is required.")


def test_stackup_merger_convert_itf() -> None:
    """Test the conversion of the ITF technology file with layer map and layer filter."""
    ins = load_stackup(str(ITF_FILE), layer_map=str(LAYER_MAP), layer_filter=str(LAYER_FILTER))

    assert "mm" == ins.unit
    assert INSERTED_HEIGHT / 1000 == pytest.approx(ins.dielectric_height)
    # The layer filter keeps only M1 and M2, so M3 and VIA2 are dropped.
    assert {"M1", "M2"} == {c.target for c in ins.conductors}
    assert ["VIA1"] == [v.target for v in ins.vias]
    # The layer map assigns the GDS layer numbers.
    assert {"M1": {"1"}, "M2": {"3"}} == {t: {c.name for c in ins.conductors if c.target == t} for t in ("M1", "M2")}


@pytest.mark.parametrize("placement", ["insert", "overlay", "replace"])
def test_stackup_merger_insert_itf_above_met5(test_tmp_dir, placement) -> None:
    """Test inserting the ITF stack-up above met5 of the sky130 control file."""
    output = test_tmp_dir / f"merged_{placement}.xml"
    data = StackupMergerExtensionData(
        left_path=str(ITF_FILE),
        right_path=str(BASE_XML),
        mode="layer",
        side="above",
        layer="conductor:met5",
        placement=placement,
        output_path=str(output),
        left_layer_map=str(LAYER_MAP),
        left_layer_filter=str(LAYER_FILTER),
    )
    report = []

    assert main(data, log=report.append)
    assert output.is_file()

    base = Stackup.load(str(BASE_XML))
    merged = Stackup.load(str(output))
    met5_bottom, met5_top = base.levels()["met5"]
    levels = merged.levels()

    assert any("converted from mm to um" in line for line in report)
    assert "um" == merged.unit
    assert merged.z_offset == pytest.approx(base.z_offset)

    # met5 does not move and the inserted stack-up starts on top of it.
    assert (met5_bottom, met5_top) == pytest.approx(levels["met5"])
    assert met5_top + 703 == pytest.approx(levels["M2"][0])
    assert met5_top + 706 == pytest.approx(levels["M1"][0])
    assert {"M1", "M2"} <= set(levels)
    assert "M3" not in levels

    via1 = next(v for v in merged.vias if v.target == "VIA1")
    assert ("M2", "M1") == (via1.elem.get("StartLayer"), via1.elem.get("StopLayer"))
    for name in ("met1", "met2", "met3", "met4"):
        assert base.levels()[name] == pytest.approx(levels[name])

    dielectrics = {d.name for d in merged.dielectrics}
    if placement == "insert":
        assert base.height + INSERTED_HEIGHT == pytest.approx(merged.height)
        assert {"PI1_bot", "PI1_top", "PI1_fill"} <= dielectrics
    elif placement == "overlay":
        assert met5_top + INSERTED_HEIGHT == pytest.approx(merged.height)
        assert {d.name for d in base.dielectrics} == dielectrics
    else:
        assert met5_top + INSERTED_HEIGHT == pytest.approx(merged.height)
        assert "substrate" in dielectrics
        assert any("Dielectric 'PI1' trimmed" in line for line in report)
