# -*- coding: utf-8 -*-
#
# Copyright (C) 2021 - 2027 Synopsys, Inc. and ANSYS, Inc. All rights reserved.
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
import tempfile
import unittest
from unittest.mock import MagicMock
from unittest.mock import patch

from ansys.aedt.core.application.design import Design


class TestImportEDBProjectSetter(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.edb_folder = Path(self._tmp.name) / "proj.aedb"
        self.edb_folder.mkdir()

        self.design = Design.__new__(Design)
        self.design._logger = MagicMock()
        self.design._add_handler = MagicMock()
        self.design._oproject = None
        self.design._project_name = None
        self.design._project_path = None

        self.desktop_class = MagicMock()
        self.desktop_class.project_list = []
        self.design._desktop_class = self.desktop_class

    def test_import_edb_waits_for_asynchronous_project(self):
        imported = MagicMock()
        imported.GetName.return_value = "proj"
        # ImportEDB is asynchronous: the project is not active on the first polls.
        self.desktop_class.active_project.side_effect = [None, None, imported]

        with patch("ansys.aedt.core.application.design.time.sleep"):
            self.design.oproject = str(self.edb_folder)

        self.assertIs(self.design._oproject, imported)
        imported.Save.assert_called_once()
