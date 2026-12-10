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

import pytest

from ansys.aedt.core.application.design import Design
from ansys.aedt.core.generic.settings import settings


@pytest.fixture
def design():
    """Design instance with a mocked AEDT connection and no real initialization."""
    app = Design.__new__(Design)
    app._skip_activation = False
    app._logger = MagicMock()
    app._design_type = "HFSS"
    app._temp_solution_type = None
    app._ic_mode = None
    app._design_name = None
    app.design_solutions = MagicMock()

    desktop_class = MagicMock()
    desktop_class.project_list = ["Project1"]
    app._desktop_class = desktop_class

    oproject = MagicMock()
    oproject.GetTopDesignList.return_value = ["Design1"]
    app._oproject = oproject
    desktop_class.active_project.return_value = oproject
    return app


@pytest.mark.parametrize("skip_activation", [False, True])
def test_project_setter_activation(design, skip_activation) -> None:
    design._skip_activation = skip_activation
    other, target = MagicMock(), MagicMock()
    other.GetName.return_value = "Other"
    target.GetName.return_value = "Project1"
    design._desktop_class.odesktop.GetProjects.return_value = [other, target]

    design.oproject = "Project1"

    if skip_activation:
        design._desktop_class.active_project.assert_not_called()
        design._desktop_class.odesktop.SetActiveProject.assert_not_called()
        assert design._oproject is target
    else:
        design._desktop_class.active_project.assert_called_once_with("Project1")


@pytest.mark.parametrize("skip_activation", [False, True])
def test_design_setter_activation(design, skip_activation) -> None:
    design._skip_activation = skip_activation
    odesign = MagicMock()
    odesign.GetDesignType.return_value = "HFSS"
    design._desktop_class.active_design.return_value = odesign
    design._oproject.GetDesign.return_value = odesign

    design.odesign = "Design1"

    if skip_activation:
        design._desktop_class.active_design.assert_not_called()
        design._oproject.SetActiveDesign.assert_not_called()
        design._oproject.GetDesign.assert_called_once_with("Design1")
    else:
        design._desktop_class.active_design.assert_called_once_with(design._oproject, "Design1", "HFSS")
    assert design._odesign is odesign


def test_missing_project_without_activation(design) -> None:
    design._skip_activation = True
    design._desktop_class.odesktop.GetProjects.return_value = []

    assert design._get_project_object("Missing") is None


def test_activate_on_init_default() -> None:
    assert settings.activate_on_init is True
    assert Design._skip_activation is False
