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

from typing import TYPE_CHECKING

from ansys.aedt.core.emit_core.nodes.emit_node import EmitNode
from ansys.aedt.core.generic.general_methods import pyaedt_function_handler
from ansys.aedt.core.internal.checks import min_aedt_version


class ComponentConnection:
    """A connection between two component ports representing a flow of power."""

    def __init__(self, emit_com_module, result_index: int):
        self._emit_com_module = emit_com_module
        self._result_index = result_index

    @pyaedt_function_handler()
    def set_components(self, from_component: str | EmitNode, to_component: str | EmitNode, from_port: str, to_port: str):
        """
        Set the components power is flowing to and from.

        Parameters
        ----------
        from_component : str | EmitNode
            Name of the component power is coming from as a string or an EmitNode object.
        to_component : str | EmitNode
            Name of the component power is going to as a string or an EmitNode object.
        from_port : str
            Name of the port power is coming from.
        to_port : str
            Name of the port power is going to.

        Returns
        -------
        None

        """
        if isinstance(from_component, EmitNode):
            self._from_component = from_component.name
        else:
            self._from_component = from_component

        if isinstance(to_component, EmitNode):
            self._to_component = to_component.name
        else:
            self._to_component = to_component

        #if from_port == "":
            # try to figure out port from connectivity

        self._from_port = from_port
        self._to_port = to_port


    @pyaedt_function_handler()
    def set_from_component(self, component: str | EmitNode = "", port: str = ""):
        """
        Set the component and port power is coming from.

        Parameters
        ----------
        component : str | EmitNode
            Name of the component as a string or an EmitNode object.
        port : str
            Name of the port.

        Returns
        -------
        None

        """
        if isinstance(component, EmitNode):
            self._from_component = component.name
        else:
            self._from_component = component

        self._from_port = port

    @pyaedt_function_handler()
    def set_to_component(self, component: str | EmitNode = "", port: str = ""):
        """
        Set the component and port power is going to.

        Parameters
        ----------
        component : str | EmitNode
            Name of the component as a string or an EmitNode object.
        port : str
            Name of the port.

        Returns
        -------
        None

        """
        if isinstance(component, EmitNode):
            self._to_component = component.name
        else:
            self._to_component = component

        self._to_port = port

    @property
    def from_component(self) -> str:
        """The name of the component the power is coming from.

        """
        return self._from_component.split("-*-")[-1]

    @property
    def to_component(self) -> str:
        """The name of the component the power is going to.

        """
        return self._to_component.split("-*-")[-1]

    @property
    def from_port(self) -> str:
        """The name of the component the power is coming from.

        """
        return self._from_port

    @property
    def to_port(self) -> str:
        """The name of the component the power is going to.

        """
        return self._to_port
