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

from unittest.mock import MagicMock
from unittest.mock import patch

import pytest

from ansys.aedt.core.generic.constants import SolutionsMaxwell3D
from ansys.aedt.core.generic.settings import settings
from ansys.aedt.core.internal.aedt_versions import aedt_versions
from ansys.aedt.core.internal.errors import AEDTRuntimeError
from ansys.aedt.core.maxwell import Maxwell3d
from ansys.aedt.core.modules.boundary.maxwell_boundary import MatrixACMagnetic
from ansys.aedt.core.modules.boundary.maxwell_boundary import MatrixMagnetostatic
from ansys.aedt.core.modules.boundary.maxwell_boundary import MaxwellMatrix
from ansys.aedt.core.modules.boundary.maxwell_boundary import SourceACMagnetic


@pytest.fixture
def maxwell_3d_setup():
    """Fixture used to mock the creation of a Maxwell instance."""
    with patch("ansys.aedt.core.maxwell.Maxwell3d.__init__", lambda x: None):
        mock_instance = MagicMock(spec=Maxwell3d)
        yield mock_instance


@patch.object(Maxwell3d, "solution_type", "Transient")
@patch("ansys.aedt.core.mixins.BoundaryObject", autospec=True)
def test_maxwell_3d_assign_resistive_sheet_failure(mock_boundary_object, maxwell_3d_setup) -> None:
    settings.aedt_version = aedt_versions.current_version
    boundary_object = MagicMock()
    boundary_object.create.return_value = False
    mock_boundary_object.return_value = boundary_object
    maxwell = Maxwell3d()
    maxwell._modeler = MagicMock()
    maxwell._logger = MagicMock()

    with pytest.raises(AEDTRuntimeError, match="Failed to create boundary"):
        maxwell.assign_resistive_sheet(None, None)


@pytest.mark.parametrize("solution_type", [SolutionsMaxwell3D.ACMagnetic, SolutionsMaxwell3D.ACMagneticwithDC])
def test_maxwell_3d_assign_matrix_ac_magnetic_family(solution_type, maxwell_3d_setup) -> None:
    """AC Magnetic and AC Magnetic with DC share the same handler and matrix schema."""
    args = MatrixACMagnetic(signal_sources=[SourceACMagnetic(name="winding")], matrix_name="matrix")
    with (
        patch.object(Maxwell3d, "solution_type", solution_type),
        patch.object(Maxwell3d, "_Maxwell__assign_matrix_ac_magnetic", return_value="matrix_obj") as handler,
    ):
        maxwell = Maxwell3d()
        assert maxwell.assign_matrix(args) == "matrix_obj"
    handler.assert_called_once_with(args)


def test_maxwell_3d_assign_matrix_ac_magnetic_with_dc_rejects_other_schema(maxwell_3d_setup) -> None:
    with patch.object(Maxwell3d, "solution_type", SolutionsMaxwell3D.ACMagneticwithDC):
        maxwell = Maxwell3d()
        with pytest.raises(TypeError, match="Expected an instance of MatrixACMagnetic"):
            maxwell.assign_matrix(MatrixMagnetostatic(signal_sources=["a"], group_sources=[]))


@pytest.mark.parametrize("solution_type", [SolutionsMaxwell3D.ACMagnetic, SolutionsMaxwell3D.ACMagneticwithDC])
def test_maxwell_matrix_reduction_ac_magnetic_family(solution_type) -> None:
    """Matrix reduction is allowed for AC Magnetic and AC Magnetic with DC."""
    matrix = MagicMock(spec=MaxwellMatrix)
    matrix._app = MagicMock()
    matrix._app.solution_type = solution_type
    matrix.name = "matrix"
    reduced = MagicMock()
    reduced.name = "red"
    matrix.reduced_matrices = [reduced]
    result = MaxwellMatrix._create_matrix_reduction(matrix, "Series", ["a", "b"], matrix_name="red")
    matrix._app.omaxwell_parameters.AddReduceOp.assert_called_once()
    assert result.name == "red"


def test_maxwell_matrix_reduction_rejects_magnetostatic() -> None:
    matrix = MagicMock(spec=MaxwellMatrix)
    matrix._app = MagicMock()
    matrix._app.solution_type = SolutionsMaxwell3D.Magnetostatic
    with pytest.raises(AEDTRuntimeError, match="Matrix reduction is available only"):
        MaxwellMatrix._create_matrix_reduction(matrix, "Series", ["a", "b"])
