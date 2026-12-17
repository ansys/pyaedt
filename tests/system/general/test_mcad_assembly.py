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

from pathlib import Path
import shutil

import pytest

from ansys.aedt.core import Hfss
from ansys.aedt.core.modeler.advanced_cad.mcad_assembly import MCADAssembly
from ansys.aedt.core.modeler.advanced_cad.mcad_assembly import MCADAssemblyService
from tests import TESTS_EXTENSIONS_PATH
from tests.conftest import edb_ignore_logger_warn
from tests.conftest import edb_ignore_udsfullpath_warn

pytestmark = [edb_ignore_logger_warn, edb_ignore_udsfullpath_warn]

MODEL_FOLDER = TESTS_EXTENSIONS_PATH / "example_models" / "mcad_assembly"


@pytest.fixture()
def hfss_app(add_app):
    app = add_app(application=Hfss, solution_type="Terminal")
    yield app
    app.close_project(app.project_name, save=False)


def test_service(test_tmp_dir, hfss_app):
    shutil.copytree(MODEL_FOLDER, test_tmp_dir, dirs_exist_ok=True)

    config = MCADAssembly()
    config.add_mcad_component_model(name="case", path=str(Path(test_tmp_dir) / "Chassi.a3dcomp"))
    config.add_ecad_component_model(name="pcb", path=str(Path(test_tmp_dir) / "DCDC-Converter-App_main.aedb"))
    config.add_model_library(str(Path(test_tmp_dir) / "model_library"))
    box = config.add_sub_mcad_component(name="case", model="case")
    pcb = box.add_sub_ecad_component(name="pcb", model="pcb")
    pcb.assembly_all_from_library = True

    service = MCADAssemblyService(config, test_tmp_dir, None, app=hfss_app)
    service.pre_process_config()
    assert len(service.config.mcad_sub_components["case"].ecad_sub_components["pcb"]._ecad_comp_info) == 32
    service.stage_models()
    service.assemble()
    assert service
