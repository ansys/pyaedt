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

"""The module contains these Primitives classes: `Polyline` and `Primitives`."""

from __future__ import annotations

import sys

if sys.version_info >= (3, 13):
    from warnings import deprecated
else:
    from typing_extensions import deprecated

from contextlib import contextmanager
import copy
import fnmatch
import math
import os
from pathlib import Path
import secrets
import string
import time
from typing import TYPE_CHECKING
import warnings

import ansys.aedt.core
from ansys.aedt.core.application.variables import Variable
from ansys.aedt.core.base import PyAedtBase
from ansys.aedt.core.generic.constants import Axis
from ansys.aedt.core.generic.constants import Plane as PlaneEnum
from ansys.aedt.core.generic.data_handlers import json_to_dict
from ansys.aedt.core.generic.file_utils import _uname
from ansys.aedt.core.generic.file_utils import generate_unique_name
from ansys.aedt.core.generic.general_methods import SetupDict
from ansys.aedt.core.generic.general_methods import clamp
from ansys.aedt.core.generic.general_methods import is_linux
from ansys.aedt.core.generic.general_methods import pyaedt_function_handler
from ansys.aedt.core.generic.general_methods import settings
from ansys.aedt.core.generic.numbers_utils import _units_assignment
from ansys.aedt.core.generic.numbers_utils import decompose_variable_value
from ansys.aedt.core.generic.numbers_utils import is_number
from ansys.aedt.core.generic.quaternion import Quaternion
from ansys.aedt.core.internal.checks import deprecated_doc
from ansys.aedt.core.internal.checks import min_aedt_version
from ansys.aedt.core.internal.errors import AEDTRuntimeError
from ansys.aedt.core.internal.errors import GrpcApiError
from ansys.aedt.core.modeler.cad.components_3d import LayoutComponent
from ansys.aedt.core.modeler.cad.components_3d import NativeComponent
from ansys.aedt.core.modeler.cad.components_3d import NativeComponentPCB
from ansys.aedt.core.modeler.cad.components_3d import UserDefinedComponent
from ansys.aedt.core.modeler.cad.elements_3d import EdgePrimitive
from ansys.aedt.core.modeler.cad.elements_3d import FacePrimitive
from ansys.aedt.core.modeler.cad.elements_3d import Plane
from ansys.aedt.core.modeler.cad.elements_3d import Point
from ansys.aedt.core.modeler.cad.elements_3d import VertexPrimitive
from ansys.aedt.core.modeler.cad.modeler import BaseCoordinateSystem
from ansys.aedt.core.modeler.cad.modeler import CoordinateSystem
from ansys.aedt.core.modeler.cad.modeler import FaceCoordinateSystem
from ansys.aedt.core.modeler.cad.modeler import Lists
from ansys.aedt.core.modeler.cad.modeler import Modeler
from ansys.aedt.core.modeler.cad.modeler import NamedSelections
from ansys.aedt.core.modeler.cad.modeler import ObjectCoordinateSystem
from ansys.aedt.core.modeler.cad.object_3d import Object3d
from ansys.aedt.core.modeler.cad.object_3d import PolylineSegment
from ansys.aedt.core.modeler.cad.polylines import Polyline
from ansys.aedt.core.modeler.geometry_operators import GeometryOperators
from ansys.aedt.core.modules.material_lib import Material

if TYPE_CHECKING:
    from ansys.aedt.core.modules.material_lib import Materials


aedt_wait_time = 0.1
"""Value for AEDT wait time."""


class Objects(dict):
    """AEDT object dictionary.

    Examples
    --------
    >>> from ansys.aedt.core import Hfss
    >>> app = Hfss()
    >>> app.modeler.objects

    """

    def _parse_objs(self) -> None:
        if self.__refreshed:
            return
        with self.__parent._cached_object_types():
            if self.__obj_type == "o":
                object_names = self.__parent.object_names
            elif self.__obj_type == "p":
                object_names = self.__parent.point_names

            if dict.__len__(self) == len(object_names):
                return
            if self.__refreshed is False and dict.__len__(self) != len(object_names):
                self.__refreshed = True
                if self.__obj_type == "o":
                    self.__parent.logger.info("Parsing design objects. This operation can take time")
                    self.__parent.logger.reset_timer()
                    self.__parent._refresh_all_ids_wrapper()
                    self.__parent.add_new_solids()
                    self.__parent.cleanup_solids()
                    self.__parent.logger.info_timer("3D Modeler objects parsed.")
                elif self.__obj_type == "p":
                    self.__parent.add_new_points()
                    self.__parent.cleanup_points()

    def __repr__(self) -> str:
        self._parse_objs()
        return dict.__repr__(self)

    def __len__(self) -> int:
        if self.__refreshed:
            return dict.__len__(self)
        elif self.__obj_type == "o":
            return len(self.__parent.object_names)
        elif self.__obj_type == "p":
            return len(self.__parent.point_names)
        else:
            return 0

    def __delitem__(self, key):
        try:
            name = [i for i, k in self.__parent._object_names_to_ids.items() if k == key or i == key][0]
            key = [k for i, k in self.__parent._object_names_to_ids.items() if k == key or i == key][0]
        except IndexError:
            try:
                dict.__delitem__(self, key)
            except KeyError:
                pass
            return
        try:
            dict.__delitem__(self, key)
        except KeyError:
            pass
        if name:
            try:
                del self.__obj_names[name]
            except KeyError:
                pass
            del self.__parent._object_names_to_ids[name]

    def __contains__(self, item) -> bool:
        if self.__refreshed:
            return True if (item in dict.keys(self) or item in self.__obj_names) else False
        elif isinstance(item, str):
            if self.__obj_type == "o":
                return True if item in self.__parent.object_names else False
            elif self.__obj_type == "p":
                return True if item in self.__parent.point_names else False
            else:
                return False
        self._parse_objs()
        return True if (item in dict.keys(self) or item in self.__obj_names) else False

    def keys(self):
        self._parse_objs()

        return dict.keys(self)

    def values(self):
        self._parse_objs()
        return dict.values(self)

    def items(self):
        self._parse_objs()
        return dict.items(self)

    def __iter__(self):
        self._parse_objs()
        return dict.__iter__(self)

    def __setitem__(self, key, value):
        value = _units_assignment(value)
        dict.__setitem__(self, key, value)
        self.__obj_names[value.name] = value
        if self.__obj_type == "o":
            self.__parent._object_names_to_ids[value.name] = key

    def __getitem__(self, item) -> Object3d:
        if item in dict.keys(self):
            return dict.__getitem__(self, item)
        elif item in self.__obj_names:
            return self.__obj_names[item]
        if self.__obj_type == "o":
            if isinstance(item, int):
                try:
                    id = item
                    name = self.__parent.oeditor.GetObjectNameByID(id)
                    o = self.__parent._create_object(name, id)
                    self.__setitem__(id, o)
                    return o
                except Exception:
                    raise KeyError(item)

            elif isinstance(item, str):
                try:
                    name = item
                    id = self.__parent.oeditor.GetObjectIDByName(name)
                    o = self.__parent._create_object(name, id)
                    self.__setitem__(id, o)
                    return o
                except Exception:
                    raise KeyError(item)

            elif isinstance(item, (Object3d, Polyline)):
                self.__setitem__(item.id, item)
                return item
            else:
                raise TypeError(item)
        self._parse_objs()
        if item in dict.keys(self):
            return dict.__getitem__(self, item)
        elif item in self.__obj_names:
            return self.__obj_names[item]
        raise KeyError(item)

    def __init__(self, parent, obj_type: str = "o", props=None) -> None:
        dict.__init__(self)
        self.__obj_names = {}
        self.__parent = parent
        self.__obj_type = obj_type
        if props:
            for key, value in props.items():
                dict.__setitem__(self, key, value)
                self.__obj_names[value.name] = value
                if self.__obj_type == "o":
                    self.__parent._object_names_to_ids[value.name] = key
        self.__refreshed = False


class GeometryModeler(Modeler, PyAedtBase):
    """Manages the main AEDT Modeler functionalities for geometry-based designs.

    Parameters
    ----------
    app :
        Inherited parent object.
    is3d : bool, optional
        Whether the model is 3D. The default is ``True``.

    Examples
    --------
    >>> from ansys.aedt.core import Hfss
    >>> app = Hfss()
    >>> app.modeler

    """

    _object_types_cached = False
    _object_types_cache_depth = 0

    @pyaedt_function_handler()
    def __getitem__(self, partId) -> Object3d:
        """Get the object ``Object3D`` for a given object ID or object name.

        Parameters
        ----------
        partId : int or str
            Object ID or object name from the 3D modeler.

        Returns
        -------
        :class:`ansys.aedt.core.modeler.cad.object_3d.Object3d`
            Returns ``None`` if the part ID or the object name is not found.

        """
        if isinstance(partId, (Object3d, UserDefinedComponent, Point)):
            return partId

        if partId in self.component_names:
            try:
                return self.components[partId]
            except KeyError:
                pass
        try:
            return self.objects[partId]
        except KeyError:
            pass

        try:
            return self.planes[partId]
        except KeyError:
            pass

        try:
            return self.points[partId]
        except KeyError:
            pass
        if isinstance(partId, int):
            try:
                obj_name = self.oeditor.GetObjectNameByFaceID(partId)
                if obj_name:
                    return FacePrimitive(self.objects[obj_name], partId)
            except (AttributeError, GrpcApiError):  # pragma: no cover
                pass
            try:
                obj_name = self.oeditor.GetObjectNameByEdgeID(partId)
                if obj_name:
                    return EdgePrimitive(self.objects[obj_name], partId)
            except (AttributeError, GrpcApiError):  # pragma: no cover
                pass
        return

    def __init__(self, app, is3d: bool = True) -> None:
        self._app = app
        self._model_data = {}
        Modeler.__init__(self, app)
        self._batch_update_depth = 0
        self._cleanup_pending = False
        self._coordinate_systems = []
        self._user_lists = []
        self._planes = []
        self._is3d = is3d
        self._solids = []
        self._sheets = []
        self._lines = []
        self._points = []
        self._unclassified = []
        self._all_object_names = []
        self._model_units = None
        self._object_names_to_ids = {}
        self._planes = {}
        self.objects = Objects(self, "o")
        self.points = Objects(self, "p")

        self.__components_data = SetupDict()
        self.__components = SetupDict()

        self.refresh()

    @property
    def rescale_model(self) -> bool:
        """Whether to rescale the model to model units.

        Returns
        -------
        bool

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.rescale_model

        """
        return self._app.units.rescale_model

    @rescale_model.setter
    def rescale_model(self, value: bool) -> None:
        self._app.units.rescale_model = value

    class Position:
        """Position.

        Parameters
        ----------
        args : list or int
            Position of the item as either a list of the ``[x, y, z]`` coordinates
            or three separate values. If no or insufficient arguments
            are specified, ``0`` is applied.

        """

        @pyaedt_function_handler()
        def __getitem__(self, item):
            if item == 0:
                return self.X
            elif item == 1:
                return self.Y
            elif item == 2:
                return self.Z
            else:
                raise IndexError

        @pyaedt_function_handler()
        def __setitem__(self, item, value):
            if item == 0:
                self.X = value
            elif item == 1:
                self.Y = value
            elif item == 2:
                self.Z = value

        def __len__(self) -> int:
            return 3

        def __init__(self, *args) -> None:
            if len(args) == 1 and type(args[0]) is list:
                try:
                    self.X = args[0][0]
                except Exception:
                    self.X = 0
                try:
                    self.Y = args[0][1]
                except Exception:
                    self.Y = 0
                try:
                    self.Z = args[0][2]
                except Exception:
                    self.Z = 0
            else:
                try:
                    self.X = args[0]
                except Exception:
                    self.X = 0
                try:
                    self.Y = args[1]
                except Exception:
                    self.Y = 0
                try:
                    self.Z = args[2]
                except Exception:
                    self.Z = 0

    class SweepOptions(PyAedtBase):
        """Manages sweep options.

        Parameters
        ----------
        draftType : str, optional
            Type of the draft. Options are ``"Round"``, ``"Natural"``,
            and ``"Extended"``. The default is ``"Round"``.
        draftAngle : str, optional
            Draft angle with units. The default is ``"0deg"``.
        twistAngle : str, optional
            Twist angle with units. The default is ``"0deg"``.

        """

        @pyaedt_function_handler()
        def __init__(self, draftType: str = "Round", draftAngle: str = "0deg", twistAngle: str = "0deg") -> None:
            self.DraftType = draftType
            self.DraftAngle = draftAngle
            self.TwistAngle = twistAngle

    @property
    def _design_properties(self):
        return self._app.design_properties

    @property
    def _odefinition_manager(self):
        return self._app.odefinition_manager

    @property
    def _omaterial_manager(self):
        return self._app.omaterial_manager

    @property
    def coordinate_systems(self) -> list:
        """Coordinate systems.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.coordinate_systems

        """
        if settings.aedt_version > "2022.2":
            cs_names = [i for i in self.oeditor.GetChildNames("CoordinateSystems") if i != "Global"]
            for cs_name in cs_names:
                props = {}
                local_names = [i.name for i in self._coordinate_systems]
                if cs_name not in local_names:
                    cs_type = self._app.get_oo_property_value(self.oeditor, cs_name, "Type")
                    if cs_type == "Relative":
                        self._coordinate_systems.append(CoordinateSystem(self, props, cs_name))
                    elif cs_type == "Face":
                        self._coordinate_systems.append(FaceCoordinateSystem(self, props, cs_name))
                    elif cs_type == "Object":
                        self._coordinate_systems.append(ObjectCoordinateSystem(self, props, cs_name))
            return self._coordinate_systems
        if not self._coordinate_systems:
            self._coordinate_systems = self._get_coordinates_data()
        return self._coordinate_systems

    @property
    def user_lists(self) -> list:
        """User lists.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.user_lists

        """
        if not self._user_lists:
            self._user_lists = self._get_lists_data()
        return self._user_lists

    @property
    def planes(self) -> list:
        """Planes.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.planes

        """
        if not self._planes:
            self._planes = self._get_planes_data()
        return self._planes

    @property
    def oeditor(self):
        """AEDT ``oEditor`` module.

        References
        ----------
        >>> oEditor = oDesign.SetActiveEditor("3D Modeler")

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.oeditor

        """
        return self._app.oeditor

    @property
    def materials(self) -> Materials:
        """Material library used in the project.

        Returns
        -------
        :class:`ansys.aedt.core.modules.material_lib.Materials`

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.materials

        """
        return self._app.materials

    @property
    def model_units(self) -> str:
        """Model units as a string. For example, ``"mm"``.

        This property allows you to get or set the model units. When setting the model units,
        you can specify whether to rescale the model by adjusting the ``rescale_model`` attribute.

        References
        ----------
        >>> oEditor.GetModelUnits
        >>> oEditor.SetModelUnits

        Examples
        --------
        >>> from ansys.aedt.core import hfss
        >>> hfss = Hfss()
        >>> hfss.modeler.model_units = "cm"
        >>> hfss.modeler.rescale_model = True
        >>> hfss.modeler.model_units = "mm"

        """
        return self._app.units.length

    @model_units.setter
    def model_units(self, units: str) -> None:
        self._app.units.length = units

    @property
    def selections(self) -> list:
        """Selections.

        References
        ----------
        >>> oEditor.GetSelections

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.selections

        """
        return self.oeditor.GetSelections()

    @property
    def obounding_box(self) -> list:
        """Bounding box.

        References
        ----------
        >>> oEditor.GetModelBoundingBox

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.obounding_box

        """
        return self.oeditor.GetModelBoundingBox()

    @property
    def dimension(self) -> str:
        """Dimensions.

        Returns
        -------
        str
            Dimensionality, which is either ``"2D"`` or ``"3D"``.

        References
        ----------
        >>> oDesign.Is2D

        Examples
        --------
        >>> from ansys.aedt.core.modeler.cad.primitives import GeometryModeler
        >>> obj = GeometryModeler()
        >>> obj.dimension

        """
        try:
            if self._odesign.Is2D():
                return "2D"
            else:
                return "3D"
        except Exception:
            if self.design_type == "2D Extractor":
                return "2D"
            else:
                return "3D"

    @property
    def design_type(self) -> str:
        """Design type.

        References
        ----------
        >>> oDesign.GetDesignType

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.design_type

        """
        return self._app.design_type

    @property
    def geometry_mode(self) -> str:
        """Geometry mode.

        References
        ----------
        >>> oDesign.GetGeometryMode

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.geometry_mode

        """
        if "GetGeometryMode" in dir(self._odesign):
            return self._odesign.GetGeometryMode()
        return

    @property
    def solid_bodies(self) -> list:
        """List of object names.

        .. note::
            Non-model objects are also returned.

        Returns
        -------
        list os str
            List of object names with the object name as the key.

        References
        ----------
        >>> oEditor.GetObjectsInGroup

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.solid_bodies

        """
        if self.dimension == "3D":
            objects = self.oeditor.GetObjectsInGroup("Solids")
        else:
            objects = self.oeditor.GetObjectsInGroup("Sheets")
        return list(objects)

    @property
    def _modeler(self):
        return self

    @property
    def solid_objects(self) -> list:
        """List of all solid objects.

        Returns
        -------
        list[:class:`ansys.aedt.core.modeler.cad.object_3d.Object3d`]
            3D object.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.solid_objects

        """
        with self._cached_object_types():
            objects = (self[name] for name in self.solid_names)
            return [obj for obj in objects if obj]

    @property
    def sheet_objects(self) -> list:
        """List of all sheet objects.

        Returns
        -------
        list[:class:`ansys.aedt.core.modeler.cad.object_3d.Object3d`]
            3D object.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.sheet_objects

        """
        self._refresh_sheets()
        return [v for k, v in self.objects_by_name.items() if k in self._sheets]

    @property
    def line_objects(self) -> list:
        """List of all line objects.

        Returns
        -------
        list[:class:`ansys.aedt.core.modeler.cad.object_3d.Object3d`]
            3D object.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.line_objects

        """
        self._refresh_lines()
        return [v for k, v in self.objects_by_name.items() if k in self._lines]

    @property
    def point_objects(self) -> list:
        """List of points objects.

        Returns
        -------
        list[:class:`ansys.aedt.core.modeler.cad.object_3d.Object3d`]
            3D object.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.point_objects

        """
        self._refresh_points()
        return [v for k, v in self.points.items() if k in self._points]

    @property
    def unclassified_objects(self) -> list:
        """List of all unclassified objects.

        Returns
        -------
        list[:class:`ansys.aedt.core.modeler.cad.object_3d.Object3d`]
            3D object.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.unclassified_objects

        """
        self._refresh_unclassified()
        return [v for k, v in self.objects_by_name.items() if k in self._unclassified]

    @property
    def object_list(self) -> list:
        """List of all objects.

        Returns
        -------
        list[:class:`ansys.aedt.core.modeler.cad.object_3d.Object3d`]
            3D object.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.object_list

        """
        with self._cached_object_types():
            self._refresh_object_types()
            point_names = set(self._points)
            return [v for name, v in self.objects_by_name.items() if name is not None and name not in point_names]

    @property
    def solid_names(self) -> list:
        """List of the names of all solid objects.

        Returns
        -------
        list

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.solid_names

        """
        self._refresh_solids()
        return self._solids

    @property
    def sheet_names(self) -> list:
        """List of the names of all sheet objects.

        Returns
        -------
        list

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.sheet_names

        """
        self._refresh_sheets()
        return self._sheets

    @property
    def line_names(self) -> list:
        """List of the names of all line objects.

        Returns
        -------
        list

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.line_names

        """
        self._refresh_lines()
        return self._lines

    @property
    def unclassified_names(self) -> list:
        """List of the names of all unclassified objects.

        Returns
        -------
        list

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.unclassified_names

        """
        self._refresh_unclassified()
        return self._unclassified

    @property
    def object_names(self) -> list:
        """List of the names of all objects.

        Returns
        -------
        list

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.object_names

        """
        self._refresh_object_types()
        excluded = set(self._unclassified).union(self._points)
        return [i for i in self._all_object_names if i not in excluded]

    @property
    def point_names(self) -> list:
        """List of the names of all points.

        Returns
        -------
        list

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.point_names

        """
        self._refresh_points()
        return self._points

    @property
    def components_data(self) -> SetupDict:
        """Get component instance data, including definition and type.

        References
        ----------
        >>> oEditor.Get3DComponentDefinitionNames
        >>> oEditor.Get3DComponentInstanceNames

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> hfss.modeler.components_data

        """
        component_data = SetupDict()
        if "Get3DComponentDefinitionNames" in dir(self.oeditor):
            comp_definitions = list(self.oeditor.Get3DComponentDefinitionNames())
            for comp3d in comp_definitions:
                comp_instances = list(self.oeditor.Get3DComponentInstanceNames(comp3d))
                comp3d_o = self._app.get_oo_object(self.oeditor, comp3d)
                for instance in comp_instances:
                    comp3d_o_methods = dir(comp3d_o)
                    if "EDB_Definition" in comp3d_o_methods:
                        comp3d_type = "layout_component"
                    elif comp3d_o and "Type" in comp3d_o_methods:
                        comp3d_type = comp3d_o.Type
                    else:
                        comp3d_type = "3d_component"
                    component_data[instance] = {"definition": comp3d, "type": comp3d_type}

        if "GetChildTypes" in dir(self.oeditor):
            child_types = self.oeditor.GetChildTypes()
            child_type = next(
                (name for name in ("UserDefinedModels", "UserDefinedModel") if name in child_types),
                None,
            )
            if child_type:
                for udm_instance in self.oeditor.GetChildNames(child_type):
                    component_data[udm_instance] = {"definition": None, "type": "UserDefinedModel"}

        self.__components_data = component_data
        return component_data

    @property
    def component_names(self) -> list:
        """List of the names of all components, 3D Components and user-defined components.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> hfss.modeler.component_names

        """
        return list(self.components_data.keys())

    @property
    @deprecated_doc(version="2.0.0")
    @deprecated("Use `component_names` instead.")
    def user_defined_component_names(self) -> list:
        """List of the names of all components, 3D Components and user-defined components.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> hfss.modeler.user_defined_component_names

        """
        return self.component_names

    @property
    def component_definition_names(self) -> list:
        """List of component definition names.

        Returns
        -------
        list

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> hfss.modeler.component_definition_names

        """
        definitions = (component_data.get("definition") for component_data in self.components_data.values())
        return list(dict.fromkeys(definition for definition in definitions if definition))

    @property
    def component_type_names(self) -> list:
        """List unique component type names in component instance order.

        Returns
        -------
        list

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> hfss.modeler.component_type_names

        """
        types = (component_data.get("type") for component_data in self.components_data.values())
        return list(dict.fromkeys(component_type for component_type in types if component_type))

    @property
    def layout_component_names(self) -> list:
        """List of the names of all Layout component objects.

        Returns
        -------
        list
            Layout component names.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> hfss.modeler.layout_component_names

        """
        return [
            instance_name
            for instance_name, component_data in self.components_data.items()
            if component_data.get("type") == "layout_component"
        ]

    @property
    def component_names_by_definition(self) -> SetupDict:
        """Map component instance names to their definition names.

        Returns
        -------
        SetupDict
            Component instance names as keys and definition names as values.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> hfss.modeler.component_names_by_definition

        """
        component_definitions_by_instance = SetupDict()
        for instance_name, instance_data in self.components_data.items():
            component_definitions_by_instance[instance_name] = instance_data.get("definition")
        return component_definitions_by_instance

    @property
    def component_names_by_type(self) -> SetupDict:
        """Map component instance names to their type names.

        Returns
        -------
        SetupDict
            Component instance names as keys and types names as values.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> hfss.modeler.component_names_by_type

        """
        component_names_by_type = SetupDict()
        for instance_name, instance_data in self.components_data.items():
            component_names_by_type[instance_name] = instance_data.get("type")
        return component_names_by_type

    @property
    def component_types(self) -> SetupDict:
        """Map component type names to their instance names.

        Instances without a type are omitted.

        Returns
        -------
        SetupDict
            Component type names as keys and instance names as values.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> hfss.modeler.component_types

        """
        component_types = SetupDict()
        for instance_name, instance_data in self.components_data.items():
            instance_type = instance_data.get("type")
            if instance_type:
                component_types.setdefault(instance_type, []).append(instance_name)
        return component_types

    @property
    def component_definitions(self) -> SetupDict:
        """Map component definition names to their instance names.

        Instances without a definition are omitted.

        Returns
        -------
        SetupDict
            Component definition names as keys and instance names as values.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> hfss.modeler.component_definitions

        """
        component_definitions = SetupDict()
        for instance_name, instance_data in self.components_data.items():
            instance_definition = instance_data.get("definition")
            if instance_definition:
                component_definitions.setdefault(instance_definition, []).append(instance_name)
        return component_definitions

    def _register_component(self, component: UserDefinedComponent) -> None:
        """Store a newly created component in the local cache."""
        self.__components[component.name] = component

    def _rename_component(self, old_name: str, new_name: str, component: UserDefinedComponent) -> None:
        """Update the cached name of a component."""
        self.__components[new_name] = component
        self.__components.pop(old_name, None)

    def _unregister_component(self, name: str) -> None:
        """Remove a component from the local cache."""
        self.__components.pop(name, None)

    @property
    def components(self) -> SetupDict:
        """Map component instance.

        Returns
        -------
        SetupDict
            Component instances.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> hfss.modeler.components

        """
        for component_name, component_data in self.components_data.items():
            if component_name not in self.__components:
                component_definition = component_data.get("definition", None)
                component_type = component_data.get("type", None)
                if component_type == "PCB":
                    self.__components[component_name] = NativeComponentPCB(app=self._app, name=component_name, props={})
                elif component_type not in ["3d_component", "layout_component"] and component_definition:
                    self.__components[component_name] = NativeComponent(
                        app=self._app,
                        name=component_name,
                        props={},
                    )
                elif component_type == "layout_component":
                    self.__components[component_name] = LayoutComponent(app=self._app, name=component_name, props={})
                else:
                    self.__components[component_name] = UserDefinedComponent(
                        app=self._app,
                        name=component_name,
                        props={},
                    )

        # If component is deleted, these lines will refresh the dictionary
        current_components = self.component_names
        for comp in list(self.__components.keys()):
            if comp not in current_components:
                del self.__components[comp]

        return self.__components

    @property
    @deprecated_doc(version="2.0.0")
    @deprecated("Use `components` instead.")
    def user_defined_components(self) -> SetupDict:
        """Map component instance.

        Returns
        -------
        SetupDict
            Component instances.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> hfss.modeler.user_defined_components

        """
        return self.components

    @property
    def native_components(self) -> SetupDict:
        """Map native component instances.

        Returns
        -------
        SetupDict
            Component instances.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> hfss.modeler.native_components

        """
        native_components = SetupDict()
        component_types = self.component_types
        for comp_type, comp_names in component_types.items():
            if comp_type != "3d_component":
                for comp_name in comp_names:
                    native_components[comp_name] = self.components[comp_name]
        return native_components

    @property
    def native_component_names(self) -> list:
        """Map native component instance names.

        Returns
        -------
        list
            Component instance names.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> hfss.modeler.native_component_names

        """
        return list(self.native_components.keys())

    @property
    def groups(self):
        """List of available groups.

        Returns
        -------
        list
            Groups.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.groups

        """
        groups = list(self.oeditor.GetChildNames("Groups"))
        if not groups:  # pragma: no cover
            groups = ["Model"]
        return groups

    @property
    def _oproject(self):
        """Project."""
        return self._app.oproject

    @property
    def _odesign(self):
        """Design."""
        return self._app._odesign

    @property
    def _materials(self):
        """Material Manager that is used to manage materials in the project.

        Returns
        -------
        :class:`ansys.aedt.core.modules.material_lib.Materials`
            Material Manager that is used to manage materials in the project.
        """
        return self._app.materials

    @property
    def defaultmaterial(self) -> Material:
        """Default material.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.defaultmaterial

        """
        return self._app._design_type.default_material

    @property
    def logger(self):
        """Logger.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.logger

        """
        return self._app.logger

    @property
    def version(self) -> str:
        """Version.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.version

        """
        return self._app._aedt_version

    @property
    def model_objects(self) -> list:
        """List of the names of all model objects.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.model_objects

        """
        return self._get_model_objects(model=True)

    @property
    def non_model_objects(self) -> list:
        """List of objects of all non-model objects.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.non_model_objects

        """
        return list(self.oeditor.GetObjectsInGroup("Non Model"))

    @property
    def model_consistency_report(self) -> dict:
        """Summary of detected inconsistencies between the AEDT modeler and PyAEDT structures.

        Returns
        -------
        dict

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.model_consistency_report

        """
        obj_names = self.object_names
        missing = []
        for name in obj_names:
            if name not in self._object_names_to_ids:
                missing.append(name)
        non_existent = []
        for name in self._object_names_to_ids:
            if name not in obj_names and name not in self.unclassified_names:
                non_existent.append(name)
        report = {"Missing Objects": missing, "Non-Existent Objects": non_existent}
        return report

    @property
    def objects_by_name(self) -> dict[str, Object3d]:
        """Object dictionary organized by name.

        Returns
        -------
        dict

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.objects_by_name

        """
        obj_dict = {}
        for _, v in self.objects.items():
            obj_dict[v._m_name] = v
        return obj_dict

    @pyaedt_function_handler()
    def refresh(self) -> None:
        """Refresh this object.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.refresh()

        """
        self._solids = []
        self._sheets = []
        self._lines = []
        self._points = []
        self._unclassified = []
        self._all_object_names = []
        self._object_names_to_ids = {}
        self.objects = Objects(self, "o")

        self._refresh_object_types()
        if not settings.objects_lazy_load:
            self._refresh_all_ids_wrapper()
            self.refresh_all_ids()

    @pyaedt_function_handler()
    def _get_commands(self, name: str):
        try:
            return self._app.get_oo_name(self.oeditor, name)
        except Exception:
            return []

    @pyaedt_function_handler()
    def _create_point(self, name: str):
        point = Point(self, name)
        self.refresh_all_ids()

        return point

    @pyaedt_function_handler()
    def _refresh_all_ids_wrapper(self):
        if settings.aedt_version >= "2023.2":
            return self._refresh_all_ids_from_data_model()
        else:
            return self._refresh_all_ids_from_aedt_file()

    @pyaedt_function_handler()
    def _refresh_all_ids_from_data_model(self):
        self._app.logger.info("Refreshing bodies from Object Info")
        self._app.logger.reset_timer()
        import json

        dm = self.oeditor.GetAllObjectInfo(self.object_names)
        dm = json.loads(dm)

        for attribs in dm:
            pid = int(attribs["id"])
            o = self._create_object(name=attribs["Name"], pid=pid, use_cached=True, is_polyline=False)

            o._part_coordinate_system = attribs.get("Orientation", None)

            model_value = attribs.get("Model", None)
            o._model = True if model_value in ["true", True, "True"] else False if model_value else None

            wireframe_value = attribs.get("Display Wireframe", None)
            o._wireframe = (
                True if wireframe_value in ["true", True, "True"] else False if wireframe_value else None
            )  # pragma: no cover

            o._m_groupName = attribs.get("Group", None)

            color_value = attribs.get("Color", None)
            if color_value is not None:
                RGBint = int(color_value)
                b = RGBint & 255
                g = (RGBint >> 8) & 255
                r = (RGBint >> 16) & 255
                o._color = (r, g, b)
            else:
                o._color = None

            o._material_name = attribs.get("Material", None)
            if o._material_name:
                o._material_name = o._material_name[1:-1]
            o._surface_material = attribs.get("Surface Material", None)
            o._solve_inside = True if attribs.get("Solve Inside", False) in ["true", True, "True"] else False
            o._is_updated = True
            o._transparency = float(attribs.get("Transparent", 0.0))
        self._app.logger.info_timer("Bodies Info Refreshed")
        return len(self.objects)

    @pyaedt_function_handler()
    def _refresh_all_ids_from_aedt_file(self):
        self._app.logger.info("Refreshing objects from AEDT file")

        dp = copy.deepcopy(self._app.design_properties)
        if not dp or "ModelSetup" not in dp:
            return False

        try:
            groups = dp["ModelSetup"]["GeometryCore"]["GeometryOperations"]["Groups"]["Group"]
        except KeyError:
            groups = []
        if not isinstance(groups, list):
            groups = [groups]
        try:
            dp["ModelSetup"]["GeometryCore"]["GeometryOperations"]["ToplevelParts"]["GeometryPart"]
        except KeyError:
            return 0

        for el in dp["ModelSetup"]["GeometryCore"]["GeometryOperations"]["ToplevelParts"]["GeometryPart"]:
            if isinstance(el, dict):
                attribs = el["Attributes"]
                operations = el.get("Operations", None)
            else:
                attribs = dp["ModelSetup"]["GeometryCore"]["GeometryOperations"]["ToplevelParts"]["GeometryPart"][
                    "Attributes"
                ]
                operations = dp["ModelSetup"]["GeometryCore"]["GeometryOperations"]["ToplevelParts"]["GeometryPart"][
                    "Operations"
                ]
            if attribs["Name"] in self._all_object_names:
                pid = 0

                if operations and isinstance(operations.get("Operation", None), dict):
                    try:
                        pid = operations["Operation"]["ParentPartID"]
                    except Exception as e:  # pragma: no cover
                        self.logger.debug(e)
                elif operations and isinstance(operations.get("Operation", None), list):
                    try:
                        pid = operations["Operation"][0]["ParentPartID"]
                    except Exception as e:
                        self.logger.debug(e)

                is_polyline = False
                if operations and "PolylineParameters" in operations.get("Operation", {}):
                    is_polyline = True

                o = self._create_object(name=attribs["Name"], pid=pid, use_cached=True, is_polyline=is_polyline)
                o._part_coordinate_system = attribs["PartCoordinateSystem"]
                if "NonModel" in attribs["Flags"]:
                    o._model = False
                else:
                    o._model = True
                if "Wireframe" in attribs["Flags"]:
                    o._wireframe = True
                else:
                    o._wireframe = False
                groupname = ""
                for group in groups:
                    if attribs["GroupId"] == group["GroupID"]:
                        groupname = group["Attributes"]["Name"]

                o._m_groupName = groupname
                try:
                    o._color = tuple(int(x) for x in attribs["Color"][1:-1].split(" "))
                except Exception:
                    o._color = None
                o._surface_material = attribs.get("SurfaceMaterialValue", None)
                if o._surface_material:
                    o._surface_material = o._surface_material[1:-1].lower()
                if "MaterialValue" in attribs:
                    o._material_name = attribs["MaterialValue"][1:-1].lower()

                o._is_updated = True
        return len(self.objects)

    @pyaedt_function_handler()
    def cleanup_objects(self) -> None:
        """Clean up objects that no longer exist in the modeler because they were removed by previous operations.

        This method also updates object IDs that may have changed via
        a modeler operation such as :func:`ansys.aedt.core.modeler.Model3D.Modeler3D.unite`
        or :func:`ansys.aedt.core.modeler.Model2D.Modeler2D.unite`.

        Returns
        -------
        dict
           Dictionary of updated object IDs.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.cleanup_objects()

        """
        if self._batch_update_depth > 0:
            self._cleanup_pending = True
            return

        self._cleanup_objects_now()

    def _cleanup_objects_now(self) -> None:
        """Synchronize object and point collections with the current AEDT geometry."""
        with self._cached_object_types():
            self.cleanup_solids()
            self.cleanup_points()

    @pyaedt_function_handler()
    def cleanup_solids(self) -> None:
        """Clean up solids that no longer exist in the modeler because
        they were removed by previous operations.

        This method also updates object IDs that may have changed via
        a modeler operation such as :func:`ansys.aedt.core.modeler.Model3D.Modeler3D.unite`
        or :func:`ansys.aedt.core.modeler.Model2D.Modeler2D.unite`.

        Returns
        -------
        dict
           Dictionary of updated object IDs.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.cleanup_solids()

        """
        new_object_dict = {}
        with self._cached_object_types():
            all_objects = self.object_names
            all_unclassified = self._unclassified
            all_objs = set(all_objects + all_unclassified)
            if all_objs != set(self._object_names_to_ids.keys()):
                for old_id, obj in self.objects.items():
                    if obj.name in all_objs:
                        # Check if ID can change in boolean operations
                        # updated_id = obj.id  # By calling the object property we get the new id
                        new_object_dict[old_id] = obj
                self._object_names_to_ids = {}
                self.objects = Objects(self, "o", new_object_dict)

    @pyaedt_function_handler()
    def cleanup_points(self) -> None:
        """Clean up points that no longer exist in the modeler because they were removed by previous operations.

        This method also updates object IDs that may have changed via
        a modeler operation such as :func:`ansys.aedt.core.modeler.Model3D.Modeler3D.unite`
        or :func:`ansys.aedt.core.modeler.Model2D.Modeler2D.unite`.

        Returns
        -------
        dict
           Dictionary of updated object IDs.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.cleanup_points()

        """
        new_points_dict = {}
        with self._cached_object_types():
            for old_id, obj in self.points.items():
                if obj.name in self._points:
                    new_points_dict[obj.name] = obj

        self.points = Objects(self, "p", new_points_dict)

    @pyaedt_function_handler()
    def find_new_objects(self) -> list:
        """Find any new objects in the modeler that were created by previous operations.

        Returns
        -------
        dict
            Dictionary of new objects.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.find_new_objects()

        """
        new_objects = []
        for obj_name in self.object_names:
            if obj_name not in self._object_names_to_ids:
                new_objects.append(obj_name)
        return new_objects

    @pyaedt_function_handler()
    def add_new_objects(self) -> list:
        """Add objects that have been created in the modeler by previous operations.

        Returns
        -------
        list
            List of added objects.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.add_new_objects()

        """
        added_objects = []
        added_objects = self.add_new_solids()
        added_objects += self.add_new_points()
        return added_objects

    @pyaedt_function_handler()
    def add_new_solids(self) -> list:
        """Add objects that have been created in the modeler by previous operations.

        Returns
        -------
        list
            List of added objects.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.add_new_solids()

        """
        added_objects = []
        objs = self._app.get_oo_name(self.oeditor)
        for obj_name in objs:
            if obj_name not in self._object_names_to_ids:
                try:
                    pid = self.oeditor.GetObjectIDByName(obj_name)
                except Exception:
                    pid = 0
                self._create_object(obj_name, pid=pid, use_cached=True)
                self._object_names_to_ids[obj_name] = pid
                added_objects.append(obj_name)

        return added_objects

    @pyaedt_function_handler()
    def add_new_points(self) -> list:
        """Add objects that have been created in the modeler by previous operations.

        Returns
        -------
        list
            List of added objects.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.add_new_points()

        """
        added_objects = []
        for obj_name in self.point_names:
            if obj_name not in self.points.keys():
                self._create_object(obj_name, pid=0, use_cached=True)
                added_objects.append(obj_name)
        return added_objects

    # TODO: Eliminate this - check about import_3d_cad
    # Should no longer be a problem
    @pyaedt_function_handler()
    def refresh_all_ids(self) -> int:
        """Refresh all IDs.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.refresh_all_ids()

        """
        self.add_new_solids()
        self.add_new_points()
        self.cleanup_objects()

        return len(self.objects)

    @pyaedt_function_handler()
    def get_objects_by_material(self, material: str | None = None) -> list:
        """Get a list of objects either of a specified material or classified by material.

        Parameters
        ----------
        material : str
            Name of the material. The default is ``None``.

        Returns
        -------
        list of class:`ansys.aedt.core.modeler.cad.object_3d.Object3d`
            If a material name is not provided, the method returns
            a list of dictionaries where keys are material names
            of conductors, dielectrics, gases, and liquids respectively
            in the design and values are objects assigned to these materials.
            If a material name is provided, the method returns a list
            of objects assigned to the material.

        References
        ----------
        >>> oEditor.GetObjectsByMaterial

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.get_objects_by_material(material="copper")

        """
        obj_lst = []
        if material is not None:
            material_lower = material.lower()
            modeler_oo = None
            for obj in self.object_list:
                if not obj:
                    continue
                material_name = obj.material_name
                if ("[" in material_name or "(" in material_name) and obj.object_type == "Solid":
                    if modeler_oo is None:
                        modeler_oo = self._app.odesign.GetChildObject("3D Modeler")
                    found_material = modeler_oo.GetChildObject(obj.name).GetPropEvaluatedValue("Material").lower()
                    if found_material == material_lower:
                        obj_lst.append(obj)
                elif material_name.lower() == material_lower:
                    obj_lst.append(obj)
        else:
            obj_lst = [
                self._get_object_dict_by_material(self.materials.conductors),
                self._get_object_dict_by_material(self.materials.dielectrics),
                self._get_object_dict_by_material(self.materials.gases),
                self._get_object_dict_by_material(self.materials.liquids),
            ]
        return obj_lst

    @pyaedt_function_handler()
    @min_aedt_version("2026.1")
    def create_named_selection(self, name: str, assignment: list[str | int]) -> NamedSelections | None:
        """Create a new named selection given objects or face ids.

        Method valid from AEDT 2026.1.

        Parameters
        ----------
        name : str
            Name of the named selection.
        assignment : list of str or int
            List of object names or face ids to include in the named selection.

        Returns
        -------
        :class:`ansys.aedt.core.modeler.Modeler.NamedSelections` or bool

        Examples
        --------
        >>> from ansys.aedt.core import Maxwell3d
        >>> aedt_app = Maxwell3d(version="2026.1")
        >>> box1 = aedt_app.modeler.create_box([0, 0, 0], [1, 2, 3], name="box1")
        >>> box2 = aedt_app.modeler.create_box([10, 10, 10], [1, 2, 3], name="box2")
        >>> sel = aedt_app.modeler.create_named_selection(name="test", assignment=aedt_app.modeler.object_names)

        References
        ----------
        >>> oEditor.CreateNamedSelection
        """
        assignment = list(self.convert_to_selections(assignment, True))

        all_str_list = all(isinstance(obj, str) for obj in assignment)
        all_id_list = all(isinstance(obj, int) and not isinstance(obj, bool) for obj in assignment)

        if all_str_list:
            selection_type = "Object"
        elif all_id_list:
            selection_type = "Face"

        user_list = NamedSelections(self)
        result = user_list.create(assignment=assignment, name=name, entity_type=selection_type)
        if result:
            return user_list
        return False

    @pyaedt_function_handler()
    @min_aedt_version("2026.1")
    def get_named_selection_objects(self, name: str) -> list:
        """Objects in named selection.

        Method valid from AEDT 2026.1.

        Parameters
        ----------
        name : str
            Name of the named selection.

        Returns
        -------
        list
            List of objects contained in the named selection.

        Reference
        ---------
        >>> oEditor.GetEntityIDsContainedByNamedSelection
        """
        try:
            ns_id = self.oeditor.GetNamedSelectionIDByName(name)
        except Exception:
            raise AEDTRuntimeError("Named selection does not exist.")

        entity_ids = self.oeditor.GetEntityIDsContainedByNamedSelection(name)

        if (ns := next((n for n in self.user_lists if n.props.get("ID") == ns_id), None)) and ns.props.get(
            "Type"
        ) == "Object":
            return [self.objects[int(entity_id)] for entity_id in entity_ids]

        return [int(entity_id) for entity_id in entity_ids]

    @pyaedt_function_handler()
    @min_aedt_version("2027.1")
    def get_named_selections(self) -> list[str]:
        """Get the names of all named selections in the design.

        Method valid from AEDT 2027.1.

        Returns
        -------
        list of str
            Names of the named selections. The list is empty if the design has no named selections.

        References
        ----------
        >>> oEditor.GetAllNamedSelections

        Examples
        --------
        >>> from ansys.aedt.core import Maxwell3d
        >>> aedt_app = Maxwell3d(version="2027.1")
        >>> box1 = aedt_app.modeler.create_box([0, 0, 0], [1, 2, 3], name="box1")
        >>> box2 = aedt_app.modeler.create_box([10, 10, 10], [1, 2, 3], name="box2")
        >>> ns1 = aedt_app.modeler.create_named_selection(name="selection_1", assignment=[box1.name])
        >>> ns2 = aedt_app.modeler.create_named_selection(name="selection_2", assignment=[box2.name])
        >>> aedt_app.modeler.get_named_selections()
        ['selection_1', 'selection_2']
        """
        return self.oeditor.GetAllNamedSelections()

    @pyaedt_function_handler()
    def _get_coordinates_data(self):  # pragma: no cover
        coord = []
        id2name = {1: "Global"}
        name2refid = {}
        dp = self._design_properties
        if dp and "ModelSetup" in dp:
            # Copy only the data handed to coordinate system objects instead of the whole design properties.
            cs = copy.deepcopy(dp["ModelSetup"]["GeometryCore"]["GeometryOperations"]["CoordinateSystems"])
            for ds in cs:
                try:
                    if isinstance(cs[ds], dict):
                        if cs[ds]["OperationType"] == "CreateRelativeCoordinateSystem":
                            props = cs[ds]["RelativeCSParameters"]
                            name = cs[ds]["Attributes"]["Name"]
                            cs_id = cs[ds]["ID"]
                            id2name[cs_id] = name
                            name2refid[name] = cs[ds]["ReferenceCoordSystemID"]
                            coord.append(CoordinateSystem(self, props, name))
                            if "ZXZ" in props["Mode"]:
                                coord[-1].mode = "zxz"
                            elif "ZYZ" in props["Mode"]:
                                coord[-1].mode = "zyz"
                            else:
                                coord[-1].mode = "axis"
                        elif cs[ds]["OperationType"] == "CreateFaceCoordinateSystem":
                            name = cs[ds]["Attributes"]["Name"]
                            cs_id = cs[ds]["ID"]
                            id2name[cs_id] = name
                            op_id = cs[ds]["PlaceHolderOperationID"]
                            geometry_part = dp["ModelSetup"]["GeometryCore"]["GeometryOperations"]["ToplevelParts"][
                                "GeometryPart"
                            ]
                            if isinstance(geometry_part, dict):
                                op = geometry_part["Operations"]["FaceCSHolderOperation"]
                                if isinstance(op, dict):
                                    if op["ID"] == op_id:
                                        props = copy.deepcopy(op["FaceCSParameters"])
                                        coord.append(FaceCoordinateSystem(self, props, name))
                                elif isinstance(op, list):
                                    for iop in op:
                                        if iop["ID"] == op_id:
                                            props = copy.deepcopy(iop["FaceCSParameters"])
                                            coord.append(FaceCoordinateSystem(self, props, name))
                                            break
                            elif isinstance(geometry_part, list):
                                for gp in geometry_part:
                                    op = gp["Operations"]["FaceCSHolderOperation"]
                                    if isinstance(op, dict):
                                        if op["ID"] == op_id:
                                            props = copy.deepcopy(op["FaceCSParameters"])
                                            coord.append(FaceCoordinateSystem(self, props, name))
                                    elif isinstance(op, list):
                                        for iop in op:
                                            if iop["ID"] == op_id:
                                                props = copy.deepcopy(iop["FaceCSParameters"])
                                                coord.append(FaceCoordinateSystem(self, props, name))
                                                break
                    elif isinstance(cs[ds], list):
                        for el in cs[ds]:
                            if el["OperationType"] == "CreateRelativeCoordinateSystem":
                                props = el["RelativeCSParameters"]
                                name = el["Attributes"]["Name"]
                                cs_id = el["ID"]
                                id2name[cs_id] = name
                                name2refid[name] = el["ReferenceCoordSystemID"]
                                coord.append(CoordinateSystem(self, props, name))
                                if "ZXZ" in props["Mode"]:
                                    coord[-1].mode = "zxz"
                                elif "ZYZ" in props["Mode"]:
                                    coord[-1].mode = "zyz"
                                else:
                                    coord[-1].mode = "axis"
                            elif el["OperationType"] == "CreateFaceCoordinateSystem":
                                name = el["Attributes"]["Name"]
                                cs_id = el["ID"]
                                id2name[cs_id] = name
                                op_id = el["PlaceHolderOperationID"]
                                geometry_part = dp["ModelSetup"]["GeometryCore"]["GeometryOperations"]["ToplevelParts"][
                                    "GeometryPart"
                                ]
                                if isinstance(geometry_part, dict):
                                    op = geometry_part["Operations"]["FaceCSHolderOperation"]
                                    if isinstance(op, dict):
                                        if op["ID"] == op_id:
                                            props = copy.deepcopy(op["FaceCSParameters"])
                                            coord.append(FaceCoordinateSystem(self, props, name))
                                    elif isinstance(op, list):
                                        for iop in op:
                                            if iop["ID"] == op_id:
                                                props = copy.deepcopy(iop["FaceCSParameters"])
                                                coord.append(FaceCoordinateSystem(self, props, name))
                                                break
                                elif isinstance(geometry_part, list):
                                    for gp in geometry_part:
                                        try:
                                            op = gp["Operations"]["FaceCSHolderOperation"]
                                        except KeyError:
                                            continue
                                        if isinstance(op, dict):
                                            if op["ID"] == op_id:
                                                props = copy.deepcopy(op["FaceCSParameters"])
                                                coord.append(FaceCoordinateSystem(self, props, name))
                                        elif isinstance(op, list):
                                            for iop in op:
                                                if iop["ID"] == op_id:
                                                    props = copy.deepcopy(iop["FaceCSParameters"])
                                                    coord.append(FaceCoordinateSystem(self, props, name))
                                                    break
                except Exception as e:
                    self.logger.debug(e)
            for cs in coord:
                if isinstance(cs, CoordinateSystem):
                    try:
                        cs._ref_cs = id2name[name2refid[cs.name]]
                    except Exception as e:
                        self.logger.debug(e)
        coord.reverse()
        return coord

    def _get_lists_data(self):  # pragma: no cover
        """Retrieve user object list data.

        Returns
        -------
        [Dict with List information]
        """
        design_lists = []
        dp = self._design_properties
        if dp and dp.get("ModelSetup", None):
            key1 = "GeometryOperations"
            key2 = "GeometryEntityLists"
            key3 = "GeometryEntityListOperation"
            try:
                entity_list = dp["ModelSetup"]["GeometryCore"][key1][key2]
                if entity_list:
                    geom_entry = copy.deepcopy(entity_list[key3])
                    if isinstance(geom_entry, dict):
                        geom_entry = [geom_entry]
                    for data in geom_entry:
                        props = {}
                        name = data["Attributes"]["Name"]
                        props["ID"] = data["ID"]
                        props["Type"] = data["GeometryEntityListParameters"]["EntityType"]
                        if props["Type"] == "Object":
                            name_list = []
                            for element in data["GeometryEntityListParameters"]["EntityList"]:
                                element_name = self.oeditor.GetObjectNameByID(int(element))
                                name_list.append(element_name)
                            props["List"] = name_list
                        else:
                            props["List"] = data["GeometryEntityListParameters"]["EntityList"]
                        if self._app._aedt_version >= "2026.1":
                            design_lists.append(NamedSelections(self, props, name))
                        else:
                            design_lists.append(Lists(self, props, name))
            except Exception:
                self.logger.info("Lists were not retrieved from AEDT file")
        return design_lists

    def _get_planes_data(self):
        """Get the plane's data.

        Returns
        -------
        [Dict with List information]
        """
        try:
            return {
                plane_name: self._app.get_oo_object(self.oeditor, plane_name)
                for plane_name in self.oeditor.GetChildNames("Planes")
            }
        except TypeError:
            return {}

    def __get__(self, instance, owner):
        self._app = instance
        return self

    @pyaedt_function_handler()
    def fit_all(self) -> None:
        """Fit all.

        References
        ----------
        >>> oEditor.FitAll

        Examples
        --------
        >>> from ansys.aedt.core import hfss
        >>> hfss = Hfss()
        >>> point_object = hfss.modeler.fit_all

        """
        self.oeditor.FitAll()

    @pyaedt_function_handler()
    def _find_perpendicular_points(self, face):
        if isinstance(face, str):
            vertices = [i.position for i in self[face].vertices]
        else:
            vertices = []
            for vertex in list(self.oeditor.GetVertexIDsFromFace(face)):
                vertices.append([float(i) for i in list(self.oeditor.GetVertexPosition(vertex))])
        if len(vertices) < 3:
            raise RuntimeError("Automatic A-B assignment requires more than 2 vertices.")

        origin = vertices[0]
        a_end = []
        b_end = []
        tol = 1e-10
        for v in vertices[1:]:
            edge1 = GeometryOperators.v_points(origin, v)
            for v2 in vertices[1:]:
                if v2 != v:
                    edge2 = GeometryOperators.v_points(origin, v2)
                    if abs(GeometryOperators.v_dot(edge1, edge2)) < tol:
                        a_end = v
                        b_end = v2
                        break
            if a_end:
                break
        if not a_end:
            a_end = vertices[1]
            b_end = vertices[2]
            return False, (origin, a_end, b_end)
        return True, (origin, a_end, b_end)

    @pyaedt_function_handler()
    def cover_lines(self, assignment: str | int) -> bool:
        """Cover closed lines and transform them to a sheet.

        Parameters
        ----------
        assignment : str, int
            Polyline object to cover.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oEditor.CoverLines

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.cover_lines(assignment="Polyline1")

        """
        obj_to_cover = self.convert_to_selections(assignment, False)
        self.oeditor.CoverLines(["NAME:Selections", "Selections:=", obj_to_cover, "NewPartsModelFlag:=", "Model"])
        return True

    @pyaedt_function_handler()
    def cover_faces(self, assignment: str | int) -> bool:
        """Cover a face.

        Parameters
        ----------
        assignment : str, int
            Sheet object to cover.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oEditor.CoverLines

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.cover_faces(assignment="Sheet1")

        """
        obj_to_cover = self.convert_to_selections(assignment, False)
        self.oeditor.CoverSurfaces(["NAME:Selections", "Selections:=", obj_to_cover, "NewPartsModelFlag:=", "Model"])
        return True

    @pyaedt_function_handler()
    def uncover_faces(self, assignment: list) -> bool:
        """Uncover faces.

        Parameters
        ----------
        assignment : list
            Sheet objects to uncover.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oEditor.UncoverFaces

        Examples
        --------
        >>> from ansys.aedt.core import Maxwell3d
        >>> app = Maxwell3d()
        >>> circle_1 = app.modeler.create_circle(orientation=0, origin=[0, 0, 0], radius=3, name="Circle1")
        >>> box_1 = app.modeler.create_box(origin=[-13.9, 0, 0], sizes=[27.8, -40, 25.4], name="Box1")
        >>> app.modeler.uncover_faces([circle_1.faces[0], [box_1.faces[0], box_1.faces[2]]])

        """
        faces = {}
        flat_assignment = []

        # create a flat list from assignment
        for item in assignment:
            if isinstance(item, list):
                flat_assignment.extend(item)
            else:
                flat_assignment.append(item)

        # loop through each item in the flattened list and create a dictionary
        # associating object names to the face ids of faces to be uncovered
        for fid in flat_assignment:
            face_id = int(self.convert_to_selections(fid, False))
            if fid.name not in faces.keys():
                faces[fid.name] = [face_id]
            elif fid.name in faces.keys():
                faces[fid.name].append(face_id)

        # create variables used in the native api in the right format
        # for selections a concatenated string and for faces_to_uncover a list of int
        selections = ", ".join(str(x) for x in faces.keys())
        faces_to_uncover = []
        for key in faces.keys():
            faces_to_uncover.append(["NAME:UncoverFacesParameters", "FacesToUncover:=", faces[key]])
        # call native api to uncover assigned faces
        self.oeditor.UncoverFaces(
            ["NAME:Selections", "Selections:=", selections, "NewPartsModelFlag:=", "Model"],
            ["NAME:Parameters", *faces_to_uncover],
        )

        return True

    @pyaedt_function_handler()
    def create_coordinate_system(
        self,
        origin: list | None = None,
        reference_cs: str = "Global",
        name: str | None = None,
        mode: str = "axis",
        view: str = "iso",
        x_pointing: list | None = None,
        y_pointing: list | None = None,
        psi: int = 0,
        theta: int = 0,
        phi: int = 0,
        u: list | None = None,
    ) -> "CoordinateSystem":
        """Create a coordinate system.

        Parameters
        ----------
        origin : list, optional
            List of ``[x, y, z]`` coordinates for the origin of the
            coordinate system.  The default is ``None``, in which case
            ``[0, 0, 0]`` is used.
        reference_cs : str, optional
            Name of the reference coordinate system. The default is
            ``"Global"``.
        name : str, optional
            Name of the coordinate system. The default is ``None``.
        mode : str, optional
            Definition mode. Options are ``"axis"``, ``"axisrotation"``,
            ``"view"``, ``"zxz"``, and ``"zyz"`` The default
            is ``"axis"``.  You can also use the ``ansys.aedt.core.generic.constants.CSMode``
            enumerator.

            * If ``mode="axis"``, specify the ``x_pointing`` and ``y_pointing`` parameters.
            * If ``mode="axisrotation"``, specify the ``theta`` and ``u`` parameters.
            * If ``mode="view"``, specify the ``view`` parameter.
            * If ``mode="zxz"`` or ``mode="zyz"``, specify the ``phi``, ``theta``,
              and ``psi`` parameters.


            Parameters not needed by the specified mode are ignored.
            The default mode, ``"axis"``, is a coordinate system parallel to the
            global coordinate system centered in the global origin.

        view : str, int optional
            View for the coordinate system if ``mode="view"``. Options
            are ``"iso"``, ``None``, ``"XY"``, ``"XZ"``, and ``"XY"``. The
            default is ``"iso"``. The ``"rotate"`` option is obsolete. You can
            also use the ``ansys.aedt.core.generic.constants.View`` enumerator.

            .. note::
              For backward compatibility, ``mode="view", view="rotate"`` are the same as
              ``mode="axis"``. Because the "rotate" option in the "view" mode is obsolete, use
              ``mode="axis"`` instead.

        x_pointing : list, optional
            List of the ``[x, y, z]`` coordinates specifying the X axis
            pointing in the global coordinate system if ``mode="axis"``.
            The default is ``[1, 0, 0]``.
        y_pointing : list, optional
            List of the ``[x, y, z]`` coordinates specifying the Y axis
            pointing in the global coordinate system if ``mode="axis"``.
            The default is ``[0, 1, 0]``.
        phi : float, optional
            Euler angle phi in degrees if ``mode="zxz"`` or ``mode="zyz"``.
            The default is ``0``.
        theta : float, optional
            Euler angle theta or rotation angle in degrees if ``mode="zxz"``,
            ``mode="zyz"``, or ``mode="axisrotation"``. The default is ``0``.
        psi : float, optional
            Euler angle psi in degrees if ``mode="zxz"`` or ``mode="zyz"``.
            The default is ``0``.
        u : list
            List of the ``[ux, uy, uz]`` coordinates for the rotation axis
            if ``mode="zxz"``. The default is ``[1, 0, 0]``.

        Returns
        -------
        :class:`ansys.aedt.core.modeler.Modeler.CoordinateSystem`
            Created coordinate system.

        References
        ----------
        >>> oEditor.CreateRelativeCS

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.create_coordinate_system(origin=[0, 0, 0], name="CS1")

        """
        if name:
            cs_names = [i.name for i in self.coordinate_systems]
            if name in cs_names:
                raise AttributeError("A coordinate system with the specified name already exists.")

        cs = CoordinateSystem(self)
        if cs:
            result = cs.create(
                origin=origin,
                reference_cs=reference_cs,
                name=name,
                mode=mode,
                view=view,
                x_pointing=x_pointing,
                y_pointing=y_pointing,
                phi=phi,
                theta=theta,
                psi=psi,
                u=u,
            )
            if result:
                return cs
        return False

    @pyaedt_function_handler()
    def create_face_coordinate_system(
        self,
        face: "int | FacePrimitive",
        origin: "int | FacePrimitive | EdgePrimitive | VertexPrimitive",
        axis_position: "int | FacePrimitive | EdgePrimitive | VertexPrimitive",
        axis: str = "X",
        name: str | None = None,
        offset: list | None = None,
        rotation: int = 0,
        always_move_to_end: bool = True,
    ) -> "FaceCoordinateSystem":
        """Create a face coordinate system.

        The face coordinate has always the Z axis parallel to face normal.
        The X and Y axis lie on the face plane.

        Parameters
        ----------
        face : int, FacePrimitive
            Face where the coordinate system is defined.
        origin : int, FacePrimitive, EdgePrimitive, VertexPrimitive
            Coordinate system origin. The origin must belong to the face where the
            coordinate system is defined.

            - If a face is specified, the origin is placed on the face center. It must be
              the same as the ``face`` parameter.
            - If an edge is specified, the origin is placed on the edge midpoint.
            - If a vertex is specified, the origin is placed on the vertex.

        axis_position : int, FacePrimitive, EdgePrimitive, VertexPrimitive
            Specify where the X or Y axis is pointing. The position must belong to the face where the
            coordinate system is defined.
            Select which axis is considered with the option ``axis``.
            If a face is specified, the position is placed on the face center. It must be the same as ``face``.
            If an edge is specified, the position is placed on the edce midpoint.
            If a vertex is specified, the position is placed on the vertex.
        axis : str, optional
            Select which axis is considered for positioning. Possible values are ``"X"`` and ``"Y"``.
            The default is ``"X"``.
        name : str, optional
            Name of the coordinate system. The default is ``None``.
        offset : list, optional
            List of the ``[x, y]`` coordinates specifying the offset of the coordinate system origin.
            The offset specified in the face coordinate system reference.
            The default is ``[0, 0]``.
        rotation : float, optional
            Rotation angle of the coordinate system around its Z axis. Angle is in degrees.
            The default is ``0``.
        always_move_to_end : bool, optional
            If ``True`` the Face Coordinate System creation operation will always be moved to the end of subsequent
            objects operation. This will guarantee that the coordinate system will remain solidal with the object
            face. If ``False`` the option "Always Move CS to End" is set to off. The default is ``True``.

        Returns
        -------
        :class:`ansys.aedt.core.modeler.Modeler.FaceCoordinateSystem`

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.create_face_coordinate_system(face=1, origin=1, axis_position=1, name="FaceCS1")

        """
        if name:
            cs_names = [i.name for i in self.coordinate_systems]
            if name in cs_names:  # pragma: no cover
                raise AttributeError("A coordinate system with the specified name already exists!")

        cs = FaceCoordinateSystem(self)
        if cs:
            result = cs.create(
                assignment=face,
                origin=origin,
                axis_position=axis_position,
                axis=axis,
                name=name,
                offset=offset,
                rotation=rotation,
                always_move_to_end=always_move_to_end,
            )

            if result:
                return cs
        return False

    @pyaedt_function_handler()
    def create_object_coordinate_system(
        self,
        assignment: "int | FacePrimitive | EdgePrimitive | VertexPrimitive",
        origin: "int | FacePrimitive | EdgePrimitive | VertexPrimitive | list",
        x_axis: "int | FacePrimitive | EdgePrimitive | VertexPrimitive | list",
        y_axis: "int | FacePrimitive | EdgePrimitive | VertexPrimitive | list",
        move_to_end: bool = True,
        reverse_x_axis: bool = False,
        reverse_y_axis: bool = False,
        name: str | None = None,
    ) -> ObjectCoordinateSystem:
        """Create an object coordinate system.

        Parameters
        ----------
        assignment : str, :class:`ansys.aedt.core.modeler.cad.object_3d.Object3d`
            Object to attach the object coordinate system to.
        origin : int, VertexPrimitive, EdgePrimitive, FacePrimitive, list
            Refer to the origin where the object coordinate system is anchored.
            It can be:

             - int in which case it refers to the entity Id.
             - VertexPrimitive, EdgePrimitive, FacePrimitive in which case it refers to the entity type.
             - list in which case it refers to the origin coordinate system ``[x, y, z]``.

        x_axis : int, VertexPrimitive, EdgePrimitive, FacePrimitive, list
            Entity that the x axis of the object coordinate system points to.
            It can be:

             - int in which case it refers to the entity Id.
             - VertexPrimitive, EdgePrimitive, FacePrimitive in which case it refers to the entity type.
             - list in which case it refers to the point coordinate system ``[x, y, z]`` that the x axis points to.

        y_axis : int, VertexPrimitive, EdgePrimitive, FacePrimitive, list
            Entity that the y axis of the object coordinate system points to.
            It can be:

             - int in which case it refers to the entity Id.
             - VertexPrimitive, EdgePrimitive, FacePrimitive in which case it refers to the entity type.
             - list in which case it refers to the point coordinate system ``[x, y, z]`` that the y axis points to.

        move_to_end : bool, optional
            If ``True`` the Coordinate System creation operation will always be moved to the end of subsequent
            objects operation. This will guarantee that the coordinate system will remain solidal with the object
            face. If ``False`` the option "Always Move CS to End" is set to off. The default is ``True``.
        reverse_x_axis : bool, optional
            Whether the x-axis is in the reverse direction.
            The default is ``False``.
        reverse_y_axis : bool, optional
            Whether the y-axis is in the reverse direction.
            The default is ``False``.
        name : str, optional
            Name of the coordinate system. The default is ``None``.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.create_object_coordinate_system(
        ...     assignment="Box1", origin=[0, 0, 0], x_axis=[1, 0, 0], y_axis=[0, 1, 0], name="ObjectCS1"
        ... )

        """
        if name:
            cs_names = [i.name for i in self.coordinate_systems]
            if name in cs_names:  # pragma: no cover
                raise AttributeError("A coordinate system with the specified name already exists.")

        cs = ObjectCoordinateSystem(self, name=name)
        if cs:
            result = cs.create(
                assignment=assignment,
                origin=origin,
                x_axis=x_axis,
                y_axis=y_axis,
                move_to_end=move_to_end,
                reverse_x_axis=reverse_x_axis,
                reverse_y_axis=reverse_y_axis,
            )

            if result:
                return cs
        return False

    @pyaedt_function_handler()
    def global_to_cs(self, point: list, coordinate_system: "str | CoordinateSystem") -> list:
        """Transform a point from the global coordinate system to another coordinate system.

        Parameters
        ----------
        point : list
            List of the ``[x, y, z]`` coordinates to transform.
        coordinate_system : str, CoordinateSystem
            Name of the destination reference system. The ``CoordinateSystem`` object can also be
            used.

        Returns
        -------
        list
            List of the transformed ``[x, y, z]`` coordinates.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.global_to_cs(point=[1, 0, 0], coordinate_system="Global")

        """
        if type(point) is not list or len(point) != 3:
            raise AttributeError("Point must be in format [x, y, z].")
        try:
            point = [float(i) for i in point]
        except Exception:
            raise AttributeError("Point must be in format [x, y, z].")
        if isinstance(coordinate_system, BaseCoordinateSystem):
            ref_cs_name = coordinate_system.name
        elif isinstance(coordinate_system, str):
            ref_cs_name = coordinate_system
        else:
            raise AttributeError("ref_cs must be either a string or a CoordinateSystem object.")
        if ref_cs_name == "Global":
            return point
        cs_names = [i.name for i in self.coordinate_systems]
        if ref_cs_name not in cs_names:
            raise AttributeError("Specified coordinate system does not exist in the design.")

        def get_total_transformation(p, cs):
            idx = cs_names.index(cs)
            q = self.coordinate_systems[idx].quaternion
            ox = GeometryOperators.parse_dim_arg(
                self.coordinate_systems[idx].props["OriginX"],
                self.model_units,
                variable_manager=self._app.variable_manager,
            )
            oy = GeometryOperators.parse_dim_arg(
                self.coordinate_systems[idx].props["OriginY"],
                self.model_units,
                variable_manager=self._app.variable_manager,
            )
            oz = GeometryOperators.parse_dim_arg(
                self.coordinate_systems[idx].props["OriginZ"],
                self.model_units,
                variable_manager=self._app.variable_manager,
            )
            o = [ox, oy, oz]
            refcs = self.coordinate_systems[idx].ref_cs
            if refcs == "Global":
                p1 = p
            else:
                p1 = get_total_transformation(p, refcs)
            p2 = q.inverse_rotate_vector(GeometryOperators.v_sub(p1, o))
            return p2

        p = get_total_transformation(point, ref_cs_name)
        return [round(p[i], 13) for i in range(3)]

    @pyaedt_function_handler()
    def set_working_coordinate_system(self, name: str) -> bool:
        """Set the working coordinate system to another coordinate system.

        Parameters
        ----------
        name : str, FaceCoordinateSystem, CoordinateSystem
            Name of the coordinate system or ``CoordinateSystem`` object to set as the working
            coordinate system.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oEditor.SetWCS

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.set_working_coordinate_system(name="Global")

        """
        if isinstance(name, BaseCoordinateSystem):
            self.oeditor.SetWCS(
                ["NAME:SetWCS Parameter", "Working Coordinate System:=", name.name, "RegionDepCSOk:=", False]
            )
        else:
            self.oeditor.SetWCS(
                ["NAME:SetWCS Parameter", "Working Coordinate System:=", name, "RegionDepCSOk:=", False]
            )
        return True

    @pyaedt_function_handler()
    def get_working_coordinate_system(self) -> str:
        """Get the active coordinate system.

        Returns
        -------
        str
            Name of the active coordinate system.

        References
        ----------
        >>> oEditor.GetActiveCoordinateSystem

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.get_working_coordinate_system()

        """
        return self.oeditor.GetActiveCoordinateSystem()

    @pyaedt_function_handler()
    def invert_cs(
        self, coordinate_system: "str | CoordinateSystem", to_global: bool = False
    ) -> tuple[list, "Quaternion"]:
        """Get the inverse translation and the conjugate quaternion of the input coordinate system.

        By defining a new coordinate system with this information, the reference coordinate system
        of the input coordinate system is obtained.

        Parameters
        ----------
        coordinate_system : str, CoordinateSystem
            Name of the destination reference system. A ``CoordinateSystem`` object can also be
            used.
        to_global : bool, optional
            Whether to compute the inverse transformation of the input coordinate system with
            respect to the global coordinate system. The default is ``False``.

        Returns
        -------
        tuple
            List of the ``[x, y, z]`` coordinates of the origin and the quaternion defining the
            coordinate system.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.invert_cs(coordinate_system="Global")

        """
        if isinstance(coordinate_system, BaseCoordinateSystem):
            cs = coordinate_system
        elif isinstance(coordinate_system, str):
            cs_names = [i.name for i in self.coordinate_systems]
            if coordinate_system not in cs_names:  # pragma: no cover
                raise AttributeError("Specified coordinate system does not exist in the design.")
            cs = self.coordinate_systems[cs_names.index(coordinate_system)]
        else:  # pragma: no cover
            raise AttributeError("coordinate_system must either be a string or a CoordinateSystem object.")

        if to_global:
            o, q = self.reference_cs_to_global(coordinate_system)
            o = GeometryOperators.v_prod(-1, q.rotate_vector(o))
            q = q.conjugate()
        else:
            q = cs.quaternion
            q = q.conjugate()
            o = GeometryOperators.v_prod(-1, q.rotate_vector(cs.origin))
        return o, q

    @pyaedt_function_handler()
    def reference_cs_to_global(self, coordinate_system: "str | CoordinateSystem") -> tuple[list, "Quaternion"]:
        """Get the origin and quaternion defining the coordinate system in the global coordinates.

        Parameters
        ----------
        coordinate_system : str, CoordinateSystem
            Name of the destination reference system. The ``CoordinateSystem`` object can also be used.

        Returns
        -------
        tuple
            List of the ``[x, y, z]`` coordinates of the origin and the quaternion defining the
            coordinate system in the global coordinates.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.reference_cs_to_global(coordinate_system="Global")

        """
        cs_names = [i.name for i in self.coordinate_systems]
        if isinstance(coordinate_system, BaseCoordinateSystem):
            cs = coordinate_system
        elif isinstance(coordinate_system, str):
            if coordinate_system not in cs_names:  # pragma: no cover
                raise AttributeError("Specified coordinate system does not exist in the design.")
            cs = self.coordinate_systems[cs_names.index(coordinate_system)]
        else:  # pragma: no cover
            raise AttributeError("coordinate_system must either be a string or a CoordinateSystem object.")
        quaternion = cs.quaternion
        origin = cs.origin
        ref_cs_name = cs.ref_cs
        while ref_cs_name != "Global":
            ref_cs = self.coordinate_systems[cs_names.index(ref_cs_name)]
            quaternion_ref = ref_cs.quaternion
            quaternion = quaternion_ref * quaternion
            origin_ref = ref_cs.origin
            origin = GeometryOperators.v_sum(origin_ref, quaternion_ref.rotate_vector(origin))
            ref_cs_name = ref_cs.ref_cs
        return origin, quaternion

    @pyaedt_function_handler()
    def duplicate_coordinate_system_to_global(self, coordinate_system: "str | CoordinateSystem") -> "CoordinateSystem":
        """Create a duplicate coordinate system referenced to the global coordinate system.

        Having this coordinate system referenced to the global coordinate
        system removes all nested coordinate system dependencies.

        Parameters
        ----------
        coordinate_system : str, CoordinateSystem
            Name of the destination reference system. The ``CoordinateSystem`` object can also be used.

        Returns
        -------
        :class:`ansys.aedt.core.modeler.Modeler.CoordinateSystem`
            Created coordinate system.

        References
        ----------
        >>> oEditor.CreateRelativeCS

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.duplicate_coordinate_system_to_global(coordinate_system="Global")

        """
        cs_names = [i.name for i in self.coordinate_systems]
        if isinstance(coordinate_system, BaseCoordinateSystem):
            cs = coordinate_system
        elif isinstance(coordinate_system, str):
            if coordinate_system not in cs_names:  # pragma: no cover
                raise AttributeError("Specified coordinate system does not exist in the design.")
            cs = self.coordinate_systems[cs_names.index(coordinate_system)]
        else:  # pragma: no cover
            raise AttributeError("coordinate_system must either be a string or a CoordinateSystem object.")
        if isinstance(cs, CoordinateSystem):
            o, q = self.reference_cs_to_global(coordinate_system)
            mm = q.to_rotation_matrix()
            x, y, _ = Quaternion.rotation_matrix_to_axis(mm)
            reference_cs = "Global"
            name = cs.name + "_RefToGlobal"
            if name in cs_names:
                name = cs.name + generate_unique_name("_RefToGlobal")
            cs = CoordinateSystem(self)
            if cs:
                result = cs.create(
                    origin=o,
                    reference_cs=reference_cs,
                    name=name,
                    mode="axis",
                    x_pointing=x,
                    y_pointing=y,
                )
                if result:
                    return cs
        elif isinstance(cs, FaceCoordinateSystem):
            name = cs.name + "_RefToGlobal"
            if name in cs_names:
                name = cs.name + generate_unique_name("_RefToGlobal")
            face_cs = FaceCoordinateSystem(self, props=cs.props, name=name, face_id=cs.props["FaceID"])
            obj = [obj for obj in self.object_list for face in obj.faces if face.id == face_cs.props["FaceID"]][0]
            face = [face for face in obj.faces if face.id == face_cs.props["FaceID"]][0]
            if face_cs.props["Origin"]["PositionType"] == "FaceCenter":
                origin = face
            elif face_cs.props["Origin"]["PositionType"] == "EdgeCenter":
                origin = [edge for edge in face.edges if edge.id == face_cs.props["Origin"]["EntityID"]][0]
            elif face_cs.props["Origin"]["PositionType"] == "OnVertex":
                edge = [
                    edge
                    for edge in face.edges
                    for vertex in edge.vertices
                    if vertex.id == face_cs.props["Origin"]["EntityID"]
                ][0]
                origin = [v for v in edge.vertices if v.id == face_cs.props["Origin"]["EntityID"]][0]
            if face_cs.props["AxisPosn"]["PositionType"] == "EdgeCenter":
                axis_position = [edge for edge in face.edges if edge.id == face_cs.props["AxisPosn"]["EntityID"]][0]
            elif face_cs.props["AxisPosn"]["PositionType"] == "OnVertex":
                edge = [
                    edge
                    for edge in face.edges
                    for vertex in edge.vertices
                    if vertex.id == face_cs.props["AxisPosn"]["EntityID"]
                ][0]
                axis_position = [v for v in edge.vertices if v.id == face_cs.props["AxisPosn"]["EntityID"]][0]
            if face_cs:
                result = face_cs.create(
                    assignment=face,
                    origin=origin,
                    axis_position=axis_position,
                    axis=face_cs.props["WhichAxis"],
                    name=name,
                    offset=[face_cs.props["XOffset"], face_cs.props["YOffset"]],
                    rotation=decompose_variable_value(face_cs.props["ZRotationAngle"])[0],
                    always_move_to_end=face_cs.props["MoveToEnd"],
                )
                if result:
                    return face_cs
        elif isinstance(cs, ObjectCoordinateSystem):
            name = cs.name + "_RefToGlobal"
            if name in cs_names:
                name = cs.name + generate_unique_name("_RefToGlobal")
            obj_cs = ObjectCoordinateSystem(self, props=cs.props, name=name, entity_id=cs.entity_id)
            objs_by_name_list = [obj for obj in self.object_list if obj.part_coordinate_system == cs.name]
            objs_by_id_list = [o for o in self.object_list if o.id == cs.entity_id]
            if objs_by_name_list:
                obj = objs_by_name_list[0]
            elif objs_by_id_list:
                obj = [o for o in self.object_list if o.id == cs.entity_id][0]
            if cs.props["Origin"]["PositionType"] != "AbsolutePosition":
                if cs.props["Origin"]["PositionType"] == "FaceCenter":
                    origin = [f for f in obj.faces if f.id == cs.props["Origin"]["EntityID"]][0]
                elif (
                    cs.props["Origin"]["PositionType"] == "EdgeCenter"
                    or cs.props["Origin"]["PositionType"] == "ArcCenter"
                ):
                    origin = [e for e in obj.edges if e.id == cs.props["Origin"]["EntityID"]][0]
                elif cs.props["Origin"]["PositionType"] == "OnVertex":
                    origin = [v for v in obj.vertices if v.id == cs.props["Origin"]["EntityID"]][0]
            else:
                origin = [
                    cs.props["Origin"]["XPosition"],
                    cs.props["Origin"]["YPosition"],
                    cs.props["Origin"]["ZPosition"],
                ]
            if "xAxisPos" in cs.props:
                if cs.props["xAxisPos"]["PositionType"] == "FaceCenter":
                    x_axis = [f for f in obj.faces if f.id == cs.props["xAxisPos"]["EntityID"]][0]
                elif (
                    cs.props["xAxisPos"]["PositionType"] == "EdgeCenter"
                    or cs.props["xAxisPos"]["PositionType"] == "ArcCenter"
                ):
                    x_axis = [e for e in obj.edges if e.id == cs.props["xAxisPos"]["EntityID"]][0]
                elif cs.props["xAxisPos"]["PositionType"] == "OnVertex":
                    x_axis = [v for v in obj.vertices if v.id == cs.props["xAxisPos"]["EntityID"]][0]
            elif "xAxis" in cs.props:
                x_axis = [
                    cs.props["xAxis"]["xDirection"],
                    cs.props["xAxis"]["yDirection"],
                    cs.props["xAxis"]["zDirection"],
                ]
            if "yAxisPos" in cs.props:
                if cs.props["yAxisPos"]["PositionType"] == "FaceCenter":
                    y_axis = [f for f in obj.faces if f.id == cs.props["yAxisPos"]["EntityID"]][0]
                elif (
                    cs.props["yAxisPos"]["PositionType"] == "EdgeCenter"
                    or cs.props["yAxisPos"]["PositionType"] == "ArcCenter"
                ):
                    y_axis = [e for e in obj.edges if e.id == cs.props["yAxisPos"]["EntityID"]][0]
                elif cs.props["yAxisPos"]["PositionType"] == "OnVertex":
                    y_axis = [v for v in obj.vertices if v.id == cs.props["yAxisPos"]["EntityID"]][0]
            elif "yAxis" in cs.props:
                y_axis = [
                    cs.props["yAxis"]["xDirection"],
                    cs.props["yAxis"]["yDirection"],
                    cs.props["yAxis"]["zDirection"],
                ]
            if obj_cs:
                result = obj_cs.create(
                    assignment=obj,
                    origin=origin,
                    x_axis=x_axis,
                    y_axis=y_axis,
                    move_to_end=cs.props["MoveToEnd"],
                    reverse_x_axis=cs.props["ReverseXAxis"],
                    reverse_y_axis=cs.props["ReverseYAxis"],
                )
                if result:
                    return obj_cs
        return False

    @pyaedt_function_handler()
    def set_objects_deformation(self, assignment: list) -> bool:
        """Assign deformation objects to a Workbench link.

        Parameters
        ----------
        assignment : list
            List of the deformation objects to assign to the Workbench link.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oDesign.SetObjectDeformation

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> box = app.modeler.create_box([0, 0, 0], [10, 10, 10])
        >>> app.modeler.set_objects_deformation(assignment=box.name)

        """
        self.logger.info("Enabling deformation feedback")
        try:
            self._odesign.SetObjectDeformation(["EnabledObjects:=", assignment])
        except Exception:  # pragma: no cover
            self.logger.error("Failed to enable the deformation dependence")
            return False
        else:
            self.logger.info("Successfully enabled deformation feedback")
            return True

    @pyaedt_function_handler()
    def set_objects_temperature(
        self, assignment: list, ambient_temperature: int = 22, create_project_var: bool = False
    ) -> bool:
        """Assign temperatures to objects.

        The materials assigned to the objects must have a thermal modifier.

        Parameters
        ----------
        assignment : list
            List of objects.
        ambient_temperature : float, optional
            Ambient temperature. The default is ``22``.
        create_project_var : bool, optional
            Whether to create a project variable for the ambient temperature.
            The default is ``False``. If ``True,`` ``$AmbientTemp`` is created.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oDesign.SetObjectTemperature

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> box = app.modeler.create_box([0, 0, 0], [10, 10, 10])
        >>> app.modeler.set_objects_temperature(assignment=box.name)

        """
        self.logger.info("Set model temperature and enabling Thermal Feedback")
        if create_project_var:
            self._app.variable_manager["$AmbientTemp"] = str(ambient_temperature) + "cel"
            var = "$AmbientTemp"
        else:
            var = str(ambient_temperature) + "cel"
        vargs1 = [
            "NAME:TemperatureSettings",
            "IncludeTemperatureDependence:=",
            True,
            "EnableFeedback:=",
            True,
            "Temperatures:=",
        ]
        vargs2 = []
        for obj in assignment:
            mat = self[obj].material_name
            th = self._app.materials.check_thermal_modifier(mat)
            if th:
                vargs2.append(obj)
                vargs2.append(var)
        if not vargs2:
            return False
        else:
            vargs1.append(vargs2)
        try:
            self._odesign.SetObjectTemperature(vargs1)
        except Exception:  # pragma: no cover
            self.logger.error("Failed to enable the temperature dependence")
            return False
        else:
            self.logger.info("Assigned Objects Temperature")
            return True

    @pyaedt_function_handler()
    def _create_sheet_from_object_closest_edge(self, startobj, endobject, axisdir, portonplane):
        """Create a sheet from the edge closest to the object.

        Parameters
        ----------
        startobj : str
            Name of the starting object.
        endobject : str
            Name of the ending object.
        axisdir : int
           Axis direction. Options are ``0`` through ``5``.
        portonplane : bool
            Whether edges are to be on the plane orthogonal to the axis
            direction.

        Returns
        -------
        str
            Name of the sheet.
        list
            List of float values of the first edge midpoint.
            Point in ``[x, y, z]`` coordinates.
        list
            List of float values of the second edge midpoint.
            Point in ``[x, y, z]`` coordinates.

        """
        out, parallel = self.find_closest_edges(startobj, endobject, axisdir)
        port_edges = self.get_equivalent_parallel_edges(out, portonplane, axisdir, startobj, endobject)
        if port_edges is None or port_edges is False:
            port_edges = []
            for e in out:
                edge = self.create_object_from_edge(e)
                port_edges.append(edge)
        edge_0 = port_edges[0].edges[0]
        edge_1 = port_edges[1].edges[0]
        sheet_name = port_edges[0].name
        point0 = edge_0.midpoint
        point1 = edge_1.midpoint
        self.connect(port_edges)
        return sheet_name, point0, point1

    @pyaedt_function_handler()
    def find_point_around(self, assignment: str, origin: list, offset: float, plane: str) -> list:
        """Find the point around an object.

        Parameters
        ----------
        assignment : str
            Name of the object.
        origin : list
            List of the ``[x, y, z]`` coordinates for the starting
            position of the object.
        offset :
            Offset to apply.
        plane : str
            Coordinate plane of the arc. Choices are ``"YZ"``,
            ``"ZX"``, and ``"XY"``.


        Returns
        -------
        list
            List of the ``[x, y, z]`` coordinates for the point.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> box = app.modeler.create_box([0, 0, 0], [10, 10, 10])
        >>> app.modeler.find_point_around(assignment=box.name, origin=[0, 0, 0], offset="1mm", plane="XY")

        """
        position = [0, 0, 0]
        angle = 0
        if plane == 0:
            while angle <= 360:
                position[0] = origin[0] + offset * math.cos(math.pi * angle / 180)
                position[1] = origin[1] + offset * math.sin(math.pi * angle / 180)
                if assignment in self.get_bodynames_from_position(origin):
                    angle = 400
                else:
                    angle += 90
        elif plane == 1:
            while angle <= 360:
                position[1] = origin[1] + offset * math.cos(math.pi * angle / 180)
                position[2] = origin[2] + offset * math.sin(math.pi * angle / 180)
                if assignment in self.get_bodynames_from_position(origin):
                    angle = 400
                else:
                    angle += 90
        elif plane == 2:
            while angle <= 360:
                position[0] = origin[0] + offset * math.cos(math.pi * angle / 180)
                position[2] = origin[2] + offset * math.sin(math.pi * angle / 180)
                if assignment in self.get_bodynames_from_position(origin):
                    angle = 400
                else:
                    angle += 90
        return position

    @pyaedt_function_handler()
    def create_sheet_to_ground(
        self, assignment: str, ground_name: str = None, orientation: int = 0, sheet_dim: int = 1
    ) -> int:
        """Create a sheet between an object and a ground plane.

        The ground plane must be bigger than the object and perpendicular
        to one of the three axes.

        Parameters
        ----------
        assignment : str
            Name of the object.
        ground_name : str, optional
            Name of the ground. The default is ``None``, in which case the
            bounding box is used.
        orientation : int, optional
            Axis direction. Options are ``0`` through ``5``. The default is ``0``.
        sheet_dim : optional
            Sheet dimension in millimeters. The default is ``1``.

        Returns
        -------
        int
            ID of the sheet created.

        References
        ----------
        >>> oEditor.CreatePolyline

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.create_sheet_to_ground(assignment="Box1")

        """
        if orientation > 2:
            obj_cent = [-1e6, -1e6, -1e6]
        else:
            obj_cent = [1e6, 1e6, 1e6]
        face_ob = None
        for face in self[assignment].faces:
            center = face.center
            if not center:
                continue
            if orientation > 2 and center[orientation - 3] > obj_cent[orientation - 3]:
                obj_cent = center
                face_ob = face
            elif orientation <= 2 and center[orientation] < obj_cent[orientation]:
                obj_cent = center
                face_ob = face
        vertex = face_ob.vertices
        start = vertex[0].position

        if not ground_name:
            gnd_cent = []
            bounding = self.get_model_bounding_box()
            if orientation < 3:
                for i in bounding[0:3]:
                    gnd_cent.append(float(i))
            else:
                for i in bounding[3:]:
                    gnd_cent.append(float(i))
        else:
            ground_plate = self[ground_name]
            if orientation > 2:
                gnd_cent = [1e6, 1e6, 1e6]
            else:
                gnd_cent = [-1e6, -1e6, -1e6]
            face_gnd = ground_plate.faces
            for face in face_gnd:
                center = face.center
                if not center:
                    continue
                if orientation > 2 and center[orientation - 3] < gnd_cent[orientation - 3]:
                    gnd_cent = center
                elif orientation <= 2 and center[orientation] > gnd_cent[orientation]:
                    gnd_cent = center

        axisdist = obj_cent[divmod(orientation, 3)[1]] - gnd_cent[divmod(orientation, 3)[1]]
        if orientation < 3:
            axisdist = -axisdist

        if divmod(orientation, 3)[1] == 0:
            cs = PlaneEnum.YZ
            vector = [axisdist, 0, 0]
        elif divmod(orientation, 3)[1] == 1:
            cs = PlaneEnum.ZX
            vector = [0, axisdist, 0]
        elif divmod(orientation, 3)[1] == 2:
            cs = PlaneEnum.XY
            vector = [0, 0, axisdist]

        offset = self.find_point_around(assignment, start, sheet_dim, cs)
        p1 = self.create_polyline([start, offset])
        p2 = p1.clone().move(vector)
        self.connect([p1, p2])

        return p1

    @pyaedt_function_handler()
    def _get_faceid_on_axis(self, objname, axisdir):
        """Get the ID of the face on the axis.

        Parameters
        ----------
        objname : str
            Name of the object.
        axisdir : int
            Axis direction. Options are ``1`` through ``5``.

        Returns
        -------
        int
            ID of the face.

        """
        faces = self.get_object_faces(objname)
        face = None
        center = None
        for f in faces:
            try:
                c = self.get_face_center(f)
                if not face and c:
                    face = f
                    center = c
                elif axisdir < 3 and c[axisdir] < center[axisdir]:
                    face = f
                    center = c
                elif axisdir > 2 and c[axisdir - 3] > center[axisdir - 3]:
                    face = f
                    center = c
            except Exception:
                self.logger.debug(f"Cannot retrieve face center from face ID {f}")
        return face

    @pyaedt_function_handler()
    def _create_microstrip_sheet_from_object_closest_edge(
        self, startobj, endobject, axisdir, vfactor: int = 3, hfactor: int = 5
    ):
        def duplicate_and_unite(sheet_name, array1, array2, dup_factor) -> None:
            status, list = self.duplicate_along_line(sheet_name, array1, dup_factor + 1)
            status, list2 = self.duplicate_along_line(sheet_name, array2, dup_factor + 1)
            list_unite.extend(list)
            list_unite.extend(list2)
            self.unite(list_unite)

        tol = 1e-6
        out, parallel = self.find_closest_edges(startobj, endobject, axisdir)
        port_edges = self.get_equivalent_parallel_edges(out, True, axisdir, startobj, endobject)
        if port_edges is None:
            return False
        sheet_name = port_edges[0].name
        point0 = port_edges[0].edges[0].midpoint
        point1 = port_edges[1].edges[0].midpoint
        len = port_edges[0].edges[0].length
        vect = GeometryOperators.v_points(point1, point0)
        l1 = out[0].length
        l2 = out[1].length
        if l1 < l2:
            vect_t = [i * (vfactor - 1) for i in vect]
            self.move(port_edges[0], vect_t)
        else:
            vect_t = [i * (1 - vfactor) for i in vect]
            self.move(port_edges[1], vect_t)

        self.connect(port_edges)
        list_unite = [sheet_name]
        dup_factor = divmod((hfactor + 1), 2)[0]
        coeff = float(hfactor - 1) / 2 / dup_factor

        if divmod(axisdir, 3)[1] == 0 and abs(vect[1]) < tol:
            duplicate_and_unite(sheet_name, [0, len * coeff, 0], [0, -len * coeff, 0], dup_factor)
        elif divmod(axisdir, 3)[1] == 0 and abs(vect[2]) < tol:
            duplicate_and_unite(sheet_name, [0, 0, len * coeff], [0, 0, -len * coeff], dup_factor)
        elif divmod(axisdir, 3)[1] == 1 and abs(vect[0]) < tol:
            duplicate_and_unite(sheet_name, [len * coeff, 0, 0], [-len * coeff, 0, 0], dup_factor)
        elif divmod(axisdir, 3)[1] == 1 and abs(vect[2]) < tol:
            duplicate_and_unite(sheet_name, [0, 0, len * coeff], [0, 0, -len * coeff], dup_factor)
        elif divmod(axisdir, 3)[1] == 2 and abs(vect[0]) < tol:
            duplicate_and_unite(sheet_name, [len * coeff, 0, 0], [-len * coeff, 0, 0], dup_factor)
        elif divmod(axisdir, 3)[1] == 2 and abs(vect[1]) < tol:
            duplicate_and_unite(sheet_name, [0, len * coeff, 0], [0, -len * coeff, 0], dup_factor)

        return sheet_name, point0, point1

    @pyaedt_function_handler()
    def get_boundaries_name(self) -> list:
        """Retrieve all boundary names.

        Returns
        -------
        list
            List of boundary names. Boundaries with multiple modes will return one
            boundary for each mode.

        References
        ----------
        >>> oModule.GetBoundaries

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.get_boundaries_name()

        """
        if self._app.design_type == "Icepak":
            return list(self._app.get_oo_name(self._app.odesign, "Thermal"))
        else:
            return list(self._app.get_oo_name(self._app.odesign, "Boundaries"))

    @pyaedt_function_handler()
    def set_object_model_state(self, assignment: list, model: bool = True) -> bool:
        """Set a list of objects to either models or non-models.

        Parameters
        ----------
        assignment : list
            List of objects IDs or names.
        model : bool, optional
            Whether to set the objects as models. The default is ``True``.
            If ``False``, the objects are set as non-models.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oEditor.ChangeProperty

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.set_object_model_state(assignment="Box1")

        """
        selections = self.convert_to_selections(assignment, True)
        arguments = [
            "NAME:AllTabs",
            [
                "NAME:Geometry3DAttributeTab",
                ["NAME:PropServers"] + selections,
                ["NAME:ChangedProps", ["NAME:Model", "Value:=", model]],
            ],
        ]
        self._modeler.oeditor.ChangeProperty(arguments)
        return True

    @pyaedt_function_handler()
    def get_objects_in_group(self, group: str) -> list:
        """Retrieve a list of objects belonging to a group.

        Parameters
        ----------
        group : str
            Name of the group.

        Returns
        -------
        list
            List of objects belonging to the group.

        References
        ----------
        >>> oEditor.GetObjectsInGroup

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.get_objects_in_group(group=1)

        """
        if not isinstance(group, str):
            raise ValueError("Group name must be a string")
        group_objs = list(self.oeditor.GetObjectsInGroup(group))
        if not group_objs:
            return None
        return group_objs

    @pyaedt_function_handler()
    def get_group_bounding_box(self, group: str) -> list:
        """Retrieve the bounding box of a group.

        Parameters
        ----------
        group : str
            Name of the group.

        Returns
        -------
        list
            List of six float values representing the bounding box
            in the form ``[min_x, min_y, min_z, max_x, max_y, max_z]``.

        References
        ----------
        >>> oEditor.GetObjectsInGroup
        >>> oEditor.GetModelBoundingBox

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.get_group_bounding_box(group=1)

        """
        if not isinstance(group, str):
            raise ValueError("Group name must be a string")
        group_objs = list(self.oeditor.GetObjectsInGroup(group))
        if not group_objs:
            return None
        all_objs = self.object_names
        objs_to_unmodel = [i for i in all_objs if i not in group_objs]
        if objs_to_unmodel:
            vArg1 = ["NAME:Model", "Value:=", False]
            self._change_geometry_property(vArg1, objs_to_unmodel)
            bounding = self.get_model_bounding_box()
            self._odesign.Undo()
        else:  # pragma: no cover
            bounding = self.get_model_bounding_box()
        return bounding

    @pyaedt_function_handler()
    def convert_to_selections(self, assignment: str | int | list | Object3d, return_list: bool = False) -> str | list:
        """Convert modeler objects.

        This method converts modeler object or IDs to the corresponding
        output according to the following scheme:

        ====================  ===========================
          ``assignment``          Return value
        ====================  ===========================

         ``int``                 object name (str)
          ``Object3D``           object name (str)
          ``FacePrimitive``      int, face ID
          ``EdgePrimitive``      int, edge ID
          ``str``                return the same ``str``


        - If ``object_id`` is a list, a list is returned according
        to the table. If ``object_id`` is a single value, a list
        of ``length == 1`` is returned (default).

        - If the second argument, ``return_list``, is set to `False` (default), a
        string is returned with elements separated by a comma (,)".


        Parameters
        ----------
        assignment : str, int, list
            One or more object IDs whose name will be returned. A list can contain
            both strings (object names) and integers (object IDs).
        return_list : bool, option
            Whether to return a list of the selections. The default is
            ``False``, in which case a string of the selections is returned.
            If ``True``, a list of the selections is returned.

        Returns
        -------
        str or list
           Name of the objects corresponding to the one or more object IDs passed as arguments.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.convert_to_selections(assignment="Box1")

        """
        if not isinstance(assignment, list):
            assignment = [assignment]
        objnames = []
        for el in assignment:
            if isinstance(el, int) and el in self.objects:
                objnames.append(self.objects[el].name)
            elif isinstance(el, int):
                objnames.append(el)
            elif isinstance(el, Object3d):
                objnames.append(el.name)
            elif isinstance(el, FacePrimitive) or isinstance(el, EdgePrimitive) or isinstance(el, VertexPrimitive):
                objnames.append(el.id)
            elif isinstance(el, str):
                objnames.append(el)
        if return_list:
            return objnames
        else:
            return ",".join([str(i) for i in objnames])

    @pyaedt_function_handler()
    def split(
        self,
        assignment: str | int | list | Object3d,
        plane: str = None,
        sides: str = "Both",
        tool: str | int | FacePrimitive | EdgePrimitive | VertexPrimitive = None,
        split_crossing_objs: bool = False,
        delete_invalid_objs: bool = True,
    ) -> list[str] | bool:
        """Split a list of objects.
        In case of 3D design possible splitting options are plane, Face Primitive, Edge Primitive or Polyline.
        In case of 2D design possible splitting option is plane.

        Parameters
        ----------
        assignment : str, int, or list
            One or more objects to split. A list can contain
            both strings (object names) and integers (object IDs).
        plane : str, optional
            Coordinate plane of the cut.
            The default value is ``None``.
            Choices for the coordinate plane are ``"XY"``, ``"YZ"``, and ``"ZX"``.
            If plane or tool parameter are not provided the method returns ``False``.
        sides : str, optional
            Which side to keep. The default is ``"Both"``, in which case
            all objects are kept after the split. Options are ``"Both"``,
            ``"NegativeOnly"``, and ``"PositiveOnly"``.
        tool : str, int, :class:`ansys.aedt.core.modeler.cad.elements_3d.FacePrimitive`or
                :class:`ansys.aedt.core.modeler.cad.elements_3d.EdgePrimitive`, optional
            For 3D design types is the name, ID, face, edge or polyline used to split the objects.
            For 2D design types is the name of the plane used to split the objects.
            The default value is ``None``.
            If plane or tool parameter are not provided the method returns ``False``.
        split_crossing_objs : bool, optional
            Whether to split crossing plane objects.
            The default is ``False``.
        delete_invalid_objs : bool, optional
            Whether to delete invalid objects.
            The default is ``True``.

        Returns
        -------
        list of str
            List of split object names.

        References
        ----------
        >>> oEditor.Split

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.split(assignment="Box1")

        """
        if plane is None and not tool or plane and tool:
            self.logger.info("One method to split the objects has to be defined.")
            return False
        assignment = self.convert_to_selections(assignment)
        all_objs = [i for i in self.object_names]
        selections = []
        planes = "Dummy"
        tool_type = "PlaneTool"
        tool_entity_id = -1
        if self._is3d:
            obj_name = None
            obj = []
            if plane is not None and not tool:
                tool_type = "PlaneTool"
                tool_entity_id = -1
                planes = GeometryOperators.cs_plane_to_plane_str(plane)
                selections = ["NAME:Selections", "Selections:=", assignment, "NewPartsModelFlag:=", "Model"]
            elif tool and plane is None:
                if isinstance(tool, str):
                    obj = [f for f in self.object_list if f.name == tool][0]
                    obj_name = obj.name
                    if isinstance(obj, Object3d) and obj.object_type != "Line":
                        obj = obj.faces[0]
                        tool_type = "FaceTool"
                    elif obj.object_type == "Line":
                        obj = obj.edges[0]
                        tool_type = "EdgeTool"
                elif isinstance(tool, int):
                    # check whether tool it's an object Id
                    if tool in self.objects.keys():
                        obj = self.objects[tool]
                    else:
                        # check whether tool is an ID of an object face
                        objs = [o for o in self.object_list for f in o.faces if f.id == tool]
                        if objs:
                            obj = objs[0]
                        else:
                            self.logger.info("Tool must be a sheet object or a face of an object.")
                            return False
                    if isinstance(obj, FacePrimitive) or isinstance(obj, Object3d) and obj.object_type != "Line":
                        obj_name = obj.name
                        obj = obj.faces[0]
                        tool_type = "FaceTool"
                    elif obj.object_type == "Line":
                        obj_name = obj.name
                        obj = obj.edges[0]
                        tool_type = "EdgeTool"
                elif isinstance(tool, FacePrimitive):
                    for o in self.object_list:
                        for f in o.faces:
                            if f.id == tool.id:
                                obj_name = o.name
                                obj = f
                    tool_type = "FaceTool"
                elif isinstance(tool, EdgePrimitive):
                    for o in self.object_list:
                        for e in o.edges:
                            if e.id == tool.id:
                                obj_name = o.name
                                obj = e
                    tool_type = "EdgeTool"
                elif isinstance(tool, Polyline) or tool.object_type != "Line":
                    for o in self.object_list:
                        if o.name == tool.name:
                            obj_name = tool.name
                            obj = o.edges[0]
                    tool_type = "EdgeTool"
                else:  # pragma: no cover
                    self.logger.error("Face tool part has to be provided as a string (name) or an int (face id).")
                    return False
                planes = "Dummy"
                tool_type = tool_type
                tool_entity_id = obj.id
                selections = [
                    "NAME:Selections",
                    "Selections:=",
                    assignment,
                    "NewPartsModelFlag:=",
                    "Model",
                    "ToolPart:=",
                    obj_name,
                ]
        else:
            if plane is None and tool or not plane:
                self.logger.info("For 2D design types only planes can be defined.")
                return False
            elif plane is not None:
                tool_type = "PlaneTool"
                tool_entity_id = -1
                planes = GeometryOperators.cs_plane_to_plane_str(plane)
                selections = ["NAME:Selections", "Selections:=", assignment, "NewPartsModelFlag:=", "Model"]
        self.oeditor.Split(
            selections,
            [
                "NAME:SplitToParameters",
                "SplitPlane:=",
                planes,
                "WhichSide:=",
                sides,
                "ToolType:=",
                tool_type,
                "ToolEntityID:=",
                tool_entity_id,
                "SplitCrossingObjectsOnly:=",
                split_crossing_objs,
                "DeleteInvalidObjects:=",
                delete_invalid_objs,
            ],
        )
        self.refresh_all_ids()
        return [assignment] + [i for i in self.object_names if i not in all_objs]

    @pyaedt_function_handler()
    def duplicate_and_mirror(
        self,
        assignment: str | int | list | Object3d,
        origin: list | GeometryModeler.Position,
        vector: list | GeometryModeler.Position,
        is_3d_comp: bool = False,
        duplicate_assignment: bool = True,
    ) -> list:
        """Duplicate and mirror a selection.

        Parameters
        ----------
        assignment : str, int, or :class:`ansys.aedt.core.modeler.cad.object_3d.Object3d`
            Name or ID of the object.
        origin : list
            List of the ``[x, y, z]`` coordinates or
            Application.Position object for the selection.
        vector : float, str
            List of the ``[x1, y1, z1]`` coordinates or
            Application.Position object for the vector.
        is_3d_comp : bool, optional
            If ``True``, the method will try to return the duplicated list of 3dcomponents. The default is ``False``.
        duplicate_assignment : bool, optional
            If True, the method duplicates selection assignments. The default value is ``True``.

        Returns
        -------
        list
            List of objects created or an empty list.

        References
        ----------
        >>> oEditor.DuplicateMirror

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.duplicate_and_mirror(assignment="Box1", origin=[0, 0, 0], vector=[1, 0, 0])

        """
        return self.mirror(
            assignment, origin, vector, duplicate=True, is_3d_comp=is_3d_comp, duplicate_assignment=duplicate_assignment
        )

    @pyaedt_function_handler()
    def mirror(
        self,
        assignment: str | int | list | Object3d,
        origin: list | GeometryModeler.Position,
        vector: list | GeometryModeler.Position,
        duplicate: bool = False,
        is_3d_comp: bool = False,
        duplicate_assignment: bool = True,
    ) -> list | bool:
        """Mirror a selection.

        Parameters
        ----------
        assignment : str, int, or Object3d
            Name or ID of the object.
        origin : int or float
            List of the ``[x, y, z]`` coordinates or the
            ``Application.Position`` object for the selection.
        duplicate : bool, optional
            Whether if duplicate the object before mirror or not. Default is ``False``.
        is_3d_comp : bool, optional
            Whether the component is 3D. The default is ``False``. If ``True``, the method
            tries to return the duplicated list of 3D components.
        vector : list
            List of the ``[x1, y1, z1]`` coordinates or
            the ``Application.Position`` object for the vector.
        duplicate_assignment : bool, optional
            Whether to duplicate selection assignments. The default is ``True``.

        Returns
        -------
        bool, list
            List of objects created or ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oEditor.Mirror
        >>> oEditor.DuplicateMirror

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.mirror(assignment="Box1", origin=[0, 0, 0], vector=[1, 0, 0])

        """
        selections = self.convert_to_selections(assignment)
        x_pos, y_pos, z_pos = self._pos_with_arg(origin)
        x_norm, y_norm, z_norm = self._pos_with_arg(vector)
        if duplicate:
            arg_1 = ["NAME:Selections", "Selections:=", selections, "NewPartsModelFlag:=", "Model"]
            arg_2 = [
                "NAME:DuplicateToMirrorParameters",
                "DuplicateMirrorBaseX:=",
                x_pos,
                "DuplicateMirrorBaseY:=",
                y_pos,
                "DuplicateMirrorBaseZ:=",
                z_pos,
                "DuplicateMirrorNormalX:=",
                x_norm,
                "DuplicateMirrorNormalY:=",
                y_norm,
                "DuplicateMirrorNormalZ:=",
                z_norm,
            ]
            arg_3 = ["NAME:Options", "DuplicateAssignments:=", duplicate_assignment]
            if is_3d_comp:
                orig_3d = [i for i in self.component_names]
            added_objs = self.oeditor.DuplicateMirror(arg_1, arg_2, arg_3)
            self.add_new_objects()
            if is_3d_comp:
                added_3d_comps = [i for i in self.component_names if i not in orig_3d]
                if added_3d_comps:
                    return added_3d_comps
                else:
                    return []
            return added_objs
        else:
            arg_1 = ["NAME:Selections", "Selections:=", selections, "NewPartsModelFlag:=", "Model"]
            arg_2 = [
                "NAME:MirrorParameters",
                "MirrorBaseX:=",
                x_pos,
                "MirrorBaseY:=",
                y_pos,
                "MirrorBaseZ:=",
                z_pos,
                "MirrorNormalX:=",
                x_norm,
                "MirrorNormalY:=",
                y_norm,
                "MirrorNormalZ:=",
                z_norm,
            ]
            self.oeditor.Mirror(arg_1, arg_2)
            return True

    @pyaedt_function_handler()
    def move(self, assignment: list | str, vector: list | GeometryModeler.Position) -> bool:
        """Move objects from a list.

        Parameters
        ----------
        assignment : list or str
            List of object IDs or object name.
        vector : list
            Vector of the direction move. It can be a list of the ``[x, y, z]``
            coordinates or a Position object.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oEditor.Move

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.move(assignment="Box1", vector=[1, 0, 0])

        """
        x_vec, y_vec, z_vec = self._pos_with_arg(vector)
        selections = self.convert_to_selections(assignment)

        arg_1 = ["NAME:Selections", "Selections:=", selections, "NewPartsModelFlag:=", "Model"]
        arg_2 = [
            "NAME:TranslateParameters",
            "TranslateVectorX:=",
            x_vec,
            "TranslateVectorY:=",
            y_vec,
            "TranslateVectorZ:=",
            z_vec,
        ]

        if self.oeditor is not None:
            self.oeditor.Move(arg_1, arg_2)
        return True

    @pyaedt_function_handler()
    def duplicate_around_axis(
        self,
        assignment: str | int | list | Object3d | UserDefinedComponent,
        axis: str | Axis,
        angle: int = 90,
        clones: int = 2,
        create_new_objects: bool = True,
        is_3d_comp: bool = False,
        duplicate_assignment: bool = True,
    ) -> tuple:
        """Duplicate a selection around an axis.

        Parameters
        ----------
        assignment : list, str, int, Object3d or UserDefinedComponent
            Name or ID of the object.
        axis : str
            Coordinate system axis or value of the :class:`ansys.aedt.core.generic.constants.Axis` enum.
        angle : float, optional
            Angle rotation in degees. The default is ``90``.
        clones : int or str, optional
            Number of clones. The default is ``2``.
        create_new_objects :
            Whether to create the copies as new objects. The
            default is ``True``.
        is_3d_comp : bool, optional
            If ``True``, the method will try to return the duplicated list of 3dcomponents. The default is ``False``.
        duplicate_assignment : bool, optional
            If True, the method duplicates selection assignments. The default value is ``True``.

        Returns
        -------
        tuple

        References
        ----------
        >>> oEditor.DuplicateAroundAxis

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> from ansys.aedt.core.generic.constants import Axis
        >>> app = Hfss()
        >>> box = app.modeler.create_box([0, 0, 0], [1, 1, 1])
        >>> app.modeler.duplicate_around_axis(assignment=box.name, axis=Axis.Z)

        """
        selections = self.convert_to_selections(assignment)

        vArg1 = ["NAME:Selections", "Selections:=", selections, "NewPartsModelFlag:=", "Model"]
        if isinstance(clones, float):
            clones = int(clones)
        vArg2 = [
            "NAME:DuplicateAroundAxisParameters",
            "CreateNewObjects:=",
            create_new_objects,
            "WhichAxis:=",
            GeometryOperators.cs_axis_str(axis),
            "AngleStr:=",
            self._app.value_with_units(angle, "deg"),
            "Numclones:=",
            str(clones),
        ]
        vArg3 = ["NAME:Options", "DuplicateAssignments:=", duplicate_assignment]

        if is_3d_comp:
            orig_3d = [i for i in self.component_names]

        self.add_new_objects()
        added_objs = self.oeditor.DuplicateAroundAxis(vArg1, vArg2, vArg3)
        self._duplicate_added_objects_tuple()
        if is_3d_comp:
            added_3d_comps = [i for i in self.component_names if i not in orig_3d]
            if added_3d_comps:
                return True, added_3d_comps
            else:  # pragma: no cover
                return False, []
        return True, list(added_objs)

    def _duplicate_added_objects_tuple(self):
        added_objects = self.add_new_objects()
        if added_objects:
            return True, added_objects
        else:
            return False, []

    @pyaedt_function_handler()
    def duplicate_along_line(
        self,
        assignment: str | int | list | Object3d,
        vector: list | GeometryModeler.Position,
        clones: int = 2,
        attach: bool = False,
        is_3d_comp: bool = False,
        duplicate_assignment: bool = True,
    ) -> tuple:
        """Duplicate a selection along a line.

        Parameters
        ----------
        assignment : list, str, int, :class:`ansys.aedt.core.modeler.cad.object_3d.Object3d`
            Name or ID of the object.
        vector : list
            List of ``[x1,y1,z1]`` coordinates or the Application.Position object for
            the vector.
        attach : bool, optional
            The default is ``False``.
        clones : int, optional
            Number of clones. The default is ``2``.
        is_3d_comp : bool, optional
            If True, the method will try to return the duplicated list of 3dcomponents. The default is ``False``.
        duplicate_assignment : bool, optional
            If True, the method duplicates selection assignments. The default value is ``True``.

        Returns
        -------
        tuple

        References
        ----------
        >>> oEditor.DuplicateAlongLine

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.duplicate_along_line(assignment="Box1", vector=[1, 0, 0])

        """
        selections = self.convert_to_selections(assignment)
        x_pos, y_pos, z_pos = self._pos_with_arg(vector)

        arg_1 = ["NAME:Selections", "Selections:=", selections, "NewPartsModelFlag:=", "Model"]
        arg_2 = [
            "NAME:DuplicateToAlongLineParameters",
            "CreateNewObjects:=",
            not attach,
            "XComponent:=",
            x_pos,
            "YComponent:=",
            y_pos,
            "ZComponent:=",
            z_pos,
            "Numclones:=",
            str(clones),
        ]
        arg_3 = ["NAME:Options", "DuplicateAssignments:=", duplicate_assignment]

        if is_3d_comp:
            orig_3d = [i for i in self.component_names]

        self.add_new_objects()
        self.oeditor.DuplicateAlongLine(arg_1, arg_2, arg_3)

        if is_3d_comp and not attach:
            added_3d_comps = [i for i in self.component_names if i not in orig_3d]
            if added_3d_comps:
                return True, added_3d_comps
            else:  # pragma: no cover
                return False, []

        if attach:
            return True, []
        return self._duplicate_added_objects_tuple()

    @pyaedt_function_handler()
    def thicken_sheet(
        self, assignment: str | int | list | Object3d, thickness: float | str, both_sides: bool = False
    ) -> Object3d:
        """Thicken the sheet of the selection.

        Parameters
        ----------
        assignment : list, str, int, :class:`ansys.aedt.core.modeler.cad.object_3d.Object3d`
            Name or ID of the object.
        thickness : float, str
            Amount to thicken the sheet by.
        both_sides : bool, optional
            Whether to thicken the sheet on both side. The default is ``False``.

        Returns
        -------
        ansys.aedt.core.modeler.cad.object_3d.Object3d

        References
        ----------
        >>> oEditor.ThickenSheet

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.thicken_sheet(assignment="Box1", thickness=[1, 2, 3])

        """
        selections = self.convert_to_selections(assignment)

        vArg1 = ["NAME:Selections", "Selections:=", selections, "NewPartsModelFlag:=", "Model"]
        vArg2 = ["NAME:SheetThickenParameters"]
        vArg2.append("Thickness:="), vArg2.append(self._app.value_with_units(thickness))
        vArg2.append("BothSides:="), vArg2.append(both_sides)

        self.oeditor.ThickenSheet(vArg1, vArg2)

        if isinstance(assignment, list):
            obj_list = []
            for objl in assignment:
                obj_list.append(self.update_object(objl))
            return obj_list
        return self.update_object(assignment)

    @pyaedt_function_handler()
    def sweep_along_normal(
        self, assignment: str | int | list | Object3d, faces: int | list, sweep_value: float = 0.1
    ) -> Object3d:
        """Sweep the selection along the vector.

        Parameters
        ----------
        assignment : list, str, int, :class:`ansys.aedt.core.modeler.cad.object_3d.Object3d`
            Name or ID of the object.
        faces : int or list
            Face or list of faces to sweep.
        sweep_value : float, optional
            Sweep value. The default is ``0.1``.

        Returns
        -------
        ansys.aedt.core.modeler.cad.object_3d.Object3d

        References
        ----------
        >>> oEditor.SweepFacesAlongNormal

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.sweep_along_normal(assignment="Box1", faces=[1])

        """
        if not isinstance(faces, list):
            faces = [faces]
        selections = self.convert_to_selections(assignment)
        vArg1 = ["NAME:Selections", "Selections:=", selections, "NewPartsModelFlag:=", "Model"]
        vArg2 = ["NAME:Parameters"]
        vArg2.append(
            [
                "NAME:SweepFaceAlongNormalToParameters",
                "FacesToDetach:=",
                faces,
                "LengthOfSweep:=",
                self._app.value_with_units(sweep_value),
            ]
        )

        objs = self._all_object_names
        self.oeditor.SweepFacesAlongNormal(vArg1, vArg2)
        self.cleanup_objects()
        objs2 = self._all_object_names
        obj = [i for i in objs2 if i not in objs]
        for el in obj:
            self._create_object(el)
        if obj:
            if len(obj) > 1:
                return [self.update_object(self[o]) for o in obj]
            else:
                return self.update_object(self[obj[0]])
        return False

    @pyaedt_function_handler()
    def sweep_along_vector(
        self,
        assignment: str | int | list | Object3d,
        sweep_vector: list,
        draft_angle: int = 0,
        draft_type: str = "Round",
    ) -> Object3d | list[Object3d]:
        """Sweep the selection along a vector.

        Parameters
        ----------
        assignment : list, str, int, :class:`ansys.aedt.core.modeler.cad.object_3d.Object3d`
            Name or ID of the object.
        sweep_vector : list
            List of ``[x1, y1, z1]`` coordinates or Application.Position object for
            the vector.
        draft_angle : float, optional
            Draft angle in degrees. The default is ``0``.
        draft_type : str
            Type of the draft. Options are ``"Round"``, ``"Natural"``,
            and ``"Extended"``. The default is ``"Round"``.

        Returns
        -------
        :class:`ansys.aedt.core.modeler.cad.object_3d.Object3d` or list of
        :class:`ansys.aedt.core.modeler.cad.object_3d.Object3d`
            One or more objects created.

        References
        ----------
        >>> oEditor.SweepAlongVector

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.sweep_along_vector(assignment="Box1", sweep_vector=[1, 0, 0])

        """
        selections = self.convert_to_selections(assignment)
        vectorx, vectory, vectorz = self._pos_with_arg(sweep_vector)
        vArg1 = ["NAME:Selections", "Selections:=", selections, "NewPartsModelFlag:=", "Model"]
        vArg2 = ["NAME:VectorSweepParameters"]
        vArg2.append("DraftAngle:="), vArg2.append(self._app.value_with_units(draft_angle, "deg"))
        vArg2.append("DraftType:="), vArg2.append(GeometryOperators.draft_type_str(draft_type))
        vArg2.append("SweepVectorX:="), vArg2.append(vectorx)
        vArg2.append("SweepVectorY:="), vArg2.append(vectory)
        vArg2.append("SweepVectorZ:="), vArg2.append(vectorz)

        self.oeditor.SweepAlongVector(vArg1, vArg2)

        if isinstance(assignment, list):
            res = []
            for sel_obj in assignment:
                res.append(self.update_object(sel_obj))
            return res
        else:
            return self.update_object(assignment)

    @pyaedt_function_handler()
    def sweep_along_path(
        self,
        assignment: str | int | list | Object3d,
        sweep_object: str | int,
        draft_angle: int = 0,
        draft_type: str = "Round",
        is_check_face_intersection: bool = False,
        twist_angle: int = 0,
    ) -> bool:
        """Sweep the selection along a path.

        Parameters
        ----------
        assignment : list, str, int, :class:`ansys.aedt.core.modeler.cad.object_3d.Object3d`
            Name or ID of the object.
        sweep_object : str, int
            Name or ID of the sweep.
        draft_angle : float, optional
            Draft angle in degrees. The default is ``0``.
        draft_type : str
            Type of the draft. Options are ``"Round"``, ``"Natural"``,
            and ``"Extended"``. The default is ``"Round"``.
        is_check_face_intersection : bool, optional
            The default is ``False``.
        twist_angle : float, optional
           Twist angle in degrees. The default is ``0``.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oEditor.SweepAlongPath

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.sweep_along_path(assignment="Box1", sweep_object=1)

        """
        selections = self.convert_to_selections(assignment) + "," + self.convert_to_selections(sweep_object)
        vArg1 = ["NAME:Selections", "Selections:=", selections, "NewPartsModelFlag:=", "Model"]
        vArg2 = ["NAME:PathSweepParameters"]
        vArg2.append("DraftAngle:="), vArg2.append(self._app.value_with_units(draft_angle, "deg"))
        vArg2.append("DraftType:="), vArg2.append(GeometryOperators.draft_type_str(draft_type))
        vArg2.append("CheckFaceFaceIntersection:="), vArg2.append(is_check_face_intersection)
        vArg2.append("TwistAngle:="), vArg2.append(str(twist_angle) + "deg")

        self.oeditor.SweepAlongPath(vArg1, vArg2)

        if isinstance(assignment, list):
            res = []
            for sel_obj in assignment:
                res.append(self.update_object(sel_obj))
            return res
        else:
            return self.update_object(assignment)

    @pyaedt_function_handler()
    def sweep_around_axis(
        self,
        assignment: str | int | list | Object3d,
        axis: "Axis",
        sweep_angle: int = 360,
        draft_angle: int = 0,
        number_of_segments: int = 0,
    ) -> bool:
        """Sweep the selection around the axis.

        Parameters
        ----------
        assignment : list, str, int, :class:`ansys.aedt.core.modeler.cad.object_3d.Object3d`
            Name or ID of the object.
        axis :
            Coordinate system axis or value of the :class:`ansys.aedt.core.generic.constants.Axis` enum.
        sweep_angle : float
            Sweep angle in degrees. The default is ``360``.
        draft_angle : float
            Draft angle in degrees. The default is ``0``.
        number_of_segments : int, optional
            Number of segments of the sweep operation. Default is ``0``.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oEditor.SweepAroundAxis

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.sweep_around_axis(assignment="Box1", axis="Z")

        """
        selections = self.convert_to_selections(assignment)

        vArg1 = ["NAME:Selections", "Selections:=", selections, "NewPartsModelFlag:=", "Model"]
        vArg2 = [
            "NAME:AxisSweepParameters",
            "DraftAngle:=",
            self._app.value_with_units(draft_angle, "deg"),
            "DraftType:=",
            "Round",
            "CheckFaceFaceIntersection:=",
            False,
            "SweepAxis:=",
            GeometryOperators.cs_axis_str(axis),
            "SweepAngle:=",
            self._app.value_with_units(sweep_angle, "deg"),
            "NumOfSegments:=",
            str(number_of_segments),
        ]

        self.oeditor.SweepAroundAxis(vArg1, vArg2)

        if isinstance(assignment, list):
            res = []
            for sel_obj in assignment:
                res.append(self.update_object(sel_obj))
            return res
        else:
            return self.update_object(assignment)

    @pyaedt_function_handler()
    def section(
        self,
        assignment: str | int | list | Object3d,
        plane: str,
        create_new: bool = True,
        section_cross_object: bool = False,
    ) -> bool:
        """Section the selection.

        Parameters
        ----------
        assignment : list, str, int, or  :class:`ansys.aedt.core.modeler.cad.object_3d.Object3d`
            One or more objects to section.
        plane : str
            Coordinate plane.
            Choices for the coordinate plane are ``"XY"``, ``"YZ"``, and ``"ZX"``.'
        create_new : bool, optional
            The default is ``True``, but this parameter has no effect.
        section_cross_object : bool, optional
            The default is ``False``, but this parameter has no effect.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oEditor.Section

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.section(assignment="Box1", plane="XY")

        """
        section_plane = GeometryOperators.cs_plane_to_plane_str(plane)

        selections = self.convert_to_selections(assignment)

        self.oeditor.Section(
            ["NAME:Selections", "Selections:=", selections, "NewPartsModelFlag:=", "Model"],
            [
                "NAME:SectionToParameters",
                "CreateNewObjects:=",
                create_new,
                "SectionPlane:=",
                section_plane,
                "SectionCrossObject:=",
                section_cross_object,
            ],
        )
        self.refresh_all_ids()
        return True

    @pyaedt_function_handler()
    def separate_bodies(
        self, assignment: str | int | list | Object3d, create_group: bool = False
    ) -> list[Object3d] | bool:
        """Separate bodies of the selection.

        Parameters
        ----------
        assignment : list, str
            List of objects to separate.
        create_group : bool, optional
            Whether to create a group. The default is ``False``.

        Returns
        -------
        :class:`ansys.aedt.core.modeler.cad.object_3d.Object3d` or bool
            3D object.
            ``False`` when failed.

        References
        ----------
        >>> oEditor.SeparateBody

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.separate_bodies(assignment="Box1")

        """
        try:
            selections = self.convert_to_selections(assignment)
            all_objs = [i for i in self.object_names]
            self.oeditor.SeparateBody(
                ["NAME:Selections", "Selections:=", selections, "NewPartsModelFlag:=", "Model"],
                ["CreateGroupsForNewObjects:=", create_group],
            )
            self.refresh_all_ids()
            new_objects_list_names = [selections] + [i for i in self.object_names if i not in all_objs]
            new_objects_list = []
            for obj in self.object_list:
                for new_obj in new_objects_list_names:
                    if obj.name == new_obj:
                        new_objects_list.append(obj)
            return new_objects_list
        except Exception:
            return False

    @pyaedt_function_handler()
    def rotate(
        self,
        assignment: str | int | list | Object3d,
        axis: str | Axis | int,
        angle: float | int | str = 90.0,
        units: str = "deg",
    ) -> bool:
        """Rotate the selection.

        Parameters
        ----------
        assignment :  list, str, int, or  :class:`ansys.aedt.core.modeler.cad.object_3d.Object3d`
             ID of the object.
        axis : str, Axis, or int
            Coordinate system axis or value of the :class:`ansys.aedt.core.generic.constants.Axis` enum.
        angle : float, str
            Angle of rotation. The units, defined by ``unit``, can be either
            degrees or radians. The default is ``90.0``.
        units : text, optional
             Units for the angle. Options are ``"deg"`` or ``"rad"``.
             The default is ``"deg"``.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oEditor.Rotate

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.rotate(assignment="Box1", axis="Z")

        """
        selections = self.convert_to_selections(assignment)
        vArg1 = ["NAME:Selections", "Selections:=", selections, "NewPartsModelFlag:=", "Model"]
        vArg2 = ["NAME:RotateParameters"]
        vArg2.append("RotateAxis:="), vArg2.append(GeometryOperators.cs_axis_str(axis))
        vArg2.append("RotateAngle:="), vArg2.append(self._app.value_with_units(angle, units))

        if self.oeditor is not None:
            self.oeditor.Rotate(vArg1, vArg2)

        return True

    @pyaedt_function_handler()
    def subtract(
        self,
        blank_list: str | int | list | Object3d,
        tool_list: str | int | list | Object3d,
        keep_originals: bool = True,
    ) -> bool:
        """Subtract objects.

        Parameters
        ----------
        blank_list : str, Object3d, int or List of str, int and Object3d.
            List of objects to subtract from. The list can be of
            either :class:`ansys.aedt.core.modeler.cad.object_3d.Object3d` objects or object IDs.
        tool_list : list, str
            List of objects to subtract. The list can be of
            either Object3d objects or object IDs.
        keep_originals : bool, optional
            Whether to keep the original objects. The default is ``True``.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oEditor.Subtract

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> from ansys.aedt.core.generic.constants import Axis
        >>> app = Hfss()
        >>> c1 = app.modeler.create_cylinder(Axis.X, [0, 0, 0], 10.0, 200)
        >>> c2 = app.modeler.create_cylinder(Axis.X, [0, 0, 0], 3.0, 200)
        >>> app.modeler.subtract(c1, c2, keep_originals=True)

        """
        szList = self.convert_to_selections(blank_list)
        szList1 = self.convert_to_selections(tool_list)

        vArg1 = ["NAME:Selections", "Blank Parts:=", szList, "Tool Parts:=", szList1]
        vArg2 = ["NAME:SubtractParameters", "KeepOriginals:=", keep_originals]

        self.oeditor.Subtract(vArg1, vArg2)

        if not keep_originals:
            self.cleanup_objects()

        return True

    @pyaedt_function_handler()
    def imprint(
        self,
        blank_list: str | int | list | Object3d,
        tool_list: str | int | list | Object3d,
        keep_originals: bool = True,
    ) -> bool:
        """Imprint an object list on another object list.

        Parameters
        ----------
        blank_list : list of Object3d or list of int
            List of objects to imprint from. The list can be of
            either :class:`ansys.aedt.core.modeler.cad.object_3d.Object3d` objects or object IDs.
        tool_list : list of Object3d or list of int
            List of objects to imprint. The list can be of
            either Object3d objects or object IDs.
        keep_originals : bool, optional
            Whether to keep the original objects. The default is ``True``.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oEditor.Imprint

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> box1 = app.modeler.create_box([0, 0, 0], [10, 10, 10], name="Box1")
        >>> box2 = app.modeler.create_box([5, 5, 0], [10, 10, 10], name="Box2")
        >>> app.modeler.imprint(blank_list=[box1], tool_list=[box2])

        """
        szList = self.convert_to_selections(blank_list)
        szList1 = self.convert_to_selections(tool_list)

        vArg1 = ["NAME:Selections", "Blank Parts:=", szList, "Tool Parts:=", szList1]
        vArg2 = ["NAME:ImprintParameters", "KeepOriginals:=", keep_originals]

        self.oeditor.Imprint(vArg1, vArg2)
        if not keep_originals:
            self.cleanup_objects()
        return True

    @pyaedt_function_handler()
    def _imprint_projection(
        self, tool_list, keep_originals: bool = True, normal: bool = True, vector_direction=None, distance: str = "1mm"
    ) -> bool:
        szList1 = self.convert_to_selections(tool_list)

        varg1 = ["NAME:Selections", "Selections:=", szList1]
        varg2 = [
            "NAME:ImprintProjectionParameters",
            "KeepOriginals:=",
            keep_originals,
            "NormalProjection:=",
            normal,
        ]
        if not normal:
            varg2.append("Distance:=")
            varg2.append(self._app.value_with_units(distance))
            varg2.append("DirectionX:=")
            varg2.append(self._app.value_with_units(vector_direction[0]))
            varg2.append("DirectionY:=")
            varg2.append(self._app.value_with_units(vector_direction[1]))
            varg2.append("DirectionZ:=")
            varg2.append(self._app.value_with_units(vector_direction[2]))

        self.oeditor.ImprintProjection(varg1, varg2)
        if not keep_originals:
            self.cleanup_objects()
        return True

    @pyaedt_function_handler()
    def imprint_normal_projection(
        self,
        assignment: list,
        keep_originals: bool = True,
    ) -> bool:
        """Imprint the normal projection of objects over a sheet.

        Parameters
        ----------
        assignment : list
            List of objects to imprint. The list can be of
            either Object3d objects or object IDs.
        keep_originals : bool, optional
            Whether to keep the original objects. The default is ``True``.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oEditor.ImprintProjection

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.imprint_normal_projection(assignment="Box1")

        """
        return self._imprint_projection(assignment, keep_originals, True)

    @pyaedt_function_handler()
    def imprint_vector_projection(
        self,
        assignment: list,
        vector_points: list,
        distance: str | int,
        keep_originals: bool = True,
    ) -> bool:
        """Imprint the projection of objects over a sheet with a specified vector and distance.

        Parameters
        ----------
        assignment : list
            List of objects to imprint. The list can be of
            either Object3d objects or object IDs.
        vector_points : list
            List of [x,y,z] vector projection.
        distance : str, int
            Distance of Projection.
        keep_originals : bool, optional
            Whether to keep the original objects. The default is ``True``.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oEditor.ImprintProjection

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.imprint_vector_projection(assignment="Box1", vector_points=[0, 0, 0], distance=1)

        """
        return self._imprint_projection(assignment, keep_originals, False, vector_points, distance)

    @pyaedt_function_handler()
    def purge_history(self, assignment: list, non_model: bool = False) -> bool:
        """Purge history objects from object names.

        Parameters
        ----------
        assignment : list
            List of object names to purge.
        non_model : bool, optional
            Convert new parts to non-model objects. The default is ``False``.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oEditor.PurgeHistory

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> cylinder1 = app.modeler.create_cylinder(orientation="X", origin=[5, 0, 0], radius=1, height=20)
        >>> app.modeler.purge_history(assignment=cylinder1)

        """
        szList = self.convert_to_selections(assignment)

        new_parts = "NonModel"
        if not non_model:
            new_parts = "Model"

        vArg1 = ["NAME:Selections", "Selections:=", szList, "NewPartsModelFlag:=", new_parts]

        self.oeditor.PurgeHistory(vArg1)
        return True

    @pyaedt_function_handler()
    def get_model_bounding_box(self) -> list:
        """Retrieve the model bounding box.

        Returns
        -------
        List
            List of six float values representing the bounding box
            in the form ``[min_x, min_y, min_z, max_x, max_y, max_z]``.

        References
        ----------
        >>> oEditor.GetModelBoundingBox

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.get_model_bounding_box()

        """
        bb = list(self.oeditor.GetModelBoundingBox())
        bound = [float(b) for b in bb]
        return bound

    @pyaedt_function_handler()
    def unite(self, assignment: list, purge: bool = False, keep_originals: bool = False) -> str | bool:
        """Unite objects from a list.

        Parameters
        ----------
        assignment : list, str
            List of objects to unite.
        purge : bool, optional
            Purge history after unite. Default is False.
        keep_originals : bool, optional
            Keep original objects used for the operation. Default is False.

        Returns
        -------
        str
            The united object that is the first in the list.

        References
        ----------
        >>> oEditor.Unite

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.unite(assignment="Box1")

        """
        slice = min(100, len(assignment))
        num_objects = len(assignment)
        remaining = num_objects
        objs_groups = []
        while remaining > 1:
            objs = assignment[:slice]
            selections = self.convert_to_selections(objs)
            arg_1 = ["NAME:Selections", "Selections:=", selections]
            arg_2 = ["NAME:UniteParameters", "KeepOriginals:=", keep_originals]
            if settings.aedt_version > "2022.2":
                arg_2 += ["TurnOnNBodyBoolean:=", True]
            self.oeditor.Unite(arg_1, arg_2)
            if selections.split(",")[0] in self.unclassified_names:  # pragma: no cover
                self.logger.error("Error in uniting objects.")
                self._odesign.Undo()
                self.cleanup_objects()
                return False
            elif purge:
                self.purge_history(objs[0])
            objs_groups.append(objs[0])
            remaining -= slice
            if remaining > 0:
                assignment = assignment[slice:]
        if remaining > 0:
            objs_groups.extend(assignment)
        self.cleanup_objects()
        if len(objs_groups) > 1:
            return self.unite(objs_groups, purge=purge)
        self.logger.info(f"Union of {num_objects} objects has been executed.")
        return self.convert_to_selections(assignment[0], False)

    @pyaedt_function_handler()
    def clone(self, assignment: list) -> tuple[bool, list]:
        """Clone objects from a list of object IDs.

        Parameters
        ----------
        assignment : list
            List of object IDs.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.
        list
            List of names of objects cloned when successful.

        References
        ----------
        >>> oEditor.Copy
        >>> oEditor.Paste

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.clone(assignment="Box1")

        """
        self.copy(assignment)
        new_objects = self.paste()
        return True, new_objects

    @pyaedt_function_handler()
    def copy(self, assignment: list) -> list | None:
        """Copy objects to the clipboard.

        Parameters
        ----------
            assignment : list
                List of objects (IDs or names).

        Returns
        -------
            list
                List of names of the objects copied when successful.

        References
        ----------
        >>> oEditor.Copy

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.copy(assignment="Box1")

        """
        # convert to string

        try:
            selections = self.convert_to_selections(assignment)
            vArg1 = ["NAME:Selections", "Selections:=", selections]
            self.oeditor.Copy(vArg1)
            return selections
        except AttributeError:  # pragma: no cover
            self.logger.error("Unable to copy selections to clipboard.")
            return None

    @pyaedt_function_handler()
    def paste(self) -> list:
        """Paste objects from the clipboard.

        Returns
        -------
        list
            List of passed objects.

        References
        ----------
        >>> oEditor.Paste

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.paste()

        """
        self.add_new_objects()
        self.oeditor.Paste()
        new_objects = self.add_new_objects()
        return new_objects

    @pyaedt_function_handler()
    def intersect(self, assignment: list, keep_originals: bool = False) -> str | None:
        """Intersect objects from a list.

        Parameters
        ----------
        assignment : list
            List of objects.
        keep_originals : bool, optional
            Whether to keep the original object. The default is ``False``.

        Returns
        -------
        str
            Retrieve the resulting 3D Object when succeeded.

        References
        ----------
        >>> oEditor.Intersect

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.intersect(assignment="Box1")

        """
        unclassified = list(self.oeditor.GetObjectsInGroup("Unclassified"))
        selections = self.convert_to_selections(assignment)

        vArg1 = ["NAME:Selections", "Selections:=", selections]
        vArg2 = ["NAME:IntersectParameters", "KeepOriginals:=", keep_originals]

        self.oeditor.Intersect(vArg1, vArg2)
        unclassified1 = list(self.oeditor.GetObjectsInGroup("Unclassified"))
        if unclassified != unclassified1:  # pragma: no cover
            self._odesign.Undo()
            self.logger.error("Error in intersection. Reverting Operation")
            return
        self.cleanup_objects()
        self.logger.info("Intersection Succeeded")
        return self.convert_to_selections(assignment[0], False)

    @pyaedt_function_handler()
    def detach_faces(self, assignment: list, faces: list | int | FacePrimitive) -> list[Object3d]:
        """Section the object.

        Parameters
        ----------
        assignment : Object3d or str
            Object from which to detach faces.
        faces : List[FacePrimitive] or List[int] or int or FacePrimitive
            Face or faces to detach from the object.

        Returns
        -------
        list[:class:`ansys.aedt.core.modeler.cad.object_3d.Object3d`]
            List of objects resulting from the operation (including the original one).

        References
        ----------
        >>> oEditor.DetachFaces

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.detach_faces(assignment="Box1", faces=[1])

        """
        if isinstance(assignment, str):
            assignment = self._modeler[assignment]
        if isinstance(faces, FacePrimitive) or isinstance(faces, int):
            faces = [faces]
        if isinstance(faces[0], FacePrimitive):
            faces = [f.id for f in faces]
        result = self.oeditor.DetachFaces(
            ["NAME:Selections", "Selections:=", assignment.name, "NewPartsModelFlag:=", "Model"],
            ["NAME:Parameters", ["NAME:DetachFacesToParameters", "FacesToDetach:=", faces]],
        )
        return [assignment] + [self._modeler[o] for o in result]

    @pyaedt_function_handler()
    def connect(self, assignment: list) -> list[Object3d] | bool:
        """Connect objects from a list.

        Parameters
        ----------
        assignment : list
            List of objects.

        Returns
        -------
        :class:`ansys.aedt.core.modeler.cad.object_3d.Object3d.Object3d` or bool
            3D object.
            ``False`` when failed.

        References
        ----------
        >>> oEditor.Connect

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.connect(assignment="Box1")

        """
        try:
            unclassified_before = list(self.unclassified_names)
            selections = self.convert_to_selections(assignment)
            selections_list = selections.split(",")
            vArg1 = ["NAME:Selections", "Selections:=", selections]

            self.oeditor.Connect(vArg1)
            if unclassified_before != self.unclassified_names:  # pragma: no cover
                self._odesign.Undo()
                self.logger.error("Error in connection. Reverting Operation")
                return False

            self.cleanup_objects()
            self.logger.info("Connection Correctly created")

            self.refresh_all_ids()
            selected_names = set(selections_list) & set(self.object_names)
            object_list = self.object_list.copy()
            objects_list_after_connection = [obj for obj in object_list if obj.name in selected_names]
            return objects_list_after_connection
        except Exception:
            return False

    @pyaedt_function_handler()
    def chassis_subtraction(self, chassis_part: str) -> bool:
        """Subtract all non-vacuum objects from the main chassis object.

        Parameters
        ----------
        chassis_part : str
            Name of the main chassis object.

        References
        ----------
        >>> oEditor.Subtract

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.chassis_subtraction(chassis_part=1)

        """
        self.logger.info("Subtract all objects from Chassis object - exclude vacuum objs")
        mat_names = self._omaterial_manager.GetNames()
        num_obj_start = self.oeditor.GetNumObjects()
        blank_part = chassis_part
        # in main code this object will need to be determined automatically eg by name such as chassis or sheer size
        self.logger.info("Blank Part in Subtraction = " + str(blank_part))
        # Check if blank part exists, if not, skip subtraction
        tool_parts = list(self.oeditor.GetObjectsInGroup("Solids"))
        tool_parts.remove(blank_part)
        for mat in mat_names:
            if str(mat).lower() == "vacuum":
                objnames = self.oeditor.GetObjectsByMaterial(mat)
                for obj in objnames:
                    tool_parts.remove(obj)
                # tool_parts_final=list(set(tool_parts).difference(set(objnames)))
        tool_parts = ",".join(tool_parts)
        num_obj_end = self.oeditor.GetNumObjects()
        res = self.subtract(blank_part, tool_parts, True)
        self.logger.info("Subtraction Objs - Initial: " + str(num_obj_start) + "  ,  Final: " + str(num_obj_end))
        return res

    @pyaedt_function_handler()
    def _offset_on_plane(self, i: int, offset: int) -> tuple[int, int, int]:
        """Offset the object on a plane.

        Parameters
        ----------
        i : int

        offset :
            Offset to apply.

        Returns
        -------
        tuple
           Position of object after offset is applied.

        """
        if i > 7:
            off1 = 0
        elif i % 4 == 0 or i % 4 == 1:
            off1 = offset
        else:
            off1 = -offset
        if 3 < i < 8:
            off2 = 0
        elif i % 2 == 0:
            off2 = offset
        else:
            off2 = -offset
        if i < 4:
            off3 = 0
        elif i != 4 and i != 7 and i != 8 and i != 11:
            off3 = -offset
        else:
            off3 = +offset
        return off1, off2, off3

    @pyaedt_function_handler()
    def check_plane(self, assignment: str | int, face_location: list, offset: int = 1) -> str | None:
        """Check for the plane that is defined as the face for an object.

        Parameters
        ----------
        assignment : str | int
            Name of the object.
        face_location : list
            List of the ``[x, y, z]`` coordinates for the position of the face.
        offset : optional
            Offset to apply. The default is ``1``.

        Returns
        -------
        str
            Name of the plane. It can be "XY", "XZ" or "YZ".

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.check_plane(assignment="Box1", face_location=[1])

        """
        x_vec, y_vec, z_vec = self._pos_with_arg(face_location)

        if isinstance(assignment, int):
            assignment = self.objects[assignment].name
        plane = None
        found = False
        i = 0
        while not found:
            off1, off2, off3 = self._offset_on_plane(i, offset)
            arg_1 = [
                "NAME:FaceParameters",
                "BodyName:=",
                assignment,
                "XPosition:=",
                x_vec + "+" + self._app.value_with_units(off1),
                "YPosition:=",
                y_vec + "+" + self._app.value_with_units(off2),
                "ZPosition:=",
                z_vec + "+" + self._app.value_with_units(off3),
            ]
            try:
                _ = self.oeditor.GetFaceByPosition(arg_1)
                if i < 4:
                    plane = "XY"
                elif i < 8:
                    plane = "XZ"
                else:
                    plane = "YZ"
                found = True
            except Exception:
                i = i + 1
                if i > 11:
                    found = True

        return plane

    @pyaedt_function_handler()
    def get_matched_object_name(self, search_string: str) -> str:
        """Retrieve the name of the matched object.

        Parameters
        ----------
        search_string : str
            Text string to search for.


        Returns
        -------
        str
            Name of the matched object.

        References
        ----------
        >>> oEditor.GetMatchedObjectName

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.get_matched_object_name(search_string=1)

        """
        return self.oeditor.GetMatchedObjectName(search_string)

    @pyaedt_function_handler()
    def clean_objects_name(self, main_part_name: str) -> bool:
        """Clean the names of the objects for a main part.

        Parameters
        ----------
        main_part_name : str
            Name of the main part.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oEditor.RenamePart

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.clean_objects_name(main_part_name=1)

        """
        cad_suffix = main_part_name + "_"
        names = self.oeditor.GetMatchedObjectName(cad_suffix + "*")
        for name in names:
            args = [
                "NAME:Rename Data",
                "Old Name:=",
                name,
                "New Name:=",
                name.replace(cad_suffix, ""),
            ]
            self.oeditor.RenamePart(args)
        return True

    @pyaedt_function_handler()
    def create_airbox(self, offset: int = 0, offset_type: str = "Absolute", name: str = "AirBox_Auto") -> int:
        """Create an airbox that is as big as the bounding extension of the project.

        Parameters
        ----------
        offset :
            Double offset value to apply on the airbox faces versus the bounding box.
            The default is ``0``.
        offset_type : str
            Type of the offset. Options are ``"Absolute"`` and ``"Relative"``.
            The default is ``"Absolute"``. If ``"Relative"``, the offset input
            is between 0 and 100.
        name : str, optional
            Name of the airbox. The default is ``"AirBox_Auto"``.

        Returns
        -------
        int
            ID of the airbox created.

        References
        ----------
        >>> oEditor.CreateBox

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.create_airbox(name="MyObject", offset="1mm")

        """
        self.logger.info("Adding Airbox to the Bounding ")

        bound = self.get_model_bounding_box()
        if offset_type == "Absolute":
            offset1 = offset2 = offset3 = offset
        else:
            offset1 = (bound[3] - bound[0]) * offset / 100
            offset2 = (bound[4] - bound[1]) * offset / 100
            offset3 = (bound[5] - bound[2]) * offset / 100
        startpos = self.Position(bound[0] - offset1, bound[1] - offset2, bound[2] - offset3)

        dim = []
        dim.append(bound[3] - bound[0] + 2 * offset1)
        dim.append(bound[4] - bound[1] + 2 * offset2)
        dim.append(bound[5] - bound[2] + 2 * offset3)
        airid = self.create_box(startpos, dim, name)
        return airid

    @pyaedt_function_handler()
    def create_air_region(
        self,
        x_pos: int = 0,
        y_pos: int = 0,
        z_pos: int = 0,
        x_neg: int = 0,
        y_neg: int = 0,
        z_neg: int = 0,
        is_percentage: bool = True,
    ) -> Object3d:
        """Create an air region.

        Parameters
        ----------
        x_pos : float or str, optional
            If float, padding in the +X direction in modeler units.
            If str, padding with units in the +X direction.
            The default is ``0``.
        y_pos : float or str, optional
            If float, padding in the +Y direction in modeler units.
            If str, padding with units in the +Y direction.
            The default is ``0``.
        z_pos : float or str, optional
            If float, padding in the +Z direction in modeler units.
            If str, padding with units in the +Z direction.
            The default is ``0``.
        x_neg : float or str, optional
            If float, padding in the -X direction in modeler units.
            If str, padding with units in the -X direction.
            The default is ``0``.
        y_neg : float or str, optional
            If float, padding in the -Y direction in modeler units.
            If str, padding with units in the -Y direction.
            The default is ``0``.
        z_neg : float or str, optional
            If float, padding in the -Z direction in modeler units.
            If str, padding with units in the -Z direction.
            The default is ``0``.
        is_percentage : bool, optional
            Region definition in percentage or absolute value. The default is `True``.

        Returns
        -------
        :class:`ansys.aedt.core.modeler.cad.object_3d.Object3d`
            3D object.

        References
        ----------
        >>> oEditor.CreateRegion

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.create_air_region(x_pos=[1, 2, 3], y_pos=[1, 2, 3])

        """
        return self.create_region(pad_percent=[x_pos, x_neg, y_pos, y_neg, z_pos, z_neg], is_percentage=is_percentage)

    @pyaedt_function_handler()
    def edit_region_dimensions(self, values: list, padding_types: list | None = None, name: str = "Region") -> bool:
        """Modify the dimensions of the region.

        Parameters
        ----------
        values : list
            List of the padding percentages along all six directions in
            the form ``[+X, -X, +Y, -Y, +Z, -Z]``.
        padding_types : list, optional
            Padding types along all six directions. Available options are ``"Percentage Offset"``,
            ``"Transverse Percentage Offset"``, ``"Absolute Offset"`` and ``"Absolute Position"``.
            The default is ``None``, in which case the existing padding types are not modified.
        name : str, optional
            Name of the region. The default is ``"Region"``.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oEditor.ChangeProperty

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.edit_region_dimensions(values=[20, 30, 40, 50, 60, 70])

        """
        arg = ["NAME:AllTabs"]
        arg2 = ["NAME:Geometry3DCmdTab", ["NAME:PropServers", f"{name}:CreateRegion:1"]]
        arg3 = ["NAME:ChangedProps"]
        p = ["+X", "-X", "+Y", "-Y", "+Z", "-Z"]
        for label, value in zip(p, values):
            padding = []
            padding.append("NAME:" + label + " Padding Data")
            padding.append("Value:=")
            padding.append(str(value))
            arg3.append(padding)
        if padding_types:
            for label, value in zip(p, padding_types):
                padding = []
                padding.append("NAME:" + label + " Padding Type")
                padding.append("Value:=")
                padding.append(str(value))
                arg3.append(padding)
        arg2.append(arg3)
        arg.append(arg2)
        self.oeditor.ChangeProperty(arg)
        return True

    @pyaedt_function_handler()
    def edit_subregion_dimensions(self, name: str, values: list, padding_types: list | None = None) -> bool:
        """Modify the dimensions of the subregion.

        Parameters
        ----------
        name : str
            Name of the subregion.
        values : list
            List of the padding percentages along all six directions in
            the form ``[+X, -X, +Y, -Y, +Z, -Z]``.
        padding_types : list, optional
            Padding types along all six directions. Available options are ``"Percentage Offset"``,
            ``"Transverse Percentage Offset"``, ``"Absolute Offset"`` and ``"Absolute Position"``.
            The default is ``None``, in which case the existing padding types are not modified.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oEditor.ChangeProperty

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> padding_types = 6 * ["Percentage Offset"]
        >>> app.modeler.edit_subregion_dimensions(
        ...     values=[20, 30, 40, 50, 60, 70], padding_types=padding_types, name="Subregion1"
        ... )

        """
        arg = ["NAME:AllTabs"]
        arg2 = ["NAME:Geometry3DCmdTab", ["NAME:PropServers", f"{name}:CreateSubRegion:1"]]
        arg3 = ["NAME:ChangedProps"]
        p = ["+X", "-X", "+Y", "-Y", "+Z", "-Z"]
        for label, value in zip(p, values):
            padding = []
            padding.append("NAME:" + label + " Padding Data")
            padding.append("Value:=")
            padding.append(str(value))
            arg3.append(padding)
        if padding_types:
            for label, value in zip(p, padding_types):
                padding = []
                padding.append("NAME:" + label + " Padding Type")
                padding.append("Value:=")
                padding.append(str(value))
                arg3.append(padding)
        arg2.append(arg3)
        arg.append(arg2)
        self.oeditor.ChangeProperty(arg)
        return True

    @pyaedt_function_handler()
    def create_face_list(self, assignment: list, name: str = None) -> Lists | bool:
        """Create a list of faces given a list of face ID or a list of objects.

        .. warning::

            This method will be deprecated in future releases.
            It is maintained for backward compatibility.
            Use `create_named_selection` for AEDT releases >= 2026.1.

        Parameters
        ----------
        assignment : list
            List of face ID or list of objects

        name : str, optional
           Name of the new list.

        Returns
        -------
        :class:`ansys.aedt.core.modeler.Modeler.Lists`
            List object when successful, ``False`` when failed.

        References
        ----------
        >>> oEditor.CreateEntityList
        """
        warnings.warn(
            "`create_face_list` will soon be deprecated and will be removed in future releases."
            "For AEDT version >= 2026.1 use `create_named_selection` instead.",
            FutureWarning,
            stacklevel=2,
        )
        if name:
            for i in self.user_lists:
                if i.name == name:
                    self.logger.warning("A List with the specified name already exists!")
                    return i
        assignment = self.convert_to_selections(assignment, True)
        user_list = Lists(self)
        list_type = "Face"
        if user_list:
            result = user_list.create(assignment=assignment, name=name, entity_type=list_type)
            if result:
                return user_list
            else:  # pragma: no cover
                self._app.logger.error("Wrong object definition. Review object list and type")
                return False
        else:  # pragma: no cover
            self._app.logger.error("User list object could not be created")
            return False

    @pyaedt_function_handler()
    def create_object_list(self, assignment: list, name: str | None = None) -> Lists | bool:
        """Create an object list given a list of object names.

        .. warning::

            This method will be deprecated in future releases.
            It is maintained for backward compatibility.
            Use `create_named_selection` for AEDT releases >= 2026.1.

        Parameters
        ----------
        assignment : list
            List of object names.
        name : str, optional
            Name of the new object list.

        Returns
        -------
        :class:`ansys.aedt.core.modeler.Modeler.Lists`
            List object when successful, ``False`` when failed.

        References
        ----------
        >>> oEditor.CreateEntityList
        """
        warnings.warn(
            "`create_object_list` will soon be deprecated and will be removed in future releases."
            "For AEDT version >= 2026.1 use `create_named_selection` instead.",
            FutureWarning,
            stacklevel=2,
        )
        if name:
            for i in self.user_lists:
                if i.name == name:
                    self.logger.warning("A List with the specified name already exists!")
                    return i
        assignment = self.convert_to_selections(assignment, True)
        user_list = Lists(self)
        list_type = "Object"
        if user_list:
            result = user_list.create(assignment=assignment, name=name, entity_type=list_type)
            if result:
                return user_list
            else:  # pragma: no cover
                self._app.logger.error("Wrong object definition. Review object list and type")
                return False
        else:  # pragma: no cover
            self._app.logger.error("User list object could not be created")
            return False

    @pyaedt_function_handler()
    def generate_object_history(self, assignment: str | int, non_model: bool = False) -> bool:
        """Generate history for the object.

        Parameters
        ----------
        assignment : str or int
            Name of the history object.
        non_model : bool, optional
            Convert new parts to non-model objects. The default is ``False``.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oEditor.GenerateHistory

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> cylinder1 = hfss.modeler.create_cylinder(orientation="X", origin=[5, 0, 0], radius=1, height=20)
        >>> aedtapp.modeler.purge_history(assignment=cylinder1)
        >>> aedtapp.modeler.generate_object_history(assignment=cylinder1)

        """
        assignment = self.convert_to_selections(assignment)

        new_parts = "NonModel"
        if not non_model:
            new_parts = "Model"

        self.oeditor.GenerateHistory(
            ["NAME:Selections", "Selections:=", assignment, "NewPartsModelFlag:=", new_parts, "UseCurrentCS:=", True]
        )
        self.cleanup_objects()
        return True

    @pyaedt_function_handler()
    def create_faceted_bondwire_from_true_surface(
        self, assignment: str, direction: list, min_size: float = 0.2, number_of_segments: int = 8
    ) -> str | bool:
        """Create a faceted bondwire from an existing true surface bondwire.

        Parameters
        ----------
        assignment : str
            Name of the bondwire to replace.
        direction : list
            List of the ``[x, y, z]`` coordinates for the axis direction
            of the bondwire. For example, ``[0, 1, 2]``.
        min_size : float
            Minimum size of the subsegment of the new polyline. The default is ``0.2``.
        number_of_segments : int, optional
            Number of segments. The default is ``8``.

        Returns
        -------
        str
            Name of the bondwire created.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.create_faceted_bondwire_from_true_surface(assignment="Box1", direction=[0, 0, 1])

        """
        objects = self.get_objects_by_name(assignment)
        if objects:
            old_bondwire = objects[0]
        else:
            raise ValueError(f"Assignment {assignment} does not match an object.")
        edges = old_bondwire.edges
        faces = old_bondwire.faces
        centers = []
        for el in faces:
            center = el.center
            if center:
                centers.append(center)
        edgelist = []
        verlist = []
        for el in edges:
            ver = el.vertices
            if len(ver) < 2:
                continue
            p1 = ver[0].position
            p2 = ver[1].position
            p3 = [abs(i - j) for i, j in zip(p1, p2)]

            dir = p3.index(max(p3))
            if dir == direction:
                edgelist.append(el)
                verlist.append([p1, p2])
        if not edgelist:  # pragma: no cover
            self.logger.error("No edges found specified direction. Check again")
            return False
        connected = [edgelist[0]]
        tol = 1e-6
        for edge in edgelist[1:]:
            ver = edge.vertices
            p1 = ver[0].position
            p2 = ver[1].position
            for el in connected:
                ver1 = el.vertices
                p3 = ver1[0].position
                p4 = ver1[1].position
                dist = GeometryOperators.points_distance(p1, p3)
                if dist < tol:
                    connected.append(edge)
                    break
                dist = GeometryOperators.points_distance(p1, p4)
                if dist < tol:
                    connected.append(edge)
                    break
                dist = GeometryOperators.points_distance(p2, p3)
                if dist < tol:
                    connected.append(edge)
                    break
                dist = GeometryOperators.points_distance(p2, p4)
                if dist < tol:
                    connected.append(edge)
                    break
        new_edges = []
        for edge in connected:
            edge_object = self.create_object_from_edge(edge)
            new_edges.append(edge_object)

        self.unite(new_edges)
        self.generate_object_history(new_edges[0])
        self.convert_segments_to_line(new_edges[0].name)

        edges = new_edges[0].edges
        i = 0
        edge_to_delete = []
        first_vert = None
        for edge in edges:
            ver = edge.vertices
            p1 = ver[0].position
            p2 = ver[1].position
            if not first_vert:
                first_vert = p1
            dist = GeometryOperators.points_distance(p1, p2)
            if dist < min_size:
                edge_to_delete.append(i)
            i += 1

        rad = 1e6
        move_vector = None
        for fc in centers:
            dist = GeometryOperators.points_distance(fc, first_vert)
            if dist < rad:
                rad = dist
                move_vector = GeometryOperators.v_sub(fc, first_vert)

        P = self.get_existing_polyline(assignment=new_edges[0])

        if edge_to_delete:
            P.remove_segments(edge_to_delete)

        angle = math.pi * (180 - 360 / number_of_segments) / 360

        status = P.set_crosssection_properties(
            section="Circle", width=(rad * (2 - math.sin(angle))) * 2, num_seg=number_of_segments
        )
        if status:
            self.move(new_edges[0], move_vector)
            old_bondwire.is_model = False
            return new_edges[0]
        else:
            return False

    @pyaedt_function_handler()
    def get_entitylist_id(self, name: str) -> int:
        """Retrieve the ID of an entity list.

        Parameters
        ----------
        name : str
            Name of the entity list.

        Returns
        -------
        int
            ID of the entity list.

        References
        ----------
        >>> oEditor.GetEntityListIDByName

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.get_entitylist_id(name="MyObject")

        """
        id = self.oeditor.GetEntityListIDByName(name)
        return id

    @pyaedt_function_handler()
    def create_outer_facelist(self, assignment: list, name: str = "outer_faces") -> bool:
        """Create a face list from a list of outer objects.

        Parameters
        ----------
        assignment : list
            List of outer objects.
        name : str, optional
            Name of the new list. The default is ``"outer_faces"``.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.create_outer_facelist(assignment="Box1")

        """
        list2 = self.select_allfaces_fromobjects(assignment)  # find ALL faces of outer objects

        if settings.aedt_version < "2026.1":
            self.create_face_list(assignment=list2, name=name)
        else:
            self.create_named_selection(assignment=list2, name=name)
        return True

    @pyaedt_function_handler()
    def explicitly_subtract(self, tool_parts: list, blank_parts: list) -> bool:
        """Explicitly subtract all elements in a SolveInside list and a SolveSurface list.

        Parameters
        ----------
        tool_parts : list
            List of dielectrics.
        blank_parts : list
            List of metals.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oEditor.Subtract
        >>> oEditor.PurgeHistory

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.explicitly_subtract(tool_parts=["Box1"], blank_parts=["Box1"])

        """
        self.logger.info("Creating explicit subtraction between objects.")
        for el in tool_parts:
            list1 = el
            list2 = ""
            for el1 in blank_parts:
                list2 = list2 + el1 + ","
            for el1 in tool_parts:
                if el1 is not el:
                    list2 = list2 + el1 + ","
            if list2:
                list2 = list2[:-1]
                self.subtract(list1, list2, True)
                self.purge_history(list1)
                self.purge_history(list2)
        for el in blank_parts:
            list1 = el
            list2 = ""
            for el1 in blank_parts:
                if el1 is not el:
                    list2 = list2 + el1 + ","
            if list2:
                list2 = list2[:-1]
                self.subtract(list1, list2, True)
                self.purge_history(list1)
                self.purge_history(list2)
        self.logger.info("Explicit subtraction is completed.")
        return True

    @pyaedt_function_handler()
    def find_port_faces(self, assignment: list) -> list:
        """Find the vacuums given a list of input sheets.

        Starting from a list of input sheets, this method creates a list of output sheets
        that represent the blank parts (vacuums) and the tool parts of all the intersections
        of solids on the sheets. After a vacuum on a sheet is found, a port can be
        created on it.

        Parameters
        ----------
        assignment : list
            List of input sheets names.

        Returns
        -------
        List
            List of output sheets (`2x len(port_sheets)`).

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.find_port_faces(assignment="Box1")

        """
        faces = []
        solids = [s for s in self.solid_objects if s.material_name not in ["vacuum", "air"] and s.is_model]
        for sheet_name in assignment:
            sheet = self[sheet_name]  # get the sheet object
            _, cloned = self.clone(sheet)
            cloned = self[cloned[0]]
            cloned.subtract(solids)
            sheet.subtract(cloned)
            cloned.name = sheet.name + "_Face1Vacuum"
            faces.append(sheet.name)
            faces.append(cloned.name)
        return faces

    @pyaedt_function_handler()
    def get_line_ids(self) -> dict:
        """Create a dictionary of object IDs for the lines in the design with the line name as the key.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.get_line_ids()

        """
        line_ids = {}
        line_list = list(self.oeditor.GetObjectsInGroup("Lines"))
        for line_object in line_list:
            # TODO: Problem with GetObjectIDByName
            try:
                line_ids[line_object] = str(self.oeditor.GetObjectIDByName(line_object))
            except Exception:
                self.logger.warning(f"Line {line_object} has an invalid ID!")
        return line_ids

    @pyaedt_function_handler()
    def get_bounding_dimension(self) -> list:
        """Retrieve the x, y and z size of the bounding box for the model.

        This method is called without arguments.

        Returns
        -------
        list
            List of three float values representing the bounding box dimensions
            in the form ``[dim_x, dim_y, dim_z]``.

        References
        ----------
        >>> oEditor.GetModelBoundingBox

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.get_bounding_dimension()

        """
        oBoundingBox = list(self.oeditor.GetModelBoundingBox())
        dimensions = []
        dimensions.append(abs(float(oBoundingBox[0]) - float(oBoundingBox[3])))
        dimensions.append(abs(float(oBoundingBox[1]) - float(oBoundingBox[4])))
        dimensions.append(abs(float(oBoundingBox[2]) - float(oBoundingBox[5])))
        return dimensions

    @pyaedt_function_handler()
    def get_object_name_from_edge_id(self, assignment: int) -> str | bool:
        """Retrieve the object name for a predefined edge ID.

        Parameters
        ----------
        assignment : int
            ID of the edge.

        Returns
        -------
        str
            Name of the edge if it exists, ``False`` otherwise.

        References
        ----------
        >>> oEditor.GetEdgeIDsFromObject

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.get_object_name_from_edge_id(assignment="Box1")

        """
        for obj in self.solid_names + self.sheet_names + self.line_names:
            try:
                oEdgeIDs = self.oeditor.GetEdgeIDsFromObject(obj)
                if str(assignment) in oEdgeIDs:
                    return obj
            except Exception:
                return False
        return False

    @pyaedt_function_handler()
    def get_solving_volume(self) -> str:
        """Generate a mesh for a setup.

        Returns
        -------
        int
            ``1`` when successful, ``0`` when failed.

        References
        ----------
        >>> oEditor.GetModelBoundingBox

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.get_solving_volume()

        """
        bound = self.get_model_bounding_box()
        volume = abs(bound[3] - bound[0]) * abs(bound[4] - bound[1]) * abs(bound[5] - bound[2])
        volume = str(round(volume, 0))
        return volume

    @pyaedt_function_handler()
    def vertex_data_of_lines(self, text_filter: str | None = None) -> dict:
        """Generate a dictionary of line vertex data for all lines contained within the design.

        Parameters
        ----------
        text_filter : str, optional
            Text string for filtering. The default is ``None``. When a text string is specified,
            line data is generated only if this text string is contained within the line name.

        Returns
        -------
        dict
            Dictionary of the line name with a list of vertex positions in either 2D or 3D.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.vertex_data_of_lines(text_filter=1)

        """
        line_data = {}
        lines = self.get_line_ids()
        if text_filter is not None:
            lines = [n for n in lines if text_filter in n]
        for x in lines:
            line_data[x] = self.get_vertices_of_line(x)

        return line_data

    @pyaedt_function_handler()
    def get_vertices_of_line(self, assignment: str) -> list:
        """Generate a list of vertex positions for a line object from AEDT in model units.

        Parameters
        ----------
        assignment : str
            Name of the line object in AEDT.

        Returns
        -------
        list
            List of the ``[x, y, (z)]`` coordinates for the 2D or 3D line object.

        References
        ----------
        >>> oEditor.GetVertexIDsFromObject

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.get_vertices_of_line(assignment="Box1")

        """
        position_list = []

        # Get all vertices in the line
        vertices_on_line = self.oeditor.GetVertexIDsFromObject(assignment)

        if settings.aedt_version > "2022.2":
            vertices_on_line = vertices_on_line[::-1]

        for x in vertices_on_line:
            pos = self.oeditor.GetVertexPosition(x)
            if self.design_type == "Maxwell 2D":
                if self.geometry_mode == "XY":
                    position_list.append([float(pos[0]), float(pos[1])])
                else:
                    position_list.append([float(pos[0]), float(pos[2])])
            else:
                position_list.append([float(pos[0]), float(pos[1]), float(pos[2])])

        return position_list

    @pyaedt_function_handler()
    def export_3d_model(
        self,
        file_name: str = "",
        file_path: str = "",
        file_format: str = ".step",
        assignment_to_export: list | None = None,
        assignment_to_remove: list | None = None,
        major_version: int = -1,
        minor_version: int = -1,
    ) -> bool:
        """Export the 3D model.

        Parameters
        ----------
        file_name : str, optional
            Name of the file.
        file_path : str, optional
            Path for the file.
        file_format : str, optional
            Format of the file. The default is ``".step"``.
        assignment_to_export : list, optional
            List of objects to export. The default is ``None``.
        assignment_to_remove : list, optional
            List of objects to remove. The default is ``None``.
        major_version : int, optional
            File format major version. The default is -1.
        minor_version : int, optional
            File format major version. The default is -1.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oEditor.Export

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.export_3d_model(file_path="example.txt", file_name="example.txt")

        """
        if not file_name:
            file_name = self.project_name + "_" + self.design_name
        if not file_path:
            file_path = self.working_directory
        if assignment_to_export is None:
            assignment_to_export = []
        if assignment_to_remove is None:
            assignment_to_remove = []

        if not assignment_to_export:
            allObjects = self.object_names
            if assignment_to_remove:
                for rem in assignment_to_remove:
                    allObjects.remove(rem)
            else:
                if "Region" in allObjects:
                    allObjects.remove("Region")
            # Scanning the history of every non-model object is slow, so only
            # do it when the sub-regions actually have to be excluded.
            if self._app.settings.aedt_version > "2023.2":
                sub_regions = [o for o in self.non_model_objects if self[o].history().command == "CreateSubRegion"]
                for o in sub_regions:
                    allObjects.remove(o)
        else:
            allObjects = assignment_to_export[:]

        self.logger.debug(f"Exporting {len(allObjects)} objects")

        # actual version supported by AEDT is 29.0
        if major_version == -1:
            if file_format in [".sm3", ".sat", ".sab"]:
                major_version = 29
        if minor_version == -1:
            if file_format in [".sm3", ".sat", ".sab"]:
                minor_version = 0
        stringa = ",".join(allObjects)
        arg = [
            "NAME:ExportParameters",
            "AllowRegionDependentPartSelectionForPMLCreation:=",
            True,
            "AllowRegionSelectionForPMLCreation:=",
            True,
            "Selections:=",
            stringa,
            "File Name:=",
            os.path.join(file_path, file_name + file_format).replace("\\", "/"),
            "Major Version:=",
            major_version,
            "Minor Version:=",
            minor_version,
        ]

        self.oeditor.Export(arg)
        return True

    @pyaedt_function_handler()
    def import_3d_cad(
        self,
        input_file: str | Path,
        healing: bool = False,
        refresh_all_ids: bool = True,
        import_materials: bool = False,
        create_lightweight_part: bool = False,
        group_by_assembly: bool = False,
        create_group: bool = True,
        separate_disjoints_lumped_object: bool = False,
        import_free_surfaces: bool = False,
        point_coincidence_tolerance: float = 1e-6,
        reduce_stl: bool = False,
        reduce_percentage: int = 0,
        reduce_error: int = 0,
        merge_planar_faces: bool = True,
        merge_angle: float = 0.02,
        input_file_unit: str = "Auto",
    ) -> bool:
        """Import a CAD model.

        Parameters
        ----------
        input_file : str or :class:`pathlib.Path`
            Full path and name of the CAD file.
        healing : bool, optional
            Whether to perform healing. The default is ``False``, in which
            case healing is not performed.
        refresh_all_ids : bool, optional
            Whether to refresh all IDs after the CAD file is loaded. The
            default is ``True``. Refreshing IDs can take a lot of time in
            a big project.
        import_materials : bool optional
            Either to import material names from the file or not if presents.
        create_lightweight_part : bool ,optional
            Either to import lightweight or not.
        group_by_assembly : bool, optional
            Either import by sub-assembly or individual parts. The default is ``False``.
        create_group : bool, optional
            Either to create a new group of imported objects. The default is ``True``.
        separate_disjoints_lumped_object : bool, optional
            Either to automatically separate disjoint parts. The default is ``False``.
        import_free_surfaces : bool, optional
            Either to import free surfaces parts. The default is ``False``.
        point_coincidence_tolerance : float, optional
            Tolerance on point. Default is ``1e-6``.
        reduce_stl : bool, optional
            Whether to reduce the stl file on import or not. Default is ``True``.
        reduce_percentage : int, optional
            Stl reduce percentage. Default is  ``0``.
        reduce_error : int, optional
            Stl error percentage during reduce operation. Default is  ``0``.
        merge_planar_faces : bool, optional
            Stl automatic planar face merge during import. Default is ``True``.
        merge_angle : float, optional
            Stl import angle in radians for which faces will be considered planar. Default is ``2e-2``.
        input_file_unit: str, optional
            Unit for the stl file. The default is ``"Auto"``, which means that the unit is automatically detected.

        Returns
        -------
         bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oEditor.Import

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.import_3d_cad(input_file="example.txt")

        """
        input_file = Path(input_file)
        vArg1 = ["NAME:NativeBodyParameters"]
        vArg1.append("HealOption:="), vArg1.append(int(healing))
        vArg1.append("Options:="), vArg1.append("-1")
        vArg1.append("FileType:="), vArg1.append("UnRecognized")
        vArg1.append("MaxStitchTol:="), vArg1.append(-1)
        vArg1.append("ImportFreeSurfaces:="), vArg1.append(import_free_surfaces)
        vArg1.append("GroupByAssembly:="), vArg1.append(group_by_assembly)
        vArg1.append("CreateGroup:="), vArg1.append(create_group)
        (
            vArg1.append("MergeFacesAngle:="),
            vArg1.append(merge_angle if input_file.suffix.lower() == ".stl" and merge_planar_faces else -1),
        )

        if input_file.suffix.lower() == ".stl":
            vArg1.append("HealSTL:="), vArg1.append(True if int(healing) != 0 else False)
            vArg1.append("ReduceSTL:="), vArg1.append(reduce_stl)
            vArg1.append("ReduceMaxError:="), vArg1.append(reduce_error)
            vArg1.append("ReducePercentage:="), vArg1.append(reduce_percentage)
        vArg1.append("PointCoincidenceTol:="), vArg1.append(point_coincidence_tolerance)
        vArg1.append("CreateLightweightPart:="), vArg1.append(create_lightweight_part)
        vArg1.append("ImportMaterialNames:="), vArg1.append(import_materials)
        vArg1.append("SeparateDisjointLumps:="), vArg1.append(separate_disjoints_lumped_object)
        vArg1.append("SourceFile:="), vArg1.append(str(input_file))
        vArg1.append("STLFileUnit:="), vArg1.append(input_file_unit)
        self.oeditor.Import(vArg1)
        if refresh_all_ids:
            self.refresh_all_ids()
        self.logger.info(f"Step file {input_file} imported")
        return True

    @pyaedt_function_handler()
    def import_spaceclaim_document(self, input_file: str) -> bool:  # pragma: no cover
        """Import a SpaceClaim document.

        Parameters
        ----------
        input_file :
            Full path and name of the SpaceClaim file.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oEditor.CreateUserDefinedModel

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.import_spaceclaim_document(input_file="example.txt")

        """
        env_var = os.environ
        latest_version = ""
        for variable in env_var:
            if "AWP_ROOT" in variable:
                if variable > latest_version:
                    latest_version = variable
                    break
        if not latest_version:  # pragma: no cover
            self.logger.error("SpaceClaim is not found.")
        else:
            scdm_path = os.path.join(os.environ[latest_version], "scdm")
        self.oeditor.CreateUserDefinedModel(
            [
                "NAME:UserDefinedModelParameters",
                [
                    "NAME:Definition",
                    [
                        "NAME:UDMParam",
                        "Name:=",
                        "GeometryFilePath",
                        "Value:=",
                        '"' + input_file + '"',
                        "DataType:=",
                        "String",
                        "PropType2:=",
                        0,
                        "PropFlag2:=",
                        1,
                    ],
                    [
                        "NAME:UDMParam",
                        "Name:=",
                        "IsSpaceClaimLinkUDM",
                        "Value:=",
                        "1",
                        "DataType:=",
                        "Int",
                        "PropType2:=",
                        5,
                        "PropFlag2:=",
                        8,
                    ],
                ],
                [
                    "NAME:Options",
                    [
                        "NAME:UDMParam",
                        "Name:=",
                        "Solid Bodies",
                        "Value:=",
                        "1",
                        "DataType:=",
                        "Int",
                        "PropType2:=",
                        5,
                        "PropFlag2:=",
                        0,
                    ],
                    [
                        "NAME:UDMParam",
                        "Name:=",
                        "Surface Bodies",
                        "Value:=",
                        "1",
                        "DataType:=",
                        "Int",
                        "PropType2:=",
                        5,
                        "PropFlag2:=",
                        0,
                    ],
                    [
                        "NAME:UDMParam",
                        "Name:=",
                        "Parameters",
                        "Value:=",
                        "1",
                        "DataType:=",
                        "Int",
                        "PropType2:=",
                        5,
                        "PropFlag2:=",
                        0,
                    ],
                    [
                        "NAME:UDMParam",
                        "Name:=",
                        "Parameter Key",
                        "Value:=",
                        '""',
                        "DataType:=",
                        "String",
                        "PropType2:=",
                        0,
                        "PropFlag2:=",
                        0,
                    ],
                    [
                        "NAME:UDMParam",
                        "Name:=",
                        "Named Selections",
                        "Value:=",
                        "1",
                        "DataType:=",
                        "Int",
                        "PropType2:=",
                        5,
                        "PropFlag2:=",
                        8,
                    ],
                    [
                        "NAME:UDMParam",
                        "Name:=",
                        "Rendering Attributes",
                        "Value:=",
                        "1",
                        "DataType:=",
                        "Int",
                        "PropType2:=",
                        5,
                        "PropFlag2:=",
                        0,
                    ],
                    [
                        "NAME:UDMParam",
                        "Name:=",
                        "Material Assignment",
                        "Value:=",
                        "1",
                        "DataType:=",
                        "Int",
                        "PropType2:=",
                        5,
                        "PropFlag2:=",
                        0,
                    ],
                    [
                        "NAME:UDMParam",
                        "Name:=",
                        "Import suppressed for physics objects",
                        "Value:=",
                        "0",
                        "DataType:=",
                        "Int",
                        "PropType2:=",
                        5,
                        "PropFlag2:=",
                        0,
                    ],
                    [
                        "NAME:UDMParam",
                        "Name:=",
                        "Explode Multi-Body Parts",
                        "Value:=",
                        "1",
                        "DataType:=",
                        "Int",
                        "PropType2:=",
                        5,
                        "PropFlag2:=",
                        8,
                    ],
                    [
                        "NAME:UDMParam",
                        "Name:=",
                        "SpaceClaim Installation Path",
                        "Value:=",
                        '"' + scdm_path + '"',
                        "DataType:=",
                        "String",
                        "PropType2:=",
                        0,
                        "PropFlag2:=",
                        8,
                    ],
                    [
                        "NAME:UDMParam",
                        "Name:=",
                        "Smart CAD Update",
                        "Value:=",
                        "1",
                        "DataType:=",
                        "Int",
                        "PropType2:=",
                        5,
                        "PropFlag2:=",
                        8,
                    ],
                ],
                ["NAME:GeometryParams"],
                "DllName:=",
                "SCIntegUDM",
                "Library:=",
                "installLib",
                "Version:=",
                "2.0",
                "ConnectionID:=",
                "",
            ]
        )
        self.refresh_all_ids()
        return True

    def import_discovery_model(self, input_file: str) -> bool:
        """Import a Discovery file.

        Parameters
        ----------
        input_file :
            Full path and name of the Discovery file.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oEditor.CreateUserDefinedModel

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.import_discovery_model(input_file="example.txt")

        """
        if is_linux:  # pragma: no cover
            self.logger.error("Discovery not supported on Linux.")
            return False
        version = self._app.aedt_env_variable[-3:]

        ansys_install_dir = os.environ.get(f"AWP_ROOT{version}", "")

        if ansys_install_dir:
            if "Discovery" not in os.listdir(ansys_install_dir):  # pragma: no cover
                self.logger.error("Discovery installation not found.")
                return False
        else:  # pragma: no cover
            self.logger.error("Discovery version is different from AEDT version.")
            return False

        model = self.oeditor.CreateUserDefinedModel(
            [
                "NAME:UserDefinedModelParameters",
                [
                    "NAME:Definition",
                    [
                        "NAME:UDMParam",
                        "Name:=",
                        "GeometryFilePath",
                        "Value:=",
                        '"' + input_file + '"',
                    ],
                ],
                [
                    "NAME:Options",
                    [
                        "NAME:UDMParam",
                        "Name:=",
                        "IsDiscoveryLink",
                        "Value:=",
                        "1",
                    ],
                ],
                ["NAME:GeometryParams"],
                "DllName:=",
                "SACADIntegUDM",
                "Library:=",
                "installLib",
                "Version:=",
                "1.0",
                "ConnectionID:=",
                "",
            ]
        )
        # Disconnect from the running Discovery instance.
        args = ["NAME:Selections", "Selections:=", model]
        self.oeditor.BreakUDMConnection(args)
        self.refresh_all_ids()
        return True

    @pyaedt_function_handler()
    def import_primitives_from_file(self, input_file: str | None = None, primitives: dict | None = None) -> list:
        """Import and create primitives from a JSON file or dictionary of properties.

        Parameters
        ----------
        input_file : str, optional
            Path to a JSON file containing all primitives to import. It can be used in alternative to ``parameters``.
        primitives : dict, optional
            Dictionary containing all primitives to import. It can be used in alternative to ``input_file``.

        Returns
        -------
        list
            List of created primitives.

        Examples
        --------
        >>> from ansys.aedt.core import Icepak
        >>> aedtapp = Icepak()
        >>> aedtapp.modeler.import_primitives_from_file("primitives.json")

        """
        primitives_builder = PrimitivesBuilder(self._app, input_file, primitives)
        primitive_names = primitives_builder.create()
        return primitive_names

    @pyaedt_function_handler()
    def modeler_variable(self, value: str) -> str:
        """Modeler variable.

        Parameters
        ----------
        value : str
            Value to be converted to a modeler variable.



        Returns
        -------

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.modeler_variable(value=1)

        """
        if isinstance(value, str):
            return value
        else:
            return str(value) + self.model_units

    @pyaedt_function_handler()
    def break_spaceclaim_connection(self) -> bool:  # TODO: Need to change this name. Don't use "break".
        """Disconnect from the running SpaceClaim instance.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oEditor.BreakUDMConnection

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.break_spaceclaim_connection()

        """
        args = ["NAME:Selections", "Selections:=", "SpaceClaim1"]
        self.oeditor.BreakUDMConnection(args)
        return True

    @pyaedt_function_handler()
    def load_scdm_in_hfss(self, input_file: str) -> bool:
        """Load a SpaceClaim file in HFSS.

        Parameters
        ----------
        input_file : str
            Full path and name of the SpaceClaim file.


        Returns
        -------
         bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oEditor.CreateUserDefinedModel
        >>> oEditor.BreakUDMConnection

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.load_scdm_in_hfss(input_file="example.txt")

        """
        self.import_spaceclaim_document(input_file)
        self.break_spaceclaim_connection()
        return True

    @pyaedt_function_handler()
    def get_faces_from_materials(self, filter_materials: list) -> list:
        """Select all outer faces given a list of materials.

        Parameters
        ----------
        filter_materials : list
            List of materials to include in the search for outer
            faces.

        Returns
        -------
        list
            List of all outer faces of the specified materials.

        References
        ----------
        >>> oEditor.GetObjectsByMaterial
        >>> oEditor.GetFaceIDs

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.get_faces_from_materials(filter_materials=["copper"])

        """
        self.logger.info("Selecting outer faces.")

        sel = []
        objs = []
        if isinstance(filter_materials, str):
            filter_materials = [filter_materials]
        for mat in filter_materials:
            objs.extend(list(self.oeditor.GetObjectsByMaterial(mat.lower())))

            for i in objs:
                oFaceIDs = self.oeditor.GetFaceIDs(i)

                for face in oFaceIDs:
                    sel.append(int(face))
        return sel

    @pyaedt_function_handler()
    def scale(self, assignment: list, x: float = 2.0, y: float = 2.0, z: float = 2.0) -> bool:
        """Scale a list of objects.

        Parameters
        ----------
        assignment : list
            List of objects IDs or names.
        x : float, optional
            Scale factor for X.
        y : float, optional
            Scale factor for Y.
        z : float, optional
            Scale factor for Z.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oEditor.Scale

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.scale(assignment="Box1")

        """
        selections = self.convert_to_selections(assignment, True)
        arg1 = ["NAME:Selections", "Selections:=", ", ".join(selections), "NewPartsModelFlag:=", "Model"]
        arg2 = ["NAME:ScaleParameters", "ScaleX:=", str(x), "ScaleY:=", str(y), "ScaleZ:=", str(z)]
        self.oeditor.Scale(arg1, arg2)
        return True

    @pyaedt_function_handler()
    def select_allfaces_fromobjects(self, assignment: list) -> list:
        """Select all outer faces given a list of objects.

        Parameters
        ----------
        assignment : list
            List of objects to include in the search for outer faces.

        Returns
        -------
        List
            List of outer faces in the given list of objects.

        References
        ----------
        >>> oEditor.GetFaceIDs

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.select_allfaces_fromobjects(assignment="Box1")

        """
        self.logger.info("Selecting outer faces.")

        sel = []

        for i in assignment:
            oFaceIDs = self.oeditor.GetFaceIDs(i)

            for face in oFaceIDs:
                sel.append(int(face))
        return sel

    @pyaedt_function_handler()
    def setunassigned_mats(self) -> bool:
        """Find unassagned objects and set them to non-model.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oEditor.SetPropertyValue

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.setunassigned_mats()

        """
        objects = list(self.oeditor.GetObjectsInGroup("Solids"))
        for obj in objects:
            pro = self.oeditor.GetPropertyValue("Geometry3DAttributeTab", obj, "Material")
            if pro == '""':
                self.oeditor.SetPropertyValue("Geometry3DAttributeTab", obj, "Model", False)
        return True

    @pyaedt_function_handler()
    def automatic_thicken_sheets(
        self, assignment: list, value: float, extrude_internally: bool = True, internal_extrusion: int = 1
    ) -> bool:
        """Create thickened sheets for a list of input faces.

        This method automatically checks the direction in which to thicken the sheets.

        Parameters
        ----------
        assignment : list
            List of faces.
        value : float
            Value in millimeters to thicken the sheets.
        extrude_internally : bool, optional
            Whether to extrude sheets internally. The default is ``True``.
        internal_extrusion : float, optional
            Value in millimeters to thicken the sheets internally (vgoing into the model).
            The default is ``1``.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oEditor.ThickenSheet

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.automatic_thicken_sheets(assignment="Box1", value=1)

        """
        aedt_bounding_box = self.get_model_bounding_box()
        directions = {}
        assignment = self.convert_to_selections(assignment, True)
        for el in assignment:
            objID = self.oeditor.GetFaceIDs(el)
            faceCenter = self.oeditor.GetFaceCenter(int(objID[0]))
            directionfound = False
            thickness = 10
            while not directionfound:
                self.oeditor.ThickenSheet(
                    ["NAME:Selections", "Selections:=", el, "NewPartsModelFlag:=", "Model"],
                    ["NAME:SheetThickenParameters", "Thickness:=", str(thickness) + "mm", "BothSides:=", False],
                )
                aedt_bounding_box2 = self.get_model_bounding_box()
                self._odesign.Undo()
                if aedt_bounding_box != aedt_bounding_box2:
                    directions[el] = "External"
                    directionfound = True
                self.oeditor.ThickenSheet(
                    ["NAME:Selections", "Selections:=", el, "NewPartsModelFlag:=", "Model"],
                    ["NAME:SheetThickenParameters", "Thickness:=", "-" + str(thickness) + "mm", "BothSides:=", False],
                )
                aedt_bounding_box2 = self.get_model_bounding_box()

                self._odesign.Undo()

                if aedt_bounding_box != aedt_bounding_box2:
                    directions[el] = "Internal"
                    directionfound = True
                else:
                    thickness = thickness + 10
        for el in assignment:
            objID = self.oeditor.GetFaceIDs(el)
            faceCenter = self.oeditor.GetFaceCenter(int(objID[0]))
            if directions[el] == "Internal":
                self.oeditor.ThickenSheet(
                    ["NAME:Selections", "Selections:=", el, "NewPartsModelFlag:=", "Model"],
                    ["NAME:SheetThickenParameters", "Thickness:=", "-" + str(value) + "mm", "BothSides:=", False],
                )
            else:
                self.oeditor.ThickenSheet(
                    ["NAME:Selections", "Selections:=", el, "NewPartsModelFlag:=", "Model"],
                    ["NAME:SheetThickenParameters", "Thickness:=", str(value) + "mm", "BothSides:=", False],
                )
            if extrude_internally:
                objID2 = self.oeditor.GetFaceIDs(el)
                for fid in objID2:
                    try:
                        faceCenter2 = self.oeditor.GetFaceCenter(int(fid))
                        if faceCenter2 == faceCenter:
                            self.oeditor.MoveFaces(
                                ["NAME:Selections", "Selections:=", el, "NewPartsModelFlag:=", "Model"],
                                [
                                    "NAME:Parameters",
                                    [
                                        "NAME:MoveFacesParameters",
                                        "MoveAlongNormalFlag:=",
                                        True,
                                        "OffsetDistance:=",
                                        str(internal_extrusion) + "mm",
                                        "MoveVectorX:=",
                                        "0mm",
                                        "MoveVectorY:=",
                                        "0mm",
                                        "MoveVectorZ:=",
                                        "0mm",
                                        "FacesToMove:=",
                                        [int(fid)],
                                    ],
                                ],
                            )
                    except Exception:
                        self.logger.info("done")
                        # self.modeler_oproject.ClearMessages()
        return True

    @pyaedt_function_handler()
    def move_face(self, assignment: list, offset: float = 1.0) -> bool:
        """Move an input face or a list of input faces of a specific object.

        This method moves a face or a list of faces which belong to the same solid.

        Parameters
        ----------
        assignment : list
            List[int] or list[:class:`ansys.aedt.core.modeler.cad.elements_3d.FacePrimitive`] object or mixed.
        offset : float, optional
             Offset to apply in model units. The default is ``1.0``.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oEditor.MoveFaces

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.move_face(assignment="Box1")

        """
        face_selection = self.convert_to_selections(assignment, True)
        selection = {}
        for f in face_selection:
            selection.setdefault(self.oeditor.GetObjectNameByFaceID(f), []).append(f)

        arg1 = [
            "NAME:Selections",
            "Selections:=",
            self.convert_to_selections(list(selection.keys()), False),
            "NewPartsModelFlag:=",
            "Model",
        ]
        arg2 = ["NAME:Parameters"]
        for el in list(selection.keys()):
            arg2.append(
                [
                    "NAME:MoveFacesParameters",
                    "MoveAlongNormalFlag:=",
                    True,
                    "OffsetDistance:=",
                    str(offset) + self.model_units,
                    "MoveVectorX:=",
                    "0mm",
                    "MoveVectorY:=",
                    "0mm",
                    "MoveVectorZ:=",
                    "0mm",
                    "FacesToMove:=",
                    selection[el],
                ]
            )
        self.oeditor.MoveFaces(arg1, arg2)
        return True

    @pyaedt_function_handler()
    def move_edge(self, assignment: list, offset: float = 1.0) -> bool:
        """Move an input edge or a list of input edges of a specific object.

        This method moves an edge or a list of edges which belong to the same solid.

        Parameters
        ----------
        assignment : list
            List of Edge ID or list[:class:`ansys.aedt.core.modeler.cad.elements_3d.EdgePrimitive`] object or mixed.
        offset : float, optional
             Offset to apply in model units. The default is ``1.0``.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oEditor.MoveEdges

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.move_edge(assignment="Box1")

        """
        edge_selection = self.convert_to_selections(assignment, True)
        selection = {}
        for f in edge_selection:
            selection.setdefault(self.oeditor.GetObjectNameByEdgeID(f), []).append(f)

        arg1 = [
            "NAME:Selections",
            "Selections:=",
            self.convert_to_selections(list(selection.keys()), False),
            "NewPartsModelFlag:=",
            "Model",
        ]
        arg2 = ["NAME:Parameters"]
        for el in list(selection.keys()):
            arg2.append(
                [
                    "NAME:MoveEdgesParameters",
                    "MoveAlongNormalFlag:=",
                    True,
                    "OffsetDistance:=",
                    str(offset) + self.model_units,
                    "MoveVectorX:=",
                    "0mm",
                    "MoveVectorY:=",
                    "0mm",
                    "MoveVectorZ:=",
                    "0mm",
                    "EdgesToMove:=",
                    selection[el],
                ]
            )
        self.oeditor.MoveEdges(arg1, arg2)
        return True

    @pyaedt_function_handler()
    def create_group(
        self,
        objects: list | None = None,
        components: list | None = None,
        groups: list | None = None,
        group_name: str | None = None,
    ):
        """Group objects or groups into one group.

        At least one between ``objects``, ``components``, ``groups`` has to be defined.

        Parameters
        ----------
        objects : list, optional
            List of objects. The default is ``None``, in which case a group
            with all objects is created.
        components : list, optional
            List of 3d components to group. The default is ``None``.
        groups : list, optional
            List of groups. The default is ``None``.
        group_name : str, optional
            Name of the new group. The default is ``None``.
            It is not possible to choose the name but a name is
            assigned automatically.

        Returns
        -------
        str
           Name assigned to the new group.

        References
        ----------
        >>> oEditor.CreateGroup

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.create_group(objects=["Box1"], components=["U1"])

        """
        if components is None and groups is None and objects is None:
            raise AttributeError("At least one between ``objects``, ``components``, ``groups`` has to be defined.")

        all_objects = self.object_names[:] + list(self.oeditor.GetChildNames("Groups"))
        if objects:
            object_selection = self.convert_to_selections(objects, return_list=False)
        else:
            object_selection = ""
        if groups:
            group_selection = self.convert_to_selections(groups, return_list=False)
        else:
            group_selection = ""
        if components:
            component_selection = self.convert_to_selections(components, return_list=False)
        else:
            component_selection = ""

        arg = [
            "NAME:GroupParameter",
            "ParentGroupID:=",
            "Model",
            "Parts:=",
            object_selection,
            "SubmodelInstances:=",
            component_selection,
            "Groups:=",
            group_selection,
        ]
        assigned_name = self.oeditor.CreateGroup(arg)
        if group_name and group_name in all_objects:
            group_name = generate_unique_name(group_name, n=2)
        if group_name:
            self.oeditor.ChangeProperty(
                [
                    "NAME:AllTabs",
                    [
                        "NAME:Attributes",
                        ["NAME:PropServers", assigned_name],
                        ["NAME:ChangedProps", ["NAME:Name", "Value:=", group_name]],
                    ],
                ]
            )
            return group_name
        return assigned_name

    @pyaedt_function_handler()
    def ungroup(self, groups: list) -> bool:
        """Ungroup one or more groups.

        Parameters
        ----------
        groups : list
            List of group names.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oEditor.Ungroup

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.ungroup(groups=["Box1"])

        """
        group_list = self.convert_to_selections(groups, return_list=True)
        arg = ["Groups:=", group_list]
        self.oeditor.Ungroup(arg)
        return True

    @pyaedt_function_handler()
    def flatten_assembly(self) -> bool:
        """Flatten the assembly, removing all group trees.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oEditor.FlattenGroup

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.flatten_assembly()

        """
        self.oeditor.FlattenGroup(["Groups:=", ["Model"]])
        return True

    @pyaedt_function_handler()
    def wrap_sheet(self, sheet: str | Object3d, object: str | Object3d, imprinted: bool = False) -> bool:
        """Execute the sheet wrapping around an object.

        If wrapping produces an unclassified operation it will be reverted.

        Parameters
        ----------
        sheet : str, :class:`ansys.aedt.core.modeler.cad.object_3d.Object3d`
            Sheet name or sheet object.
        object : str, :class:`ansys.aedt.core.modeler.cad.object_3d.Object3d`
            Object name or solid object.
        imprinted : bool, optional
            Either if imprint or not over the sheet. Default is ``False``.

        Returns
        -------
        bool
            Command execution status.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.wrap_sheet(sheet="Box1", object="Box1")

        """
        sheet = self.convert_to_selections(sheet, False)
        object = self.convert_to_selections(object, False)

        if sheet not in self.sheet_names:  # pragma: no cover
            self.logger.error(f"{sheet} is not a valid sheet.")
            return False
        if object not in self.solid_names:  # pragma: no cover
            self.logger.error(f"{object} is not a valid solid body.")
            return False
        unclassified = [i for i in self.unclassified_objects]
        self.oeditor.WrapSheet(
            ["NAME:Selections", "Selections:=", f"{sheet},{object}"],
            ["NAME:WrapSheetParameters", "Imprinted:=", imprinted],
        )
        is_unclassified = [i for i in self.unclassified_objects if i not in unclassified]
        if is_unclassified:  # pragma: no cover
            self.logger.error("Failed to Wrap sheet. Reverting to original objects.")
            self._odesign.Undo()
            return False
        if imprinted:
            self.cleanup_objects()
        return True

    def project_sheet(
        self,
        sheet: str | int | Object3d,
        object: list | str | int | Object3d,
        thickness: float | str,
        draft_angle: float | str = 0,
        angle_unit: str = "deg",
        keep_originals: bool = True,
    ) -> bool:
        """Project sheet on an object.

        If projection produces an unclassified operation it will be reverted.

        Parameters
        ----------
        sheet : str, int, or :class:`ansys.aedt.core.modeler.cad.object_3d.Object3d`
            Sheet name, id, or sheet object.
        object : list, str, int, or :class:`ansys.aedt.core.modeler.cad.object_3d.Object3d`
            Object name, id, or solid object to be projected on.
        thickness : float, str
            Thickness of the projected sheet in model units.
        draft_angle : float, str, optional
            Draft angle for the projection. Default is ``0``.
        angle_unit : str, optional
            Angle unit. Default is ``deg``.
        keep_originals : bool, optional
            Whether to keep the original objects. Default is ``True``.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oEditor.ProjectSheet

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.project_sheet(sheet="Box1", object=["Box1"], thickness=[1, 2, 3])

        """
        sheet = self.convert_to_selections(sheet, False)
        object = self.convert_to_selections(object, False)

        try:
            unclassified = [i for i in self.unclassified_objects]
            self.oeditor.ProjectSheet(
                ["NAME:Selections", "Selections:=", f"{sheet},{object}"],
                [
                    "NAME:ProjectSheetParameters",
                    "Thickness:=",
                    self._app.value_with_units(thickness),
                    "DraftAngle:=",
                    self._app.value_with_units(draft_angle, angle_unit),
                    "KeepOriginals:=",
                    keep_originals,
                ],
            )
            unclassified_new = [i for i in self.unclassified_objects if i not in unclassified]
            if unclassified_new:
                self.logger.error("Failed to Project Sheet. Reverting to original objects.")
                self._odesign.Undo()
                return False
        except Exception:
            self.logger.error("Failed to Project Sheet.")
            return False

        if not keep_originals:
            self.cleanup_objects()
        return True

    @pyaedt_function_handler()
    def heal_objects(
        self,
        assignment: str,
        auto_heal: bool = True,
        tolerant_stitch: bool = True,
        simplify_geometry: bool = True,
        tighten_gaps: bool = True,
        heal_to_solid: bool = False,
        stop_after_first_stitch_error: bool = False,
        max_stitch_tolerance: float = 0.001,
        explode_and_stitch: bool = True,
        geometry_simplification_tolerance: int = 1,
        maximum_generated_radius: int = 1,
        simplify_type: int = 0,
        tighten_gaps_width: float = 0.00001,
        remove_silver_faces: bool = True,
        remove_small_edges: bool = True,
        remove_small_faces: bool = True,
        silver_face_tolerance: int = 1,
        small_edge_tolerance: int = 1,
        small_face_area_tolerance: int = 1,
        bounding_box_scale_factor: int = 0,
        remove_holes: bool = True,
        remove_chamfers: bool = True,
        remove_blends: bool = True,
        hole_radius_tolerance: int = 1,
        chamfer_width_tolerance: int = 1,
        blend_radius_tolerance: int = 1,
        allowable_surface_area_change: int = 5,
        allowable_volume_change: int = 5,
    ) -> bool:
        """Repair invalid geometry entities for the selected objects within the specified tolerance settings.

        Parameters
        ----------
        assignment : str
            List of object names to analyze.
        auto_heal : bool, optional
            Auto heal option. Default value is ``True``.
        tolerant_stitch : bool, optional
            Tolerant stitch for manual healing. The default is ``True``.
        simplify_geometry : bool, optional
            Simplify geometry for manual healing. The default is ``True``.
        tighten_gaps : bool, optional
            Tighten gaps for manual healing. The default is ``True``.
        heal_to_solid : bool, optional
            Heal to solid for manual healing. The default is ``False``.
        stop_after_first_stitch_error : bool, optional
            Stop after first stitch error for manual healing. The default is ``False``.
        max_stitch_tolerance : float, str, optional
            Max stitch tolerance for manual healing. The default is ``0.001``.
        explode_and_stitch : bool, optional
            Explode and stitch for manual healing. The default is ``True``.
        geometry_simplification_tolerance : float, str, optional
            Geometry simplification tolerance for manual healing in mm. The default is ``1``.
        maximum_generated_radius : float, str, optional
            Maximum generated radius for manual healing in mm. The default is ``1``.
        simplify_type : int, optional
            Simplify type for manual healing. The default is ``0`` which refers to ``Curves``.
            Other available values are ``1`` for ``Surfaces`` and ``2`` for ``Both``.
        tighten_gaps_width : float, str, optional
            Tighten gaps width for manual healing in mm. The default is ``0.00001``.
        remove_silver_faces : bool, optional
            Remove silver faces for manual healing. The default is ``True``.
        remove_small_edges : bool, optional
            Remove small edges faces for manual healing. The default is ``True``.
        remove_small_faces : bool, optional
            Remove small faces for manual healing. The default is ``True``.
        silver_face_tolerance : float, str, optional
            Silver face tolerance for manual healing in mm. The default is ``1``.
        small_edge_tolerance : float, str, optional
            Silver face tolerance for manual healing in mm. The default is ``1``.
        small_face_area_tolerance : float, str, optional
            Silver face tolerance for manual healing in mm^2. The default is ``1``.
        bounding_box_scale_factor : int, optional
            Bounding box scaling factor for manual healing. The default is ``0``.
        remove_holes : bool, optional
            Remove holes for manual healing. The default is ``True``.
        remove_chamfers : bool, optional
            Remove chamfers for manual healing. The default is``True``.
        remove_blends : bool, optional
            Remove blends for manual healing. The default is ``True``.
        hole_radius_tolerance : float, str, optional
            Hole radius tolerance for manual healing in mm. The default is ``1``.
        chamfer_width_tolerance : float, str, optional
            Chamfer width tolerance for manual healing in mm. The default is ``1``.
        blend_radius_tolerance : float, str, optional
            Blend radius tolerance for manual healing in mm. The default is ``1``.
        allowable_surface_area_change : float, str, optional
            Allowable surface area for manual healing in mm. The default is ``1``.
        allowable_volume_change : float, str, optional
            Allowable volume change for manual healing in mm. The default is ``1``.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.heal_objects(assignment="Box1")

        """
        if not assignment:
            self.logger.error("Provide an object name or a list of object names as a string.")
            return False
        elif not isinstance(assignment, str):
            self.logger.error("Provide an object name or a list of object names as a string.")
            return False
        elif "," in assignment:
            assignment = assignment.strip()
            if ", " in assignment:
                input_objects_list_split = assignment.split(", ")
            else:
                input_objects_list_split = assignment.split(",")
            for obj in input_objects_list_split:
                if obj not in self.object_names:
                    self.logger.error("Provide an object name or a list of object names that exists in current design.")
                    return False
            objects_selection = ",".join(input_objects_list_split)
        else:
            objects_selection = assignment

        if simplify_type not in [0, 1, 2]:
            self.logger.error("Invalid simplify type.")
            return False

        selections_args = ["NAME:Selections", "Selections:=", objects_selection, "NewPartsModelFlag:=", "Model"]
        healing_parameters = [
            "NAME:ObjectHealingParameters",
            "Version:=",
            1,
            "AutoHeal:=",
            auto_heal,
            "TolerantStitch:=",
            tolerant_stitch,
            "SimplifyGeom:=",
            simplify_geometry,
            "TightenGaps:=",
            tighten_gaps,
            "HealToSolid:=",
            heal_to_solid,
            "StopAfterFirstStitchError:=",
            stop_after_first_stitch_error,
            "MaxStitchTol:=",
            max_stitch_tolerance,
            "ExplodeAndStitch:=",
            explode_and_stitch,
            "GeomSimplificationTol:=",
            geometry_simplification_tolerance,
            "MaximumGeneratedRadiusForSimplification:=",
            maximum_generated_radius,
            "SimplifyType:=",
            simplify_type,
            "TightenGapsWidth:=",
            tighten_gaps_width,
            "RemoveSliverFaces:=",
            remove_silver_faces,
            "RemoveSmallEdges:=",
            remove_small_edges,
            "RemoveSmallFaces:=",
            remove_small_faces,
            "SliverFaceTol:=",
            silver_face_tolerance,
            "SmallEdgeTol:=",
            small_edge_tolerance,
            "SmallFaceAreaTol:=",
            small_face_area_tolerance,
            "SpikeTol:=",
            -1,
            "GashWidthBound:=",
            -1,
            "GashAspectBound:=",
            -1,
            "BoundingBoxScaleFactor:=",
            bounding_box_scale_factor,
            "RemoveHoles:=",
            remove_holes,
            "RemoveChamfers:=",
            remove_chamfers,
            "RemoveBlends:=",
            remove_blends,
            "HoleRadiusTol:=",
            hole_radius_tolerance,
            "ChamferWidthTol:=",
            chamfer_width_tolerance,
            "BlendRadiusTol:=",
            blend_radius_tolerance,
            "AllowableSurfaceAreaChange:=",
            allowable_surface_area_change,
            "AllowableVolumeChange:=",
            allowable_volume_change,
        ]
        self.oeditor.HealObject(selections_args, healing_parameters)
        return True

    @pyaedt_function_handler()
    def simplify_objects(
        self,
        assignment,
        simplify_type: str = "Polygon Fit",
        extrusion_axis: str = "Auto",
        clean_up: bool = True,
        allow_splitting: bool = True,
        separate_bodies: bool = True,
        clone_body: bool = True,
        generate_primitive_history: bool = False,
        interior_points_on_arc: int = 5,
        length_threshold_percentage: int = 25,
        create_group_for_new_objects: bool = False,
    ) -> bool:
        """Simplify command to converts complex objects into simpler primitives which are easy to mesh and solve.

        Parameters
        ----------
        assignment : str
            List of object names to simplify.
        simplify_type : str, optional
            Simplify type. The default is ``"Polygon Fit"``. Options are
            ``"Bounding Box"``, ``"Polygon Fit"``, and ``"Primitive Fit"`.
        extrusion_axis : str, optional
            Extrusion axis. The default is ``"Auto"``.
            Options are ``"Auto"``, ``"X"``, ``"Y"``, and ``"Z"``.
        clean_up : bool, optional
            Whether to clean up. The default is ``True``.
        allow_splitting : bool, optional
            Whether to allow splitting. The default is ``True``.
        separate_bodies : bool, optional
            Whether to separate bodies. The default is ``True``.
        clone_body : bool, optional
            Whether to clone the body. The default is ``True``.
        generate_primitive_history : bool, optional
            Whether to generate primitive history. The default is ``False``.
            If ``True``, the history for the selected objects is purged.
            ```
        interior_points_on_arc : float, optional
            Number points on curve. The default is ``5``.
        length_threshold_percentage : float, optional
            Length threshold percentage. The default is ``25``.
        create_group_for_new_objects : bool, optional
            Create group for new objects. The default is ``False``.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        Examples
        --------
        >>> from ansys.aedt.core.modeler.cad.primitives import GeometryModeler
        >>> obj = GeometryModeler()
        >>> obj.simplify_objects(assignment="Box1")

        """
        if not assignment:
            self.logger.error("Provide an object name or a list of object names as a string.")
            return False
        elif not isinstance(assignment, str):
            self.logger.error("Provide an object name or a list of object names as a string.")
            return False
        elif "," in assignment:
            assignment = assignment.strip()
            if ", " in assignment:
                input_objects_list_split = assignment.split(", ")
            else:
                input_objects_list_split = assignment.split(",")
            for obj in input_objects_list_split:
                if obj not in self.object_names:
                    self.logger.error("Provide an object name or a list of object names that exists in current design.")
                    return False
            objects_selection = ",".join(input_objects_list_split)
        else:
            objects_selection = assignment

        if simplify_type not in ["Polygon Fit", "Primitive Fit", "Bounding Box"]:
            self.logger.error("Invalid simplify type.")
            return False

        if extrusion_axis not in ["Auto", "X", "Y", "Z"]:
            self.logger.error("Invalid extrusion axis.")
            return False

        selections_args = ["NAME:Selections", "Selections:=", objects_selection, "NewPartsModelFlag:=", "Model"]
        simplify_parameters = [
            "NAME:SimplifyParameters",
            "Type:=",
            simplify_type,
            "ExtrusionAxis:=",
            extrusion_axis,
            "Cleanup:=",
            clean_up,
            "Splitting:=",
            allow_splitting,
            "SeparateBodies:=",
            separate_bodies,
            "CloneBody:=",
            clone_body,
            "Generate Primitive History:=",
            generate_primitive_history,
            "NumberPointsCurve:=",
            interior_points_on_arc,
            "LengthThresholdCurve:=",
            length_threshold_percentage,
        ]
        groups_for_new_object = ["CreateGroupsForNewObjects:=", create_group_for_new_objects]

        try:
            self.oeditor.Simplify(selections_args, simplify_parameters, groups_for_new_object)
            return True
        except Exception:  # pragma: no cover
            self.logger.error("Simplify objects failed.")
            return False

    @pyaedt_function_handler()
    def get_face_by_id(self, assignment: int) -> FacePrimitive | bool:
        """Get the face object given its ID.

        Parameters
        ----------
        assignment : int
            ID of the face to retrieve.

        Returns
        -------
        modeler.cad.elements_3d.FacePrimitive
            Face object.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.get_face_by_id(assignment="Box1")

        """
        obj = [o for o in self.object_list for face in o.faces if face.id == assignment]
        if obj:
            face_obj = [face for face in obj[0].faces if face.id == assignment][0]
            return face_obj
        else:
            return False

    @pyaedt_function_handler()
    def create_point(self, position: list, name: str | None = None, color: str = "(143 175 143)") -> Point:
        """Create a point.

        Parameters
        ----------
        position : list
            List of ``[x, y, z]`` coordinates. Note, The list can be empty or contain less than 3 elements.
        name : str, optional
            Name of the point. The default is ``None``, in which case the
            default name is assigned.
        color : str, optional
            String exposing 3 int values such as "(value1 value2 value3)". Default value is ``"(143 175 143)"``.

        Returns
        -------
        :class:`ansys.aedt.core.modeler.cad.elements_3d.Point`
            Point object.

        References
        ----------
        >>> oEditor.CreateBox

        Examples
        --------
        >>> from ansys.aedt.core import hfss
        >>> hfss = Hfss()
        >>> point_object = hfss.modeler.primivites.create_point([0, 0, 0], name="mypoint")

        """
        x_position, y_position, z_position = self._pos_with_arg(position)

        if not name:
            char_set = string.ascii_uppercase + string.digits
            name_suffix = "".join(secrets.choice(char_set) for _ in range(6))
            name = "NewPoint_" + name_suffix

        parameters = ["NAME:PointParameters"]
        parameters.append("PointX:="), parameters.append(x_position)
        parameters.append("PointY:="), parameters.append(y_position)
        parameters.append("PointZ:="), parameters.append(z_position)

        attributes = ["NAME:Attributes"]
        attributes.append("Name:="), attributes.append(name)
        attributes.append("Color:="), attributes.append(color)

        self.oeditor.CreatePoint(parameters, attributes)
        self._refresh_points()
        return self._create_object(name)

    @pyaedt_function_handler()
    def create_plane(
        self,
        name: str | None = None,
        plane_base_x: str = "0mm",
        plane_base_y: str = "0mm",
        plane_base_z: str = "0mm",
        plane_normal_x: str = "0mm",
        plane_normal_y: str = "0mm",
        plane_normal_z: str = "0mm",
        color: str = "(143 175 143)",
    ) -> Plane:
        """Create a plane.

        Parameters
        ----------
        name : str, optional
            Name of the plane. The default is ``None``, in which case the
            default name is assigned.
        plane_base_x : str
            X coordinate of the plane base. The default value is ``"0mm"``.
        plane_base_y : str
            Y coordinate of the plane base. The default value is ``"0mm"``.
        plane_base_z : str
            Z coordinate of the plane base. The default value is ``"0mm"``.
        plane_normal_x : str
            X coordinate of the normal plane. The default value is ``"0mm"``.
        plane_normal_y : str
            Y coordinate of the normal plane. The default value is ``"0mm"``.
        plane_normal_z : str
            Z coordinate of the normal plane. The default value is ``"0mm"``.
        color : str, optional
            String exposing the three integer values for the color of the plane. The
            default value is ``"(143 175 143)"``.

        Returns
        -------
        :class:`ansys.aedt.core.modeler.cad.primitives.Plane`
            Planes object.

        References
        ----------
        >>> oEditor.CreateBox

        Examples
        --------
        Create a new plane.
        >>> from ansys.aedt.core import hfss
        >>> hfss = Hfss()
        >>> plane_object = hfss.modeler.primivites.create_plane(
        ...     plane_base_y="-0.8mm", plane_normal_x="-0.7mm", name="myplane"
        ... )

        """
        if not name:
            char_set = string.ascii_uppercase + string.digits
            name_suffix = "".join(secrets.choice(char_set) for _ in range(6))
            name = "Plane_" + name_suffix

        parameters = ["NAME:PlaneParameters"]
        parameters.append("PlaneBaseX:="), parameters.append(plane_base_x)
        parameters.append("PlaneBaseY:="), parameters.append(plane_base_y)
        parameters.append("PlaneBaseZ:="), parameters.append(plane_base_z)
        parameters.append("PlaneNormalX:="), parameters.append(plane_normal_x)
        parameters.append("PlaneNormalY:="), parameters.append(plane_normal_y)
        parameters.append("PlaneNormalZ:="), parameters.append(plane_normal_z)

        attributes = ["NAME:Attributes"]
        attributes.append("Name:="), attributes.append(name)
        attributes.append("Color:="), attributes.append(color)

        self.oeditor.CreateCutplane(parameters, attributes)
        # self._refresh_planes()
        self.planes[name] = None
        plane = self._create_object(name)
        self.planes[name] = plane
        return plane

    @pyaedt_function_handler()
    def _change_component_property(self, vPropChange, names_list) -> bool:
        names = self.convert_to_selections(names_list, True)
        vChangedProps = ["NAME:ChangedProps", vPropChange]
        vPropServers = ["NAME:PropServers"]
        for el in names:
            vPropServers.append(el)
        vGeo3d = ["NAME:General", vPropServers, vChangedProps]
        vOut = ["NAME:AllTabs", vGeo3d]
        self.oeditor.ChangeProperty(vOut)
        return True

    @pyaedt_function_handler()
    def _change_geometry_property(self, vPropChange, names_list) -> bool:
        names = self.convert_to_selections(names_list, True)
        vChangedProps = ["NAME:ChangedProps", vPropChange]
        vPropServers = ["NAME:PropServers"]
        for el in names:
            vPropServers.append(el)
        vGeo3d = ["NAME:Geometry3DAttributeTab", vPropServers, vChangedProps]
        vOut = ["NAME:AllTabs", vGeo3d]
        self.oeditor.ChangeProperty(vOut)
        if "NAME:Name" in vPropChange:
            self.cleanup_objects()
        return True

    @pyaedt_function_handler()
    def _change_point_property(self, vPropChange, names_list) -> bool:
        names = self.convert_to_selections(names_list, True)
        vChangedProps = ["NAME:ChangedProps", vPropChange]
        vPropServers = ["NAME:PropServers"]
        for el in names:
            vPropServers.append(el)
        vGeo3d = ["NAME:Geometry3DPointTab", vPropServers, vChangedProps]
        vOut = ["NAME:AllTabs", vGeo3d]
        self.oeditor.ChangeProperty(vOut)
        if "NAME:Name" in vPropChange:
            self.cleanup_objects()
        return True

    @pyaedt_function_handler()
    def _change_plane_property(self, vPropChange, names_list) -> bool:
        names = self.convert_to_selections(names_list, True)
        vChangedProps = ["NAME:ChangedProps", vPropChange]
        vPropServers = ["NAME:PropServers"]
        for el in names:
            vPropServers.append(el)
        vGeo3d = ["NAME:Geometry3DPlaneTab", vPropServers, vChangedProps]
        vOut = ["NAME:AllTabs", vGeo3d]
        self.oeditor.ChangeProperty(vOut)
        if "NAME:Name" in vPropChange:
            self.cleanup_objects()
        return True

    @pyaedt_function_handler()
    def update_object(self, assignment: int | str | Object3d) -> Object3d:
        """Update any :class:`ansys.aedt.core.modeler.cad.object_3d.Object3d` derivatives
        that have potentially been modified by a modeler operation.

        Parameters
        ----------
        assignment : int, str, or :class:`ansys.aedt.core.modeler.cad.object_3d.Object3d`
            Object to be updated after a modeler operation.

        Returns
        -------
        :class:`ansys.aedt.core.modeler.cad.object_3d.Object3d`
           Updated 3D object.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.update_object(assignment="Box1")

        """
        o = self._resolve_object(assignment)
        name = o.name

        del self.objects[self.objects_by_name[name].id]
        o = self._create_object(name)
        return o

    @pyaedt_function_handler()
    def update_geometry_property(self, assignment: str | list, name: str | None = None, value=None) -> bool:
        """Update property of assigned geometry objects.

        Parameters
        ----------
        assignment : str, or list
            Object name or list of object names to be updated.
        name : str, optional
            Property name to change. The default is ``None``, in which case no property is updated.
            Available options are: ``"display_wireframe"``, `"material"``, and `"solve_inside"``.
        value : bool or str, optional
            Property value. The default is ``None`` in which case
            no value is assigned.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.update_geometry_property(assignment="Box1")

        """
        assignment = self.convert_to_selections(assignment, True)

        # Define property mapping
        property_mapping = {
            "display_wireframe": {"property_name": "Display Wireframe", "reset_attr": ["_wireframe"]},
            "material_name": {"property_name": "Material", "reset_attr": ["_material_name", "_model", "_solve_inside"]},
            "solve_inside": {"property_name": "Solve Inside", "reset_attr": ["_solve_inside"]},
            "color": {"property_name": "Color", "reset_attr": ["_color"]},
            "transparency": {"property_name": "Transparent", "reset_attr": ["_transparency"]},
            "part_coordinate_system": {
                "property_name": "Orientation",
                "reset_attr": ["_part_coordinate_system"],
            },
            "material_appearance": {"property_name": "Material Appearance", "reset_attr": ["_material_appearance"]},
        }

        # Check if property name is valid
        property_key = name.lower()
        if property_key not in property_mapping:
            self.logger.error("Invalid property name.")
            return False

        # Retrieve property settings
        property_name = property_mapping[property_key]["property_name"]
        reset_attr = property_mapping[property_key]["reset_attr"]

        # Handle special cases for material
        if property_key == "material_name" and isinstance(value, str):
            matobj = self._materials.exists_material(value)
            if matobj:
                value = f'"{matobj.name}"'
            elif "[" in value or "(" in value:  # pragma: no cover
                value = value
            else:
                self.logger.error("Invalid material value.")
                return False

        value_command = ["Value:=", value]
        if property_key == "color":
            if isinstance(value, tuple) or isinstance(value, list):
                R = clamp(value[0], 0, 255)
                G = clamp(value[1], 0, 255)
                B = clamp(value[2], 0, 255)
                value_command = ["R:=", str(R), "G:=", str(G), "B:=", str(B)]
            else:
                self.logger.error("Invalid color.")
                return False

        # Reset property values
        for obj_name in assignment:
            obj = self.objects_by_name[obj_name]
            for attr in reset_attr:
                setattr(obj, attr, None)

        props = [f"NAME:{property_name}"]
        props.extend(value_command)

        return self._change_geometry_property(props, assignment)

    @pyaedt_function_handler()
    def value_in_object_units(self, value: str | list) -> list[float]:
        """Convert one or more strings for numerical lengths to floating point values.

        Parameters
        ----------
        value : str or list of str
            One or more strings for numerical lengths. For example, ``"10mm"``
            or ``["10mm", "12mm", "14mm"]``. When a list is given, the entire
            list is converted.

        Returns
        -------
        List of floats
            Defined in model units :attr:`ansys.aedt.core.modeler.model_units`.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.value_in_object_units(value=1)

        """
        # Convert to a list if a scalar is presented

        scalar = False
        if not isinstance(value, list):
            value = [value]
            scalar = True

        numeric_list = []
        for element in value:
            if is_number(element):
                num_val = float(element)
            elif isinstance(element, str):
                # element is an existing variable
                si_value = self._app.evaluate_expression(element)
                if is_number(si_value):
                    v = Variable(f"{si_value}meter")
                    v.rescale_to(self.model_units)
                    num_val = v.numeric_value
                else:
                    # if element is a string then is kept as is
                    num_val = element
            else:
                raise TypeError("Inputs to value_in_object_units must be strings or numbers.")

            numeric_list.append(num_val)

        if scalar:
            return numeric_list[0]
        else:
            return numeric_list

    @pyaedt_function_handler()
    def does_object_exists(self, assignment: int | str | Object3d) -> bool:
        """Check to see if an object exists.

        Parameters
        ----------
        assignment : str, int or :class:`ansys.aedt.core.modeler.cad.object_3d.Object3d`
            Object name or object ID or Object3d to check.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.does_object_exists(assignment="Box1")

        """
        if isinstance(assignment, int):
            return assignment in self.objects
        elif isinstance(assignment, str):
            return self.get_obj_id(assignment) is not None
        elif isinstance(assignment, Object3d):
            return self.get_obj_id(assignment.name) is not None
        return False

    @pyaedt_function_handler()
    def create_subregion(
        self,
        padding_values: float | str | list,
        padding_types: str | list,
        assignment: list[str],
        name: str | None = None,
    ) -> Object3d:
        """Create a subregion.

        Parameters
        ----------
        padding_values : float, str, list of floats or list of str
            Padding values to apply. If a list is not provided, the same
            value is applied to all padding directions. If a list of floats
            or strings is provided, the values are
            interpreted as padding for ``["+X", "-X", "+Y", "-Y", "+Z", "-Z"]``.
        padding_types : str or list of str, optional
            Padding definition. The default is ``"Percentage Offset"``.
            Options are ``"Absolute Offset"``,
            ``"Absolute Position"``, ``"Percentage Offset"``, and
            ``"Transverse Percentage Offset"``. When using a list,
            different padding types can be provided for different
           directions.
        assignment : list of str
            One or more names of the parts to include in the subregion.
        name : str, optional
            Region name. The default is ``None``, in which case the name
            is generated automatically.

        Returns
        -------
        :class:`ansys.aedt.core.modeler.cad.object_3d.Object3d`
            Subregion object.

        References
        ----------
        >>> oEditor.CreateRegion

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.create_subregion(padding_values=[1, 2, 3], padding_types=["Box1"], assignment="Box1")

        """
        if name is None:
            name = generate_unique_name("SubRegion")
        is_percentage = padding_types in ["Percentage Offset", "Transverse Percentage Offset"]
        arg, arg2 = self._parse_region_args(padding_values, padding_types, name, assignment, "SubRegion", is_percentage)
        self.oeditor.CreateSubregion(arg, arg2)
        return self._create_object(name)

    def reassign_subregion(self, region: Object3d, parts: list[str]) -> bool:
        """Modify parts in the subregion.

        Parameters
        ----------
        region : :class:`ansys.aedt.core.modules.mesh_icepak.SubRegion`
            Subregion to modify.
        parts : list of str
            One or more names of the parts to include in the subregion.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oEditor.CreateRegion

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.reassign_subregion(region=1, parts=["Box1"])

        """
        is_percentage = region.padding_types in ["Percentage Offset", "Transverse Percentage Offset"]
        arg, arg2 = self._parse_region_args(
            region.padding_values, region.padding_types, region.name, parts, "SubRegion", is_percentage
        )
        self.oeditor.ReassignSubregion(arg, arg2)
        if self._create_object(region.name):
            return True
        return False

    @pyaedt_function_handler()
    def _parse_region_args(self, pad_value, pad_type, region_name, parts, region_type, is_percentage):
        arg = [f"NAME:{region_type}Parameters"]
        p = ["+X", "-X", "+Y", "-Y", "+Z", "-Z"]
        if not isinstance(pad_value, list):
            pad_value = [pad_value] * 6
        if not isinstance(pad_type, list):
            pad_type = [pad_type] * 6
        for i, pval in enumerate(p):
            pvalstr = str(pval) + "PaddingType:="
            qvalstr = str(pval) + "Padding:="
            arg.append(pvalstr)
            arg.append(pad_type[i])
            arg.append(qvalstr)
            if isinstance(pad_value[i], str):
                units = decompose_variable_value(pad_value[i])[1]
                if not units and pad_value[i].isnumeric() and not is_percentage:
                    units = self.model_units
                    pad_value[i] += units
                elif units and is_percentage:  # pragma: no cover
                    self.logger.error("Percentage input must not have units")
                    return False, False
            elif not is_percentage:
                units = self.model_units
                pad_value[i] = str(pad_value[i])
                pad_value[i] += units
            arg.append(str(pad_value[i]))
        flags = "Wireframe#"
        if region_type == "SubRegion":
            if not isinstance(parts, list):
                parts = [parts]
            normal_parts = [p for p in parts if p in self._app.modeler.objects_by_name]
            submodel_parts = [p for p in parts if p in self._app.modeler.component_names]
            arg += [["NAME:SubRegionPartNames"] + normal_parts, ["NAME:SubRegionSubmodelNames"] + submodel_parts]
            flags = "NonModel#Wireframe"
        arg2 = [
            "NAME:Attributes",
            "Name:=",
            region_name,
            "Flags:=",
            flags,
            "Color:=",
            "(143 175 143)",
            "Transparency:=",
            0.75,
            "PartCoordinateSystem:=",
            "Global",
            "UDMId:=",
            "",
            "MaterialValue:=",
            '"air"',
            "SurfaceMaterialValue:=",
            '""',
            "SolveInside:=",
            True,
            "IsMaterialEditable:=",
            True,
            "UseMaterialAppearance:=",
            False,
            "IsLightweight:=",
            False,
        ]
        return arg, arg2

    @pyaedt_function_handler()
    def _create_region(
        self,
        pad_value: int = 300,
        pad_type: str = "Percentage Offset",
        name: str = "Region",
        parts=None,
        region_type: str = "Region",
    ):
        if name in self._app.modeler.objects_by_name:  # pragma: no cover
            self._app.logger.error(f"{name} object already exists")
            return False
        if not isinstance(pad_value, list):
            pad_value = [pad_value] * 6
        is_percentage = pad_type in ["Percentage Offset", "Transverse Percentage Offset"]
        arg, arg2 = self._parse_region_args(pad_value, pad_type, name, parts, region_type, is_percentage)
        if arg and arg2:
            self.oeditor.CreateRegion(arg, arg2)
            return self._create_object(name)
        else:
            return False

    @pyaedt_function_handler()
    def create_region(
        self,
        pad_value: float | str | list[float | str | int] = 300,
        pad_type: str = "Percentage Offset",
        name: str = "Region",
        **kwarg,
    ) -> Object3d:
        """Create an air region.

        Parameters
        ----------
        pad_value : float, str, int, list of floats, list of str, or list of int, optional
            Padding values to apply. If a list is not provided, the same
            value is applied to all padding directions. If a list of floats,
            strings, or integers is provided, the values are
            interpreted as padding for ``["+X", "-X", "+Y", "-Y", "+Z", "-Z"]``.
        pad_type : str, optional
            Padding definition. The default is ``"Percentage Offset"``.
            Options are ``"Absolute Offset"``,
            ``"Absolute Position"``, ``"Percentage Offset"``, and
            ``"Transverse Percentage Offset"``. When using a list,
            different padding types can be provided for different
           directions.
        name : str, optional
            Region name. The default is ``None``, in which case the name
            is generated automatically.

        Returns
        -------
        :class:`ansys.aedt.core.modeler.cad.object_3d.Object3d`
            Region object.

        References
        ----------
        >>> oEditor.CreateRegion

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.create_region(name="MyObject", pad_value=[1, 2, 3])

        """
        # backward compatibility
        if kwarg:
            if "is_percentage" in kwarg.keys():
                is_percentage = kwarg["is_percentage"]
            else:
                is_percentage = True
            if kwarg.get("pad_percent", False):
                pad_percent = kwarg["pad_percent"]
                pad_value = pad_percent
            if isinstance(pad_value, list) and len(pad_value) < 6:
                pad_value = [pad_value[i // 2 + 3 * (i % 2)] for i in range(6)]
            pad_type = ["Absolute Offset", "Percentage Offset"][int(is_percentage)]

        if isinstance(pad_type, bool):
            pad_type = ["Absolute Offset", "Percentage Offset"][int(pad_type)]
            if isinstance(pad_value, list):
                pad_value = [pad_value[i // 2 + 3 * (i % 2)] for i in range(6)]

        return self._create_region(pad_value, pad_type, name, region_type="Region")

    @pyaedt_function_handler()
    def create_object_from_edge(
        self, assignment: list | int | FacePrimitive, non_model: bool = False
    ) -> Object3d | list:
        """Create an object from one or multiple edges.

        Parameters
        ----------
        assignment : list, int or :class:`ansys.aedt.core.modeler.cad.elements_3d.FacePrimitive`
            Face ID or :class:`ansys.aedt.core.modeler.cad.elements_3d.FacePrimitive` object or Face List.
        non_model : bool, optional
            Either if create the new object as model or non-model. The default is `False`.

        Returns
        -------
        :class:`ansys.aedt.core.modeler.cad.object_3d.Object3d` or list
            3D objects.

        References
        ----------
        >>> oEditor.CreateObjectFromFaces

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.create_object_from_edge(assignment="Box1")

        """
        edge_ids = self.convert_to_selections(assignment, True)
        objs = {}
        for edge_id in edge_ids:
            obj_name = self._find_object_from_edge_id(edge_id)
            if obj_name not in objs:
                objs[obj_name] = [edge_id]
            else:
                objs[obj_name].append(edge_id)

        if objs:
            varg1 = ["NAME:Selections"]
            varg1.append("Selections:="), varg1.append(self.convert_to_selections(list(objs.keys()), False))
            varg1.append("NewPartsModelFlag:="), varg1.append("Model" if not non_model else "NonModel")
            varg3 = ["NAME:Parameters"]
            for val in list(objs.values()):
                varg2 = ["NAME:BodyFromEdgeToParameters"]
                varg2.append("Edges:="), varg2.append(val)
                varg3.append(varg2)
            new_object_name = self.oeditor.CreateObjectFromEdges(varg1, varg3, ["CreateGroupsForNewObjects:=", False])
            new_objects = []
            for new_object in new_object_name:
                new_objects.append(self._create_object(new_object))
            if len(new_objects) > 1:
                return new_objects
            else:
                return new_objects[0]
        self.logger.error("Error creating object from edges.")
        return

    @pyaedt_function_handler()
    def create_object_from_face(
        self, assignment: list | int | FacePrimitive, non_model: bool = False
    ) -> Object3d | list:
        """Create an object from one or multiple face.

        Parameters
        ----------
        assignment : list, int or :class:`ansys.aedt.core.modeler.cad.elements_3d.FacePrimitive`
            Face ID or :class:`ansys.aedt.core.modeler.cad.elements_3d.FacePrimitive` object or Face List.
        non_model : bool, optional
            Either if create the new object as model or non-model. Default is `False`.

        Returns
        -------
        :class:`ansys.aedt.core.modeler.cad.object_3d.Object3d` or list
            3D objects.

        References
        ----------
        >>> oEditor.CreateObjectFromFaces

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.create_object_from_face(assignment="Box1")

        """
        face_ids = self.convert_to_selections(assignment, True)
        objs = {}
        for face_id in face_ids:
            obj_name = self._find_object_from_face_id(face_id)
            if obj_name not in objs:
                objs[obj_name] = [face_id]
            else:
                objs[obj_name].append(face_id)

        if objs:
            varg1 = ["NAME:Selections"]
            varg1.append("Selections:="), varg1.append(self.convert_to_selections(list(objs.keys()), False))
            varg1.append("NewPartsModelFlag:="), varg1.append("Model" if not non_model else "NonModel")
            varg3 = ["NAME:Parameters"]
            for val in list(objs.values()):
                varg2 = ["NAME:BodyFromFaceToParameters"]
                varg2.append("FacesToDetach:="), varg2.append(val)
                varg3.append(varg2)
            new_object_name = self.oeditor.CreateObjectFromFaces(varg1, varg3, ["CreateGroupsForNewObjects:=", False])
            new_objects = []
            for new_object in new_object_name:
                new_objects.append(self._create_object(new_object))
            if len(new_objects) > 1:
                return new_objects
            else:
                return new_objects[0]
        self.logger.error("Error creating object from faces.")
        return

    @pyaedt_function_handler()
    def polyline_segment(
        self,
        type: str,
        num_seg: int = 0,
        num_points: int = 0,
        arc_angle: int = 0,
        arc_center: list | str = None,
        arc_plane: str | int = None,
    ) -> PolylineSegment:
        """New segment of a polyline.

        Parameters
        ----------
        type : str
            Type of the object. Choices are ``"Line"``, ``"Arc"``, ``"Spline"``,
            and ``"AngularArc"``.
        num_seg : int, optional
            Number of segments for the types ``"Arc"``, ``"Spline"``, and
            ``"AngularArc"``.  The default is ``0``. For the type
            ``Line``, this parameter is ignored.
        num_points : int, optional
            Number of control points for the type ``Spline``. For other
            types, this parameter
            is defined automatically.
        arc_angle : float or str, optional
            Sweep angle in radians or a valid value string. For example,
            ``"35deg"`` or ``"Specific
            to type AngularArc"``.
        arc_center : list or str, optional
            List of values in model units or a valid value string. For
            example, a list of ``[x, y, z]`` coordinates or ``"Specific to
            type AngularArc"``.
        arc_plane : str, int optional
            Plane in which the arc sweep is performed in the active
            coordinate system ``"XY"``, ``"YZ"`` or ``"ZX"``. The default is
            ``None``, in which case the plane is determined automatically
            by the first coordinate for which the starting point and
            center point have the same value.

        Returns
        -------
        :class:`ansys.aedt.core.modeler.polylines.PolylineSegment`

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.polyline_segment(type=1)

        """
        return PolylineSegment(
            segment_type=type,
            num_seg=num_seg,
            num_points=num_points,
            arc_angle=arc_angle,
            arc_center=arc_center,
            arc_plane=arc_plane,
        )

    @pyaedt_function_handler()
    def create_polyline(
        self,
        points: list,
        segment_type: PolylineSegment | list = None,
        cover_surface: bool = False,
        close_surface: bool = False,
        name: str | None = None,
        material: str | None = None,
        xsection_type: str = None,
        xsection_orient: str = None,
        xsection_width: int = 1,
        xsection_topwidth: int = 1,
        xsection_height: int = 1,
        xsection_num_seg: int = 0,
        xsection_bend_type: str = None,
        non_model: bool = False,
    ) -> Polyline:
        """Draw a polyline object in the 3D modeler.

        This method retrieves the
        :class:`ansys.aedt.core.modeler.cad.primitives.Polyline` object, which has
        additional methods for manipulating the polyline. For example,
        you can use
        :func:`ansys.aedt.core.modeler.cad.primitives.Polyline.insert_segment` to
        insert a segment or
        :attr:`ansys.aedt.core.modeler.cad.primitives.Polyline.id` to retrieve the
        ID of the polyline object.

        Parameters
        ----------
        points : list
            Array of positions of each point of the polyline.  A
            position is a list of 2D or 3D coordinates. Position
            coordinate values can be numbers or valid AEDT string
            expressions. For example, ``[0, 1, 2]``, ``["0mm", "5mm",
            "1mm"]``, or ``["x1", "y1", "z1"]``.
        segment_type : str or PolylineSegment or list, optional
            The default behavior is to connect all points as
            ``"Line"`` segments. The default is ``None``.
            Use a ``"PolylineSegment"``, for ``"Line"``, ``"Arc"``, ``"Spline"``,
            or ``"AngularArc"``.
            A list of segment types (str or :class:`ansys.aedt.core.modeler.cad.primitives.PolylineSegment`) is
            valid for a compound polyline.
        cover_surface : bool, optional
            The default is ``False``.
        close_surface : bool, optional
            The default is ``False``, which automatically joins the
            starting and ending points.
        name : str, optional
            Name of the polyline. The default is ``None``.
        material : str, optional
            Name of the material. The default is ``None``, in which case the
            default material is assigned.
        xsection_type : str, optional
            Type of the cross-section. Options are ``"Line"``, ``"Circle"``,
            ``"Rectangle"``, and ``"Isosceles Trapezoid"``. The default is ``None``.
        xsection_orient : str, optional
            Direction of the normal vector to the width of the cross-section.
            Options are ``"X"``, ``"Y"``, ``"Z"``, and ``"Auto"``. The default is
            ``None``, which sets the direction to ``"Auto"``.
        xsection_width : float or str, optional
            Width or diameter of the cross-section for all  types. The
            default is ``1``.
        xsection_topwidth : float or str, optional
            Top width of the cross-section for type ``"Isosceles Trapezoid"`` only.
            The default is ``1``.
        xsection_height : float or str
            Height of the cross-section for type ``"Rectangle"`` or ``"Isosceles
            Trapezoid"`` only. The default is ``1``.
        xsection_num_seg : int, optional
            Number of segments in the cross-section surface for type ``"Circle"``,
            ``"Rectangle"``, or ``"Isosceles Trapezoid"``. The default is ``0``. The
            value must be ``0`` or greater than ``2``.
        xsection_bend_type : str, optional
            Type of the bend for the cross-section. The default is
            ``None``, in which case the bend type is set to
            ``"Corner"``. For the type ``"Circle"``, the bend type
            should be set to ``"Curved"``.
        non_model : bool, optional
            Either if the polyline will be created as model or unmodel object.

        Returns
        -------
        ansys.aedt.core.modeler.polylines.Polyline
           Polyline object.

        References
        ----------
        >>> oEditor.CreatePolyline

        Examples
        --------
        Set up the desktop environment.

        >>> from ansys.aedt.core.modeler.cad.polylines import PolylineSegment
        >>> from ansys.aedt.core import Desktop
        >>> from ansys.aedt.core import Maxwell3d
        >>> desktop = Desktop(version="2026.1", new_desktop=False)
        >>> m3d = Maxwell3d()
        >>> m3d.modeler.model_units = "mm"

        Define some test data points.

        >>> test_points = [
        ...     ["0mm", "0mm", "0mm"],
        ...     ["100mm", "20mm", "0mm"],
        ...     ["71mm", "71mm", "0mm"],
        ...     ["0mm", "100mm", "0mm"],
        ... ]

        The default behavior assumes that all points are to be
        connected by line segments.  Optionally specify the name.

        >>> P1 = m3d.modeler.create_polyline(test_points, name="PL_line_segments")

        Specify that the first segment is a line and the last three
        points define a three-point arc.

        >>> P2 = m3d.modeler.create_polyline(test_points, segment_type=["Line", "Arc"], name="PL_line_plus_arc")

        Redraw the 3-point arc alone from the last three points and
        additionally specify five segments using ``PolylineSegment``.

        >>> P3 = m3d.modeler.create_polyline(
        ...     test_points[1:], segment_type=PolylineSegment(segment_type="Arc", num_seg=7), name="PL_segmented_arc"
        ... )

        Specify that the four points form a spline and add a circular
        cross-section with a diameter of 1 mm.

        >>> P4 = m3d.modeler.create_polyline(
        ...     test_points, segment_type="Spline", name="PL_spline", xsection_type="Circle", xsection_width="1mm"
        ... )

        Use the ``PolylineSegment`` object to specify more detail about
        the individual segments.  Create a center point arc starting
        from the position ``test_points[1]``, rotating about the
        center point position ``test_points[0]`` in the XY plane.

        >>> start_point = test_points[1]
        >>> center_point = test_points[0]
        >>> segment_def = PolylineSegment(
        ...     segment_type="AngularArc", arc_center=center_point, arc_angle="90deg", arc_plane="XY"
        ... )
        >>> m3d.modeler.create_polyline(start_point, segment_type=segment_def, name="PL_center_point_arc")

        Create a spline using a list of variables for the coordinates of the points.

        >>> x0, y0, z0 = "0", "0", "1"
        >>> x1, y1, z1 = "1", "3", "1"
        >>> x2, y2, z2 = "2", "2", "1"
        >>> P5 = m3d.modeler.create_polyline(
        ...     points=[[x0, y0, z0], [x1, y1, z1], [x2, y2, z2]], segment_type="Spline", name="polyline_with_variables"
        ... )

        Create a closed geometry by specifying in ``segment_type`` a list of ``PolylineSegments`` including
        ``AngularArc`` segments.

        >>> test_points_1 = [[0.4, 0, 0], [-0.4, -0.6, 0], [0.4, 0, 0]]
        >>> P6 = m3d.modeler.create_polyline(
        ...     points=test_points_1,
        ...     segment_type=[
        ...         PolylineSegment(
        ...             segment_type="AngularArc", arc_center=[0, 0, 0], arc_angle="180deg", arc_plane="XY"
        ...         ),
        ...         PolylineSegment(segment_type="Line"),
        ...         PolylineSegment(
        ...             segment_type="AngularArc", arc_center=[0, -0.6, 0], arc_angle="180deg", arc_plane="XY"
        ...         ),
        ...         PolylineSegment(segment_type="Line"),
        ...     ],
        ... )

        """
        new_polyline = Polyline(
            primitives=self,
            position_list=points,
            segment_type=segment_type,
            cover_surface=cover_surface,
            close_surface=close_surface,
            name=name,
            matname=material,
            xsection_type=xsection_type,
            xsection_orient=xsection_orient,
            xsection_width=xsection_width,
            xsection_topwidth=xsection_topwidth,
            xsection_height=xsection_height,
            xsection_num_seg=xsection_num_seg,
            xsection_bend_type=xsection_bend_type,
            non_model=non_model,
        )
        return new_polyline

    @pyaedt_function_handler()
    def create_spiral_on_face(
        self, assignment: int | str | FacePrimitive, width: float, filling_factor: float = 1.5
    ) -> Polyline:
        """Create a Spiral Polyline inside a face.

        Parameters
        ----------
        assignment : int or str or :class:`ansys.aedt.core.modeler.cad.elements_3d.FacePrimitive`
        width : float
        filling_factor : float

        Returns
        -------
        :class:`ansys.aedt.core.modeler.cad.elements_3d.Polyline`

        Examples
        --------
        >>> from ansys.aedt.core.modeler.cad.primitives import GeometryModeler
        >>> obj = GeometryModeler()
        >>> obj.create_spiral_on_face(assignment="Box1", width="2mm")

        """
        # fmt: off
        if isinstance(assignment, FacePrimitive):
            face_id = assignment.id
        elif isinstance(assignment, int):
            face_id = assignment
        else:
            face_id = self.get_object_faces(assignment)[0]

        vertices = self.get_face_vertices(face_id)
        vertex_coordinates = []
        for v in vertices:
            vertex_coordinates.append(self.get_vertex_position(v))

        centroid = self.get_face_center(face_id)

        segments_lengths = []
        for vc in vertex_coordinates:
            segments_lengths.append(GeometryOperators.points_distance(vc, centroid))

        n = math.floor(min(segments_lengths) / (width * filling_factor))

        if n % 2 == 0:
            n_points = int(n / 2 - 1)
        else:
            n_points = int((n - 1) / 2)

        if n_points < 1:
            raise Exception

        inner_points = []
        for vc in vertex_coordinates:
            temp = [[] for i in range(n_points)]
            for i in range(3):  # loop for x, y, z
                delta = (centroid[i] - vc[i]) / (n_points + 1)
                for j in range(1, n_points + 1):
                    temp[j - 1].append(vc[i] + delta * j)
            inner_points.append(temp)

        poly_points_list = []
        for p in range(n_points):
            for v in inner_points:
                poly_points_list.append(v[p])

        del poly_points_list[-1]

        # fmt: on
        return self.create_polyline(poly_points_list, xsection_type="Line", xsection_width=width)

    @pyaedt_function_handler()
    def get_existing_polyline(self, assignment: int | str | Polyline) -> Polyline:
        """Retrieve a polyline object to manipulate it.

        Parameters
        ----------
        src_object : :class:`ansys.aedt.core.modeler.cad.object_3d.Object3d`
            An existing polyline object in the 3D Modeler.

        Returns
        -------
        Polyline

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.get_existing_polyline(assignment="Box1")

        """
        return Polyline(self, src_object=assignment)

    @pyaedt_function_handler()
    def create_udp(self, dll: str, parameters: list, library: str = "syslib", name: str | None = None) -> Object3d:
        """Create a user-defined primitive (UDP).

        Parameters
        ----------
        dll : str
            Name of the UDP DLL or Python file. The default for the file format
            is ``".dll"``.
        parameters :
            List of the UDP parameters.
        library : str, optional
            Name of the UDP library. The default is ``"syslib"``.
        name : str, optional
            Name of the component. The default is ``None``.

        Returns
        -------
        :class:`ansys.aedt.core.modeler.cad.object_3d.Object3d`
            UDP object created.

        References
        ----------
        >>> oEditor.CreateUserDefinedPart

        Examples
        --------
        >>> my_udp = self.aedtapp.modeler.create_udp(
        ...     dll="RMxprt/ClawPoleCore", parameters=my_udpPairs, library="syslib"
        ... )
        <class 'ansys.aedt.core.modeler.cad.object_3d.Object3d'>

        """
        if ".dll" not in dll and ".py" not in dll:
            vArg1 = [
                "NAME:UserDefinedPrimitiveParameters",
                "DllName:=",
                dll + ".dll",
                "Library:=",
                library,
            ]
        else:
            vArg1 = ["NAME:UserDefinedPrimitiveParameters", "DllName:=", dll, "Library:=", library]

        vArgParamVector = ["NAME:ParamVector"]

        for pair in parameters:
            if isinstance(pair, list):
                vArgParamVector.append(["NAME:Pair", "Name:=", pair[0], "Value:=", pair[1]])

            else:
                vArgParamVector.append(["NAME:Pair", "Name:=", pair.Name, "Value:=", pair.Value])

        vArg1.append(vArgParamVector)
        if name:
            obj_name = name
        else:
            obj_name, ext = os.path.splitext(os.path.basename(dll))
        vArg2 = self._default_object_attributes(name=obj_name)
        obj_name = self.oeditor.CreateUserDefinedPart(vArg1, vArg2)
        return self._create_object(obj_name)

    @pyaedt_function_handler()
    def update_udp(self, assignment: str, operation: str, parameters: list) -> bool:
        """Update an existing geometrical object that was originally created using a user-defined primitive (UDP).

        Parameters
        ----------
        assignment : str
            Name of the object to update.
        operation : str
            Name of the operation used to create the object.
        parameters : list
            List of the UDP parameters to update and their value.

        Returns
        -------
        bool
            ``True`` when successful.

        References
        ----------
        >>> oEditor.CreateUserDefinedPart

        Examples
        --------
        >>> self.aedtapp.modeler.update_udp(
        ...     assignment="ClawPoleCore",
        ...     operation="CreateUserDefinedPart",
        ...     parameters=[["Length", "110mm"], ["DiaGap", "125mm"]],
        ... )
        True

        """
        vArg1 = ["NAME:AllTabs"]

        prop_servers = ["NAME:PropServers"]
        prop_servers.append(f"{assignment}:{operation}:1")

        cmd_tab = ["NAME:Geometry3DCmdTab"]
        cmd_tab.append(prop_servers)

        changed_props = ["NAME:ChangedProps"]

        for pair in parameters:
            if isinstance(pair, list):
                changed_props.append([f"NAME:{pair[0]}", "Value:=", pair[1]])
            else:
                changed_props.append(["NAME:", pair.Name, "Value:=", pair.Value])

        cmd_tab.append(changed_props)
        vArg1.append(cmd_tab)
        self.oeditor.ChangeProperty(vArg1)
        return True

    @pyaedt_function_handler()
    def delete(self, assignment: list = None) -> bool:
        """Delete objects or groups.

        Parameters
        ----------
        assignment : list, optional
            List of objects or group names. The default is ``None``,
            in which case all objects are deleted.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oEditor.Delete

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.delete(assignment="Box1")

        """
        if assignment is None:
            assignment = self.object_names
        assignment = self._modeler.convert_to_selections(assignment, return_list=True)
        object_names = set(self.object_names)
        has_unclassified = None
        valid_assignment = []
        for el in assignment:
            if el in object_names or list(self.oeditor.GetObjectsInGroup(el)):
                valid_assignment.append(el)
                continue
            if has_unclassified is None:
                has_unclassified = bool(self.oeditor.GetObjectsInGroup("Unclassified"))
            if has_unclassified:
                valid_assignment.append(el)
        assignment = valid_assignment
        if not assignment:
            self.logger.warning("No objects to delete")
            return False
        slice = min(100, len(assignment))
        num_objects = len(assignment)
        remaining = num_objects
        while remaining > 0:
            objs = assignment[:slice]
            objects_str = self._modeler.convert_to_selections(objs, return_list=False)
            arg = ["NAME:Selections", "Selections:=", objects_str]
            try:
                self.oeditor.Delete(arg)
            except Exception:
                self.logger.warning(f"Failed to delete {objects_str}.")
            remaining -= slice
            if remaining > 0:
                assignment = assignment[slice:]

        with self._cached_object_types():
            self._refresh_object_types()

            if len(assignment) > 0:
                self.cleanup_objects()
                self.logger.info(f"Deleted {num_objects} Objects: {objects_str}.")
        return True

    @pyaedt_function_handler()
    def delete_objects_containing(self, contained_string: str, case_sensitive: bool = True) -> bool:
        """Delete all objects with a given prefix.

        Parameters
        ----------
        contained_string : str
            Prefix in the names of the objects to delete.
        case_sensitive : bool, optional
            Whether the prefix is case sensitive. The default is ``True``.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oEditor.Delete

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.delete_objects_containing(contained_string=1)

        """
        objnames = self.object_names
        num_del = 0
        for el in objnames:
            if case_sensitive:
                if contained_string in el:
                    self.delete(el)
                    num_del += 1
            else:
                if contained_string.lower() in el.lower():
                    self.delete(el)
                    num_del += 1
        self.logger.info("Deleted %s objects", num_del)
        return True

    # NOTE: This method can be deleted once AEDT's API of the form CreateStuff are
    # returning a string and we can completely rely on our PyAEDT methods to delete
    # objects. Right now, it's not possible when one create multiple objects with the
    # same name as we can have a different name in AEDT and PyAEDT.
    # See https://github.com/ansys/pyaedt/issues/7290 for more information.
    def delete_all_points(self) -> bool:
        """Delete all points.

        This method doesn't rely on the PyAEDT object management and directly deletes
        all points in the modeler. This avoid issues with points created in AEDT which
        are renamed on the fly.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oEditor.GetPoints
        >>> oEditor.Delete

        Note
        ----
        This method is used to clean up any points.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.delete_all_points()

        """
        res = False
        points = self.oeditor.GetPoints()
        if points:
            try:
                self.oeditor.Delete(
                    [
                        "NAME:Selections",
                        "Selections:=",
                        ",".join(points),
                    ]
                )
                res = True
            except Exception:
                self.logger.warning("Failed to delete points.")
        self._refresh_object_types()
        return res

    @pyaedt_function_handler()
    def get_obj_id(self, assignment: str) -> int | None:
        """Return the object ID from an object name.

        Parameters
        ----------
        assignment : str
            Name of the object.

        Returns
        -------
        int
            Object ID.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.get_obj_id(assignment="Box1")

        """
        if assignment in self._object_names_to_ids:
            obj = self.objects.get(self._object_names_to_ids[assignment])
            if obj is not None and obj._m_name == assignment:
                # Validate with a single native call instead of a full object type refresh.
                try:
                    oid = self.oeditor.GetObjectIDByName(assignment)
                except (GrpcApiError, AttributeError, TypeError):
                    oid = None
                if oid is not None and int(oid) == obj.id:
                    return obj.id
                self.logger.debug(f"Cached id of object {assignment} is stale. Refreshing objects.")
        obj = self.objects_by_name.get(assignment)
        if obj is not None:
            return obj.id
        return None

    @pyaedt_function_handler()
    def get_objects_by_name(
        self,
        assignment: str,
        case_sensitive: bool = True,
    ) -> list[Object3d]:
        """Return the objects whose names match a wildcard pattern.

        The ``*`` character acts as a wildcard that matches any sequence of
        characters (including none). The matching mode is inferred
        automatically from the position of ``*`` in ``assignment``:

        Parameters
        ----------
        assignment : str
            Wildcard pattern to match against object names.
            Use ``*`` as a wildcard for any sequence of characters.
        case_sensitive : bool, optional
            Whether the match is case-sensitive. The default is ``True``.

        Returns
        -------
        list of :class:`ansys.aedt.core.modeler.cad.object_3d.Object3d`
            Objects whose names satisfy the pattern.

        Examples
        --------
        # Exact match
        >>> objs = modeler.get_objects_by_name("Patch_1")

        # All objects whose name starts with "Substrate"
        >>> objs = modeler.get_objects_by_name("Substrate*")

        # All objects whose name ends with "_gnd"
        >>> objs = modeler.get_objects_by_name("*_gnd")

        # All objects whose name contains "patch"
        >>> objs = modeler.get_objects_by_name("*patch*", case_sensitive=False)

        # Mid-string wildcard: names like "Sub_1", "Sub_gnd_1".
        >>> objs = modeler.get_objects_by_name("Sub*_1")

        """
        names = list(self.objects_by_name.keys())
        if case_sensitive:
            matched = [n for n in names if fnmatch.fnmatchcase(n, assignment)]
        else:
            pat = assignment.lower()
            matched = [n for n in names if fnmatch.fnmatchcase(n.lower(), pat)]
        return [self.objects_by_name[n] for n in matched]

    @pyaedt_function_handler()
    def get_object_from_name(self, assignment: str) -> Object3d | None:
        """Return the object from an object name.

        Parameters
        ----------
        assignment : str
            Name of the object.

        Returns
        -------
        :class:`ansys.aedt.core.modeler.cad.object_3d.Object3d`
            3D object returned.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.get_object_from_name(assignment="Box1")

        """
        if assignment in self.object_names:
            return self.objects[assignment]

    @pyaedt_function_handler()
    def get_objects_w_string(self, string_name: str, case_sensitive: bool = True) -> list:
        """Retrieve all objects with a given string in their names.

        Parameters
        ----------
        string_name : str
            String to search object names for.
        case_sensitive : bool, optional
            Whether the string is case-sensitive. The default is ``True``.

        Returns
        -------
        list
            List of object names with the given string.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.get_objects_w_string(string_name=1)

        """
        list_objs = []
        for name in list(self.objects_by_name.keys()):
            if case_sensitive:
                if string_name in name:
                    list_objs.append(name)
            else:
                if string_name.lower() in name.lower():
                    list_objs.append(name)
        return list_objs

    @pyaedt_function_handler()
    def find_closest_edges(self, start_object: str, end_object: str, direction: int = 0) -> list:
        """Retrieve the two closest edges that are not perpendicular for two objects.

        Parameters
        ----------
        start_object : str
            Name of the starting object.
        end_object : str
            Name of the ending object.
        direction : str, optional
            Direction of the port to which to give edges precedence when more than two couples
            are at the same distance. For example, for a coax or microstrip, precedence is given
            to the edges that are on the given axis direction, such as ``"XNeg"``. Options are
            ``"XNeg"``, ``"XPos"``, ``"YNeg"``, ``"YPos`"``, ``"ZNeg"``, and ``"ZPos"``.
            The default is ``0``.

        Returns
        -------
        list
            List with two edges if present.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.find_closest_edges(start_object=1, end_object=1)

        """
        start_object = self._resolve_object(start_object)
        end_object = self._resolve_object(end_object)
        edge_start_list = None
        edge_stop_list = None
        if direction == 0:
            if start_object.bottom_face_x:
                edge_start_list = start_object.bottom_face_x.edges
            if end_object.bottom_face_x:
                edge_stop_list = end_object.bottom_face_x.edges
        elif direction == 3:
            if start_object.top_face_x:
                edge_start_list = start_object.top_face_x.edges
            if end_object.top_face_x:
                edge_stop_list = end_object.top_face_x.edges
        elif direction == 1:
            if start_object.bottom_face_y:
                edge_start_list = start_object.bottom_face_y.edges
            if end_object.bottom_face_y:
                edge_stop_list = end_object.bottom_face_y.edges
        elif direction == 4:
            if start_object.top_face_y:
                edge_start_list = start_object.top_face_y.edges
            if end_object.top_face_y:
                edge_stop_list = end_object.top_face_y.edges
        elif direction == 2:
            if start_object.bottom_face_z:
                edge_start_list = start_object.bottom_face_z.edges
            if end_object.bottom_face_z:
                edge_stop_list = end_object.bottom_face_z.edges
        elif direction == 5:
            if start_object.top_face_z:
                edge_start_list = start_object.top_face_z.edges
            if end_object.top_face_z:
                edge_stop_list = end_object.top_face_z.edges
        if not edge_start_list:
            edge_start_list = start_object.edges
        if not edge_stop_list:
            edge_stop_list = end_object.edges
        mindist = 1e6
        tol = 1e-12
        pos_tol = 1e-6
        edge_list = []
        actual_point = None
        is_parallel = False
        for el in edge_start_list:
            vertices_i = el.vertices
            if not vertices_i:
                for f in start_object.faces:
                    if len(f.edges) == 1:
                        edges_ids = [i.id for i in f.edges]
                        if el.id in edges_ids:
                            vertices_i.append(f.center)
                            break
            vertex1_i = None
            vertex2_i = None
            if len(vertices_i) == 2:  # normal segment edge
                vertex1_i = vertices_i[0].position
                vertex2_i = vertices_i[1].position
                start_midpoint = el.midpoint
            elif len(vertices_i) == 1:
                if isinstance(vertices_i[0], list):
                    start_midpoint = vertices_i[0]
                else:
                    start_midpoint = vertices_i[0].position
            else:
                continue
            for el1 in edge_stop_list:
                vertices_j = el1.vertices
                if not vertices_j:
                    for f in end_object.faces:
                        if len(f.edges) == 1:
                            edges_ids = [i.id for i in f.edges]
                            if el1.id in edges_ids:
                                vertices_j.append(f.center)
                                break
                vertex1_j = None
                vertex2_j = None
                if len(vertices_j) == 2:  # normal segment edge
                    vertex1_j = vertices_j[0].position
                    vertex2_j = vertices_j[1].position
                    end_midpoint = el1.midpoint
                elif len(vertices_j) == 1:
                    if isinstance(vertices_j[0], list):
                        end_midpoint = vertices_j[0]
                    else:
                        end_midpoint = vertices_j[0].position
                else:
                    continue

                parallel_edges = False
                if vertex1_i and vertex1_j:
                    if (
                        abs(
                            GeometryOperators._v_dot(
                                GeometryOperators.v_points(vertex1_i, vertex2_i),
                                GeometryOperators.v_points(vertex1_j, vertex2_j),
                            )
                        )
                        < tol
                    ):
                        continue  # skip perperndicular edges
                    if GeometryOperators.is_parallel(vertex1_i, vertex2_i, vertex1_j, vertex2_j):
                        parallel_edges = True
                    vert_dist_sum = GeometryOperators.arrays_positions_sum(
                        [vertex1_i, vertex2_i], [vertex1_j, vertex2_j]
                    )
                else:
                    vert_dist_sum = GeometryOperators.arrays_positions_sum([start_midpoint], [end_midpoint])

                if parallel_edges:
                    pd1 = GeometryOperators.points_distance(vertex1_i, vertex2_i)
                    pd2 = GeometryOperators.points_distance(vertex1_j, vertex2_j)

                    if pd1 < pd2 and not GeometryOperators.is_projection_inside(
                        vertex1_i, vertex2_i, vertex1_j, vertex2_j
                    ):
                        continue
                    elif pd1 >= pd2 and not GeometryOperators.is_projection_inside(
                        vertex1_j, vertex2_j, vertex1_i, vertex2_i
                    ):
                        continue

                if actual_point is None:
                    edge_list = [el, el1]
                    is_parallel = parallel_edges
                    actual_point = GeometryOperators.find_point_on_plane([start_midpoint, end_midpoint], direction)
                    mindist = vert_dist_sum
                else:
                    new_point = GeometryOperators.find_point_on_plane([start_midpoint, end_midpoint], direction)
                    if (direction <= 2 and new_point - actual_point < 0) or (
                        direction > 2 and actual_point - new_point < 0
                    ):
                        edge_list = [el, el1]
                        is_parallel = parallel_edges
                        actual_point = new_point
                        mindist = vert_dist_sum
                    elif direction <= 2 and new_point - actual_point < tol and vert_dist_sum - mindist < pos_tol:
                        edge_list = [el, el1]
                        is_parallel = parallel_edges
                        actual_point = new_point
                        mindist = vert_dist_sum
                    elif direction > 2 and actual_point - new_point < tol and vert_dist_sum - mindist < pos_tol:
                        edge_list = [el, el1]
                        is_parallel = parallel_edges
                        actual_point = new_point
                        mindist = vert_dist_sum
        return edge_list, is_parallel

    @pyaedt_function_handler()
    def get_equivalent_parallel_edges(
        self, assignment: list, port_on_plane: bool = True, axis: int = 0, start_object: str = "", end_object: str = ""
    ) -> list | None:
        """Create two new edges that are parallel and equal to the smallest edge given a parallel couple of edges.

        Parameters
        ----------
        assignment : list
            List of two parallel edges.
        port_on_plane : bool, optional
            Whether edges are to be on the plane orthogonal to the axis direction.
            The default is ``True``.
        axis : int, optional
            Axis direction. Choices are ``0`` through ``5``. The default is ``0``.
        start_object : str, optional
             Name of the starting object. The default is ``""``.
        end_object : str, optional
             Name of the ending object. The default is ``""``.

        Returns
        -------
        list
            List of two created edges.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.get_equivalent_parallel_edges(assignment="Box1")

        """
        if isinstance(assignment[0], str):
            assignment[0] = self.get_object_from_name(assignment[0])
        if isinstance(assignment[1], str):
            assignment[1] = self.get_object_from_name(assignment[1])

        l1 = assignment[0].length
        l2 = assignment[1].length
        if l1 < l2:
            orig_edge = assignment[0]
            dest_edge = assignment[1]
        else:
            orig_edge = assignment[1]
            dest_edge = assignment[0]

        first_edge = self.create_object_from_edge(orig_edge)
        second_edge = self.create_object_from_edge(orig_edge)
        ver1 = orig_edge.vertices
        ver2 = dest_edge.vertices
        if len(ver2) == 2:
            p = ver1[0].position
            a1 = ver2[0].position
            a2 = ver2[1].position
            vect = GeometryOperators.distance_vector(p, a1, a2)
            if port_on_plane:
                vect[divmod(axis, 3)[1]] = 0
            # TODO: can we avoid this translate operation - is there another way to check ?
            self.move(second_edge, vect)
            p_check = second_edge.vertices[0].position
            p_check2 = second_edge.vertices[1].position
        # elif len(ver2) == 1:  # for circular edges with one vertex
        #     p_check = first_edge.vertices[0].position
        #     p_check2 = second_edge.vertices[0].position
        else:
            self.delete(first_edge)
            self.delete(second_edge)
            return False

        obj_check = self.get_bodynames_from_position(p_check)
        obj_check2 = self.get_bodynames_from_position(p_check2)
        # if (startobj in obj_check and endobject in obj_check2) or (startobj in obj_check2 and endobject in obj_check):
        if (start_object in obj_check or end_object in obj_check) and (
            start_object in obj_check2 or end_object in obj_check2
        ):
            if l1 < l2:
                return_edges = [first_edge, second_edge]
            else:
                return_edges = [second_edge, first_edge]
            return return_edges
        else:
            self.delete(second_edge)
            self.delete(first_edge)
            return None

    @pyaedt_function_handler()
    def get_object_faces(self, assignment: int | str) -> list:
        """Retrieve the face IDs of a given object ID or object name.

        Parameters
        ----------
        assignment : int or str
            Object ID or object name.

        Returns
        -------
        List
            List of faces IDs.

        References
        ----------
        >>> oEditor.GetFaceIDs

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.get_object_faces(assignment="Box1")

        """
        oFaceIDs = []
        if isinstance(assignment, str) and assignment in self.objects_by_name:
            oFaceIDs = self.oeditor.GetFaceIDs(assignment)
            oFaceIDs = [int(i) for i in oFaceIDs]
        elif assignment in self.objects:
            o = self.objects[assignment]
            name = o.name
            oFaceIDs = self.oeditor.GetFaceIDs(name)
            oFaceIDs = [int(i) for i in oFaceIDs]
        return oFaceIDs

    @pyaedt_function_handler()
    def get_object_edges(self, assignment: int | str) -> list:
        """Retrieve the edge IDs of a given object ID or object name.

        Parameters
        ----------
        assignment : int or str
            Object ID or object name.

        Returns
        -------
        List
            List of edge IDs.

        References
        ----------
        >>> oEditor.GetEdgeIDsFromObject

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.get_object_edges(assignment="Box1")

        """
        oEdgeIDs = []
        if isinstance(assignment, str) and assignment in self._object_names_to_ids:
            oEdgeIDs = self.oeditor.GetEdgeIDsFromObject(assignment)
            oEdgeIDs = [int(i) for i in oEdgeIDs]
        elif assignment in self.objects:
            o = self.objects[assignment]
            oEdgeIDs = self.oeditor.GetEdgeIDsFromObject(o.name)
            oEdgeIDs = [int(i) for i in oEdgeIDs]
        return oEdgeIDs

    @pyaedt_function_handler()
    def get_face_edges(self, assignment: int | str) -> list:
        """Retrieve the edge IDs of a given face name or face ID.

        Parameters
        ----------
        assignment : int or str
            Object ID or object name.

        Returns
        -------
        List
            List of edge IDs.

        References
        ----------
        >>> oEditor.GetEdgeIDsFromFace

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.get_face_edges(assignment="Box1")

        """
        oEdgeIDs = self.oeditor.GetEdgeIDsFromFace(assignment)
        oEdgeIDs = [int(i) for i in oEdgeIDs]
        return oEdgeIDs

    @pyaedt_function_handler()
    def get_object_vertices(self, assignment: int | str) -> list:
        """Retrieve the vertex IDs of a given object name or object ID.

        Parameters
        ----------
        assignment : int or str
            Object ID or object name.

        Returns
        -------
        List
            List of vertex IDs.

        References
        ----------
        >>> oEditor.GetVertexIDsFromObject

        Examples
        --------
        >>> from ansys.aedt.core.modeler.cad.primitives import GeometryModeler
        >>> obj = GeometryModeler()
        >>> obj.get_object_vertices(assignment="Box1")

        """
        oVertexIDs = []
        if isinstance(assignment, str) and assignment in self._object_names_to_ids:
            oVertexIDs = self.oeditor.GetVertexIDsFromObject(assignment)
            oVertexIDs = [int(i) for i in oVertexIDs]
        elif assignment in self.objects:
            o = self.objects[assignment]
            oVertexIDs = self.oeditor.GetVertexIDsFromObject(o.name)
            oVertexIDs = [int(i) for i in oVertexIDs]
        return oVertexIDs

    @pyaedt_function_handler()
    def get_face_vertices(self, assignment: int | str) -> list:
        """Retrieve the vertex IDs of a given face ID or face name.

        Parameters
        ----------
        assignment : int or str
            Object ID or object name, which is available
            using the methods :func:`ansys.aedt.core.modeler.cad.primitives_3d.Primitives3D.get_object_vertices`
            or :func:`ansys.aedt.core.modeler.cad.primitives_2d.Primitives2D.get_object_vertices`.

        Returns
        -------
        List
            List of vertex IDs.

        References
        ----------
        >>> oEditor.GetVertexIDsFromFace

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.get_face_vertices(assignment="Box1")

        """
        try:
            oVertexIDs = self.oeditor.GetVertexIDsFromFace(assignment)
        except Exception:
            oVertexIDs = []
        else:
            oVertexIDs = [int(i) for i in oVertexIDs]
        return oVertexIDs

    @pyaedt_function_handler()
    def get_edge_length(self, assignment: int) -> float:
        """Get the length of an edge.

        Parameters
        ----------
        assignment : int
            ID of the edge.

        Returns
        -------
        type
            Edge length.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.get_edge_length(assignment="Box1")

        """
        vertexID = self.get_edge_vertices(assignment)
        pos1 = self.get_vertex_position(vertexID[0])
        if len(vertexID) < 2:
            return 0
        pos2 = self.get_vertex_position(vertexID[1])
        length = GeometryOperators.points_distance(pos1, pos2)
        return length

    @pyaedt_function_handler()
    def get_edge_vertices(self, assignment: int | str) -> list:
        """Retrieve the vertex IDs of a given edge ID or edge name.

        Parameters
        ----------
        assignment : int, str
            Object ID or object name, which is available using the
            methods :func:`ansys.aedt.core.modeler.cad.primitives_3d.Primitives3D.get_object_vertices`
            or :func:`ansys.aedt.core.modeler.cad.primitives_2d.Primitives2D.get_object_vertices`.

        Returns
        -------
        List
            List of vertex IDs.

        References
        ----------
        >>> oEditor.GetVertexIDsFromEdge

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.get_edge_vertices(assignment="Box1")

        """
        try:
            oVertexIDs = self.oeditor.GetVertexIDsFromEdge(assignment)
        except Exception:
            oVertexIDs = []
        else:
            oVertexIDs = [int(i) for i in oVertexIDs]
        return oVertexIDs

    @pyaedt_function_handler()
    def get_vertex_position(self, assignment: int | str) -> list:
        """Retrieve a vector of vertex coordinates.

        Parameters
        ----------
        assignment : int or str
            ID or name of the vertex.

        Returns
        -------
        List
            List of ``[x, y, z]`` coordinates indicating the position.

        References
        ----------
        >>> oEditor.GetVertexPosition

        Examples
        --------
        >>> from ansys.aedt.core.modeler.cad.primitives import GeometryModeler
        >>> obj = GeometryModeler()
        >>> obj.get_vertex_position(assignment="Box1")

        """
        try:
            pos = self.oeditor.GetVertexPosition(assignment)
        except Exception:
            position = []
        else:
            position = [float(i) for i in pos]
        return position

    @pyaedt_function_handler()
    def get_face_area(self, assignment: int) -> float:
        """Retrieve the area of a given face ID.

        Parameters
        ----------
        assignment : int
            ID of the face.

        Returns
        -------
        float
            Value for the face area.

        References
        ----------
        >>> oEditor.GetFaceArea

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.get_face_area(assignment="Box1")

        """
        area = self.oeditor.GetFaceArea(assignment)
        return area

    @pyaedt_function_handler()
    def get_face_center(self, assignment: int) -> list:
        """Retrieve the center position for a given planar face ID.

        Parameters
        ----------
        assignment : int
            ID of the face.

        Returns
        -------
        List
            A list of ``[x, y, z]`` coordinates for the
            planar face center position.

        References
        ----------
        >>> oEditor.GetFaceCenter

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.get_face_center(assignment="Box1")

        """
        try:
            c = self.oeditor.GetFaceCenter(assignment)
        except Exception:
            self.logger.warning("Non Planar Faces doesn't provide any Face Center")
            return False
        center = [float(i) for i in c]
        return center

    @pyaedt_function_handler()
    def get_mid_points_on_dir(self, assignment: str, axis: int) -> tuple:
        """Retrieve midpoints on a given axis direction.

        Parameters
        ----------
        assignment :

        axis : int
            Axis direction. Choices are ``0`` through ``5``.

        Returns
        -------
        type

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.get_mid_points_on_dir(assignment="Box1", axis="Z")

        """
        edgesid = self.get_object_edges(assignment)
        id_ = divmod(axis, 3)[1]
        midpoint_array = []
        for ed in edgesid:
            midpoint_array.append(self.get_edge_midpoint(ed))
        point0 = []
        point1 = []
        for el in midpoint_array:
            if not point0:
                point0 = el
                point1 = el
            elif axis < 3 and el[id_] < point0[id_] or axis > 2 and el[id_] > point0[id_]:
                point0 = el
            elif axis < 3 and el[id_] > point1[id_] or axis > 2 and el[id_] < point1[id_]:
                point1 = el
        return point0, point1

    @pyaedt_function_handler()
    def get_edge_midpoint(self, assignment: int | str) -> list:
        """Retrieve the midpoint coordinates of a given edge ID or edge name.

        Parameters
        ----------
        assignment : int or str
            Object ID  or object name.

        Returns
        -------
        list
            List of midpoint coordinates. If the edge is not a segment with
            two vertices, an empty list is returned.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.get_edge_midpoint(assignment="Box1")

        """
        if isinstance(assignment, str) and assignment in self._object_names_to_ids:
            assignment = self._object_names_to_ids[assignment]

        if assignment in self.objects and self.objects[assignment].object_type == "Line":
            vertices = self.get_object_vertices(assignment)
        else:
            try:
                vertices = self.get_edge_vertices(assignment)
            except Exception:
                vertices = []
        if len(vertices) == 2:
            vertex1 = self.get_vertex_position(vertices[0])
            vertex2 = self.get_vertex_position(vertices[1])
            midpoint = GeometryOperators.get_mid_point(vertex1, vertex2)
            return list(midpoint)
        elif len(vertices) == 1:
            return list(self.get_vertex_position(vertices[0]))
        else:
            return

    @pyaedt_function_handler()
    def get_bodynames_from_position(self, position: list, units: str = None, include_non_model: bool = True) -> list:
        """Retrieve the names of the objects that are in contact with a given point.

        Parameters
        ----------
        position : list
            List of ``[x, y, z]`` coordinates for the point.
        units : str, optional
            Units, such as ``"m"``. The default is ``None``, in which case the
            model units are used.
        include_non_model : bool, optional
            Either if include or not non model objects.

        Returns
        -------
        list
            List of object names.

        References
        ----------
        >>> oEditor.GetBodyNamesByPosition

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.get_bodynames_from_position(position=[0, 0, 0])

        """
        if not isinstance(position, (self.Position, list)):
            # self.logger.error("A list of point has to be provided")
            return []
        x_center, y_center, z_center = self._pos_with_arg(position, units)
        arg_1 = [
            "NAME:Parameters",
            "XPosition:=",
            x_center,
            "YPosition:=",
            y_center,
            "ZPosition:=",
            z_center,
        ]
        list_of_bodies = list(self.oeditor.GetBodyNamesByPosition(arg_1))
        if not include_non_model:
            non_models = set(self.non_model_objects)
            list_of_bodies = [i for i in list_of_bodies if i not in non_models]
        return list_of_bodies

    @pyaedt_function_handler()
    def get_edgeid_from_position(self, position: list, assignment: str = None, units: str = None) -> int:
        """Get an edge ID from a position.

        Parameters
        ----------
        position : list
            List of ``[x, y, z]`` coordinates for the position.
        assignment : str, optional
            Name of the object. The default is ``None``, in which case all
            objects are searched.
        units : str, optional
            Units for the position, such as ``"m"``. The default is ``None``,
            in which case the model units are used.

        Returns
        -------
        type
            Edge ID of the first object touching this position.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.get_edgeid_from_position(position=[0, 0, 0])

        """
        if isinstance(assignment, str):
            object_list = [assignment]
        else:
            object_list = self.object_names

        edge_id = -1
        x_center, y_center, z_center = self._pos_with_arg(position, units)

        arg_1 = [
            "NAME:EdgeParameters",
            "BodyName:=",
            "",
            "XPosition:=",
            x_center,
            "YPosition:=",
            y_center,
            "ZPosition:=",
            z_center,
        ]
        for obj in object_list:
            arg_1[2] = obj
            try:
                edge_id = int(self.oeditor.GetEdgeByPosition(arg_1))
                return edge_id
            except Exception:
                self.logger.debug(f"Cannot retrieve edge id from {obj}")

    @pyaedt_function_handler()
    def get_edgeids_from_vertexid(self, vertex: int, assignment: str) -> list:
        """Retrieve edge IDs for a vertex ID.

        Parameters
        ----------
        vertex : int
            Vertex ID.
        assignment : str
            Name of the object.

        Returns
        -------
        List
            List of edge IDs for the vertex ID.

        References
        ----------
        >>> oEditor.GetEdgeIDsFromObject
        >>> oEditor.GetVertexIDsFromEdge

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.get_edgeids_from_vertexid(vertex=1, assignment="Box1")

        """
        edge_ids = []
        edges = self.get_object_edges(assignment)
        for edge in edges:
            vertices = self.get_edge_vertices(edge)
            if vertex in vertices:
                edge_ids.append(edge)

        return edge_ids

    @pyaedt_function_handler()
    def get_faceid_from_position(self, position: list, assignment: str = None, units: str = None) -> int:
        """Retrieve a face ID from a position.

        Parameters
        ----------
        position : list
            List of ``[x, y, z]`` coordinates for the position.
        assignment : str, optional
            Name of the object. The default is ``None``, in which case all
            objects are searched.
        units : str, optional
            Units, such as ``"m"``. The default is ``None``, in which case the
            model units are used.

        Returns
        -------
        int
            Face ID of the first object touching this position.

        References
        ----------
        >>> oEditor.GetFaceByPosition

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.get_faceid_from_position(position=[0, 0, 0])

        """
        if isinstance(assignment, str):
            object_list = [assignment]
        else:
            object_list = self.object_names

        x_center, y_center, z_center = self._pos_with_arg(position, units)
        arg_1 = [
            "NAME:FaceParameters",
            "BodyName:=",
            "",
            "XPosition:=",
            x_center,
            "YPosition:=",
            y_center,
            "ZPosition:=",
            z_center,
        ]
        for obj in object_list:
            arg_1[2] = obj
            try:
                face_id = self.oeditor.GetFaceByPosition(arg_1)
                return face_id
            except Exception:
                self.logger.debug(f"Cannot retrieve face id from {obj}")

    @pyaedt_function_handler()
    def get_edges_on_bounding_box(
        self, assignment: int | str | list, return_colinear: bool = True, tolerance: float = 1e-6
    ) -> list:
        """Retrieve the edges of the sheets passed in the input that are lying on the bounding box.

        This method creates new lines for the detected edges and returns the IDs of these lines.
        If required, only colinear edges are returned.

        Parameters
        ----------
        assignment : int, str, or list
            ID or name for one or more sheets.
        return_colinear : bool, optional
            Whether to return only colinear edges. The default is ``True``.
            If ``False``, all edges on the bounding box are returned.
        tolerance : float, optional
            Geometric tolerance. The default is ``1e-6``.

        Returns
        -------
        list
            List of edge IDs lying on the bounding box.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.get_edges_on_bounding_box(assignment="Box1")

        """
        port_sheets = self._modeler.convert_to_selections(assignment, return_list=True)
        bb = self._modeler.get_model_bounding_box()

        candidate_edges = []
        for p in port_sheets:
            edges = self[p].edges
            for edge in edges:
                vertices = edge.vertices
                v_flag = False
                for vertex in vertices:
                    v = vertex.position
                    xyz_flag = 0
                    if abs(v[0] - bb[0]) < tolerance or abs(v[0] - bb[3]) < tolerance:
                        xyz_flag += 1
                    if abs(v[1] - bb[1]) < tolerance or abs(v[1] - bb[4]) < tolerance:
                        xyz_flag += 1
                    if abs(v[2] - bb[2]) < tolerance or abs(v[2] - bb[5]) < tolerance:
                        xyz_flag += 1
                    if xyz_flag >= 2:
                        v_flag = True
                    else:
                        v_flag = False
                        break
                if v_flag:
                    candidate_edges.append(edge)

        if not return_colinear:
            return candidate_edges

        selected_edges = []
        for i, edge_i in enumerate(candidate_edges[:-1]):
            vertex1_i = edge_i.vertices[0].position
            midpoint_i = edge_i.midpoint
            for j, edge_j in enumerate(candidate_edges[i + 1 :]):
                midpoint_j = edge_j.midpoint
                area = GeometryOperators.get_triangle_area(midpoint_i, midpoint_j, vertex1_i)
                if area < tolerance**2:
                    selected_edges.extend([edge_i, edge_j])
                    break
        selected_edges = list(set(selected_edges))

        for edge in selected_edges:
            self.create_object_from_edge(edge)
            time.sleep(aedt_wait_time)

        return selected_edges

    @pyaedt_function_handler()
    def get_edges_for_circuit_port_from_sheet(
        self,
        assignment: int | str | list,
        xy_plane: bool = True,
        yz_plane: bool = True,
        xz_plane: bool = True,
        allow_perpendicular: bool = False,
        tolerance: float = 1e-6,
    ) -> list:
        """Retrieve two edge IDs that are suitable for a circuit port from a sheet.

        One edge belongs to the sheet passed in the input, and the second edge
        is the closest edge's coplanar to the first edge (aligned to the XY, YZ,
        or XZ plane). This method creates new lines for the detected edges and returns
        the IDs of these lines.

        This method accepts one or more sheet objects as input,
        while the method :func:`Primitives.get_edges_for_circuit_port`
        accepts a face ID.

        Parameters
        ----------
        assignment : int, str, or list
            ID or name for one or more sheets.
        xy_plane : bool, optional
            Whether the edge's pair are to be on the XY plane.
            The default is ``True``.
        yz_plane : bool, optional
            Whether the edge's pair are to be on the YZ plane.
            The default is ``True``.
        xz_plane : bool, optional
            Whether the edge's pair are to be on the XZ plane.
            The default is ``True``.
        allow_perpendicular : bool, optional
            Whether the edge's pair are to be perpendicular.
            The default is ``False``.
        tolerance : float, optional
            Geometric tolerance. The default is ``1e-6``.

        Returns
        -------
        list
            List of edge IDs.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.get_edges_for_circuit_port_from_sheet(assignment="Box1")

        """
        tol2 = tolerance**2
        port_sheet = self._modeler.convert_to_selections(assignment, return_list=True)
        if len(port_sheet) > 1:
            return []
        else:
            port_sheet = port_sheet[0]
        port_edges = self.get_object_edges(port_sheet)

        # find the bodies to exclude
        port_sheet_midpoint = self.get_face_center(self.get_object_faces(port_sheet)[0])
        point = self._modeler.Position(*port_sheet_midpoint)
        list_of_bodies = self.get_bodynames_from_position(point)

        # select all edges
        all_edges = []
        solids = [s for s in self.solid_names if s not in list_of_bodies]
        for solid in solids:
            edges = self.get_object_edges(solid)
            all_edges.extend(edges)
        all_edges = list(set(all_edges))  # remove duplicates

        # select edges coplanar to port edges (aligned to XY, YZ, or XZ plane)
        ux = [1.0, 0.0, 0.0]
        uy = [0.0, 1.0, 0.0]
        uz = [0.0, 0.0, 1.0]
        midpoints = {}
        candidate_edges = []
        for ei in port_edges:
            vertices_i = self.get_edge_vertices(ei)
            if len(vertices_i) == 1:  # maybe a circle
                vertex1_i = self.get_vertex_position(vertices_i[0])
                area_i = self.get_face_area(self.get_object_faces(port_sheet)[0])
                if area_i is None or area_i < tol2:  # degenerated face
                    continue
                center_i = self.get_face_center(self.get_object_faces(port_sheet)[0])
                if not center_i:  # non planar face
                    continue
                radius_i = GeometryOperators.points_distance(vertex1_i, center_i)
                area_i_eval = math.pi * radius_i**2
                if abs(area_i - area_i_eval) < tol2:  # it is a circle
                    vertex2_i = center_i
                    midpoints[ei] = center_i
                else:  # not a circle
                    continue
            elif len(vertices_i) == 2:  # normal segment edge
                vertex1_i = self.get_vertex_position(vertices_i[0])
                vertex2_i = self.get_vertex_position(vertices_i[1])
                midpoints[ei] = self.get_edge_midpoint(ei)
            else:  # undetermined edge --> skip
                continue
            for ej in all_edges:
                vertices_j = self.get_edge_vertices(ej)
                if len(vertices_j) == 1:  # edge is an arc, not supported
                    continue
                elif len(vertices_j) == 2:  # normal segment edge
                    vertex1_j = self.get_vertex_position(vertices_j[0])
                    vertex2_j = self.get_vertex_position(vertices_j[1])
                else:  # undetermined edge --> skip
                    continue

                if (
                    not allow_perpendicular
                    and abs(
                        GeometryOperators._v_dot(
                            GeometryOperators.v_points(vertex1_i, vertex2_i),
                            GeometryOperators.v_points(vertex1_j, vertex2_j),
                        )
                    )
                    < tolerance
                ):
                    continue

                normal1 = GeometryOperators.v_cross(
                    GeometryOperators.v_points(vertex1_i, vertex2_i), GeometryOperators.v_points(vertex1_i, vertex1_j)
                )
                normal1_norm = GeometryOperators.v_norm(normal1)
                if yz_plane and abs(abs(GeometryOperators._v_dot(normal1, ux)) - normal1_norm) < tolerance:
                    pass
                elif xz_plane and abs(abs(GeometryOperators._v_dot(normal1, uy)) - normal1_norm) < tolerance:
                    pass
                elif xy_plane and abs(abs(GeometryOperators._v_dot(normal1, uz)) - normal1_norm) < tolerance:
                    pass
                else:
                    continue

                vec1 = GeometryOperators.v_points(vertex1_i, vertex2_j)
                if abs(GeometryOperators._v_dot(normal1, vec1)) < tol2:  # the 4th point is coplanar
                    candidate_edges.append(ej)

        minimum_distance = tolerance**-1
        selected_edges = []
        for ei in midpoints:
            midpoint_i = midpoints[ei]
            for ej in candidate_edges:
                midpoint_j = self.get_edge_midpoint(ej)
                d = GeometryOperators.points_distance(midpoint_i, midpoint_j)
                if d < minimum_distance:
                    minimum_distance = d
                    selected_edges = [ei, ej]

        if selected_edges:
            self.create_object_from_edge(selected_edges[0])
            time.sleep(aedt_wait_time)
            self.create_object_from_edge(selected_edges[1])
            return selected_edges
        else:
            return []

    @pyaedt_function_handler()
    def get_edges_for_circuit_port(
        self,
        assignment: int | str,
        xy_plane: bool = True,
        yz_plane: bool = True,
        xz_plane: bool = True,
        allow_perpendicular: bool = False,
        tolerance: float = 1e-6,
    ) -> list:
        """Retrieve two edge IDs suitable for the circuit port.

        One edge belongs to the face ID passed in the input, and the second edge
        is the closest edge's coplanar to the first edge (aligned to the XY, YZ,
        or XZ plane). This method creates new lines for the detected edges and returns
        the IDs of these lines.

        This method accepts a face ID in the input, while the `get_edges_for_circuit_port_from_port`
        method accepts one or more sheet objects.

        Parameters
        ----------
        assignment : int or str
            ID of the face.
        xy_plane : bool, optional
            Whether the edge's pair are to be on the XY plane.
            The default is ``True``.
        yz_plane : bool, optional
            Whether the edge's pair are to be on the YZ plane.
            The default is ``True``.
        xz_plane : bool, optional
            Whether the edge's pair are to be on the XZ plane.
            The default is ``True``.
        allow_perpendicular : bool, optional
            Whether the edge's pair are to be perpendicular.
            The default is ``False``.
        tolerance : float, optional
            Geometric tolerance. The default is ``1e-6``.

        Returns
        -------
        list
            List of edge IDs.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.get_edges_for_circuit_port(assignment="Box1")

        """
        tol2 = tolerance**2

        port_edges = self.get_face_edges(assignment)

        # find the bodies to exclude
        port_sheet_midpoint = self.get_face_center(assignment)
        point = self._modeler.Position(port_sheet_midpoint)
        list_of_bodies = self.get_bodynames_from_position(point)

        # select all edges
        all_edges = []
        solids = [s for s in self.solid_names if s not in list_of_bodies]
        for solid in solids:
            edges = self.get_object_edges(solid)
            all_edges.extend(edges)
        all_edges = list(set(all_edges))  # remove duplicates

        # select edges coplanar to port edges (aligned to XY, YZ, or XZ plane)
        ux = [1.0, 0.0, 0.0]
        uy = [0.0, 1.0, 0.0]
        uz = [0.0, 0.0, 1.0]
        midpoints = {}
        candidate_edges = []
        for ei in port_edges:
            vertices_i = self.get_edge_vertices(ei)
            if len(vertices_i) == 1:  # maybe a circle
                vertex1_i = self.get_vertex_position(vertices_i[0])
                area_i = self.get_face_area(assignment)
                if area_i is None or area_i < tol2:  # degenerated face
                    continue
                center_i = self.get_face_center(assignment)
                if not center_i:  # non planar face
                    continue
                radius_i = GeometryOperators.points_distance(vertex1_i, center_i)
                area_i_eval = math.pi * radius_i**2
                if abs(area_i - area_i_eval) < tol2:  # it is a circle
                    vertex2_i = center_i
                    midpoints[ei] = center_i
                else:  # not a circle
                    continue
            elif len(vertices_i) == 2:  # normal segment edge
                vertex1_i = self.get_vertex_position(vertices_i[0])
                vertex2_i = self.get_vertex_position(vertices_i[1])
                midpoints[ei] = self.get_edge_midpoint(ei)
            else:  # undetermined edge --> skip
                continue
            for ej in all_edges:
                vertices_j = self.get_edge_vertices(ej)
                if len(vertices_j) == 1:  # edge is an arc, not supported
                    continue
                elif len(vertices_j) == 2:  # normal segment edge
                    vertex1_j = self.get_vertex_position(vertices_j[0])
                    vertex2_j = self.get_vertex_position(vertices_j[1])
                else:  # undetermined edge --> skip
                    continue

                if (
                    not allow_perpendicular
                    and abs(
                        GeometryOperators._v_dot(
                            GeometryOperators.v_points(vertex1_i, vertex2_i),
                            GeometryOperators.v_points(vertex1_j, vertex2_j),
                        )
                    )
                    < tolerance
                ):
                    continue

                normal1 = GeometryOperators.v_cross(
                    GeometryOperators.v_points(vertex1_i, vertex2_i), GeometryOperators.v_points(vertex1_i, vertex1_j)
                )
                normal1_norm = GeometryOperators.v_norm(normal1)
                if yz_plane and abs(abs(GeometryOperators._v_dot(normal1, ux)) - normal1_norm) < tolerance:
                    pass
                elif xz_plane and abs(abs(GeometryOperators._v_dot(normal1, uy)) - normal1_norm) < tolerance:
                    pass
                elif xy_plane and abs(abs(GeometryOperators._v_dot(normal1, uz)) - normal1_norm) < tolerance:
                    pass
                else:
                    continue

                vec1 = GeometryOperators.v_points(vertex1_i, vertex2_j)
                if abs(GeometryOperators._v_dot(normal1, vec1)) < tol2:  # the 4th point is coplanar
                    candidate_edges.append(ej)

        minimum_distance = tolerance**-1
        selected_edges = []
        for ei in midpoints:
            midpoint_i = midpoints[ei]
            for ej in candidate_edges:
                midpoint_j = self.get_edge_midpoint(ej)
                d = GeometryOperators.points_distance(midpoint_i, midpoint_j)
                if d < minimum_distance:
                    minimum_distance = d
                    selected_edges = [ei, ej]

        if selected_edges:
            self.create_object_from_edge(selected_edges[0])
            time.sleep(aedt_wait_time)
            self.create_object_from_edge(selected_edges[1])
            return selected_edges
        else:
            return []

    @pyaedt_function_handler()
    def get_closest_edgeid_to_position(self, position: list, units: str = None) -> int:
        """Get the edge ID closest to a given position.

        Parameters
        ----------
        position : list
            List of ``[x,y,z]`` coordinates for the position.
        units :
            Units for the position, such as ``"m"``. The default is ``None``, which means the model units are used.

        Returns
        -------
        int
            Edge ID of the edge closest to this position.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.modeler.get_closest_edgeid_to_position(position=[0, 0, 0])

        """
        if isinstance(position, list):
            position = self.Position(position)

        bodies = self.get_bodynames_from_position(position, units)
        # the function searches in all bodies, not efficient
        face_id = self.get_faceid_from_position(position, assignment=bodies[0], units=units)
        edges = self.get_face_edges(face_id)
        distance = 1e6
        selected_edge = None
        for edge in edges:
            midpoint = self.get_edge_midpoint(edge)
            if self.model_units == "mm" and units == "meter":
                midpoint = [i / 1000 for i in midpoint]
            elif self.model_units == "meter" and units == "mm":
                midpoint = [i * 1000 for i in midpoint]
            d = GeometryOperators.points_distance(midpoint, [position.X, position.Y, position.Z])
            if d < distance:
                selected_edge = int(edge)
                distance = d
        return selected_edge

    @pyaedt_function_handler()
    def _resolve_object(self, object):
        if isinstance(object, Object3d):
            return object
        else:
            return self[object]

    @pyaedt_function_handler()
    def _get_model_objects(self, model: bool = True):
        """Retrieve all model objects.

        Parameters
        ----------
        model : bool, optional
            Whether to retrieve all model objects. The default is ``True``. When ``False``,
            all non-model objects are retrieved.

        Returns
        -------
        list
            List of retrieved objects.

        """
        list_objs = []
        for id, obj in self.objects.items():
            if obj.is_model == model:
                list_objs.append(obj.name)
        return list_objs

    @pyaedt_function_handler()
    def _check_material(self, material: str, default_material: str, threshold: int = 100000):
        """Check for a material name.

        If a material name exists, it is assigned. Otherwise, the material
        specified as the default is assigned.

        Parameters
        ----------
        material : str
            Name of the material.
        default_material : str
            Name of the default material to assign if ``material`` does not exist.
        threshold : float
            Threshold conductivity in S/m to distinguish dielectric from conductor.
            The default value is ``100000``.

        Returns
        -------
        (str, bool)
            Material name, Boolean True if the material is a dielectric, otherwise False.

        """
        # Note: Material.is_dielectric() does not work if the conductivity
        # value is an expression.
        if isinstance(material, Material):
            if self._app.design_type == "HFSS":
                return material.name, material.is_dielectric(threshold)
            else:
                return material.name, True
        if material:
            if "[" in material:
                array = material.split("[")
                if array[0] in self._app.variable_manager.design_variables.keys():
                    if "(" not in array[1]:
                        index = int(array[1].strip("]"))
                        material = self._app.variable_manager.design_variables[array[0]].numeric_value[index]
                    else:
                        condition = array[1].strip("]")
                        condition_name = ansys.aedt.core.generate_unique_name("condition")
                        self._app.variable_manager.set_variable(
                            name=condition_name, expression=condition, is_post_processing=True
                        )
                        condition_value = int(
                            self._app.variable_manager.post_processing_variables[condition_name].numeric_value
                        )
                        material = self._app.variable_manager.design_variables[array[0]].numeric_value[condition_value]
                        self._app.variable_manager.delete_variable(name=condition_name)
                else:
                    self.logger.debug(f"Design variable {array[0]} does not exist.")
            material_obj = self._app.materials[material]
            if material_obj:
                if self._app.design_type == "HFSS":
                    return material_obj.name, material_obj.is_dielectric(threshold)
                else:
                    return material_obj.name, True
            else:
                self.logger.warning("Material %s does not exists. Assigning default material", material)
        if self._app.design_type == "HFSS":
            return default_material, self._app.materials.material_keys[default_material].is_dielectric(threshold)
        else:
            return default_material, True

    # TODO: Checks should be performed to check if all objects values are really reachable
    @pyaedt_function_handler()
    def __refresh_object_type(self, object_type: str):
        ALLOWED_TYPES = ["Solids", "Sheets", "Lines", "Unclassified"]
        OBJECT_TYPE_TO_ATTRIBUTE = {
            "Solids": "_solids",
            "Sheets": "_sheets",
            "Lines": "_lines",
            "Unclassified": "_unclassified",
        }

        if object_type not in ALLOWED_TYPES:
            raise ValueError(f"Object type {object_type} is not allowed.")

        try:
            objects = self.oeditor.GetObjectsInGroup(object_type)
        except (TypeError, AttributeError):
            objects = []
        # TODO: To be checked
        if objects is False:
            raise RuntimeError(f"Get {object_type.lower()} is failing")
        # TODO: To be checked (in IronPython True is supposed to be returned when no solids are present)
        elif objects is True or objects is None:
            setattr(
                self, OBJECT_TYPE_TO_ATTRIBUTE[object_type], []
            )  # In IronPython True is returned when no solids are present
        else:
            setattr(self, OBJECT_TYPE_TO_ATTRIBUTE[object_type], list(objects))
        self._all_object_names = self._solids + self._sheets + self._lines + self._points

    @pyaedt_function_handler()
    def _refresh_solids(self) -> None:
        self.__refresh_object_type("Solids")

    @pyaedt_function_handler()
    def _refresh_sheets(self) -> None:
        self.__refresh_object_type("Sheets")

    @pyaedt_function_handler()
    def _refresh_lines(self) -> None:
        self.__refresh_object_type("Lines")

    @pyaedt_function_handler()
    def _refresh_unclassified(self) -> None:
        self.__refresh_object_type("Unclassified")

    # TODO: Checks should be performed to check if all objects values are really reachable
    @pyaedt_function_handler()
    def _refresh_points(self):
        try:
            objects = self.oeditor.GetPoints()
        except (TypeError, AttributeError):
            objects = []
        if objects is False:
            raise RuntimeError("Get points is failing")
        elif objects is True or objects is None:
            self._points = []  # In IronPython True is returned when no points are present
        else:
            self._points = list(objects)
        self._all_object_names = self._solids + self._sheets + self._lines + self._points

    @pyaedt_function_handler()
    def _refresh_planes(self) -> None:
        cached = self._planes if isinstance(self._planes, dict) else {}
        try:
            planes = {}
            for plane_name in self.oeditor.GetChildNames("Planes"):
                # Reuse handles already retrieved to avoid one GetChildObject call per plane on every refresh.
                handle = cached.get(plane_name)
                if not handle or isinstance(handle, Plane):
                    handle = self._app.get_oo_object(self.oeditor, plane_name)
                planes[plane_name] = handle
            self._planes = planes
        except (TypeError, AttributeError):
            self._planes = {}
        self._all_object_names = self._solids + self._sheets + self._lines + self._points + list(self._planes.keys())

    @contextmanager
    def _cached_object_types(self):
        """Reuse one AEDT object-type refresh for grouped queries.

        The first call to ``_refresh_object_types`` inside the context fetches the object lists from AEDT,
        later calls reuse those lists instead of repeating the (potentially expensive) AEDT queries. The
        geometry must not change after that first refresh while the context is active. Direct calls to
        individual refresh methods, such as ``_refresh_solids``, do not use this cache. This context is
        not thread-safe.
        """
        self._object_types_cache_depth += 1
        try:
            yield
        finally:
            self._object_types_cache_depth -= 1
            if self._object_types_cache_depth == 0:
                self._object_types_cached = False

    @contextmanager
    def batch_geometry_operations(self):
        """Batch geometry operations in a single cleanup phase.

        This context manager is useful when several modeler operations are applied in sequence and
        intermediate ``cleanup_objects`` calls would otherwise make Python object references stale.
        It can also improve performance for large geometries by deferring repeated cleanup work until
        the batch completes. Operations inside the context may temporarily leave the Python object
        dictionaries out of sync with AEDT. Any ``cleanup_objects`` calls are combined into one
        cleanup when the outermost context exits, so names or other stable selections should be used
        for objects that may be removed or changed during the batch.

        This context is not thread-safe.

        Examples
        --------
        >>> from ansys.aedt.core.hfss import Hfss
        >>> from ansys.aedt.core.generic.constants import Axis
        >>> app = Hfss()
        >>> target = app.modeler.create_box(origin=[0, 0, 0], sizes=[100, 100, 20])
        >>> cutter = app.modeler.create_cylinder(orientation=Axis.Z, origin=[0, 0, -1], radius=1, height=22)
        >>> with app.modeler.batch_geometry_operations():
        ...     app.modeler.subtract(target.name, cutter.name, keep_originals=False)

        """
        self._batch_update_depth += 1
        try:
            yield
        finally:
            self._batch_update_depth -= 1
            if self._batch_update_depth == 0 and self._cleanup_pending:
                self._cleanup_pending = False
                self._cleanup_objects_now()

    @pyaedt_function_handler()
    def _refresh_object_types(self) -> None:
        if self._object_types_cached:
            return
        self._refresh_solids()
        self._refresh_sheets()
        self._refresh_lines()
        self._refresh_points()
        self._refresh_planes()
        self._refresh_unclassified()
        self._all_object_names = self._solids + self._sheets + self._lines + self._points + self._unclassified
        if self._object_types_cache_depth > 0:
            self._object_types_cached = True

    @pyaedt_function_handler()
    def _create_object(
        self, name: str, pid: int = 0, use_cached: bool = False, is_polyline: bool | None = None, **kwargs
    ):
        """Create the PyAEDT object for an AEDT object name.

        ``is_polyline=None`` queries AEDT for line objects. An explicit ``True`` or ``False`` skips that query.
        """
        if use_cached:
            line_names = self._lines
        elif is_polyline is None:
            line_names = self.line_names
        else:
            line_names = []
        if name in self._points:
            o = Point(self, name)
            self.points[name] = o
        elif name in self.planes.keys():
            o = Plane(self, name)
            self.planes[name] = o
        elif name in line_names:
            o = Object3d(self, name)
            o.is_polyline = True
            if pid:
                new_id = pid
            else:
                new_id = o.id
            self.objects[new_id] = o

        else:
            o = Object3d(self, name)
            o.is_polyline = bool(is_polyline)
            if pid:
                new_id = pid
            else:
                new_id = o.id
            self.objects[new_id] = o

        #  Set properties from kwargs.
        if len(kwargs) > 0:
            props = [
                attr
                for attr in dir(o)
                if isinstance(getattr(type(o), attr, None), property)  # Get a list of settable properties.
                and getattr(type(o), attr).fset is not None
            ]
            for k, val in kwargs.items():
                if k in props:  # Only try to set valid properties.
                    try:
                        setattr(o, k, val)
                    except Exception:
                        self.logger.warning("Unable to assign " + str(k) + " to object " + o.name + ".")
                else:
                    self.logger.debug("'" + str(k) + "' is not a valid property of the primitive.")
        return o

    @pyaedt_function_handler()
    def _default_object_attributes(self, name: str | None = None, material: str | None = None, flags: str = ""):
        if not material:
            material = self.defaultmaterial

        material, is_dielectric = self._check_material(material, self.defaultmaterial)

        solve_inside = True if is_dielectric else False

        if not name:
            name = _uname()
        try:
            color = str(tuple(self._app.materials.material_keys[material].material_appearance)).replace(",", " ")
        except Exception:
            color = "(132 132 193)"
        if material in ["vacuum", "air", "glass", "water_distilled", "water_fresh", "water_sea"]:
            transparency = 0.8
        else:
            transparency = 0.2
        args = [
            "NAME:Attributes",
            "Name:=",
            name,
            "Flags:=",
            flags,
            "Color:=",
            color,
            "Transparency:=",
            transparency,
            "PartCoordinateSystem:=",
            "Global",
            "SolveInside:=",
            solve_inside,
        ]

        if self.version >= "2019.3":
            args += [
                "MaterialValue:=",
                chr(34) + material + chr(34),
                "UDMId:=",
                "",
                "SurfaceMaterialValue:=",
                chr(34) + "Steel-oxidised-surface" + chr(34),
            ]
        else:
            args += ["MaterialName:=", material]

        if self.version >= "2021.2":
            args += [
                "ShellElement:=",
                False,
                "ShellElementThickness:=",
                "0mm",
                "IsMaterialEditable:=",
                True,
                "UseMaterialAppearance:=",
                False,
                "IsLightweight:=",
                False,
            ]

        return args

    @pyaedt_function_handler()
    def _crosssection_arguments(self, type, orient, width, topwidth, height, num_seg, bend_type=None):
        """Generate the properties array for the polyline cross-section."""
        arg_str = ["NAME:PolylineXSection"]

        # Set the default section type to "None"
        section_type = type
        if not section_type:
            section_type = "None"

        # Set the default orientation to "Auto"
        section_orient = orient
        if not section_orient:
            section_orient = "Auto"

        # Set the default bend-type to "Corner"
        section_bend = bend_type
        if not section_bend:
            section_bend = "Corner"

        # Ensure number-of segments is valid
        if num_seg and num_seg < 3:
            self.logger.error("Number of segments for a cross-section must be 0 or greater than 2")

        model_units = self.model_units
        arg_str += ["XSectionType:=", section_type]
        arg_str += ["XSectionOrient:=", section_orient]
        arg_str += ["XSectionWidth:=", self._app.value_with_units(width, model_units)]
        arg_str += ["XSectionTopWidth:=", self._app.value_with_units(topwidth, model_units)]
        arg_str += ["XSectionHeight:=", self._app.value_with_units(height, model_units)]
        arg_str += ["XSectionNumSegments:=", f"{num_seg}"]
        arg_str += ["XSectionBendType:=", section_bend]

        return arg_str

    @pyaedt_function_handler()
    def _pos_with_arg(self, pos, units=None):
        x_pos = self._app.value_with_units(pos[0], units)
        if len(pos) < 2:
            y_pos = self._app.value_with_units(0, units)
        else:
            y_pos = self._app.value_with_units(pos[1], units)
        if len(pos) < 3:
            z_pos = self._app.value_with_units(0, units)
        else:
            z_pos = self._app.value_with_units(pos[2], units)

        return x_pos, y_pos, z_pos

    @pyaedt_function_handler()
    def _str_list(self, theList):
        szList = ""
        for id in theList:
            o = self.objects[id]
            if len(szList):
                szList += ","
            szList += str(o.name)

        return szList

    @pyaedt_function_handler()
    def _find_object_name_from_entity_id(self, entity_id, method_name: str):
        """Get the name of the solid or sheet owning a face or edge ID, or ``None`` if not found."""
        try:
            obj_name = getattr(self.oeditor, method_name)(int(entity_id))
        except Exception:  # Native API raises different errors with gRPC and COM for unknown IDs.
            self.logger.debug(f"{method_name} failed for ID {entity_id}.")
            return None
        if obj_name and (obj_name in self.solid_names or obj_name in self.sheet_names):
            return obj_name
        return None

    @pyaedt_function_handler()
    def _find_object_from_edge_id(self, lval):
        return self._find_object_name_from_entity_id(lval, "GetObjectNameByEdgeID")

    @pyaedt_function_handler()
    def _find_object_from_face_id(self, lval):
        if self.oeditor is not None:
            return self._find_object_name_from_entity_id(lval, "GetObjectNameByFaceID")
        return None

    @pyaedt_function_handler()
    def _get_object_dict_by_material(self, material: str):
        obj_dict = {}
        # Evaluate the object list and parametric materials once, not once per material.
        object_list = [obj for obj in self.object_list if obj]
        evaluated_materials = {}
        modeler_oo = None
        for obj in object_list:
            if "[" in obj.material_name or "(" in obj.material_name:
                if modeler_oo is None:
                    modeler_oo = self._app.odesign.GetChildObject("3D Modeler")
                evaluated_materials[obj.name] = (
                    modeler_oo.GetChildObject(obj.name).GetPropEvaluatedValue("Material").lower()
                )
        for mat in material:
            objs = []
            for obj in object_list:
                if obj.name in evaluated_materials:
                    if mat == evaluated_materials[obj.name]:
                        objs.append(obj)
                elif obj.material_name == mat or obj.material_name == mat.lower():
                    objs.append(obj)
            obj_dict[mat] = objs
        return obj_dict

    @pyaedt_function_handler()
    def convert_segments_to_line(self, assignment: int | str | Object3d) -> bool:
        """Convert a CreatePolyline list of segments to lines.

        This method applies to splines and 3-point arguments.

        Parameters
        ----------
        assignment : int, str, or :class:`ansys.aedt.core.modeler.cad.object_3d.Object3d`
            Specified for the object.

        Returns
        -------
        bool
            ``True`` if successful, ``False`` if it fails.

        References
        ----------
        >>> oEditor.ChangeProperty

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> aedtapp = Hfss()
        >>> edge_object = aedtapp.modeler.create_object_from_edge("my_edge")
        >>> aedtapp.modeler.generate_object_history(edge_object)
        >>> aedtapp.modeler.convert_segments_to_line(edge_object.name)

        """
        this_object = self._resolve_object(assignment)
        edges = this_object.edges
        for i in reversed(range(len(edges))):
            self.oeditor.ChangeProperty(
                [
                    "NAME:AllTabs",
                    [
                        "NAME:Geometry3DPolylineTab",
                        ["NAME:PropServers", this_object.name + ":CreatePolyline:1:Segment" + str(i)],
                        ["NAME:ChangedProps", ["NAME:Segment Type", "Value:=", "Line"]],
                    ],
                ]
            )
        return True


class PrimitivesBuilder(PyAedtBase):
    """Create primitives from a JSON file or dictionary of properties.

    Parameters
    ----------
    app :
        Inherited parent object.
    input_file : str, optional
        Path to a JSON file containing primitive settings.
    input_dict : dict, optional
        Dictionary containing primitive settings.

    Returns
    -------
    :class:`ansys.aedt.core.modeler.cad.primitives.PrimitivesBuilder`
        Primitives builder object if successful.

    Examples
    --------
    >>> from ansys.aedt.core import Hfss
    >>> from ansys.aedt.core.modeler.cad.primitives import PrimitivesBuilder
    >>> aedtapp = Hfss()
    >>> primitive_file = "primitives_file.json"
    >>> primitives_builder = PrimitivesBuilder(aedtapp, input_file=primitive_file)
    >>> primitives_builder.create()
    >>> aedtapp.desktop_class.close_desktop()

    """

    def __init__(self, app, input_file: str | None = None, input_dict=None) -> None:
        self._app = app
        props = {}
        if not input_dict and not input_file:  # pragma: no cover
            msg = "Either a JSON file or a dictionary must be passed as input."
            self.logger.error(msg)
            raise TypeError(msg)
        elif input_file:
            file_format = os.path.splitext(os.path.basename(input_file))[1]
            if file_format == ".json":
                props = json_to_dict(input_file)
            elif file_format == ".csv":
                import re

                from ansys.aedt.core.generic.file_utils import read_csv_pandas

                csv_data = read_csv_pandas(input_file=input_file)
                primitive_type = csv_data.columns[0]
                primitive_type_cleaned = re.sub(r"^#\s*", "", primitive_type)

                if primitive_type_cleaned in ["Blocks Cylinder", "Cylinder"]:
                    props = self._read_csv_cylinder_props(csv_data)
                if primitive_type_cleaned in ["Blocks Prism", "Prism"]:
                    props = self._read_csv_prism_props(csv_data)
                if not props:  # pragma: no cover
                    msg = "CSV file not valid."
                    self.logger.error(msg)
                    raise TypeError(msg)
            else:  # pragma: no cover
                msg = "Format is not valid."
                self.logger.error(msg)
                raise TypeError(msg)
        else:
            props = input_dict

        if not props or not all(key in props for key in ["Primitives", "Instances"]):  # pragma: no cover
            msg = "Input data is wrong."
            self.logger.error(msg)
            raise AttributeError(msg)

        if "Units" in props:
            self.units = props["Units"]
        else:
            self.units = "mm"
        self._app.modeler.units = self.units
        self.primitives = props["Primitives"]
        self.instances = props["Instances"]
        self.coordinate_systems = None
        if "Coordinate Systems" in props:
            self.coordinate_systems = props["Coordinate Systems"]

    @property
    def logger(self):
        """Logger.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> from ansys.aedt.core.modeler.cad.primitives import PrimitivesBuilder
        >>> app = Hfss()
        >>> builder = PrimitivesBuilder(app, input_dict={"Primitives": {}, "Instances": []})
        >>> builder.logger

        """
        return self._app.logger

    @pyaedt_function_handler()
    def create(self) -> list | bool:
        """Create instances of defined primitives.

        Returns
        -------
        list
            List of instance names created.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> from ansys.aedt.core.modeler.cad.primitives import PrimitivesBuilder
        >>> app = Hfss()
        >>> builder = PrimitivesBuilder(app, input_dict={"Primitives": {}, "Instances": []})
        >>> builder.create()

        """
        created_instances = []

        if self.coordinate_systems:
            cs_flag = self._create_coordinate_system()
            if not cs_flag:  # pragma: no cover
                self.logger.error("Wrong coordinate system is defined.")
                return False

        cs_names = [cs.name for cs in self._app.modeler.coordinate_systems]

        for instance_data in self.instances:
            name = instance_data.get("Name")
            if not name:  # pragma: no cover
                self.logger.error("``Name`` parameter is not defined.")
                return False

            cs = instance_data.get("Coordinate System")
            if not cs:
                self.logger.warning("``Coordinate System`` parameter is not defined, ``Global`` is assigned.")
                instance_data["Coordinate System"] = "Global"
                cs = instance_data.get("Coordinate System")
            elif (
                instance_data["Coordinate System"] != "Global" and instance_data["Coordinate System"] not in cs_names
            ):  # pragma: no cover
                self.logger.error(f"Coordinate system {cs} does not exist.")
                return False

            origin = instance_data.get("Origin")
            if not origin:
                self.logger.warning("``Origin`` parameter not defined. ``[0, 0, 0]`` is assigned.")
                instance_data["Origin"] = [0, 0, 0]
                origin = instance_data.get("Origin")
            else:
                origin = self.convert_units(origin)

            primitive_data = next((primitive for primitive in self.primitives if primitive["Name"] == name), None)

            if primitive_data:
                instance = self._create_instance(name, cs, origin, primitive_data)
                created_instances.append(instance)

        return created_instances

    @pyaedt_function_handler()
    def _create_instance(self, name: str, cs, origin, primitive_data):
        """Create a primitive instance.

        This method determines the primitive type and creates an instance based on this type.

        Parameters
        ----------
        name : str
            Name for the primitive.
        cs : str
            Reference coordinate system.
        origin : list
            Instance origin position.
        primitive_data : dict
            Primitive information.

        Returns
        -------
        str
            Instance name.
        """
        primitive_type = primitive_data["Primitive Type"]
        instance = None
        if primitive_type == "Cylinder":
            if self._app.modeler._is3d:
                instance = self._create_cylinder_instance(name, cs, origin, primitive_data)
        if primitive_type == "Box":
            if self._app.modeler._is3d:
                instance = self._create_box_instance(name, cs, origin, primitive_data)

        if not instance:
            self.logger.warning(f"Primitive type: {primitive_type} is unsupported.")
            return None

        return instance

    @pyaedt_function_handler()
    def _create_cylinder_instance(self, name: str, cs, origin, data):
        """Create a cylinder instance.

        Parameters
        ----------
        name : str
            Name for the primitive.
        cs : str
            Reference coordinate system.
        origin : list
            Instance origin position.
        data : dict
            Cylinder information.

        Returns
        -------
        str
            Instance name.
        """
        if not data.get("Plane"):
            data["Plane"] = 0
        if not data.get("Radius"):
            data["Radius"] = 10
        if not data.get("Height"):
            data["Height"] = 50
        if not data.get("Number of Segments"):
            data["Number of Segments"] = 0

        self._app.modeler.set_working_coordinate_system(cs)

        cyl1 = self._app.modeler.create_cylinder(
            orientation=data.get("Plane"),
            origin=origin,
            radius=data.get("Radius"),
            height=data.get("Height"),
            num_sides=int(data.get("Number of Segments")),
            name=name,
        )

        internal_radius = data.get("Internal Radius")
        if internal_radius:
            internal_radius = self.convert_units([internal_radius])[0]
            radius = self.convert_units([data.get("Radius")])[0]
            if internal_radius > radius:
                self.logger.warning("Internal radius is larger than external radius.")
            elif internal_radius != 0:
                cyl2 = self._app.modeler.create_cylinder(
                    orientation=data.get("Plane"),
                    origin=origin,
                    radius=internal_radius,
                    height=data.get("Height"),
                    num_sides=data.get("Number of Segments"),
                    name=name,
                )
                self._app.modeler.subtract(blank_list=cyl1, tool_list=cyl2, keep_originals=False)

        return cyl1

    def _create_box_instance(self, name: str, cs, origin, data):
        """Create a box instance.

        Parameters
        ----------
        name : str
            Name for the primitive.
        cs : str
            Reference coordinate system.
        origin : list
            Instance origin position.
        data : dict
            Box information.

        Returns
        -------
        str
            Instance name.
        """
        if not data.get("X Length"):
            data["X Length"] = 10
        if not data.get("Y Length"):
            data["Y Length"] = 10
        if not data.get("Z Length"):
            data["Z Length"] = 10

        self._app.modeler.set_working_coordinate_system(cs)

        box1 = self._app.modeler.create_box(
            origin=origin, sizes=[data["X Length"], data["Y Length"], data["Z Length"]], name=name
        )
        return box1

    @pyaedt_function_handler()
    def _read_csv_cylinder_props(self, csv_data):
        """Convert CSV data to ``PrimitivesBuilder`` properties.

        Create a cylinder instance.

        Parameters
        ----------
        csv_data : :class:`pandas.DataFrame`

        Returns
        -------
        dict
            PrimitivesBuilder properties.
        """
        primitive_props = {
            "Primitive Type": "Cylinder",
            "Name": "",
            "Plane": 0,
            "Height": 1.0,
            "Radius": 2,
            "Internal Radius": 0.0,
            "Number of Segments": 0,
        }
        instances_props = {"Name": "", "Coordinate System": "Global", "Origin": [0, 0, 0]}
        required_csv_keys = ["name", "xc", "yc", "zc", "plane", "radius", "iradius", "height"]
        # Take the keys
        csv_keys = []
        index_row = 0
        for index_row, row in csv_data.iterrows():
            if "#" not in row.iloc[0]:
                csv_keys = row.array.dropna()
                csv_keys = csv_keys.tolist()
                break

        if not all(k in required_csv_keys for k in csv_keys):  # pragma: no cover
            msg = "The column names in the CSV file do not match the expected names."
            self.logger.error(msg)
            raise ValueError
        # Create instances and primitives
        props_cyl = {}
        row_cont = 0
        for index_row_new, row in csv_data.iloc[index_row + 1 :].iterrows():
            row_info = row.dropna().values
            if len(row_info) != len(csv_keys):  # pragma: no cover
                msg = "Values missing in the CSV file "
                self.logger.error(msg)
                raise ValueError

            if not props_cyl:
                props_cyl = {"Primitives": [primitive_props], "Instances": [instances_props]}
            else:
                props_cyl["Primitives"].append(primitive_props.copy())
                props_cyl["Instances"].append(instances_props.copy())

            col_cont = 0
            # Check for nan values in each column
            for value in row_info:
                if csv_keys[col_cont] == "name":
                    props_cyl["Primitives"][row_cont]["Name"] = str(value)
                    props_cyl["Instances"][row_cont]["Name"] = str(value)
                elif csv_keys[col_cont] == "xc":
                    props_cyl["Instances"][row_cont]["Origin"][0] = float(value)
                elif csv_keys[col_cont] == "yc":
                    props_cyl["Instances"][row_cont]["Origin"][1] = float(value)
                elif csv_keys[col_cont] == "zc":
                    props_cyl["Instances"][row_cont]["Origin"][2] = float(value)
                elif csv_keys[col_cont] == "plane":
                    props_cyl["Primitives"][row_cont]["Plane"] = int(value)
                elif csv_keys[col_cont] == "radius":
                    props_cyl["Primitives"][row_cont]["Radius"] = float(value)
                elif csv_keys[col_cont] == "iradius":
                    props_cyl["Primitives"][row_cont]["Internal Radius"] = float(value)
                elif csv_keys[col_cont] == "height":
                    props_cyl["Primitives"][row_cont]["Height"] = float(value)
                col_cont += 1
            row_cont += 1
        return props_cyl

    @pyaedt_function_handler()
    def _read_csv_prism_props(self, csv_data):
        """Convert CSV data to ``PrimitivesBuilder`` properties.

        Create a box instance.

        Parameters
        ----------
        csv_data : :class:`pandas.DataFrame`

        Returns
        -------
        dict
            PrimitivesBuilder properties.
        """
        primitive_props = {
            "Primitive Type": "Box",
            "Name": "",
            "X Length": 0,
            "Y Length": 0,
            "Z Length": 0,
        }
        instances_props = {"Name": "", "Coordinate System": "Global", "Origin": [0, 0, 0]}
        required_csv_keys = ["name", "xs", "ys", "zs", "xd", "yd", "zd"]
        # Take the keys
        csv_keys = []
        index_row = 0
        for index_row, row in csv_data.iterrows():
            if "#" not in row.iloc[0]:
                csv_keys = row.array.dropna()
                csv_keys = csv_keys.tolist()
                break

        if not all(k in required_csv_keys for k in csv_keys):  # pragma: no cover
            msg = "The column names in the CSV file do not match the expected names."
            self.logger.error(msg)
            raise ValueError
        # Create instances and primitives
        props_box = {}
        row_cont = 0
        for index_row_new, row in csv_data.iloc[index_row + 1 :].iterrows():
            row_info = row.dropna().values
            if len(row_info) != len(csv_keys):  # pragma: no cover
                msg = "Values missing in the CSV file "
                self.logger.error(msg)
                raise ValueError

            if not props_box:
                props_box = {"Primitives": [primitive_props], "Instances": [instances_props]}
            else:
                props_box["Primitives"].append(primitive_props.copy())
                props_box["Instances"].append(instances_props.copy())

            col_cont = 0
            # Check for nan values in each column
            for value in row_info:
                if csv_keys[col_cont] == "name":
                    props_box["Primitives"][row_cont]["Name"] = str(value)
                    props_box["Instances"][row_cont]["Name"] = str(value)
                elif csv_keys[col_cont] == "xs":
                    props_box["Instances"][row_cont]["Origin"][0] = float(value)
                elif csv_keys[col_cont] == "ys":
                    props_box["Instances"][row_cont]["Origin"][1] = float(value)
                elif csv_keys[col_cont] == "zs":
                    props_box["Instances"][row_cont]["Origin"][2] = float(value)
                elif csv_keys[col_cont] == "xd":
                    props_box["Primitives"][row_cont]["X Length"] = float(value)
                elif csv_keys[col_cont] == "yd":
                    props_box["Primitives"][row_cont]["Y Length"] = float(value)
                elif csv_keys[col_cont] == "zd":
                    props_box["Primitives"][row_cont]["Z Length"] = float(value)
                col_cont += 1
            row_cont += 1
        return props_box

    @pyaedt_function_handler()
    def convert_units(self, values: list) -> list:
        """Convert input values to default units.

        If a value has units, convert it to a numeric value with the default units.

        Parameters
        ----------
        values : list
            List of values.

        Returns
        -------
        list
            List of numeric values.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> from ansys.aedt.core.modeler.cad.primitives import PrimitivesBuilder
        >>> app = Hfss()
        >>> builder = PrimitivesBuilder(app, input_dict={"Primitives": {}, "Instances": []})
        >>> builder.convert_units(values=["1mm"])

        """
        extracted_values = []
        for value in values:
            if isinstance(value, (int, float)):
                extracted_values.append(value)
            elif isinstance(value, str):
                value_number, units = decompose_variable_value(value)
                if units:
                    value_number = self._length_unit_conversion(value_number, units)
                extracted_values.append(value_number)

        return extracted_values

    @pyaedt_function_handler()
    def _length_unit_conversion(self, value, input_units):
        """Convert value to input units."""
        from ansys.aedt.core.generic.constants import unit_converter

        converted_value = unit_converter(value, unit_system="Length", input_units=input_units, output_units=self.units)
        return converted_value

    @pyaedt_function_handler()
    def _create_coordinate_system(self) -> bool:
        """Create a coordinate system defined in the object."""
        for cs in self.coordinate_systems:
            cs_names = [cs.name for cs in self._app.modeler.coordinate_systems]
            name = cs.get("Name")
            if not name:
                self.logger.warning("Coordinate system does not have a 'Name' parameter.")
                return False
            if name in cs_names:
                self.logger.warning(f"Coordinate system {name} already exists.")
                continue
            mode = cs.get("Mode")
            if not mode or not any(key in mode for key in ["Axis/Position", "Euler Angle ZYZ", "Euler Angle ZXZ"]):
                self.logger.warning(
                    "Coordinate system does not have a 'Mode' parameter or it is not valid. "
                    "Options are 'Axis/Position', 'Euler Angle ZYZ', and 'Euler Angle ZXZ'."
                )
                return False

            origin = cs.get("Origin")
            reference_cs = cs.get("Reference CS")
            if not origin:
                origin = [0, 0, 0]
                cs["Origin"] = origin
            else:
                origin = self.convert_units(origin)

            if not reference_cs:
                reference_cs = "Global"
                cs["Reference CS"] = reference_cs

            if mode == "Axis/Position":
                x_axis = cs.get("X Axis")
                y_point = cs.get("Y Point")

                if not x_axis:
                    x_axis = [1, 0, 0]
                    cs["X Axis"] = x_axis
                if not y_point:
                    y_point = [0, 1, 0]
                    cs["Y Point"] = y_point
                new_cs = self._app.modeler.create_coordinate_system(
                    origin=origin,
                    reference_cs=reference_cs,
                    name=name,
                    mode="axis",
                    x_pointing=x_axis,
                    y_pointing=y_point,
                    psi=0,
                    theta=0,
                    phi=0,
                )
                cs["Name"] = new_cs.name
            else:
                phi = cs.get("Phi")
                theta = cs.get("Theta")
                psi = cs.get("Psi")

                if not phi:
                    phi = "0deg"
                    cs["Phi"] = phi
                elif isinstance(phi, (int, float)):
                    phi = str(phi) + "deg"
                    cs["Phi"] = phi

                if not theta:
                    theta = "0deg"
                    cs["Theta"] = theta
                elif isinstance(theta, (int, float)):
                    theta = str(theta) + "deg"
                    cs["Theta"] = theta

                if not psi:
                    psi = "0deg"
                    cs["Psi"] = psi
                elif isinstance(psi, (int, float)):
                    psi = str(psi) + "deg"
                    cs["Psi"] = psi

                if mode == "Euler Angle ZYZ":
                    cs_mode = "zyz"
                else:
                    cs_mode = "zxz"

                new_cs = self._app.modeler.create_coordinate_system(
                    origin=origin, reference_cs=reference_cs, name=name, mode=cs_mode, psi=psi, theta=theta, phi=phi
                )
                cs["Name"] = new_cs.name

        return True
