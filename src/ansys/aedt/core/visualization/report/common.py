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

from __future__ import annotations

import copy
import itertools
import os
import re
from typing import TYPE_CHECKING

from ansys.aedt.core.base import PyAedtBase
from ansys.aedt.core.generic.constants import DisplayFamiliesType
from ansys.aedt.core.generic.file_utils import generate_unique_name
from ansys.aedt.core.generic.file_utils import write_configuration_file
from ansys.aedt.core.generic.general_methods import pyaedt_function_handler
from ansys.aedt.core.generic.numbers_utils import _units_assignment
from ansys.aedt.core.internal.errors import AEDTRuntimeError
from ansys.aedt.core.modeler.cad.elements_3d import BinaryTreeNode
from ansys.aedt.core.modeler.cad.elements_3d import HistoryProps
from ansys.aedt.core.modeler.geometry_operators import GeometryOperators

if TYPE_CHECKING:
    from ansys.aedt.core.visualization.post.solution_data import SolutionData


class LimitLine(BinaryTreeNode, PyAedtBase):
    """Line Limit Management Class.

    A ``LimitLine`` object is not created directly. Limit lines are added to a report with
    ``add_limit_line_from_points()`` or ``add_limit_line_from_equation()`` and are then accessed
    through the ``limit_lines`` property of the report.

    Examples
    --------
    >>> from ansys.aedt.core import Hfss
    >>> hfss = Hfss()
    >>> report = hfss.post.create_report(expressions="dB(S(1,1))")
    >>> report.add_limit_line_from_points([3, 5, 5, 3], [-50, -50, -60, -60], "GHz")
    >>> limit_line = report.limit_lines[0]

    """

    def __init__(self, post, trace_name, oo=None) -> None:
        self._oo = oo
        self._app = post._app
        self._oreport_setup = post.oreportsetup
        self.line_name = trace_name
        # self._initialize_tree_node()

    @pyaedt_function_handler()
    def _initialize_tree_node(self) -> bool:
        BinaryTreeNode.__init__(self, self.line_name, self._oo, False, app=self._app)
        return True

    @pyaedt_function_handler()
    def _change_property(self, props_value) -> bool:
        self._oreport_setup.ChangeProperty(
            ["NAME:AllTabs", ["NAME:Limit Line", ["NAME:PropServers", self.line_name], props_value]]
        )
        return True

    @pyaedt_function_handler()
    def set_line_properties(
        self,
        style: str = None,
        width: int = None,
        hatch_above: bool = None,
        violation_emphasis: bool = None,
        hatch_pixels: int = None,
        color: tuple = None,
    ) -> bool:
        """Set trace properties.

        Parameters
        ----------
        style : str, optional
            Style for the limit line. The default is ``None``. You can also use
            the ``LIFESTYLE`` property.
        width : int, optional
            Width of the limit line. The default is ``None``.
        hatch_above : bool
           Whether the hatch is above the limit line. The default is ``None``.
        violation_emphasis : bool
            Whether to add violation emphasis. The default is ``None``.
        hatch_pixels : int
            Number of pixels for the hatch. The default is ``None``.
        color : tuple, list
            Trace color as a tuple (R,G,B) or a list of integers [0,255].
            The default is ``None``.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> report = hfss.post.reports_by_category.modal_solution("dB(S(1,1))")
        >>> report.create()
        >>> report.add_limit_line_from_points([3, 5, 5, 3], [-50, -50, -60, -60], "GHz")
        >>> report.limit_lines[0].set_line_properties(
        ...     style="Dot", width=4, violation_emphasis=True, color=(255, 255, 0)
        ... )

        """
        props = ["NAME:ChangedProps"]
        if style:
            props.append(["NAME:Line Style", "Value:=", style])
        if width and isinstance(width, (int, float, str)):
            props.append(["NAME:Line Width", "Value:=", str(width)])
        if hatch_above is not None and isinstance(hatch_pixels, (int, str)):
            props.append(["NAME:Hatch Above", "Value:=", hatch_above])
        if hatch_pixels and isinstance(hatch_pixels, (int, str)):
            props.append(["NAME:Hatch Pixels", "Value:=", str(hatch_pixels)])
        if violation_emphasis:
            props.append(["NAME:Violation Emphasis", "Value:=", violation_emphasis])
        if color and isinstance(color, (list, tuple)) and len(color) == 3:
            props.append(["NAME:Color", "R:=", color[0], "G:=", color[1], "B:=", color[2]])
        return self._change_property(props)


class Note(BinaryTreeNode, PyAedtBase):
    """Note Management Class.

    A ``Note`` object is not created directly. Notes are added to a report with ``add_note()``
    and are then accessed through the ``notes`` property of the report.

    Examples
    --------
    >>> from ansys.aedt.core import Hfss
    >>> hfss = Hfss()
    >>> report = hfss.post.create_report(expressions="dB(S(1,1))")
    >>> report.add_note(text="Resonance", x_position=8000, y_position=1500)
    >>> note = report.notes[0]

    """

    def __init__(self, post, plot_note_name, oo=None) -> None:
        self._oo = oo
        self._app = post._app
        self._oreport_setup = post.oreportsetup
        self.plot_note_name = plot_note_name

    @pyaedt_function_handler()
    def _initialize_tree_node(self) -> bool:
        BinaryTreeNode.__init__(self, self.plot_note_name, self._oo, False, app=self._app)
        return True

    @pyaedt_function_handler()
    def _change_property(self, props_value) -> bool:
        prop_server_name = self.plot_note_name
        self._oreport_setup.ChangeProperty(
            ["NAME:AllTabs", ["NAME:Note", ["NAME:PropServers", prop_server_name], props_value]]
        )
        return True

    @pyaedt_function_handler()
    def set_note_properties(
        self,
        text: str = None,
        back_color: tuple = None,
        background_visibility: bool = None,
        border_color: tuple = None,
        border_visibility: bool = None,
        border_width: int = None,
        font: str = "Arial",
        font_size: int = 12,
        italic: bool = False,
        bold: bool = False,
        color: tuple = (0, 0, 0),
    ) -> bool:
        """Set note properties.

        Parameters
        ----------
        text : str, optional
            Style for the limit line. The default is ``None``. You can also use
            the ``LIFESTYLE`` property.
        back_color : int
            Background color specified as a tuple (R,G,B) or a list of integers [0,255].
            The default is ``None``.
        background_visibility : bool
            Whether to view background. The default is ``None``.
        border_color : int
            Trace color specified as a tuple (R,G,B) or a list of integers [0,255].
            The default is ``None``.
        border_visibility : bool
            Whether to view text border. The default is ``None``.
            The default is ``None``.
        border_width : int
            Text boarder width.
            The default is ``None``.
        font : str, optional
            The default is ``None``.
        font_size : int, optional
            The default is ``None``.
        italic : bool
            Whether the text is italic.
            The default is ``None``.
        bold : bool
            Whether the text is bold.
            The default is ``None``.
        color : int =(0, 0, 0)
            Trace color specified as a tuple (R,G,B) or a list of integers [0,255].
            The default is ``None``.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> report = hfss.post.create_report(expressions="dB(S(1,1))")
        >>> report.add_note(text="Resonance", x_position=8000, y_position=1500)
        >>> report.notes[0].set_note_properties(
        ...     text="Resonance at 5 GHz", back_color=(255, 255, 0), border_visibility=True, bold=True
        ... )

        """
        props = ["NAME:ChangedProps"]
        if text:
            props.append(["NAME:Note Text", "Value:=", text])
        if back_color and isinstance(back_color, (list, tuple)) and len(back_color) == 3:
            props.append(["NAME:Back Color", "R:=", back_color[0], "G:=", back_color[1], "B:=", back_color[2]])
        if background_visibility is not None:
            props.append(["NAME:Background Visibility", "Value:=", background_visibility])
        if border_color and isinstance(border_color, (list, tuple)) and len(border_color) == 3:
            props.append(["NAME:Border Color", "R:=", border_color[0], "G:=", border_color[1], "B:=", border_color[2]])
        if border_visibility is not None:
            props.append(["NAME:Border Visibility", "Value:=", border_visibility])
        if border_width and isinstance(border_width, (int, float)):
            props.append(["NAME:Border Width", "Value:=", str(border_width)])

        font_props = [
            "NAME:Note Font",
            "Height:=",
            -1 * font_size - 2,
            "Width:=",
            0,
            "Escapement:=",
            0,
            "Orientation:=",
            0,
            "Weight:=",
            700 if bold else 400,
            "Italic:=",
            255 if italic else 0,
            "Underline:=",
            0,
            "StrikeOut:=",
            0,
            "CharSet:=",
            0,
            "OutPrecision:=",
            3,
            "ClipPrecision:=",
            2,
            "Quality:=",
            1,
            "PitchAndFamily:=",
            34,
            "FaceName:=",
            font,
            "R:=",
            color[0],
            "G:=",
            color[1],
            "B:=",
            color[2],
        ]
        props.append(font_props)
        return self._change_property(props)


class Trace(BinaryTreeNode, PyAedtBase):
    """Provides trace management.

    A ``Trace`` object is not created directly. It is accessed through the ``traces`` property
    of a report.

    Examples
    --------
    >>> from ansys.aedt.core import Hfss
    >>> hfss = Hfss()
    >>> report = hfss.post.create_report(expressions="dB(S(1,1))")
    >>> trace = report.traces[0]

    """

    def __repr__(self) -> str:
        return self.name

    def __str__(self) -> str:
        return self.name

    def __init__(
        self,
        post,
        aedt_name,
        trace_name,
        oo=None,
    ) -> None:
        self._oo = oo
        self._app = post._app
        self._oreport_setup = post.oreportsetup
        self.aedt_name = aedt_name
        self._name = trace_name
        self._trace_style = None
        self._trace_width = None
        self._trace_color = None
        self._symbol_style = None
        self._show_arrows = None
        self._fill_symbol = None
        self._symbol_color = None
        self._show_symbol = False
        self._available_props = []
        # self._initialize_tree_node()

    @pyaedt_function_handler()
    def _initialize_tree_node(self) -> bool:
        BinaryTreeNode.__init__(self, self.aedt_name, self._oo, False, app=self._app)
        return True

    @property
    def curve_properties(self) -> dict:
        """All curve graphical properties. It includes colors, trace and symbol settings.

        Returns
        -------
            :class:`ansys.aedt.core.modeler.cad.elements_3d.BinaryTree` when successful,
            ``False`` when failed.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> report = hfss.post.create_report(expressions="dB(S(1,1))")
        >>> properties = report.traces[0].curve_properties

        """
        if self.aedt_name.split(":")[-1] in self.children:
            return self.children[self.aedt_name.split(":")[-1]].properties
        return {}

    @property
    def name(self) -> str:
        """Trace name.

        Returns
        -------
        str
            Trace name.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> report = hfss.post.create_report(expressions="dB(S(1,1))")
        >>> trace_name = report.traces[0].name
        >>> report.traces[0].name = "S11"

        """
        return self._name

    @name.setter
    def name(self, value: str) -> None:
        report_name = self.aedt_name.split(":")[0]
        prop_name = report_name + ":" + self.name

        self._oreport_setup.ChangeProperty(
            [
                "NAME:AllTabs",
                [
                    "NAME:Trace",
                    ["NAME:PropServers", prop_name],
                    ["NAME:ChangedProps", ["NAME:Specify Name", "Value:=", True]],
                ],
            ]
        )
        self._oreport_setup.ChangeProperty(
            [
                "NAME:AllTabs",
                ["NAME:Trace", ["NAME:PropServers", prop_name], ["NAME:ChangedProps", ["NAME:Name", "Value:=", value]]],
            ]
        )
        self.aedt_name = self.aedt_name.replace(self.name, value)

    @pyaedt_function_handler()
    def _change_property(self, props_value) -> bool:
        self._oreport_setup.ChangeProperty(
            ["NAME:AllTabs", ["NAME:Attributes", ["NAME:PropServers", self.aedt_name], props_value]]
        )
        return True

    @pyaedt_function_handler()
    def set_trace_properties(
        self, style: str = None, width: int = None, trace_type: str = None, color: tuple = None
    ) -> bool:
        """Set trace properties.

        Parameters
        ----------
        style : str, optional
            Style for the trace line. The default is ``None``.
            You can also use an instance of :func:`ansys.aedt.core.generic.constants.LineStyle`.
        width : int, optional
            Width of the trace line. The default is ``None``.
        trace_type : str
            Type of the trace line. The default is ``None``.
            You can also use an instance of :func:`ansys.aedt.core.generic.constants.TraceType`.
        color : tuple, list
            Trace line color specified as a tuple (R,G,B) or a list of integers [0,255].
            The default is ``None``.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> report = hfss.post.reports_by_category.modal_solution("dB(S(1,1))")
        >>> report.create()
        >>> report.traces[0].set_trace_properties(style="Dot", width=5, trace_type="Digital", color=(0, 255, 0))

        """
        props = ["NAME:ChangedProps"]
        if style:
            props.append(["NAME:Line Style", "Value:=", style])
        if width and isinstance(width, (int, float, str)):
            props.append(["NAME:Line Width", "Value:=", str(width)])
        if trace_type:
            props.append(["NAME:Trace Type", "Value:=", trace_type])
        if color and isinstance(color, (list, tuple)) and len(color) == 3:
            props.append(["NAME:Color", "R:=", color[0], "G:=", color[1], "B:=", color[2]])
        return self._change_property(props)

    @pyaedt_function_handler()
    def set_symbol_properties(
        self, show: bool = True, style: str = None, show_arrows: bool = None, fill: bool = None, color: tuple = None
    ) -> bool:
        """Set symbol properties.

        Parameters
        ----------
        show : bool, optional
            Whether to show the symbol. The default is ``True``.
        style : str, optional
           Style of the style. The default is ``None``.
           You can use an instance of :func:`ansys.aedt.core.generic.constants.SymbolStyle`.
        show_arrows : bool, optional
            Whether to show arrows. The default is ``None``.
        fill : bool, optional
            Whether to fill the symbol with a color. The default is ``None``.
        color : tuple, list
            Symbol fill color specified as a tuple (R,G,B) or a list of integers [0,255].
            The default is ``None``.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        Examples
        --------
        >>> from ansys.aedt.core.generic.constants import SymbolStyle
        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> report = hfss.post.create_report(expressions="dB(S(1,1))")
        >>> report.traces[0].set_symbol_properties(style=SymbolStyle.Circle, fill=True, color=(255, 255, 0))

        """
        props = ["NAME:ChangedProps", ["NAME:Show Symbol", "Value:=", show]]
        if style:
            props.append(["NAME:Symbol Style", "Value:=", style])
        if show_arrows:
            props.append(["NAME:Show Arrows", "Value:=", show_arrows])
        if fill:
            props.append(["NAME:Fill Symbol", "Value:=", fill])
        if color and isinstance(color, (list, tuple)) and len(color) == 3:
            props.append(["NAME:Symbol Color", "R:=", color[0], "G:=", color[1], "B:=", color[2]])
        return self._change_property(props)


class CommonReport(BinaryTreeNode, PyAedtBase):
    """Provides common reports.

    This is the base class of all report types. A report object is not created directly. It is
    returned by ``create_report()`` or by the ``reports_by_category`` methods of the application
    ``post`` object, and existing reports are listed in ``post.plots``.

    Examples
    --------
    Create a report of the S11 magnitude in dB from the nominal sweep of a solved HFSS design.

    >>> from ansys.aedt.core import Hfss
    >>> hfss = Hfss()
    >>> report = hfss.post.create_report(expressions="dB(S(1,1))")

    Reports can also be built step by step from a category, then created in AEDT.

    >>> new_report = hfss.post.reports_by_category.modal_solution("dB(S(1,1))")
    >>> new_report.create()

    """

    def __repr__(self) -> str:
        return self.plot_name

    def __str__(self) -> str:
        return self.plot_name

    def __init__(self, app, report_category, setup_name, expressions=None) -> None:
        self._variations = None
        self._post = app
        self._app = self._post._app
        self._legacy_props = {}
        self._legacy_props["report_category"] = report_category
        self._setup = setup_name
        self._legacy_props["report_type"] = "Rectangular Plot"
        self._legacy_props["context"] = {}
        self._legacy_props["context"]["domain"] = "Sweep"
        self._legacy_props["context"]["primary_sweep"] = "Freq"
        self._legacy_props["context"]["primary_sweep_range"] = ["All"]
        self._legacy_props["context"]["secondary_sweep_range"] = ["All"]
        self._legacy_props["context"]["variations"] = {"Freq": ["All"]}
        if hasattr(self._app, "available_variations") and self._app.available_variations:
            nominal_variation = self._post._app.available_variations.nominal_variation(dependent_params=False)
            for el, k in nominal_variation.items():
                self._legacy_props["context"]["variations"][el] = k
        self._legacy_props["expressions"] = None
        self._legacy_props["plot_name"] = None
        if expressions:
            self.expressions = expressions
        self._is_created = False
        self.siwave_dc_category = 0
        self._display_families_type = None
        self._display_families_options = {}
        self._traces = []
        # self._initialize_tree_node()

    @property
    def setup(self):
        if self._setup:
            return self._setup
        for trc_name in self.traces:
            try:
                self._setup = trc_name.properties["Solution"]
                break
            except Exception:  # nosec
                pass
        return self._setup

    @setup.setter
    def setup(self, setup):
        self._setup = setup

    @pyaedt_function_handler()
    def _initialize_tree_node(self) -> bool:
        if self._is_created:
            oo = self._app.get_oo_object(self._post.oreportsetup, self.internal_plot_name)
            if oo:
                BinaryTreeNode.__init__(self, self.internal_plot_name, oo, False, app=self._app)
                return True
        return False

    @property
    def __all_props(self):
        from ansys.aedt.core.modeler.cad.elements_3d import BinaryTreeNode

        try:
            oo = self._app.get_oo_object(self._post.oreportsetup, self.internal_plot_name)
            _child_object = BinaryTreeNode(self.internal_plot_name, oo, False, app=self._app)
            for var in [i.split(" ,")[-1] for i in list(_child_object.properties.values())[4:]]:
                if var in _child_object.children:
                    del _child_object.children[var]
            els = [i for i in _child_object.children.keys() if i.startswith("LimitLine") or i.startswith("Note")]
            for var in els:
                del _child_object.children[var]
            return _child_object
        except Exception:
            return {}

    @pyaedt_function_handler()
    def delete(self) -> bool:
        """Delete current report.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> report = hfss.post.create_report(expressions="dB(S(1,1))")
        >>> report.delete()

        """
        self._post.oreportsetup.DeleteReports([self.plot_name])
        for i in self._post.plots:
            if i.plot_name == self.plot_name:
                del i
                break
        return True

    @property
    def differential_pairs(self) -> bool:
        """Differential pairs flag.

        Returns
        -------
        bool
            ``True`` when differential pairs is enabled, ``False`` otherwise.

        Examples
        --------
        Enable differential pairs on a Circuit report so the traces use the differential
        (``Diff``/``Comm``) excitations defined in the design.

        >>> from ansys.aedt.core import Circuit
        >>> circuit = Circuit()
        >>> report = circuit.post.reports_by_category.standard("dB(S(1,1))")
        >>> report.differential_pairs = True
        >>> report.create()

        """
        return self._legacy_props["context"].get("differential_pairs", False)

    @differential_pairs.setter
    def differential_pairs(self, value: bool) -> None:
        self._legacy_props["context"]["differential_pairs"] = value

    @property
    def matrix(self) -> str:
        """Maxwell 2D/3D or Q2D/Q3D matrix name.

        Returns
        -------
        str
            Matrix name.

        Examples
        --------
        Create a data table of the inductance quantities of a matrix in a solved Maxwell 3D eddy
        current or AC magnetic design. The report context is the matrix name, here ``"Matrix1"``.

        >>> from ansys.aedt.core import Maxwell3d
        >>> m3d = Maxwell3d()
        >>> quantities = m3d.post.available_report_quantities(
        ...     display_type="Data Table", quantities_category="L", context="Matrix1"
        ... )
        >>> report = m3d.post.create_report(expressions=quantities, plot_type="Data Table", context="Matrix1")
        >>> report.matrix
        'Matrix1'

        """
        if self._is_created and (
            self._app.design_type in ["Q3D Extractor", "2D Extractor"]
            or (
                self._app.design_type in ["Maxwell 2D", "Maxwell 3D"]
                and self._app.solution_type in ["EddyCurrent", "AC Magnetic"]
            )
        ):
            try:
                if "Parameter" in self.traces[0].properties:
                    self._legacy_props["context"]["matrix"] = self.traces[0].properties["Parameter"]
                elif "Matrix" in self.traces[0].properties:
                    self._legacy_props["context"]["matrix"] = self.traces[0].properties["Matrix"]
            except Exception:
                self._app.logger.warning("Property `matrix` not found.")
        return self._legacy_props["context"].get("matrix", None)

    @matrix.setter
    def matrix(self, value: str) -> None:
        self._legacy_props["context"]["matrix"] = value

    @property
    def reduced_matrix(self) -> str:
        """Maxwell 2D/3D reduced matrix name for eddy current/ AC Magnetic solvers.

        Returns
        -------
        str
            Reduced matrix name.

        Examples
        --------
        For an eddy current/ AC Magnetic design, the report context maps the parent matrix to a reduced matrix.
        Here ``"Matrix1"`` is the parent matrix and ``"ReducedMatrix1"`` is a reduced matrix created
        from it.

        >>> from ansys.aedt.core import Maxwell3d
        >>> m3d = Maxwell3d()
        >>> context = {"Matrix1": "ReducedMatrix1"}
        >>> quantities = m3d.post.available_report_quantities(
        ...     report_category="EddyCurrent", display_type="Data Table", context=context
        ... )
        >>> report = m3d.post.create_report(
        ...     expressions=quantities, report_category="EddyCurrent", plot_type="Data Table", context=context
        ... )
        >>> report.reduced_matrix
        'ReducedMatrix1'

        """
        return self._legacy_props["context"].get("reduced_matrix", None)

    @reduced_matrix.setter
    def reduced_matrix(self, value: str) -> None:
        self._legacy_props["context"]["reduced_matrix"] = value

    @property
    def polyline(self) -> str:
        """Polyline name for the field report.

        Returns
        -------
        str
            Polyline name.

        Examples
        --------
        Create a field report along a polyline in a Q3D design. The polyline must be a non-model
        object so that it does not affect the solution.

        >>> from ansys.aedt.core import Q3d
        >>> q3d = Q3d()
        >>> q3d.modeler.create_polyline([[0, -5, 0.425], [0.5, 5, 0.5]], name="Poly1", non_model=True)
        >>> report = q3d.post.reports_by_category.rl_fields("Mag_SurfaceJac", polyline="Poly1")
        >>> report.polyline
        'Poly1'

        """
        if self._is_created and self.report_category != "Far Fields" and self.report_category.endswith("Fields"):
            try:
                self._legacy_props["context"]["polyline"] = self.traces[0].properties["Geometry"]
            except Exception:
                self._app.logger.debug("Something went wrong while processing polyline.")
        return self._legacy_props["context"].get("polyline", None)

    @polyline.setter
    def polyline(self, value: str) -> None:
        self._legacy_props["context"]["polyline"] = value

    @property
    def expressions(self) -> list:
        """Expressions.

        Returns
        -------
        list
            Expressions.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> report = hfss.post.create_report(expressions="dB(S(1,1))")
        >>> report.expressions
        ['dB(S(1,1))']

        """
        # self._initialize_tree_node()
        if self._is_created:
            return [i.split(" ,")[-1] for i in list(self.properties.values())[4:] if i]
        if self._legacy_props.get("expressions", None) is None:
            return []
        return [k.get("name", None) for k in self._legacy_props["expressions"] if k.get("name", None) is not None]

    @expressions.setter
    def expressions(self, value: list) -> None:
        if isinstance(value, dict):
            self._legacy_props["expressions"] = [value]
        elif isinstance(value, list):
            self._legacy_props["expressions"] = []
            for el in value:
                if isinstance(el, dict):
                    self._legacy_props["expressions"].append(el)
                else:
                    self._legacy_props["expressions"].append({"name": el})
        elif isinstance(value, str):
            self._legacy_props["expressions"] = []
            self._legacy_props["expressions"].append({"name": value})

    @property
    def report_category(self) -> str:
        """Report category.

        Returns
        -------
        str
            Report category.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> report = hfss.post.create_report(expressions="dB(S(1,1))")
        >>> category = report.report_category

        """
        if self._is_created:
            try:
                return self.properties["Report Type"]
            except Exception:
                return self._legacy_props["report_category"]
        return self._legacy_props["report_category"]

    @report_category.setter
    def report_category(self, value: str) -> None:
        if not self._is_created:
            self._legacy_props["report_category"] = value

    @property
    def report_type(self) -> str:
        """Report type. Options are ``"3D Polar Plot"``, ``"3D Spherical Plot"``,
        ``"Radiation Pattern"``, ``"Rectangular Plot"``, ``"Data Table"``,
        ``"Smith Chart"``, and ``"Rectangular Contour Plot"``.

        Returns
        -------
        str
            Report type.

        Examples
        --------
        If not explicitly defined in ``create_report`` the default report type is ``"Rectangular Plot"``.

        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> report = hfss.post.create_report(expressions="dB(S(1,1))")
        >>> report.report_type
        'Rectangular Plot'

        """
        if self._is_created:
            try:
                return self.properties["Display Type"]
            except Exception:
                return self._legacy_props["report_type"]
        return self._legacy_props["report_type"]

    @report_type.setter
    def report_type(self, report: str) -> None:
        if not self._is_created:
            self._legacy_props["report_type"] = report
            if not self.primary_sweep:
                if self._legacy_props["report_type"] in ["3D Polar Plot", "3D Spherical Plot"]:
                    self.primary_sweep = "Phi"
                    self.secondary_sweep = "Theta"
                elif self._legacy_props["report_type"] == "Radiation Pattern":
                    self.primary_sweep = "Phi"
                elif self.domain == "Sweep":
                    self.primary_sweep = "Freq"
                elif self.domain == "Time":
                    self.primary_sweep = "Time"

    @property
    def traces(self) -> list:
        """List of available traces in the report.

        .. note::
            This property works in version 2022 R1 and later. However, it works only in
            non-graphical mode in version 2022 R2 and later.

        Returns
        -------
        List of :class:`ansys.aedt.core.modules.report_templates.Trace`

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> report = hfss.post.create_report(expressions="dB(S(1,1))")
        >>> trace_names = [trace.name for trace in report.traces]

        """
        _ = self.expressions[::]
        _traces = []
        try:
            oo = self._app.get_oo_object(self._post.oreportsetup, self.internal_plot_name)
            oo_names = self._app.get_oo_name(self._post.oreportsetup, self.internal_plot_name)
        except Exception:
            return _traces
        for el in oo_names:
            new_trace_name = self._post._rename_internal_object(el)
            if {"Families", "Source"}.isdisjoint(set(self._app.get_oo_properties(oo, new_trace_name))):
                continue
            try:
                oo1 = self._app.get_oo_object(oo, new_trace_name)
                oo1_name = self._app.get_oo_name(oo, new_trace_name)
                trace_names = self._app.oreportsetup.GetCurvePropServerName(self.plot_name, el)
                if trace_names:
                    for aedt_name in trace_names:
                        _traces.append(Trace(self._post, aedt_name, el, oo1))
                elif not oo1_name:
                    aedt_name = f"{self.plot_name}:{el}"
                    _traces.append(Trace(self._post, aedt_name, el, oo1))
            except Exception:
                self._app.logger.debug(f"Something went wrong while processing element {el}.")
        return _traces

    @pyaedt_function_handler()
    def _update_traces(self) -> None:
        for trace in self.traces[::]:
            trace_name = trace.name
            for trace_val in self._legacy_props["expressions"]:
                if trace_val["name"] == trace_name:
                    trace_style = self.__props_with_default(trace_val, "trace_style")
                    trace_width = self.__props_with_default(trace_val, "width")
                    trace_type = self.__props_with_default(trace_val, "trace_type")
                    trace_color = self.__props_with_default(trace_val, "color")

                    if trace_style or trace_width or trace_type or trace_color:
                        try:
                            trace.set_trace_properties(
                                style=trace_style, width=trace_width, trace_type=trace_type, color=trace_color
                            )
                        except Exception:
                            self._app.logger.warning(
                                f"Something went wrong while updating trace properties {trace_name}."
                            )
        for trace in self.traces[::]:
            trace_name = trace.name
            for trace_val in self._legacy_props["expressions"]:
                if trace_val["name"] == trace_name:
                    if self.report_category in ["Eye Diagram", "Spectrum"]:
                        continue
                    symbol_show = self.__props_with_default(trace_val, "show_symbols", False)
                    symbol_style = self.__props_with_default(trace_val, "symbol_style", None)
                    symbol_arrows = self.__props_with_default(trace_val, "show_arrows", None)
                    symbol_fill = self.__props_with_default(trace_val, "symbol_fill", False)
                    symbol_color = self.__props_with_default(trace_val, "symbol_color", None)
                    if symbol_style or symbol_color or symbol_fill or symbol_arrows:
                        try:
                            trace.set_symbol_properties(
                                show=symbol_show,
                                style=symbol_style,
                                show_arrows=symbol_arrows,
                                fill=symbol_fill,
                                color=symbol_color,
                            )
                        except Exception:
                            self._app.logger.warning(
                                f"Something went wrong while updating symbol properties {trace_name}."
                            )

        for trace in self.traces[::]:
            trace_name = trace.name
            for trace_val in self._legacy_props["expressions"]:
                if trace_val["name"] == trace_name:
                    y_axis = self.__props_with_default(trace_val, "y_axis", "Y1")
                    if y_axis != "Y1":
                        self._change_property(
                            "Trace",
                            trace_name,
                            [
                                "NAME:ChangedProps",
                                [
                                    "NAME:Y Axis",
                                    "Value:=",
                                    y_axis,
                                ],
                            ],
                        )

        if (
            "eye_mask" in self._legacy_props
            and self.report_category in ["Eye Diagram", "Statistical Eye"]
            or ("quantity_type" in self._legacy_props and self.report_type == "Rectangular Contour Plot")
        ):
            eye_xunits = self.__props_with_default(self._legacy_props["eye_mask"], "xunits", "ns")
            eye_yunits = self.__props_with_default(self._legacy_props["eye_mask"], "yunits", "mV")
            eye_points = self.__props_with_default(self._legacy_props["eye_mask"], "points", [])
            eye_enable = self.__props_with_default(self._legacy_props["eye_mask"], "enable_limits", False)
            eye_upper = self.__props_with_default(self._legacy_props["eye_mask"], "upper_limit", 500)
            eye_lower = self.__props_with_default(self._legacy_props["eye_mask"], "lower_limit", 0.3)
            eye_transparency = self.__props_with_default(self._legacy_props["eye_mask"], "transparency", 0.3)
            eye_color = self.__props_with_default(self._legacy_props["eye_mask"], "color", (0, 128, 0))
            eye_xoffset = self.__props_with_default(self._legacy_props["eye_mask"], "X Offset", "0ns")
            eye_yoffset = self.__props_with_default(self._legacy_props["eye_mask"], "Y Offset", "0V")
            if "quantity_type" in self._legacy_props and self.report_type == "Rectangular Contour Plot":
                if "contours_number" in self._legacy_props.get("general", {}):
                    self._change_property(
                        "Contour",
                        f" Plot {self.traces[0].name}",
                        [
                            "NAME:ChangedProps",
                            ["NAME:Num. Contours", "Value:=", str(self._legacy_props["general"]["contours_number"])],
                        ],
                    )
                if "contours_scale" in self._legacy_props.get("general", {}):
                    self._change_property(
                        "Contour",
                        f" Plot {self.traces[0].name}",
                        [
                            "NAME:ChangedProps",
                            ["NAME:Axis Scale", "Value:=", str(self._legacy_props["general"]["contours_scale"])],
                        ],
                    )

                if "contours_min_limit" in self._legacy_props.get("general", {}):
                    self._change_property(
                        "Contour",
                        f" Plot {self.traces[0].name}",
                        [
                            "NAME:ChangedProps",
                            ["NAME:Min", "Value:=", str(self._legacy_props["general"]["contours_min_limit"])],
                        ],
                    )
                if "contours_max_limit" in self._legacy_props.get("general", {}):
                    self._change_property(
                        "Contour",
                        f" Plot {self.traces[0].name}",
                        [
                            "NAME:ChangedProps",
                            ["NAME:Max", "Value:=", str(self._legacy_props["general"]["contours_max_limit"])],
                        ],
                    )
                    messages = self._app.odesktop.GetMessages("", "", 1)
                    if messages:
                        last_message = messages[-1].strip()[:-1]
                        if "value of specify limits is greater than data maximum" in last_message:
                            val = last_message.split(" ")[-1]
                            self._change_property(
                                "Contour",
                                f" Plot {self.traces[0].name}",
                                [
                                    "NAME:ChangedProps",
                                    ["NAME:Max", "Value:=", val],
                                ],
                            )
                if "enable_contours_auto_limit" in self._legacy_props.get("general", {}):
                    if self._legacy_props["general"]["enable_contours_auto_limit"]:
                        self._change_property(
                            "Contour",
                            f" Plot {self.traces[0].name}",
                            ["NAME:ChangedProps", ["NAME:Scale Type", "Value:=", "Auto Limits"]],
                        )
            self.eye_mask(
                points=eye_points,
                x_units=eye_xunits,
                y_units=eye_yunits,
                enable_limits=eye_enable,
                upper_limit=eye_upper,
                lower_limit=eye_lower,
                color=eye_color,
                transparency=eye_transparency,
                x_offset=eye_xoffset,
                y_offset=eye_yoffset,
            )
        if "limitLines" in self._legacy_props and self.report_category not in ["Eye Diagram", "Statistical Eye"]:
            for line in self._legacy_props["limitLines"].values():
                if "equation" in line:
                    line_start = self.__props_with_default(line, "start")
                    line_stop = self.__props_with_default(line, "stop")
                    line_step = self.__props_with_default(line, "step")
                    line_equation = self.__props_with_default(line, "equation")
                    line_axis = self.__props_with_default(line, "y_axis", 1)
                    if not line_start or not line_step or not line_stop or not line_equation:
                        self._app.logger.error("Equation Limit Lines needs Start, Stop, Step and Equation fields.")
                        continue
                    self.add_limit_line_from_equation(
                        start_x=line_start, stop_x=line_stop, step=line_step, equation=line_equation, y_axis=line_axis
                    )
                else:
                    line_x = self.__props_with_default(line, "xpoints")
                    line_y = self.__props_with_default(line, "ypoints")
                    line_xunits = self.__props_with_default(line, "xunits")
                    line_yunits = self.__props_with_default(line, "yunits", "")
                    line_axis = self.__props_with_default(line, "y_axis", "Y1")
                    self.add_limit_line_from_points(line_x, line_y, line_xunits, line_yunits, line_axis)
                line_style = self.__props_with_default(line, "trace_style")
                line_width = self.__props_with_default(line, "width")
                line_hatchabove = self.__props_with_default(line, "hatch_above")
                line_viol = self.__props_with_default(line, "violation_emphasis")
                line_hatchpix = self.__props_with_default(line, "hatch_pixels")
                line_color = self.__props_with_default(line, "color")
                self.limit_lines[-1].set_line_properties(
                    style=line_style,
                    width=line_width,
                    hatch_above=line_hatchabove,
                    violation_emphasis=line_viol,
                    hatch_pixels=line_hatchpix,
                    color=line_color,
                )
        if "notes" in self._legacy_props:
            for note in self._legacy_props["notes"].values():
                note_text = self.__props_with_default(note, "text")
                note_position = self.__props_with_default(note, "position", [0, 0])
                self.add_note(note_text, note_position[0], note_position[1])
                note_back_color = self.__props_with_default(note, "background_color")
                note_background_visibility = self.__props_with_default(note, "background_visibility")
                note_border_color = self.__props_with_default(note, "border_color")
                note_border_visibility = self.__props_with_default(note, "border_visibility")
                note_border_width = self.__props_with_default(note, "border_width")
                note_font = self.__props_with_default(note, "font", "Arial")
                note_font_size = self.__props_with_default(note, "font_size", 12)
                note_italic = self.__props_with_default(note, "italic")
                note_bold = self.__props_with_default(note, "bold")
                note_color = self.__props_with_default(note, "color", (0, 0, 0))

                self.notes[-1].set_note_properties(
                    back_color=note_back_color,
                    background_visibility=note_background_visibility,
                    border_color=note_border_color,
                    border_visibility=note_border_visibility,
                    border_width=note_border_width,
                    font=note_font,
                    font_size=note_font_size,
                    italic=note_italic,
                    bold=note_bold,
                    color=note_color,
                )
        if "general" in self._legacy_props:
            if "show_rectangular_plot" in self._legacy_props["general"] and self.report_category in ["Eye Diagram"]:
                eye_rectangular = self.__props_with_default(
                    self._legacy_props["general"], "show_rectangular_plot", True
                )
                self.rectangular_plot(eye_rectangular)
            if "legend" in self._legacy_props["general"] and self.report_type != "Rectangular Contour Plot":
                legend = self._legacy_props["general"]["legend"]
                legend_sol_name = self.__props_with_default(legend, "show_solution_name", True)
                legend_var_keys = self.__props_with_default(legend, "show_variation_key", True)
                leend_trace_names = self.__props_with_default(legend, "show_trace_name", True)
                legend_color = self.__props_with_default(legend, "back_color", (255, 255, 255))
                legend_font_color = self.__props_with_default(legend, "font_color", (0, 0, 0))
                self.edit_legend(
                    show_solution_name=legend_sol_name,
                    show_variation_key=legend_var_keys,
                    show_trace_name=leend_trace_names,
                    back_color=legend_color,
                    font_color=legend_font_color,
                )
            if "grid" in self._legacy_props["general"]:
                grid = self._legacy_props["general"]["grid"]
                grid_major_color = self.__props_with_default(grid, "major_color", (200, 200, 200))
                grid_minor_color = self.__props_with_default(grid, "minor_color", (230, 230, 230))
                grid_enable_major_x = self.__props_with_default(grid, "major_x", True)
                grid_enable_major_y = self.__props_with_default(grid, "major_y", True)
                grid_enable_minor_x = self.__props_with_default(grid, "minor_x", True)
                grid_enable_minor_y = self.__props_with_default(grid, "minor_y", True)
                grid_style_minor = self.__props_with_default(grid, "style_minor", "Solid")
                grid_style_major = self.__props_with_default(grid, "style_major", "Solid")
                self.edit_grid(
                    minor_x=grid_enable_minor_x,
                    minor_y=grid_enable_minor_y,
                    major_x=grid_enable_major_x,
                    major_y=grid_enable_major_y,
                    minor_color=grid_minor_color,
                    major_color=grid_major_color,
                    style_minor=grid_style_minor,
                    style_major=grid_style_major,
                )
            if "appearance" in self._legacy_props["general"]:
                general = self._legacy_props["general"]["appearance"]
                general_back_color = self.__props_with_default(general, "background_color", (255, 255, 255))
                general_plot_color = self.__props_with_default(general, "plot_color", (255, 255, 255))
                enable_y_stripes = self.__props_with_default(general, "enable_y_stripes", True)
                if self._legacy_props["report_type"] == "Radiation Pattern":
                    enable_y_stripes = None
                general_field_width = self.__props_with_default(general, "field_width", 4)
                general_precision = self.__props_with_default(general, "precision", 4)
                general_use_scientific_notation = self.__props_with_default(general, "use_scientific_notation", True)
                self.edit_general_settings(
                    background_color=general_back_color,
                    plot_color=general_plot_color,
                    enable_y_stripes=enable_y_stripes,
                    field_width=general_field_width,
                    precision=general_precision,
                    use_scientific_notation=general_use_scientific_notation,
                )
            if "header" in self._legacy_props["general"]:
                header = self._legacy_props["general"]["header"]
                company_name = self.__props_with_default(header, "company_name", "")
                show_design_name = self.__props_with_default(header, "show_design_name", True)
                header_font = self.__props_with_default(header, "font", "Arial")
                header_title_size = self.__props_with_default(header, "title_size", 12)
                header_subtitle_size = self.__props_with_default(header, "subtitle_size", 12)
                header_italic = self.__props_with_default(header, "italic", False)
                header_bold = self.__props_with_default(header, "bold", False)
                header_color = self.__props_with_default(header, "color", (0, 0, 0))
                self.edit_header(
                    company_name=company_name,
                    show_design_name=show_design_name,
                    font=header_font,
                    title_size=header_title_size,
                    subtitle_size=header_subtitle_size,
                    italic=header_italic,
                    bold=header_bold,
                    color=header_color,
                )

            for i in list(self._legacy_props["general"].keys()):
                if "axis" in i:
                    axis = self._legacy_props["general"][i]
                    axis_font = self.__props_with_default(axis, "font", "Arial")
                    axis_size = self.__props_with_default(axis, "font_size", 12)
                    axis_italic = self.__props_with_default(axis, "italic", False)
                    axis_bold = self.__props_with_default(axis, "bold", False)
                    axis_color = self.__props_with_default(axis, "color", (0, 0, 0))
                    axis_label = self.__props_with_default(axis, "label")
                    axis_linear_scaling = self.__props_with_default(axis, "linear_scaling", True)
                    axis_min_scale = self.__props_with_default(axis, "min_scale")
                    axis_max_scale = self.__props_with_default(axis, "max_scale")
                    axis_min_trick_div = self.__props_with_default(axis, "minor_tick_divs", 5)
                    specify_spacing = self.__props_with_default(axis, "specify_spacing", True)
                    if not specify_spacing:
                        axis_min_spacing = None
                    else:
                        axis_min_spacing = self.__props_with_default(axis, "min_spacing")
                    axis_units = self.__props_with_default(axis, "units")
                    if i == "axisx":
                        self.edit_x_axis(
                            font=axis_font,
                            font_size=axis_size,
                            italic=axis_italic,
                            bold=axis_bold,
                            color=axis_color,
                            label=axis_label,
                        )
                        if self.report_category in ["Eye Diagram", "Statistical Eye"]:
                            continue
                        self.edit_x_axis_scaling(
                            linear_scaling=axis_linear_scaling,
                            min_scale=axis_min_scale,
                            max_scale=axis_max_scale,
                            minor_tick_divs=axis_min_trick_div,
                            min_spacing=axis_min_spacing,
                            units=axis_units,
                        )
                    else:
                        self.edit_y_axis(
                            font=axis_font,
                            font_size=axis_size,
                            italic=axis_italic,
                            bold=axis_bold,
                            color=axis_color,
                            label=axis_label,
                        )
                        if self.report_category in ["Eye Diagram", "Statistical Eye"]:
                            continue
                        self.edit_y_axis_scaling(
                            name=i.replace("axis", "").upper(),
                            linear_scaling=axis_linear_scaling,
                            min_scale=axis_min_scale,
                            max_scale=axis_max_scale,
                            minor_tick_divs=axis_min_trick_div,
                            min_spacing=axis_min_spacing,
                            units=axis_units,
                        )

    @property
    def limit_lines(self) -> list:
        """List of available limit lines in the report.

        .. note::
            This property works in version 2022 R1 and later. However, it works only in
            non-graphical mode in version 2022 R2 and later.

        Returns
        -------
        List of :class:`ansys.aedt.core.modules.report_templates.LimitLine`

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> report = hfss.post.create_report(expressions="dB(S(1,1))")
        >>> report.add_limit_line_from_points([3, 5, 5, 3], [-50, -50, -60, -60], "GHz")
        >>> limit_lines = report.limit_lines

        """
        _traces = []
        oo_names = self._app.get_oo_name(self._post.oreportsetup, self.internal_plot_name)
        for el in oo_names:
            if "LimitLine" in el:
                oo = self._app.get_oo_object(self._post.oreportsetup, self.internal_plot_name)
                oo1 = self._app.get_oo_object(oo, el)
                _traces.append(
                    LimitLine(
                        self._post,
                        f"{self.plot_name}:{el}",
                        oo1,
                    )
                )

        return _traces

    @property
    def notes(self) -> list:
        """List of available notes in the report.

        .. note::
            This property works in version 2022 R1 and later. However, it works only in
            non-graphical mode in version 2022 R2 and later.

        Returns
        -------
        List of :class:`ansys.aedt.core.modules.report_templates.Note`

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> report = hfss.post.create_report(expressions="dB(S(1,1))")
        >>> report.add_note(text="Resonance", x_position=8000, y_position=1500)
        >>> notes = report.notes

        """
        _notes = []
        try:
            oo_names = self._app.get_oo_name(self._post.oreportsetup, self.internal_plot_name)
        except Exception:
            return _notes
        for el in oo_names:
            if "Note" in el:
                oo = self._app.get_oo_object(self._post.oreportsetup, self.internal_plot_name)
                oo1 = self._app.get_oo_object(oo, el)
                _notes.append(
                    Note(
                        self._post,
                        f"{self.plot_name}:{el}",
                        oo1,
                    )
                )

        return _notes

    @property
    def plot_name(self) -> str:
        """Plot name.

        Returns
        -------
        str
            Plot name.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> report = hfss.post.create_report(expressions="dB(S(1,1))", name="my_plot")
        >>> name = report.plot_name
        "my_plot"

        """
        return self._legacy_props["plot_name"]

    @plot_name.setter
    def plot_name(self, name: str) -> None:
        if self._is_created:
            if name not in self._post.oreportsetup.GetAllReportNames():
                self._post.oreportsetup.RenameReport(self._legacy_props["plot_name"], name)
            self._legacy_props["plot_name"] = name
            self._initialize_tree_node()
        self._legacy_props["plot_name"] = name

    @property
    def internal_plot_name(self) -> str:
        """Internal AEDT plot name.

        Prior to AEDT 2027R1, some AEDT APIs (such as ``oReportSetup.GetChildObject`` and a few
        report-related operations) required special characters in the plot
        name to be escaped: backslashes are doubled (``\\`` -> ``\\\\``) and
        forward slashes that are not already preceded by a backslash are
        prefixed with a backslash (``/`` -> ``\\/``). Starting with AEDT 2027R1,
        this escaping is no longer needed and the plot name is returned as-is.

        This property returns the plot name in the appropriate form for the current
        AEDT version, ready to be passed to AEDT APIs, while :attr:`plot_name`
        keeps the original user-facing name.

        Returns
        -------
        str
            Plot name in the format appropriate for AEDT internal API calls.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> report = hfss.post.create_report(expressions="dB(S(1,1))")
        >>> aedt_name = report.internal_plot_name

        """
        return self._post._rename_internal_object(self.plot_name)

    @property
    def variations(self) -> dict:
        """Variations.

        Returns
        -------
        :class:`ansys.aedt.core.generic.props.Props`
            Dictionary that maps each sweep or design variable name to its values.

        Examples
        --------
        The variations select which values of each sweep and design variable the report shows. Each
        key is a sweep (for example ``Freq``, ``Theta``, or ``Phi``) or a design variable, and each value
        is a list of values or ``["All"]``. Start from the nominal design variation, then pick the sweep
        values to plot. Here the far-field gain is plotted against ``Theta`` for two ``Phi`` cuts at
        30 GHz, on a design with an infinite sphere named ``"3D"``.

        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> variations = hfss.available_variations.nominal_variation(dependent_params=False)
        >>> variations["Freq"] = ["30GHz"]
        >>> variations["Theta"] = ["All"]
        >>> variations["Phi"] = ["0deg", "90deg"]
        >>> report = hfss.post.reports_by_category.far_field("db(RealizedGainTotal)", hfss.nominal_adaptive, "3D")
        >>> report.variations = variations
        >>> report.primary_sweep = "Theta"
        >>> report.create()

        Once the report is created, the variations are read back from its traces.

        >>> report.variations["Phi"]
        ['0deg', '90deg']

        Design variables of a parametric sweep are selected the same way. In this Maxwell 2D motor
        design, ``Ipeak`` and ``din`` are swept design variables. The report plots the torque of the
        ``Moving1`` band against ``Time`` for every ``Ipeak`` value, with the inner diameter ``din``
        fixed to 78 mm.

        >>> from ansys.aedt.core import Maxwell2d
        >>> m2d = Maxwell2d()
        >>> report = m2d.post.create_report(
        ...     expressions="Moving1.Torque",
        ...     domain="Sweep",
        ...     variations={"Time": ["All"], "Ipeak": ["All"], "din": ["78mm"]},
        ...     primary_sweep_variable="Time",
        ... )


        """
        if self._is_created:
            try:
                variations = {}
                for tr in self.traces:
                    for fam in tr.properties["Families"]:
                        k = 0
                        while k < len(fam):
                            key = fam[k][:-2]
                            v = fam[k + 1]
                            if key in variations:
                                variations[key].extend(v)
                                variations[key] = list(set(variations[key]))
                            else:
                                variations[key] = v
                            k += 2
                    # Far field traces do not expose the fixed sweeps in ``Families``, but they are part
                    # of the curve name, for example ``Phi='0deg' Theta='0deg' [Curve1]``.
                    # Project variables (``$name='value'``) are also part of the curve name and are not sweeps.
                    if self.report_category == "Far Fields":
                        curve_families = tr.aedt_name.rpartition(tr._name)[2]
                        for key, val in re.findall(r"(?<![\w$])(\w+)='([^']*)'", curve_families):
                            if key == tr.properties["Primary Sweep"] or key == tr.properties.get(
                                "Secondary Sweep", None
                            ):
                                continue
                            values = variations.setdefault(key, [])
                            if val not in values:
                                values.append(val)
                    variations[tr.properties["Primary Sweep"]] = ["All"]
                    if tr.properties.get("Secondary Sweep", None):
                        variations[tr.properties["Secondary Sweep"]] = ["All"]
                self._legacy_props["context"]["variations"] = variations
                self._variations = None
            except Exception:
                self._app.logger.debug("Something went wrong while processing variations.")
        if not self._variations:
            self._variations = HistoryProps(self, self._legacy_props["context"]["variations"])
        return self._variations

    @variations.setter
    def variations(self, value: dict) -> None:
        if isinstance(value, list):
            value_dict = {}
            for i in range(0, len(value), 2):
                value_dict[value[i][:-2]] = value[i + 1]
            value = value_dict
        self._legacy_props["context"]["variations"] = value
        self._variations = HistoryProps(self, value)
        self._legacy_props["context"]["variations"] = HistoryProps(self, value)

    @property
    def primary_sweep(self) -> str:
        """Primary sweep report.

        Returns
        -------
        str
            Primary sweep.

        Examples
        --------
        The primary sweep is the variable on the X axis of the report. Set it with the
        ``primary_sweep_variable`` argument of ``create_report()``. When it is not given, it defaults
        to ``"Freq"`` for the ``"Sweep"`` domain and to ``"Time"`` for the ``"Time"`` domain.
        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> report = hfss.post.create_report(expressions="dB(S(1,1))", primary_sweep_variable="Freq")
        >>> report.primary_sweep
        'Freq'

        Plot the far-field gain against ``Theta`` instead of frequency, on a design with an infinite
        sphere named ``"3D"``. The other sweeps are fixed with the ``variations`` argument.
        >>> variations = hfss.available_variations.nominal_variation(dependent_params=False)
        >>> variations["Freq"] = ["30GHz"]
        >>> variations["Theta"] = ["All"]
        >>> variations["Phi"] = ["0deg"]
        >>> gain_report = hfss.post.create_report(
        ...     expressions="db(GainTotal)",
        ...     setup_sweep_name=hfss.nominal_adaptive,
        ...     variations=variations,
        ...     primary_sweep_variable="Theta",
        ...     report_category="Far Fields",
        ...     context="3D",
        ... )
        >>> gain_report.primary_sweep
        'Theta'

        """
        if self._is_created:
            try:
                return list(self.properties.values())[4].split(" ,")[0]
            except Exception:
                self._legacy_props["context"]["primary_sweep"]
        return self._legacy_props["context"]["primary_sweep"]

    @primary_sweep.setter
    def primary_sweep(self, value: str) -> None:
        if value == self._legacy_props["context"].get("secondary_sweep", None):
            self._legacy_props["context"]["secondary_sweep"] = self._legacy_props["context"]["primary_sweep"]
        self._legacy_props["context"]["primary_sweep"] = value
        if value == "Time":
            self.variations.pop("Freq", None)
            self.variations["Time"] = ["All"]
        elif value == "Freq":
            self.variations.pop("Time", None)
            self.variations["Freq"] = ["All"]

    @property
    def secondary_sweep(self) -> str:
        """Secondary sweep report.

        Returns
        -------
        str
            Secondary sweep.

        Examples
        --------
        The secondary sweep is the second independent variable of reports with two sweeps, such as
        3D polar plots and contour plots. Set it with the ``secondary_sweep_variable`` argument of
        ``create_report()``. Reports with a single sweep, such as a rectangular plot of S-parameters
            Secondary sweep.

        Examples
        --------
        against frequency, have no secondary sweep and return ``None``.
        Create a 3D polar plot of the far-field gain at 30 GHz, on a design with an infinite sphere
        named ``"3D"``. ``Phi`` and ``Theta`` are both swept over all their values.

        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> variations = hfss.available_variations.nominal_variation(dependent_params=False)
        >>> variations["Freq"] = ["30GHz"]
        >>> variations["Theta"] = ["All"]
        >>> variations["Phi"] = ["All"]
        >>> report = hfss.post.create_report(
        ...     expressions="db(GainTotal)",
        ...     setup_sweep_name=hfss.nominal_adaptive,
        ...     variations=variations,
        ...     primary_sweep_variable="Phi",
        ...     secondary_sweep_variable="Theta",
        ...     report_category="Far Fields",
        ...     plot_type="3D Polar Plot",
        ...     context="3D",
        ... )
        >>> secondary = report.secondary_sweep
        "Theta"

        """
        if self._is_created:
            els = list(self.properties.values())[4].split(" ,")

            return els[1] if len(els) == 3 else None
        return self._legacy_props["context"].get("secondary_sweep", None)

    @secondary_sweep.setter
    def secondary_sweep(self, value: str) -> None:
        if value == self._legacy_props["context"]["primary_sweep"]:
            self._legacy_props["context"]["primary_sweep"] = self._legacy_props["context"]["secondary_sweep"]
        self._legacy_props["context"]["secondary_sweep"] = value
        if value == "Time":
            self.variations.pop("Freq", None)
            self.variations["Time"] = ["All"]
        elif value == "Freq":
            self.variations.pop("Time", None)
            self.variations["Freq"] = ["All"]

    @property
    def primary_sweep_range(self) -> str:
        """Primary sweep range report.

        Returns
        -------
        str
            Primary sweep range.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> report = hfss.post.create_report(expressions="dB(S(1,1))")
        >>> report.primary_sweep_range
        ['All']

        """
        return self._legacy_props["context"]["primary_sweep_range"]

    @primary_sweep_range.setter
    def primary_sweep_range(self, value: str) -> None:
        self._legacy_props["context"]["primary_sweep_range"] = value

    @property
    def secondary_sweep_range(self) -> str:
        """Secondary sweep range report.

        Returns
        -------
        str
            Secondary sweep range.

        Examples
        --------
        The secondary sweep range is used by reports with two sweeps, such as 3D and contour plots.

        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> report = hfss.post.create_report(expressions="dB(S(1,1))")
        >>> secondary_range = report.secondary_sweep_range

        """
        return self._legacy_props["context"]["secondary_sweep_range"]

    @secondary_sweep_range.setter
    def secondary_sweep_range(self, value: str) -> None:
        self._legacy_props["context"]["secondary_sweep_range"] = value

    @property
    def _context(self):
        return []

    @pyaedt_function_handler()
    def update_expressions_with_defaults(self, quantities_category: str = None) -> bool:
        """Update the list of expressions by taking all quantities from a given category.

        Parameters
        ----------
        quantities_category : str, optional
            Quantities category to use. The default is ``None``, in which case the default
            category for the specified report is used.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        Examples
        --------
        Fill the expressions of a new report with all the default quantities of its category
        before creating it.

        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> report = hfss.post.reports_by_category.modal_solution()
        >>> report.update_expressions_with_defaults()
        >>> report.create()

        """
        self.expressions = self._post.available_report_quantities(
            self.report_category, self.report_type, self.setup, quantities_category
        )

    @pyaedt_function_handler()
    def _trace_info(self, expressions=None):
        if not expressions:
            if not self.expressions:
                self.update_expressions_with_defaults()
            expressions = self.expressions[::]
        if isinstance(expressions, list):
            expr = expressions
        else:
            expr = [expressions]
        arg = ["X Component:=", self.primary_sweep, "Y Component:=", expr]
        if self.report_type in ["3D Polar Plot", "3D Spherical Plot"]:
            arg = [
                "Phi Component:=",
                self.primary_sweep,
                "Theta Component:=",
                self.secondary_sweep,
                "Mag Component:=",
                expr,
            ]
        elif self.report_type == "Radiation Pattern":
            arg = ["Ang Component:=", self.primary_sweep, "Mag Component:=", expr]
        elif self.report_type in ["Smith Chart", "Polar Plot"]:
            arg = ["Polar Component:=", expr]
        elif self.report_type == "Rectangular Contour Plot":
            arg = [
                "X Component:=",
                self.primary_sweep,
                "Y Component:=",
                self.secondary_sweep,
                "Z Component:=",
                expr,
            ]
        return arg

    @property
    def display_families_type(self) -> str:
        """Display families type for reports with X and Y components.

        Options are ``DisplayFamiliesType.Histogram``, ``DisplayFamiliesType.Statistics``,
        and ``DisplayFamiliesType.Cumulative``.

        Returns
        -------
        str
            Display families type or ``None`` if not set.
        """
        return self._display_families_type

    @display_families_type.setter
    def display_families_type(self, value: str | None) -> None:
        valid = [
            DisplayFamiliesType.Histogram,
            DisplayFamiliesType.Statistics,
            DisplayFamiliesType.Cumulative,
        ]
        if value is not None and value not in valid:
            raise ValueError(f"Invalid display_families_type '{value}'. Valid options: {valid}")
        self._display_families_type = value
        if value == DisplayFamiliesType.Histogram:
            self._display_families_options.setdefault("val_to_sample_at", "")
            self._display_families_options.setdefault("num_bins", 10)
        elif value == DisplayFamiliesType.Statistics:
            self._display_families_options.setdefault("functions", [])
        else:
            self._display_families_options = {}

    @property
    def display_families_options(self) -> dict:
        """Options for the display families type.

        Default values are populated automatically when ``display_families_type``
        is set:

        - ``DisplayFamiliesType.Histogram``: ``{"val_to_sample_at": "", "num_bins": 10}``
        - ``DisplayFamiliesType.Statistics``: ``{"functions": []}``
        - ``DisplayFamiliesType.Cumulative``: no options needed (empty dict).

        Returns
        -------
        dict
            Display families options.
        """
        return self._display_families_options

    @display_families_options.setter
    def display_families_options(self, value: dict) -> None:
        self._display_families_options = value if value else {}

    def _display_families_arg(self):
        """Build the display families argument for CreateReport.

        Returns
        -------
        list
            Display families argument list, or empty list if not applicable.
        """
        if not self._display_families_type:
            return []
        # Only applicable when report uses X Component and Y Component
        if self.report_type not in ["Rectangular Plot", "Radiation Pattern", "Data Table"]:
            return []
        arg = ["DisplayFamiliesType:=", self._display_families_type]
        if self._display_families_type == DisplayFamiliesType.Histogram:
            val = self._display_families_options["val_to_sample_at"]
            num_bins = self._display_families_options["num_bins"]
            arg.append("ValToSampleAt:=")
            arg.append(val)
            arg.append("NumBins:=")
            arg.append(num_bins)
        elif self._display_families_type == DisplayFamiliesType.Statistics:
            functions = self._display_families_options["functions"]
            func_list = ["NAME:functions"] + functions
            arg.append(func_list)
        # CumulativeDistribute has no extra options
        return arg

    @property
    def domain(self) -> str:
        """Plot domain.

        Returns
        -------
        str
            Plot domain.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> report = hfss.post.create_report(expressions="dB(S(1,1))")
        >>> report.domain
        'Sweep'

        """
        if self._is_created:
            try:
                return self.traces[0].properties["Domain"]
            except Exception:
                self._app.logger.debug("Something went wrong while accessing trace's Domain property.")
        return self._legacy_props["context"]["domain"]

    @domain.setter
    def domain(self, domain: str) -> None:
        self._legacy_props["context"]["domain"] = domain
        if self._app.design_type in ["Maxwell 3D", "Maxwell 2D"]:
            return
        if self.primary_sweep == "Freq" and domain == "Time":
            self.primary_sweep = "Time"
            if isinstance(self._legacy_props["context"]["variations"], dict):
                self._legacy_props["context"]["variations"].pop("Freq", None)
                self._legacy_props["context"]["variations"]["Time"] = ["All"]
            else:  # pragma: no cover
                self._legacy_props["context"]["variations"] = {"Time": "All"}

        elif self.primary_sweep == "Time" and domain == "Sweep":
            self.primary_sweep = "Freq"
            if isinstance(self._legacy_props["context"]["variations"], dict):
                self._legacy_props["context"]["variations"].pop("Time", None)
                self._legacy_props["context"]["variations"]["Freq"] = ["All"]
            else:  # pragma: no cover
                self._legacy_props["context"]["variations"] = {"Freq": "All"}

    @property
    def use_pulse_in_tdr(self) -> bool:
        """Defines if the TDR should use a pulse or step.

        Returns
        -------
        bool
            ``True`` when option is enabled, ``False`` otherwise.

        Examples
        --------
        Create a TDR impedance report. By default the TDR uses a step excitation, so the property
        is ``False``.

        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> report = hfss.post.create_report(
        ...     expressions="TDRZ(1,1)",
        ...     report_category="TDR Impedance",
        ...     domain="Time",
        ...     primary_sweep_variable="Time",
        ...     variations={"Time": ["All"]},
        ... )
        >>> report.use_pulse_in_tdr
        False

        """
        return self._legacy_props["context"].get("use_pulse_in_tdr", False)

    @use_pulse_in_tdr.setter
    def use_pulse_in_tdr(self, val: bool) -> None:
        self._legacy_props["context"]["use_pulse_in_tdr"] = val

    @pyaedt_function_handler()
    def _convert_dict_to_report_sel(self, sweeps):
        if not sweeps:
            return []
        sweep_list = []
        if self.primary_sweep:
            sweep_list.append(self.primary_sweep + ":=")
            if self.primary_sweep_range == ["All"] and self.primary_sweep in self.variations:
                sweep_list.append(_units_assignment(self.variations[self.primary_sweep]))
            else:
                sweep_list.append(self.primary_sweep_range)
        if self.secondary_sweep:
            sweep_list.append(self.secondary_sweep + ":=")
            if self.secondary_sweep_range == ["All"] and self.secondary_sweep in self.variations:
                sweep_list.append(_units_assignment(self.variations[self.secondary_sweep]))
            else:
                sweep_list.append(self.secondary_sweep_range)
        for el, k in sweeps.items():
            if el in [self.primary_sweep, self.secondary_sweep]:
                continue
            sweep_list.append(el + ":=")

            if isinstance(sweeps[el], list):
                sweep_list.append(_units_assignment(k))
            else:
                sweep_list.append([_units_assignment(k)])
        nominal_values = self._app.available_variations.nominal_variation(dependent_params=False)
        for el in list(nominal_values.keys()):
            if el not in sweeps:
                sweep_list.append(f"{el}:=")
                sweep_list.append(["Nominal"])
        return sweep_list

    @pyaedt_function_handler()
    def create(self, name: str = None) -> bool:
        """Create a report.

        Parameters
        ----------
        name : str, optional
            Name for the plot. The default is ``None``, in which case the
            default name is used.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> report = hfss.post.reports_by_category.modal_solution("dB(S(1,1))")
        >>> report.create(name="S11 Magnitude")

        """
        self._is_created = False
        if not name:
            self.plot_name = generate_unique_name("Plot")
        else:
            self.plot_name = name
        if (
            self.setup not in self._app.existing_analysis_sweeps
            and "AdaptivePass" not in self.setup
            and " : Table" not in self.setup
        ):
            self._app.logger.error("Setup doesn't exist in this design.")
            return False
        self._post.oreportsetup.CreateReport(
            self.plot_name,
            self.report_category,
            self.report_type,
            self.setup,
            self._context,
            self._convert_dict_to_report_sel(self.variations),
            self._trace_info(),
            *([self._display_families_arg()] if self._display_families_arg() else []),
        )
        self._post.plots.append(self)
        self._is_created = True
        # self._initialize_tree_node()
        return True

    @pyaedt_function_handler()
    def _export_context(self, output_dict):
        from ansys.aedt.core.visualization.report.eye import AMIConturEyeDiagram
        from ansys.aedt.core.visualization.report.eye import AMIEyeDiagram
        from ansys.aedt.core.visualization.report.eye import EyeDiagram
        from ansys.aedt.core.visualization.report.field import AntennaParameters
        from ansys.aedt.core.visualization.report.field import FarField
        from ansys.aedt.core.visualization.report.field import Fields

        output_dict["context"] = {
            "domain": self.domain,
            "primary_sweep": self.primary_sweep,
            "primary_sweep_range": self.primary_sweep_range if self.primary_sweep_range else ["All"],
        }
        if isinstance(self, (FarField, AntennaParameters)):
            output_dict["context"]["far_field_sphere"] = self.far_field_sphere
        elif isinstance(self, Fields) and self.polyline:
            output_dict["context"]["polyline"] = self.polyline
            output_dict["context"]["point_number"] = self.point_number
        elif self._app.design_type in ["Q3D Extractor", "2D Extractor"] or (
            self._app.design_type in ["Maxwell 2D", "Maxwell 3D"]
            and self._app.solution_type in ["EddyCurrent", "AC Magnetic"]
        ):
            output_dict["context"]["matrix"] = self.matrix
        elif self.traces and any(
            [i for i in self._post.available_report_quantities(differential_pairs=True) if i in self.traces[0].name]
        ):
            output_dict["context"]["differential_pairs"] = True
        if self.secondary_sweep:
            output_dict["context"]["secondary_sweep"] = self.secondary_sweep
            output_dict["context"]["secondary_sweep_range"] = (
                self.secondary_sweep_range if self.secondary_sweep_range else ["All"]
            )
        output_dict["context"]["variations"] = self.variations

        if isinstance(self, (AMIEyeDiagram, EyeDiagram)):
            output_dict["context"]["unit_interval"] = self.unit_interval
            output_dict["context"]["offset"] = self.offset
            output_dict["context"]["auto_delay"] = self.auto_delay
            output_dict["context"]["manual_delay"] = self.manual_delay
            output_dict["context"]["auto_cross_amplitude"] = self.auto_cross_amplitude
            output_dict["context"]["cross_amplitude"] = self.cross_amplitude
            output_dict["context"]["auto_compute_eye_meas"] = self.auto_compute_eye_meas
            output_dict["context"]["eye_measurement_point"] = self.eye_measurement_point
            try:
                trace_name = self.traces[0].name
                if "Initial" in trace_name:
                    output_dict["quantity_type"] = 0
                elif "AfterSource" in trace_name:
                    output_dict["quantity_type"] = 1
                elif "AfterChannel" in trace_name:
                    output_dict["quantity_type"] = 2
                elif "AfterProbe" in trace_name:
                    output_dict["quantity_type"] = 3
                else:
                    output_dict["quantity_type"] = 0
            except Exception:
                output_dict["quantity_type"] = 0
            if isinstance(self, EyeDiagram):
                output_dict["context"]["time_start"] = self.time_start
                output_dict["context"]["time_stop"] = self.time_stop
                output_dict["context"]["thinning"] = self.thinning
                output_dict["context"]["dy_dx_tolerance"] = self.dy_dx_tolerance
                output_dict["context"]["thinning_points"] = self.thinning_points
        elif isinstance(self, AMIConturEyeDiagram):
            output_dict["quantity_type"] = self.quantity_type
            output_dict["error_rate"] = self.error_rate

    @pyaedt_function_handler()
    def _export_expressions(self, output_dict):
        output_dict["expressions"] = {}
        for expr in self.traces:
            name = self.properties[expr.name].split(" ,")[-1]
            pr = expr.curve_properties
            output_dict["expressions"][name] = {}
            if "Trace Type" in pr:
                output_dict["expressions"][name] = {
                    "color": [pr["Color/Red"], pr["Color/Green"], pr["Color/Blue"]],
                    "trace_style": pr["Line Style"],
                    "width": pr["Line Width"],
                }
            if "Y Axis" in expr.properties:
                output_dict["expressions"][name]["y_axis"] = expr.properties["Y Axis"]
            if "Show Symbol" in pr:
                symbol_dict = {
                    "symbol_color": [pr["Symbol Color/Red"], pr["Symbol Color/Green"], pr["Symbol Color/Blue"]],
                    "show_symbols": pr["Show Symbol"],
                    "symbol_style": pr["Symbol Style"],
                    "symbol_fill": pr["Fill Symbol"],
                    "show_arrows": pr["Show Arrows"],
                    "symbol_frequency": pr["Symbol Frequency"],
                }
                output_dict["expressions"][name].update(symbol_dict)

    @pyaedt_function_handler()
    def _export_graphical_objects(self, output_dict):
        from ansys.aedt.core.visualization.report.eye import AMIEyeDiagram
        from ansys.aedt.core.visualization.report.eye import EyeDiagram

        if isinstance(self, (AMIEyeDiagram, EyeDiagram)) and "EyeDisplayTypeProperty" in self.children:
            pr = self.children["EyeDisplayTypeProperty"].properties
            if pr.get("Mask/MaskPoints", None) and len(pr["Mask/MaskPoints"]) > 1:
                pts_x = pr["Mask/MaskPoints"][1::2]
                pts_y = pr["Mask/MaskPoints"][2::2]

                output_dict["eye_mask"] = {
                    "xunits": pr["Mask/XUnits"],
                    "yunits": pr["Mask/YUnits"],
                    "points": [[i, j] for i, j in zip(pts_x, pts_y)],
                    "enable_limits": pr["Mask/ShowLimits"],
                    "upper_limit": pr["Mask/UpperLimit"],
                    "lower_limit": pr["Mask/LowerLimit"],
                    "color": [pr["Mask Fill Color/Red"], pr["Mask Fill Color/Green"], pr["Mask Fill Color/Blue"]],
                    "transparency": pr["Mask Trans/Transparency"],
                }

        output_dict["limitLines"] = {}
        for expr in self.limit_lines:
            pr = expr.properties
            name = expr.line_name
            output_dict["limitLines"][name] = {
                "color": [pr["Color/Red"], pr["Color/Green"], pr["Color/Blue"]],
                "trace_style": pr["Line Style"],
                "width": pr["Line Width"],
                "hatch_above": pr["Hatch Above"],
                "violation_emphasis": pr["Violation Emphasis"],
                "hatch_pixels": pr["Hatch Pixels"],
                "y_axis": pr["Y Axis"],
            }
            if "Point Data" in pr:  # supported only point data
                pdata = pr["Point Data"]
                output_dict["limitLines"][name]["xunits"] = ""
                output_dict["limitLines"][name]["yunits"] = ""
                output_dict["limitLines"][name]["xpoints"] = pdata[-1][1::2]
                output_dict["limitLines"][name]["ypoints"] = pdata[-1][2::2]
            else:
                output_dict["limitLines"][name]["start"] = pr["Start"]
                output_dict["limitLines"][name]["stop"] = pr["Stop"]
                output_dict["limitLines"][name]["step"] = pr["Step"]
                output_dict["limitLines"][name]["equation"] = pr["Equation"]
                output_dict["limitLines"][name]["y_axis"] = pr["Y Axis"]

        output_dict["notes"] = {}
        position = [1000, 1000]  # no way to retrieve position of notes
        for expr in self.notes:
            pr = expr.properties
            name = expr.plot_note_name
            output_dict["notes"][name] = {
                "text": pr["Note Text"][1],
                "color": [pr["Note Font/R"], pr["Note Font/G"], pr["Note Font/B"]],
                "font": pr["Note Font/FaceName"],
                "font_size": pr["Note Font/Height"],
                "italic": True if pr["Note Font/Italic"] else False,
                "background_color": [pr["Back Color/Red"], pr["Back Color/Green"], pr["Back Color/Blue"]],
                "background_visibility": pr["Background Visibility"],
                "border_color": [pr["Border Color/Red"], pr["Border Color/Green"], pr["Border Color/Blue"]],
                "border_visibiliy": pr["Border Visibility"],
                "border_width": pr["Border Width"],
                "position": position,
            }

    @pyaedt_function_handler()
    def _export_general_appearance(self, output_dict):
        from ansys.aedt.core.visualization.report.eye import AMIEyeDiagram
        from ansys.aedt.core.visualization.report.eye import EyeDiagram

        output_dict["general"] = {}
        if "AxisX" in self.children:
            axis = self.children["AxisX"].properties
            output_dict["general"]["axisx"] = {
                "label": axis["Name"],
                "font": axis["Text Font/FaceName"],
                "font_size": axis["Text Font/Height"],
                "italic": True if axis["Text Font/Italic"] else False,
                "color": [axis["Text Font/R"], axis["Text Font/G"], axis["Text Font/B"]],
                "specify_spacing": axis.get("Specify Spacing", False),
                "spacing": axis.get("Spacing", "1GHz"),
                "minor_tick_divs": axis.get("Minor Tick Divs", None),
                "auto_units": axis["Auto Units"],
                "units": axis["Units"],
            }
            if not isinstance(self, (AMIEyeDiagram, EyeDiagram)):
                output_dict["general"]["axisx"]["linear_scaling"] = True if axis["Axis Scaling"] == "Linear" else False
            y_axis_available = [i for i in self.children.keys() if i.startswith("AxisY")]
            for yaxis in y_axis_available:
                axis = self.children[yaxis].properties
                output_dict["general"][yaxis.lower()] = {
                    "label": axis["Name"],
                    "font": axis["Text Font/FaceName"],
                    "font_size": axis["Text Font/Height"],
                    "italic": True if axis["Text Font/Italic"] else False,
                    "color": [axis["Text Font/R"], axis["Text Font/G"], axis["Text Font/B"]],
                    "specify_spacing": axis.get("Specify Spacing", False),
                    "minor_tick_divs": axis.get("Minor Tick Divs", None),
                    "auto_units": axis["Auto Units"],
                    "units": axis["Units"],
                }
                if not isinstance(self, (AMIEyeDiagram, EyeDiagram)):
                    output_dict["general"][yaxis.lower()]["linear_scaling"] = (
                        True if axis["Axis Scaling"] == "Linear" else False
                    )
        if "General" in self.children:
            props = self.children["General"].properties
            output_dict["general"]["appearance"] = {
                "background_color": [
                    props["Back Color/Red"],
                    props["Back Color/Green"],
                    props["Back Color/Blue"],
                ],
                "plot_color": [
                    props["Plot Area Color/Red"],
                    props["Plot Area Color/Green"],
                    props["Plot Area Color/Blue"],
                ],
                "enable_y_stripes": props.get("Enable Y Axis Stripes", None),
                "Auto Scale Fonts": props["Auto Scale Fonts"],
                "field_width": props["Field Width"],
                "precision": props["Precision"],
                "use_scientific_notation": props["Use Scientific Notation"],
            }

        if "Grid" in self.children:
            props = self.children["Grid"].properties
            output_dict["general"]["grid"] = {
                "major_color": [
                    props["Major grid line color/Red"],
                    props["Major grid line color/Green"],
                    props["Major grid line color/Blue"],
                ],
                "minor_color": [
                    props["Minor grid line color/Red"],
                    props["Minor grid line color/Green"],
                    props["Minor grid line color/Blue"],
                ],
                "major_x": props["Show major X grid"],
                "major_y": props["Show major Y grid"],
                "minor_x": props["Show minor X grid"],
                "minor_y": props["Show minor Y grid"],
                "style_major": props["Major grid line style"],
                "style_minor": props["Minor grid line style"],
            }
        if "Legend" in self.children:
            props = self.children["Legend"].properties
            output_dict["general"]["legend"] = {
                "back_color": [
                    props["Back Color/Red"],
                    props["Back Color/Green"],
                    props["Back Color/Blue"],
                ],
                "font_color": [
                    props["Font/R"],
                    props["Font/G"],
                    props["Font/B"],
                ],
                "show_solution_name": props["Show Solution Name"],
                "show_variation_key": props["Show Variation Key"],
                "show_trace_name": props["Show Trace Name"],
            }
        if "Header" in self.children:
            props = self.children["Header"].properties
            output_dict["general"]["header"] = {
                "font": props["Title Font/FaceName"],
                "title_size": props["Title Font/Height"],
                "color": [
                    props["Title Font/R"],
                    props["Title Font/G"],
                    props["Title Font/B"],
                ],
                "italic": True if props["Title Font/Italic"] else False,
                "subtitle_size": props["Sub Title Font/Height"],
                "company_name": props["Company Name"],
                "show_design_name": props["Show Design Name"],
            }

    @pyaedt_function_handler()
    def export_config(self, output_file: str) -> bool:
        """Generate a configuration file from active report.

        Parameters
        ----------
        output_file : str
            Full path to json file.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        Examples
        --------
        Export the report settings to a JSON file, which can later be used to re-create the report.

        >>> from pathlib import Path
        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> report = hfss.post.create_report(expressions="dB(S(1,1))")
        >>> report.export_config(str(Path(hfss.working_directory) / f"{report.plot_name}.json"))

        """
        output_dict = {}
        output_dict["Help"] = "Report Generated automatically by PyAEDT"
        output_dict["report_category"] = self.report_category
        output_dict["report_type"] = self.report_type
        output_dict["plot_name"] = self.plot_name

        self._export_context(output_dict)
        self._export_expressions(output_dict)
        self._export_graphical_objects(output_dict)
        self._export_general_appearance(output_dict)

        return write_configuration_file(output_dict, output_file)

    @pyaedt_function_handler()
    def get_solution_data(self) -> SolutionData | bool:
        """Get the report solution data.

        Returns
        -------
        :class:`ansys.aedt.core.visualization.post.solution_data.SolutionData` or bool
            Solution data object.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> report = hfss.post.create_report(expressions="dB(S(1,1))")
        >>> data = report.get_solution_data()
        >>> frequencies, s11_db = data.get_expression_data()

        """
        if self._is_created:
            expr = [i.name for i in self.traces]
        elif not self.expressions:
            self.update_expressions_with_defaults()
            expr = [i for i in self.expressions]
        else:
            expr = [i for i in self.expressions]
        if not expr:
            self._app.logger.warning("No Expressions Available. Check inputs")
            return False
        solution_data = self._post.get_solution_data_per_variation(
            self.report_category, self.setup, self._context, self.variations, expr
        )
        if not solution_data:
            self._app.logger.warning("No Data Available. Check inputs")
            return False
        if self.primary_sweep:
            solution_data.primary_sweep = self.primary_sweep
        return solution_data

    @pyaedt_function_handler()
    def get_expression_data_all_curves(
        self,
        expression: str = None,
        formula: str = "real",
        convert_to_si: bool = False,
        use_quantity: bool = False,
    ) -> list[dict] | bool:
        """Get the data of an expression for all the curves of the report.

        A curve is identified by one combination of values of the sweeps of the report
        that are not the primary sweep. For example, a report versus ``Freq`` with
        ``Theta`` set to ``-41deg, 0deg, 64deg`` has three curves.

        Parameters
        ----------
        expression : str, optional
            Name of the expression. The default is ``None``, in which case the first expression
            of the report is used.
        formula : str, optional
            Data type to be retrieved. Default is ``real``. See
            :meth:`ansys.aedt.core.visualization.post.solution_data.SolutionData.get_expression_data`
            for the available options.
        convert_to_si : bool, optional
            Whether to convert the data to the SI unit system.
            The default is ``False``.
        use_quantity : bool, optional
            Whether to output data in ``Quantity`` format or not.
            The default is ``False``.

        Returns
        -------
        list of dict or bool
            One dictionary per curve with the keys ``"variation"`` (dictionary with the value of each
            non-primary sweep), ``"x"`` and ``"y"``. ``False`` if the solution data is not available.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> report = hfss.post.plots[0]
        >>> curves = report.get_expression_data_all_curves(formula="real")
        >>> curves[0]["variation"], curves[0]["x"], curves[0]["y"]

        """
        solution_data = self.get_solution_data()
        if not solution_data:
            return False
        names = [name for name in solution_data.intrinsics if name != solution_data.primary_sweep]
        curves = []
        for combination in itertools.product(*[solution_data.intrinsics[name] for name in names]):
            for name, value in zip(names, combination):
                solution_data.active_intrinsic[name] = value
            x_axis, y_axis = solution_data.get_expression_data(
                expression, formula=formula, convert_to_si=convert_to_si, use_quantity=use_quantity
            )
            if y_axis is None or len(y_axis) == 0:
                continue
            variation = {name: float(value) for name, value in zip(names, combination)}
            curves.append({"variation": variation, "x": x_axis, "y": y_axis})
        return curves

    @pyaedt_function_handler()
    def add_limit_line_from_points(
        self, x_list: list, y_list: list, x_units: str = "", y_units: str = "", y_axis: str = "Y1"
    ) -> bool:  # pragma: no cover
        """Add a Cartesian limit line from point lists. This method works only in graphical mode.

        Parameters
        ----------
        x_list : list
            List of float inputs.
        y_list : list
            List of float y values.
        x_units : str, optional
            Units for the ``x_list`` parameter. The default is ``""``.
        y_units : str, optional
            Units for the ``y_list`` parameter. The default is ``""``.
        y_axis : int, optional
            Y axis. The default is `"Y1"`.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        Examples
        --------
        Add a closed limit line that marks the region between 3 GHz and 5 GHz where S11 must
        stay between -60 dB and -50 dB.

        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> report = hfss.post.create_report(expressions="dB(S(1,1))")
        >>> report.add_limit_line_from_points([3, 5, 5, 3], [-50, -50, -60, -60], "GHz")

        """
        x_list = [GeometryOperators.parse_dim_arg(str(i) + x_units) for i in x_list]
        y_list = [GeometryOperators.parse_dim_arg(str(i) + y_units) for i in y_list]
        if self.plot_name and self._is_created:
            xvals = ["NAME:XValues"]
            xvals.extend(x_list)
            yvals = ["NAME:YValues"]
            yvals.extend(y_list)
            self._post.oreportsetup.AddCartesianLimitLine(
                self.plot_name,
                [
                    "NAME:CartesianLimitLine",
                    xvals,
                    "XUnits:=",
                    x_units,
                    yvals,
                    "YUnits:=",
                    y_units,
                    "YAxis:=",
                    y_axis,
                ],
            )
            return True
        return False

    @pyaedt_function_handler()
    def add_limit_line_from_equation(
        self, start_x: float, stop_x: float, step: float, equation: str = "x", units: str = "GHz", y_axis: int = 1
    ) -> bool:  # pragma: no cover
        """Add a Cartesian limit line from point lists. This method works only in graphical mode.

        Parameters
        ----------
        start_x : float
            Start X value.
        stop_x : float
            Stop X value.
        step : float
            X step value.
        equation : str, optional
            Y equation to apply. The default is Y=X.
        units : str
            Units for the X axis. The default is ``"GHz"``.
        y_axis : str, int, optional
            Y axis. The default is ``1``.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        Examples
        --------
        Add a limit line that follows the equation ``y = x`` from 1 GHz to 20 GHz, with a point
        every 0.5 GHz.

        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> report = hfss.post.create_report(expressions="dB(S(1,1))")
        >>> report.add_limit_line_from_equation(start_x=1, stop_x=20, step=0.5, units="GHz")

        """
        if self.plot_name and self._is_created:
            self._post.oreportsetup.AddCartesianLimitLineFromEquation(
                self.plot_name,
                [
                    "NAME:CartesianLimitLineFromEquation",
                    "YAxis:=",
                    int(str(y_axis).replace("Y", "")),
                    "Start:=",
                    self._app.value_with_units(start_x, units),
                    "Stop:=",
                    self._app.value_with_units(stop_x, units),
                    "Step:=",
                    self._app.value_with_units(step, units),
                    "Equation:=",
                    equation,
                ],
            )
            return True
        return False

    @pyaedt_function_handler()
    def add_note(self, text: str, x_position: float = 0.0, y_position: float = 0.0) -> bool:  # pragma: no cover
        """Add a note at a position.

        Parameters
        ----------
        text : string
            Text of the note.
        x_position : float, optional
            x position of the note. The default is ``0.0``.
        y_position : float, optional
            y position of the note. The default is ``0.0``.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> report = hfss.post.create_report(expressions="dB(S(1,1))")
        >>> report.add_note(text="Resonance", x_position=8000, y_position=1500)

        """
        note_name = generate_unique_name("Note", n=3)
        if self.plot_name and self._is_created:
            self._post.oreportsetup.AddNote(
                self.plot_name,
                [
                    "NAME:NoteDataSource",
                    [
                        "NAME:NoteDataSource",
                        "SourceName:=",
                        note_name,
                        "HaveDefaultPos:=",
                        True,
                        "DefaultXPos:=",
                        x_position,
                        "DefaultYPos:=",
                        y_position,
                        "String:=",
                        text,
                    ],
                ],
            )
            return True
        return False

    @pyaedt_function_handler()
    def add_cartesian_x_marker(self, value: str, name: str | None = None) -> str:  # pragma: no cover
        """Add a cartesian X marker.

        .. note::
           This method only works in graphical mode.

        Parameters
        ----------
        value : str
            Value to apply with units.
        name : str, optional
            Marker name. The default is ``None``.

        Returns
        -------
        str
            Marker name if created.

        Examples
        --------
        Add a vertical marker at 3 GHz. The value must include its units.

        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> report = hfss.post.create_report(expressions="dB(S(1,1))")
        >>> marker_name = report.add_cartesian_x_marker("3GHz")

        """
        if not name:
            name = generate_unique_name("MX")
            self._post.oreportsetup.AddCartesianXMarker(self.plot_name, name, GeometryOperators.parse_dim_arg(value))
            return name
        return ""

    @pyaedt_function_handler()
    def add_cartesian_y_marker(self, value: str, name: str | None = None, y_axis: int = 1) -> str:  # pragma: no cover
        """Add a cartesian Y marker.

        .. note::
           This method only works in graphical mode.

        Parameters
        ----------
        value : str, float
            Value to apply with units.
        name : str, optional
            Marker name. The default is ``None``.
        y_axis : str, optional
            Y axis. The default is ``"Y1"``.

        Returns
        -------
        str
            Marker name if created.

        Examples
        --------
        Add a horizontal marker at -55 dB on the first Y axis.

        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> report = hfss.post.create_report(expressions="dB(S(1,1))")
        >>> marker_name = report.add_cartesian_y_marker("-55", y_axis=1)

        """
        if not name:
            name = generate_unique_name("MY")
            self._post.oreportsetup.AddCartesianYMarker(
                self.plot_name, name, f"Y{y_axis}", GeometryOperators.parse_dim_arg(value), ""
            )
            return name
        return ""

    @pyaedt_function_handler()
    def _change_property(self, tab_name, property_name, property_val) -> bool:
        if not self._is_created:
            self._app.logger.error("Plot has not been created. Create it and then change the properties.")
            return False
        arg = [
            "NAME:AllTabs",
            ["NAME:" + tab_name, ["NAME:PropServers", f"{self.plot_name}:{property_name}"], property_val],
        ]
        self._post.oreportsetup.ChangeProperty(arg)
        return True

    @pyaedt_function_handler()
    def edit_grid(
        self,
        minor_x: bool = True,
        minor_y: bool = True,
        major_x: bool = True,
        major_y: bool = True,
        style_minor: str = "Solid",
        style_major: str = "Solid",
        minor_color: tuple = (0, 0, 0),
        major_color: tuple = (0, 0, 0),
    ) -> bool:
        """Edit the grid settings for the plot.

        Parameters
        ----------
        minor_x : bool, optional
            Whether to enable the minor X grid. The default is ``True``.
        minor_y : bool, optional
            Whether to enable the minor Y grid. The default is ``True``.
        major_x : bool, optional
            Whether to enable the major X grid. The default is ``True``.
        major_y : bool, optional
            Whether to enable the major Y grid. The default is ``True``.
        style_minor : str, optional
            Minor grid style. The default is ``"Solid"``.
        style_major : str, optional
            Major grid style. The default is ``"Solid"``.
        minor_color : tuple, optional
            Minor grid (R, G, B) color. The default is ``(0, 0, 0)``.
            Each color value must be an integer in a range from 0 to 255.
        major_color : tuple, optional
            Major grid (R, G, B) color. The default is ``(0, 0, 0)``.
            Each color value must be an integer in a range from 0 to 255.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> report = hfss.post.create_report(expressions="dB(S(1,1))")
        >>> report.edit_grid(minor_x=False, style_major="Dot", major_color=(0, 0, 125))

        """
        props = [
            "NAME:ChangedProps",
            ["NAME:Show minor X grid", "Value:=", minor_x],
            ["NAME:Show minor Y grid", "Value:=", minor_y],
            ["NAME:Show major X grid", "Value:=", major_x],
            ["NAME:Show major Y grid", "Value:=", major_y],
            ["NAME:Minor grid line style", "Value:=", style_minor],
            ["NAME:Major grid line style", "Value:=", style_major],
            ["NAME:Minor grid line color", "R:=", minor_color[0], "G:=", minor_color[1], "B:=", minor_color[2]],
            ["NAME:Major grid line color", "R:=", major_color[0], "G:=", major_color[1], "B:=", major_color[2]],
        ]
        return self._change_property("Grid", "Grid", props)

    @pyaedt_function_handler()
    def edit_x_axis(
        self,
        font: str = "Arial",
        font_size: int = 12,
        italic: bool = False,
        bold: bool = False,
        color: tuple = (0, 0, 0),
        label: str = None,
        display_units: bool = True,
    ) -> bool:
        """Edit the X-axis settings.

        Parameters
        ----------
        font : str, optional
            Font name. The default is ``"Arial"``.
        font_size : int, optional
            Font size. The default is ``12``.
        italic : bool, optional
            Whether to use italic type. The default is ``False``.
        bold : bool, optional
            Whether to use bold type. The default is ``False``.
        color : tuple, optional
            Font (R, G, B) color. The default is ``(0, 0, 0)``. Each color value
            must be an integer in a range from 0 to 255.
        label : str, optional
            Label for the Y axis. The default is ``None``.
        display_units : bool, optional
            Whether to display units. The default is ``True``.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> report = hfss.post.create_report(expressions="dB(S(1,1))")
        >>> report.edit_x_axis(font="Courier", font_size=14, italic=True, color=(0, 128, 0), label="Freq")

        """
        props = [
            "NAME:ChangedProps",
            [
                "NAME:Text Font",
                "Height:=",
                -1 * font_size - 2,
                "Width:=",
                0,
                "Escapement:=",
                0,
                "Orientation:=",
                0,
                "Weight:=",
                700 if bold else 400,
                "Italic:=",
                255 if italic else 0,
                "Underline:=",
                0,
                "StrikeOut:=",
                0,
                "CharSet:=",
                0,
                "OutPrecision:=",
                3,
                "ClipPrecision:=",
                2,
                "Quality:=",
                1,
                "PitchAndFamily:=",
                34,
                "FaceName:=",
                font,
                "R:=",
                color[0],
                "G:=",
                color[1],
                "B:=",
                color[2],
            ],
        ]
        if label:
            props.append(["NAME:Name", "Value:=", label])
        props.append(["NAME:Axis Color", "R:=", color[0], "G:=", color[1], "B:=", color[2]])
        props.append(["NAME:Display Units", "Value:=", display_units])

        return self._change_property("Axis", "AxisX", props)

    @pyaedt_function_handler()
    def edit_x_axis_scaling(
        self,
        linear_scaling: bool = True,
        min_scale: str | float | None = None,
        max_scale: str | float | None = None,
        minor_tick_divs: int = 5,
        min_spacing: str = None,
        units: str = None,
    ) -> bool:
        """Edit the X-axis scaling settings.

        Parameters
        ----------
        linear_scaling : bool, optional
            Whether to use the linear scale. The default is ``True``.
            When ``False``, the log scale is used.
        min_scale : str or float, optional
            Minimum scale value with units. The default is ``None``.
        max_scale : str or float, optional
            Maximum scale value with units. The default is ``None``.
        minor_tick_divs : int, optional
            Minor tick division. The default is ``5``.
        min_spacing : str, optional
            Minimum spacing with units. The default is ``None``.
        units : str, optional
            Units in the plot. The default is ``None``.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        Examples
        --------
        Show the frequency axis from 1 GHz to 5 GHz, with tick labels in MHz.

        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> report = hfss.post.create_report(expressions="dB(S(1,1))")
        >>> report.edit_x_axis_scaling(
        ...     linear_scaling=True, min_scale="1GHz", max_scale="5GHz", minor_tick_divs=10, units="MHz"
        ... )

        """
        if linear_scaling:
            props = ["NAME:ChangedProps", ["NAME:Axis Scaling", "Value:=", "Linear"]]
        else:
            props = ["NAME:ChangedProps", ["NAME:Axis Scaling", "Value:=", "Log"]]
        if min_scale is not None:
            props.append(["NAME:Min", "Value:=", str(min_scale)])
        if max_scale is not None:
            props.append(["NAME:Max", "Value:=", str(max_scale)])
        if minor_tick_divs and linear_scaling:
            props.append(["NAME:Minor Tick Divs", "Value:=", str(minor_tick_divs)])
        if min_spacing:
            props.append(["NAME:Spacing", "Value:=", min_spacing])
        if units:
            props.append((["NAME:Auto Units", "Value:=", False]))
            props.append(["NAME:Units", "Value:=", units])
        return self._change_property("Scaling", "AxisX", props)

    @pyaedt_function_handler()
    def edit_legend(
        self,
        show_solution_name: bool = True,
        show_variation_key: bool = True,
        show_trace_name: bool = True,
        back_color: tuple = (255, 255, 255),
        font_color: tuple = (0, 0, 0),
    ) -> bool:
        """Edit the plot legend.

        Parameters
        ----------
        show_solution_name : bool, optional
            Whether to show the solution name. The default is ``True``.
        show_variation_key : bool, optional
            Whether to show the variation key. The default is ``True``.
        show_trace_name : bool, optional
            Whether to show the trace name. The default is ``True``.
        back_color : tuple, optional
            Background (R, G, B) color. The default is ``(255, 255, 255)``. Each color value
            must be an integer in a range from 0 to 255.
        font_color : tuple, optional
            Legend font (R, G, B) color. The default is ``(0, 0, 0)``. Each color value
            must be an integer in a range from 0 to 255.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> report = hfss.post.create_report(expressions="dB(S(1,1))")
        >>> report.edit_legend(show_solution_name=True, show_variation_key=False, show_trace_name=False)

        """
        props = [
            "NAME:ChangedProps",
            ["NAME:Show Solution Name", "Value:=", show_solution_name],
            ["NAME:Show Variation Key", "Value:=", show_variation_key],
            ["NAME:Show Trace Name", "Value:=", show_trace_name],
            ["NAME:Back Color", "R:=", back_color[0], "G:=", back_color[1], "B:=", back_color[2]],
            ["NAME:Font", "R:=", font_color[0], "G:=", font_color[1], "B:=", font_color[2]],
        ]
        return self._change_property("legend", "legend", props)

    @pyaedt_function_handler()
    def hide_legend(
        self, solution_name: bool = True, trace_name: bool = True, variation_key: bool = True, font_size: int = 1
    ) -> bool:
        """Hide the Legend.

        Parameters
        ----------
        solution_name : bool, optional
            Whether to show or hide the solution name. Default is ``True``.
        trace_name : bool, optional
            Whether to show or hide the trace name. Default is ``True``.
        variation_key : bool, optional
            Whether to show or hide the variations. Default is ``True``.
        font_size : int
            Font size. The default is ``1``.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> report = hfss.post.create_report(expressions="dB(S(1,1))")
        >>> report.hide_legend()

        """
        try:
            oo = self._app.get_oo_object(self._post.oreportsetup, self.plot_name)
            legend = self._app.get_oo_object(oo, "Legend")
            legend.Show_Solution_Name = not solution_name
            legend.Show_Trace_Name = not trace_name
            legend.Show_Variation_Key = not variation_key
            legend.SetPropValue("Font/Height", font_size)
            legend.SetPropValue("Header Row Font/Height", font_size)
            return True
        except Exception:
            self._app.logger.error("Failed to hide legend.")
            return False

    @pyaedt_function_handler()
    def edit_y_axis(
        self,
        name: str = "Y1",
        font: str = "Arial",
        font_size: int = 12,
        italic: bool = False,
        bold: bool = False,
        color: tuple = (0, 0, 0),
        label: str = None,
        display_units: bool = True,
    ) -> bool:
        """Edit the Y-axis settings.

        Parameters
        ----------
        name : str, optional
            Name for the main Y axis. The default is ``"Y1"``.
        font : str, optional
            Font name. The default is ``"Arial"``.
        font_size : int, optional
            Font size. The default is ``12``.
        italic : bool, optional
            Whether to use italic type. The default is ``False``.
        bold : bool, optional
            Whether to use bold type. The default is ``False``.
        color : tuple, optional
            Font (R, G, B) color. The default is ``(0, 0, 0)``. Each color value
            must be an integer in a range from 0 to 255.
        label : str, optional
            Label for the Y axis. The default is ``None``.
        display_units : bool, optional
            Whether to display units. The default is ``True``.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> report = hfss.post.create_report(expressions="dB(S(1,1))")
        >>> report.edit_y_axis(font="Courier", font_size=14, italic=True, color=(0, 128, 0), label="S11 (dB)")

        """
        props = [
            "NAME:ChangedProps",
            [
                "NAME:Text Font",
                "Height:=",
                -1 * font_size - 2,
                "Width:=",
                0,
                "Escapement:=",
                0,
                "Orientation:=",
                0,
                "Weight:=",
                700 if bold else 400,
                "Italic:=",
                255 if italic else 0,
                "Underline:=",
                0,
                "StrikeOut:=",
                0,
                "CharSet:=",
                0,
                "OutPrecision:=",
                3,
                "ClipPrecision:=",
                2,
                "Quality:=",
                1,
                "PitchAndFamily:=",
                34,
                "FaceName:=",
                font,
                "R:=",
                color[0],
                "G:=",
                color[1],
                "B:=",
                color[2],
            ],
        ]
        if label:
            props.append(["NAME:Name", "Value:=", label])
        props.append(["NAME:Axis Color", "R:=", color[0], "G:=", color[1], "B:=", color[2]])
        props.append(["NAME:Display Units", "Value:=", display_units])
        return self._change_property("Axis", "Axis" + name, props)

    @pyaedt_function_handler()
    def edit_y_axis_scaling(
        self,
        name: str = "Y1",
        linear_scaling: bool = True,
        min_scale: str | float | None = None,
        max_scale: str | float | None = None,
        minor_tick_divs: int = 5,
        min_spacing: str = None,
        units: str = None,
    ) -> bool:
        """Edit the Y-axis scaling settings.

        Parameters
        ----------
        axis name : str, optional
            Axis name. The default is ``Y``.
        linear_scaling : bool, optional
            Whether to use the linear scale. The default is ``True``.
            When ``False``, the log scale is used.
        min_scale : str or float, optional
            Minimum scale value with units. The default is ``None``.
        max_scale : str or float, optional
            Maximum scale value with units. The default is ``None``.
        minor_tick_divs : int, optional
            Minor tick division. The default is ``5``.
        min_spacing : str, optional
            Minimum spacing with units. The default is ``None``.
        units : str, optional
            Units in the plot. The default is ``None``.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        Examples
        --------
        Show the S11 axis from -50 dB to 10 dB.

        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> report = hfss.post.create_report(expressions="dB(S(1,1))")
        >>> report.edit_y_axis_scaling(min_scale="-50", max_scale="10", minor_tick_divs=10, min_spacing="5")

        """
        if linear_scaling:
            props = ["NAME:ChangedProps", ["NAME:Axis Scaling", "Value:=", "Linear"]]
        else:
            props = ["NAME:ChangedProps", ["NAME:Axis Scaling", "Value:=", "Log"]]
        if min_scale is not None:
            props.append(["NAME:Min", "Value:=", str(min_scale)])
        if max_scale is not None:
            props.append(["NAME:Max", "Value:=", str(max_scale)])
        if minor_tick_divs and linear_scaling:
            props.append(["NAME:Minor Tick Divs", "Value:=", str(minor_tick_divs)])
        if min_spacing:
            props.append(["NAME:Spacing", "Value:=", min_spacing])
        if units:
            props.append((["NAME:Auto Units", "Value:=", False]))
            props.append(["NAME:Units", "Value:=", units])
        return self._change_property("Scaling", "Axis" + name, props)

    @pyaedt_function_handler()
    def edit_general_settings(
        self,
        background_color: tuple = (255, 255, 255),
        plot_color: tuple = (255, 255, 255),
        enable_y_stripes: bool = True,
        field_width: int = 4,
        precision: int = 4,
        use_scientific_notation: bool = True,
    ) -> bool:
        """Edit general settings for the plot.

        Parameters
        ----------
        background_color : tuple, optional
            Backgoround (R, G, B) color. The default is ``(255, 255, 255)``. Each color value
            must be an integer in a range from 0 to 255.
        plot_color : tuple, optional
            Plot (R, G, B) color. The default is ``(255, 255, 255)``. Each color value
            must be an integer in a range from 0 to 255.
        enable_y_stripes : bool, optional
            Whether to enable Y stripes. The default is ``True``.
        field_width : int, optional
            Field width. The default is ``4``.
        precision : int, optional
            Field precision. The default is ``4``.
        use_scientific_notation : bool, optional
            Whether to enable scientific notation. The default is ``True``.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> report = hfss.post.create_report(expressions="dB(S(1,1))")
        >>> report.edit_general_settings(
        ...     background_color=(128, 255, 255), plot_color=(255, 0, 255), field_width=6, precision=6
        ... )

        """
        if enable_y_stripes is None:
            props = [
                "NAME:ChangedProps",
                ["NAME:Back Color", "R:=", background_color[0], "G:=", background_color[1], "B:=", background_color[2]],
                ["NAME:Plot Area Color", "R:=", plot_color[0], "G:=", plot_color[1], "B:=", plot_color[2]],
                ["NAME:Field Width", "Value:=", str(field_width)],
                ["NAME:Precision", "Value:=", str(precision)],
                ["NAME:Use Scientific Notation", "Value:=", use_scientific_notation],
            ]
        else:
            props = [
                "NAME:ChangedProps",
                ["NAME:Back Color", "R:=", background_color[0], "G:=", background_color[1], "B:=", background_color[2]],
                ["NAME:Plot Area Color", "R:=", plot_color[0], "G:=", plot_color[1], "B:=", plot_color[2]],
                ["NAME:Enable Y Axis Stripes", "Value:=", enable_y_stripes],
                ["NAME:Field Width", "Value:=", str(field_width)],
                ["NAME:Precision", "Value:=", str(precision)],
                ["NAME:Use Scientific Notation", "Value:=", use_scientific_notation],
            ]
        return self._change_property("general", "general", props)

    @pyaedt_function_handler()
    def edit_header(
        self,
        company_name: str = "PyAEDT",
        show_design_name: bool = True,
        font: str = "Arial",
        title_size: int = 12,
        subtitle_size: int = 12,
        italic: bool = False,
        bold: bool = False,
        color: tuple = (0, 0, 0),
    ) -> bool:
        """Edit the plot header.

        Parameters
        ----------
        company_name : str, optional
            Company name. The default is ``PyAEDT``.
        show_design_name : bool, optional
            Whether to show the design name in the plot. The default is ``True``.
        font : str, optional
            Font name. The default is ``"Arial"``.
        title_size : int, optional
            Title font size. The default is ``12``.
        subtitle_size : int, optional
            Subtitle font size. The default is ``12``.
        italic : bool, optional
            Whether to use italic type. The default is ``False``.
        bold : bool, optional
            Whether to use bold type. The default is ``False``.
        color : tuple, optional
            Title (R, G, B) color. The default is ``(0, 0, 0)``.
            Each color value must be an integer in a range from 0 to 255.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> report = hfss.post.create_report(expressions="dB(S(1,1))")
        >>> report.edit_header(company_name="PyAEDT", show_design_name=True, color=(0, 125, 125))

        """
        props = [
            "NAME:ChangedProps",
            [
                "NAME:Title Font",
                "Height:=",
                -1 * title_size - 2,
                "Width:=",
                0,
                "Escapement:=",
                0,
                "Orientation:=",
                0,
                "Weight:=",
                700 if bold else 400,
                "Italic:=",
                255 if italic else 0,
                "Underline:=",
                0,
                "StrikeOut:=",
                0,
                "CharSet:=",
                0,
                "OutPrecision:=",
                3,
                "ClipPrecision:=",
                2,
                "Quality:=",
                1,
                "PitchAndFamily:=",
                34,
                "FaceName:=",
                font,
                "R:=",
                color[0],
                "G:=",
                color[1],
                "B:=",
                color[2],
            ],
            [
                "NAME:Sub Title Font",
                "Height:=",
                -1 * subtitle_size - 2,
                "Width:=",
                0,
                "Escapement:=",
                0,
                "Orientation:=",
                0,
                "Weight:=",
                700 if bold else 400,
                "Italic:=",
                255 if italic else 0,
                "Underline:=",
                0,
                "StrikeOut:=",
                0,
                "CharSet:=",
                0,
                "OutPrecision:=",
                3,
                "ClipPrecision:=",
                2,
                "Quality:=",
                1,
                "PitchAndFamily:=",
                34,
                "FaceName:=",
                font,
                "R:=",
                color[0],
                "G:=",
                color[1],
                "B:=",
                color[2],
            ],
            ["NAME:Company Name", "Value:=", company_name],
            ["NAME:Show Design Name", "Value:=", show_design_name],
        ]
        return self._change_property("Header", "Header", props)

    @pyaedt_function_handler()
    def import_traces(self, input_file: str, plot_name: str) -> bool:
        """Import report data from a file into a specified report.

        Parameters
        ----------
        input_file : str
            Path for the file to import. The extensions supported are ``".csv"``,
            ``".tab"``, ``".dat"``, and ``".rdat"``.
        plot_name : str
            Name of the plot to import the file data into.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        Examples
        --------
        Export the report data to a CSV file, then import it back into the same report as new
        traces. Supported file extensions are ``.csv``, ``.tab``, ``.dat``, and ``.rdat``.

        >>> from pathlib import Path
        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> report = hfss.post.create_report(expressions="dB(S(1,1))")
        >>> csv_file = str(Path(hfss.working_directory) / "s11.csv")
        >>> report.get_solution_data().export_data_to_csv(output=csv_file)
        >>> report.import_traces(input_file=csv_file, plot_name=report.plot_name)

        """
        if not os.path.exists(input_file):
            msg = "File does not exist."
            raise FileExistsError(msg)

        if not plot_name:
            msg = "Plot name can't be None."
            raise ValueError(msg)
        else:
            if plot_name not in self._post.all_report_names:
                msg = "Plot name provided doesn't exists in current report."
                raise ValueError(msg)
            self.plot_name = plot_name

        split_path = os.path.splitext(input_file)
        extension = split_path[1]

        supported_ext = [".csv", ".tab", ".dat", ".rdat"]
        if extension not in supported_ext:
            msg = f"Extension {extension} is not supported. Use one of {', '.join(supported_ext)}"
            raise ValueError(msg)

        try:
            if extension == ".rdat":
                self._post.oreportsetup.ImportReportDataIntoReport(self.plot_name, input_file)
            else:
                self._post.oreportsetup.ImportIntoReport(self.plot_name, input_file)
            return True
        except Exception:
            return False

    @pyaedt_function_handler()
    def delete_traces(self, plot_name: str, traces_list: list) -> bool:
        """Delete an existing trace or traces.

        Parameters
        ----------
        plot_name : str
            Plot name.
        traces_list : list
            List of one or more traces to delete.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        Examples
        --------
        Delete the first trace of a report that shows all S-parameters.

        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> report = hfss.post.create_report(expressions=hfss.get_traces_for_plot(category="S"))
        >>> report.delete_traces(plot_name=report.plot_name, traces_list=[report.expressions[0]])

        """
        if plot_name not in self._post.all_report_names:
            raise ValueError("Plot does not exist in current project.")

        for trace in traces_list:
            if trace not in self._trace_info()[3]:
                raise ValueError("Trace does not exist in the selected plot.")

        props = [f"{plot_name}:=", traces_list]
        try:
            self._post.oreportsetup.DeleteTraces(props)
            # self._initialize_tree_node()
            return True
        except Exception:
            return False

    @pyaedt_function_handler()
    def add_trace_to_report(
        self, traces: list, setup_name: str = None, variations: dict | None = None, context: list | None = None
    ) -> bool:
        """Add a trace to a specific report.

        Parameters
        ----------
        traces : list
            List of traces to add.
        setup_name : str, optional
            Name of the setup. The default is ``None`` which automatically take ``nominal_adaptive`` setup.
            Please make sure to build a setup string in the form of ``"SetupName : SetupSweep"``
            where ``SetupSweep`` is the Sweep name to use in the export or ``LastAdaptive``.
        variations : dict, optional
            Dictionary of variations. The default is ``None``.
        context : list, optional
            List of solution context.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        Examples
        --------
        Add the S21 magnitude in dB to an existing S11 report. When ``setup_name`` and
        ``variations`` are not given, those of the report are used.

        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> report = hfss.post.create_report(expressions="dB(S(1,1))")
        >>> report.add_trace_to_report(traces=["dB(S(2,1))"])

        """
        try:
            self._post.oreportsetup.AddTraces(
                self.plot_name,
                setup_name if setup_name else self.setup,
                context if context else self._context,
                self._convert_dict_to_report_sel(variations if variations else self.variations),
                self._trace_info(traces),
            )
            # self._initialize_tree_node()
            return True
        except Exception:
            return False

    @pyaedt_function_handler()
    def update_trace_in_report(
        self, traces: list, setup_name: str = None, variations: dict | None = None, context: list | None = None
    ) -> bool:
        """Update a trace in a specific report.

        Parameters
        ----------
        traces : list
            List of traces to add.
        setup_name : str, optional
            Name of the setup. The default is ``None``.
        variations : dict, optional
            Dictionary of variations. The default is ``None``.
        context : list, optional
            List of solution context.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        Examples
        --------
        Update the existing traces of a report so they use the setup and variations of the report.

        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> report = hfss.post.create_report(expressions="dB(S(1,1))")
        >>> report.update_trace_in_report(
        ...     traces=report.expressions, setup_name=report.setup, variations=report.variations
        ... )

        """
        expr = copy.deepcopy(self.expressions)
        self.expressions = traces

        try:
            self._post.oreportsetup.UpdateTraces(
                self.plot_name,
                traces,
                setup_name if setup_name else self.setup,
                context if context else self._context,
                self._convert_dict_to_report_sel(variations if variations else self.variations),
                self._trace_info(),
            )
            return True
        except Exception:
            return False
        finally:
            self.expressions = expr

    @pyaedt_function_handler()
    def apply_report_template(self, input_file: str, property_type: str = "Graphical") -> bool:  # pragma: no cover
        """Apply report template.

        .. note::
            This method works in only in graphical mode.

        Parameters
        ----------
        input_file : str
            Path for the file to import. The extension supported is ``".rpt"``.
        property_type : str, optional
            Property types to apply. Options are ``"Graphical"``, ``"Data"``, and ``"All"``.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oModule.ApplyReportTemplate

        Examples
        --------
        Apply the graphical settings (colors, fonts, axes) of a report template saved from AEDT as an
        ``.rpt`` file. The template must come from a report of the same type, here an antenna
        parameters data table of a design with an infinite sphere named ``"3D"``.

        >>> from pathlib import Path
        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> report = hfss.post.reports_by_category.antenna_parameters("db(PeakRealizedGain)", infinite_sphere="3D")
        >>> report.report_type = "Data Table"
        >>> report.create()
        >>> template = str(Path(hfss.working_directory) / "antenna_table_template.rpt")
        >>> report.apply_report_template(input_file=template, property_type="Graphical")


        """
        if not os.path.exists(input_file):  # pragma: no cover
            msg = "File does not exist."
            self._post.logger.error(msg)
            return False

        split_path = os.path.splitext(input_file)
        extension = split_path[1]

        supported_ext = [".rpt"]
        if extension not in supported_ext:  # pragma: no cover
            msg = f"Extension {extension} is not supported."
            self._post.logger.error(msg)
            return False

        if property_type not in ["Graphical", "Data", "All"]:  # pragma: no cover
            msg = "Invalid value for `property_type`. The value must be 'Graphical', 'Data', or 'All'."
            self._post.logger.error(msg)
            return False
        self._post.oreportsetup.ApplyReportTemplate(self.plot_name, input_file, property_type)
        return True

    @pyaedt_function_handler()
    def add_trace_characteristics(self, name: str, arguments: list = None, solution_range: list = None) -> bool:
        """Add a trace characteristic to the plot.

        Parameters
        ----------
        name : str
            Name of the trace characteristic.
        arguments : list, optional
            Arguments if any. The default is ``None``.
        solution_range : list, optional
            Output range. The default is ``None``, in which case
            the full range is used.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        Examples
        --------
        Add the maximum value of each trace to the report legend. Use ``arguments`` for
        characteristics that need input values, such as ``XAtYVal``.

        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> report = hfss.post.create_report(expressions="dB(S(1,1))")
        >>> report.add_trace_characteristics(name="max")

        """
        if not arguments:
            arguments = []
        if not solution_range:
            solution_range = ["Full"]
        self._post.oreportsetup.AddTraceCharacteristics(self.plot_name, name, arguments, solution_range)
        return True

    @pyaedt_function_handler()
    def export_table_to_file(self, plot_name: str, output_file: str, table_type: str = "Marker") -> bool:
        """Export a marker table or a legend (with trace characteristics result) from a report to a file.

        Parameters
        ----------
        plot_name : str
            Plot name.
        output_file : str
            Full path of the outputted file.
            Valid extensions for the output file are: ``.tab``, ``.csv``
        table_type : str
            Valid table types are: ``Marker``, ``DeltaMarker``, ``Legend``.
            Default table_type is ``Marker``.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oModule.ExportTableToFile

        Examples
        --------
        Add the maximum value of each trace to the legend, then export the legend table to a CSV
        file.

        >>> from pathlib import Path
        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> report = hfss.post.create_report(expressions="dB(S(1,1))")
        >>> report.add_trace_characteristics(name="max")
        >>> report.export_table_to_file(
        ...     plot_name=report.plot_name,
        ...     output_file=str(Path(hfss.working_directory) / "legend.csv"),
        ...     table_type="Legend",
        ... )

        """
        plot_names = [plot.plot_name for plot in self._post.plots]
        if plot_name not in plot_names:
            raise AEDTRuntimeError("Please enter a plot name.")
        extension = os.path.splitext(output_file)[1]
        if extension not in [".tab", ".csv"]:
            raise AEDTRuntimeError("Please enter a valid file extension: ``.tab``, ``.csv``.")
        if table_type not in ["Marker", "DeltaMarker", "Legend"]:
            raise AEDTRuntimeError("Please enter a valid file extension: ``Marker``, ``DeltaMarker``, ``Legend``.")
        self._post.oreportsetup.ExportTableToFile(plot_name, output_file, table_type)
        return True

    @staticmethod
    @pyaedt_function_handler()
    def __props_with_default(dict_in, key, default_value=None):
        """Update dictionary value."""
        return dict_in[key] if dict_in.get(key, None) is not None else default_value
