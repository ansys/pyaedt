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

import logging
from unittest.mock import MagicMock
from unittest.mock import PropertyMock
from unittest.mock import patch

import pytest

from ansys.aedt.core import Hfss
from ansys.aedt.core.modeler.cad.primitives import GeometryModeler


@pytest.fixture
def mock_hfss_app():
    """Fixture used to mock the creation of a Maxwell instance."""
    with patch("ansys.aedt.core.hfss.Hfss.__init__", lambda x: None):
        mock_instance = Hfss()
        mock_instance._logger = logging.getLogger(__name__)
        mock_instance._oeditor = PropertyMock(return_value=MagicMock())
        mock_instance.value_with_units = MagicMock(return_value="1mm")
        mock_instance._odesign = MagicMock()
        yield mock_instance


@patch("ansys.aedt.core.modeler.cad.primitives.GeometryModeler.unclassified_objects", new_callable=PropertyMock)
def test_project_object_failure(mock_unclassified_objects, mock_hfss_app, caplog: pytest.LogCaptureFixture) -> None:
    mock_unclassified_objects.side_effect = [[], [MagicMock()]]
    gm = GeometryModeler(mock_hfss_app)

    assert not gm.project_sheet("rect", "box", 1)
    assert any(
        "Failed to Project Sheet. Reverting to original objects." in record.getMessage() for record in caplog.records
    )


def test_delete_all_points_failure(mock_hfss_app, caplog: pytest.LogCaptureFixture) -> None:
    """Test delete all points failure behavior."""
    mock_editor = MagicMock()
    mock_editor.GetPoints.return_value = ["point_1"]
    mock_editor.Delete.side_effect = Exception("Delete failed")
    mock_hfss_app._oeditor = mock_editor

    gm = GeometryModeler(mock_hfss_app)
    res = gm.delete_all_points()

    assert not res
    assert any("Failed to delete points." in record.getMessage() for record in caplog.records)


def test_batch_update_defers_object_cleanup(mock_hfss_app) -> None:
    """Test object cleanup is performed once when the outermost batch exits."""
    gm = GeometryModeler(mock_hfss_app)
    gm.cleanup_solids = MagicMock()
    gm.cleanup_points = MagicMock()

    with gm.batch_geometry_operations():
        gm.cleanup_objects()
        with gm.batch_geometry_operations():
            gm.cleanup_objects()
        gm.cleanup_solids.assert_not_called()
        gm.cleanup_points.assert_not_called()

    gm.cleanup_solids.assert_called_once()
    gm.cleanup_points.assert_called_once()


def _export_selections(oeditor: MagicMock) -> str:
    """Return the ``Selections`` value passed to ``oeditor.Export``."""
    args = oeditor.Export.call_args[0][0]
    return args[args.index("Selections:=") + 1]


@pytest.fixture
def export_modeler(mock_hfss_app):
    """GeometryModeler with a box, a region and a sub-region."""
    settings = MagicMock(aedt_version="2025.2")
    sub_region = MagicMock()
    sub_region.history.return_value.command = "CreateSubRegion"
    oeditor = MagicMock()
    with (
        patch.object(type(mock_hfss_app), "settings", new_callable=PropertyMock, return_value=settings),
        patch.object(GeometryModeler, "oeditor", new_callable=PropertyMock, return_value=oeditor),
        patch.object(
            GeometryModeler,
            "object_names",
            new_callable=PropertyMock,
            side_effect=lambda: ["box", "Region", "SubRegion1"],
        ),
        patch.object(
            GeometryModeler, "non_model_objects", new_callable=PropertyMock, return_value=["SubRegion1"]
        ) as non_model_objects,
        patch.object(GeometryModeler, "__getitem__", lambda self, name: sub_region),
    ):
        yield GeometryModeler(mock_hfss_app), oeditor, non_model_objects


def test_export_3d_model_excludes_sub_regions(export_modeler) -> None:
    gm, oeditor, _ = export_modeler

    assert gm.export_3d_model(file_name="model", file_path="/tmp")

    assert _export_selections(oeditor) == "box"


def test_export_3d_model_skips_sub_region_scan_with_assignment(export_modeler) -> None:
    gm, oeditor, non_model_objects = export_modeler

    assert gm.export_3d_model(file_name="model", file_path="/tmp", assignment_to_export=["box"])

    assert _export_selections(oeditor) == "box"
    non_model_objects.assert_not_called()
