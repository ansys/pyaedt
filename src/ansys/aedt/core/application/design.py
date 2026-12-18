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

"""The module contains these classes: ``Design``.

The module provides all functionalities for basic project information and objects.
These classes are inherited in the main tool class.

"""

from abc import abstractmethod
import gc
import os
from pathlib import Path
import re
import secrets
import shutil
import string
import sys
import threading
import time
from types import TracebackType
from typing import Any
from typing import cast

if sys.version_info >= (3, 13):
    from warnings import deprecated
else:
    from typing_extensions import deprecated

from ansys.aedt.core.aedt_logger import AedtLogger
from ansys.aedt.core.application import _get_obj_data
from ansys.aedt.core.application import _has_get_obj_data
from ansys.aedt.core.application.aedt_objects import AedtObjects
from ansys.aedt.core.application.design_solutions import DesignSolution
from ansys.aedt.core.application.design_solutions import HFSSDesignSolution
from ansys.aedt.core.application.design_solutions import IcepakDesignSolution
from ansys.aedt.core.application.design_solutions import Maxwell2DDesignSolution
from ansys.aedt.core.application.design_solutions import RmXprtDesignSolution
from ansys.aedt.core.application.variables import DataSet
from ansys.aedt.core.application.variables import VariableManager
from ansys.aedt.core.base import PyAedtBase
from ansys.aedt.core.desktop import Desktop
from ansys.aedt.core.desktop import exception_to_desktop
from ansys.aedt.core.generic.aedt_constants import DesignType
from ansys.aedt.core.generic.constants import AEDT_UNITS
from ansys.aedt.core.generic.constants import unit_system
from ansys.aedt.core.generic.data_handlers import variation_string_to_dict
from ansys.aedt.core.generic.file_utils import available_file_name
from ansys.aedt.core.generic.file_utils import check_and_download_file
from ansys.aedt.core.generic.file_utils import generate_unique_name
from ansys.aedt.core.generic.file_utils import is_project_locked
from ansys.aedt.core.generic.file_utils import open_file
from ansys.aedt.core.generic.file_utils import read_configuration_file
from ansys.aedt.core.generic.file_utils import read_csv
from ansys.aedt.core.generic.file_utils import read_tab
from ansys.aedt.core.generic.file_utils import read_xlsx
from ansys.aedt.core.generic.file_utils import remove_project_lock
from ansys.aedt.core.generic.file_utils import write_csv
from ansys.aedt.core.generic.general_methods import is_windows
from ansys.aedt.core.generic.general_methods import pyaedt_function_handler
from ansys.aedt.core.generic.general_methods import settings
from ansys.aedt.core.generic.numbers_utils import _units_assignment
from ansys.aedt.core.generic.numbers_utils import decompose_variable_value
from ansys.aedt.core.generic.protocols import _OChildObject
from ansys.aedt.core.generic.protocols import _ODesign
from ansys.aedt.core.generic.protocols import _OProject
from ansys.aedt.core.generic.settings import Settings
from ansys.aedt.core.generic.settings import inner_project_settings
from ansys.aedt.core.internal.aedt_versions import aedt_versions
from ansys.aedt.core.internal.checks import deprecated_doc
from ansys.aedt.core.internal.errors import AEDTRuntimeError
from ansys.aedt.core.internal.errors import GrpcApiError
from ansys.aedt.core.internal.load_aedt_file import load_entire_aedt_file
from ansys.aedt.core.modules.boundary.common import BoundaryObject
from ansys.aedt.core.modules.boundary.icepak_boundary import NetworkObject
from ansys.aedt.core.modules.boundary.layout_boundary import BoundaryObject3dLayout
from ansys.aedt.core.modules.boundary.maxwell_boundary import MaxwellParameters
from ansys.aedt.core.modules.profile import Profiles

if sys.version_info.major > 2:
    import base64


def load_aedt_thread(project_path) -> None:
    """Load an AEDT file in a separate thread and update project settings.

    Parameters
    ----------
    project_path : str
        Path to the AEDT project file.

    Examples
    --------
    >>> from ansys.aedt.core.application.design import load_aedt_thread
    >>> load_aedt_thread("project.aedt")

    """
    pp = load_entire_aedt_file(project_path)
    inner_project_settings.properties[Path(project_path)] = pp
    inner_project_settings.time_stamp = Path(project_path).stat().st_mtime


class Design(AedtObjects, PyAedtBase):
    """Contains all functions and objects connected to the active project and design.

    This class is inherited in the caller application and is accessible through it for
    example, ``hfss.method_name``.

    Parameters
    ----------
    design_type : str
        Type of the design.
    project_name : str, optional
        Name of the project to select or the full path to the project
        or AEDTZ archive to open. The default is ``None``, in which
        case an attempt is made to get an active project. If no
        projects are present, an empty project is created.
    design_name : str, optional
        Name of the design to select. The default is ``None``, in
        which case an attempt is made to get an active design. If no
        designs are present, an empty design is created.
    solution_type : str, optional
        Solution type to apply to the design. The default is
        ``None``, in which case the default type is applied.
    version : str, int, float, optional
        Version of AEDT to use. The default is ``None``, in which case
        the active version or latest installed version is used.
    non_graphical : bool, optional
        Whether to run AEDT in non-graphical mode. The default
        is ``False``, in which case AEDT launches in graphical mode.
    new_desktop : bool, optional
        Whether to launch an instance of AEDT in a new thread, even if
        another instance of the ``version`` is active on the
        machine. The default is ``False``.
    close_on_exit : bool, optional
        Whether to release AEDT on exit. The default is ``False``.
    student_version : bool, optional
        Whether to enable the student version of AEDT. The default
        is ``False``.
    aedt_process_id : int, optional
        Only used when ``new_desktop = False``, specifies by process ID which instance
        of Electronics Desktop to point PyAEDT at.
    ic_mode : bool, optional
        Whether to set the design to IC mode or not. The default is ``None``, which means to retain
        the existing setting. Applicable only to ``Hfss3dLayout``.
    remove_lock : bool, optional
        Whether to remove lock to project before opening it or not.
        The default is ``False``, which means to not unlock
        the existing project if needed and raise an exception.

    Examples
    --------
    >>> from ansys.aedt.core import Hfss
    >>> app = Hfss()
    >>> app.design_name

    """

    def __init__(
        self,
        design_type: str,
        project_name: str | Path = None,
        design_name: str = None,
        solution_type: str = None,
        version: str | int | float = None,
        non_graphical: bool = False,
        new_desktop: bool = False,
        close_on_exit: bool = False,
        student_version: bool = False,
        machine: str = "",
        port: int = 0,
        aedt_process_id: int = None,
        ic_mode: bool = None,
        remove_lock: bool = False,
    ):
        self._design_name: str = None
        self._project_name: str = None
        self._project_path: str = None
        self._skip_activation = False
        self.__t: threading.Thread = None
        if isinstance(project_name, Path):
            project_name = str(project_name)
        if (
            is_windows
            and project_name
            and Path(project_name).exists()
            and (Path(project_name).suffix == ".aedt" or Path(project_name).suffix == ".a3dcomp")
        ):
            self.__t = threading.Thread(target=load_aedt_thread, args=(project_name,), daemon=True)
            self.__t.start()
        self._init_variables()
        self._ic_mode: bool = ic_mode
        self.last_run_log: str = ""
        self.last_run_job: str = ""
        self._design_dictionary: dict = None
        self._project_dictionary: dict = {}
        self._boundaries: dict = {}
        self._project_datasets: list = []
        self._design_datasets: list = []
        self.close_on_exit: bool = close_on_exit
        self._desktop_class = None

        if version is not None:
            # Clear global state before initialization
            settings.aedt_version = None

        self._desktop_class = self.__init_desktop_from_design(
            settings.aedt_version if settings.aedt_version else version,
            non_graphical,
            new_desktop,
            close_on_exit,
            student_version,
            machine,
            port,
            aedt_process_id,
        )
        from ansys.aedt.core.generic.aedt_constants import DesignType

        self._design_type: str = getattr(DesignType, design_type)
        self._global_logger = self._desktop_class.logger
        self._logger = self._desktop_class.logger

        self.student_version = self._desktop_class.student_version
        if self.student_version:
            settings.disable_bounding_box_sat = True

        self._mttime: float = None
        self._desktop = self._desktop_class.odesktop
        self._desktop_install_dir: str = self._desktop_class.aedt_install_dir
        self._odesign: Any = None
        self._oproject: _OProject | None = None
        if self._design_type == DesignType.HFSS.NAME:
            self.design_solutions = HFSSDesignSolution(None, self._design_type, self._aedt_version)
        elif self._design_type == DesignType.ICEPAK.NAME:
            self.design_solutions = IcepakDesignSolution(None, self._design_type, self._aedt_version)
        elif self._design_type == DesignType.MAXWELL2D.NAME:
            self.design_solutions = Maxwell2DDesignSolution(None, self._design_type, self._aedt_version)
        elif self._design_type in [DesignType.RMXPRT.NAME, DesignType.MODELCREATION.NAME]:
            self.design_solutions = RmXprtDesignSolution(None, self._design_type, self._aedt_version)
        else:
            self.design_solutions = DesignSolution(None, self._design_type, self._aedt_version)
        self.design_solutions._solution_type = solution_type

        self._temp_solution_type: str = solution_type
        self._remove_lock: bool = remove_lock

        # ensure load_aedt_thread, if started, has finished before opening the project
        if self.__t:
            self.__t.join()
            self.__t = None

        # Resolve the project and design without changing the AEDT active ones if set by the settings.
        self._skip_activation = not settings.activate_on_init
        try:
            self.oproject: str = project_name
            self.odesign: str | _ODesign = design_name
        finally:
            self._skip_activation = False

        self._logger.oproject = self.oproject
        self._logger.odesign = self.odesign
        AedtObjects.__init__(self, self._desktop_class, self.oproject, self.odesign, is_inherithed=True)
        self.logger.info("AEDT API correctly parsed for selected design")
        if is_windows and not self.__t and not settings.lazy_load and Path(self.project_file).exists():
            self.__t = threading.Thread(target=load_aedt_thread, args=(self.project_file,), daemon=True)
            self.__t.start()

        self._variable_manager = VariableManager(self)
        self._project_datasets = []
        self._design_datasets = []

        if self._design_type not in ["Maxwell Circuit", "Circuit Netlist"]:
            self.design_settings = DesignSettings(self)
            # Lambda helper to safely retrieve AEDT object properties.
            # Uses _has_get_obj_data() to check if the object supports the GetObjData API
            # (available from AEDT 2026 R1 onwards), then calls _get_obj_data() to extract
            # the object's property dictionary. Returns None if the API is not supported.
            # This pattern avoids repeated try/except blocks when accessing object data
            # throughout the codebase.
            self.__get_props = lambda obj: _get_obj_data(obj) if _has_get_obj_data(obj) else None

    def __repr__(self) -> str:
        return f"Project: {self.project_name}\nDesign: {self.design_name}\nPath: {self.project_path}"

    @property
    def _pyaedt_details(self) -> dict[str, str]:
        """Retrieve detailed session information for PyAEDT.

        This property collects metadata about the current PyAEDT session,
        including version information, design context, and runtime environment.
        It is used internally for logging, debugging, and displaying session
        information via ``__str__`` and the public ``info`` property.

        Returns
        -------
        dict[str, str]
            Dictionary containing session details with the following keys:

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> details = hfss._pyaedt_details

        """
        import platform

        from ansys.aedt.core import __version__ as pyaedt_version

        _p_dets = {
            "PyAEDT Version": pyaedt_version,
            "Product": f"Ansys Electronics Desktop {settings.aedt_version}",
            "Design Type": self.design_type,
            "Solution Type": self.solution_type,
            "Project Name": self.project_name,
            "Design Name": self.design_name,
            "Project Path": "",
        }
        if self._oproject:
            _p_dets["Project Path"] = self.project_file
        _p_dets["Platform"] = platform.platform()
        _p_dets["Python Version"] = platform.python_version()
        _p_dets["AEDT Process ID"] = self.desktop_class.aedt_process_id
        _p_dets["AEDT GRPC Port"] = self.desktop_class.port
        return _p_dets

    def __str__(self) -> str:
        return "\n".join(
            [
                f"{each_name}:".ljust(25) + f"{each_attr}".ljust(25)
                for each_name, each_attr in self._pyaedt_details.items()
            ]
        )

    def __exit__(
        self,
        ex_type: type[BaseException] | None,
        ex_value: BaseException | None,
        ex_traceback: TracebackType | None,
    ) -> None:
        if ex_type:
            exception_to_desktop(ex_value, ex_traceback)
        if self._desktop_class._connected_app_instances > 0:  # pragma: no cover
            self._desktop_class._connected_app_instances -= 1
        if self._desktop_class._connected_app_instances <= 0 and self._desktop_class._initialized_from_design:
            if self.close_on_exit:
                self.desktop_class.close_desktop()
            else:
                self.desktop_class.release_desktop(False, False)

    def __enter__(self):  # pragma: no cover
        self._desktop_class._connected_app_instances += 1
        return self

    @pyaedt_function_handler()
    def __getitem__(self, variable_name: str) -> str:
        return self.variable_manager[variable_name].expression

    @pyaedt_function_handler()
    def __setitem__(self, variable_name: str, variable_value: str | int | float | None) -> bool:
        variable_value = _units_assignment(variable_value)
        self.variable_manager[variable_name] = variable_value
        return True

    @property
    def info(self) -> dict[str, str]:
        """Dictionary of the PyAEDT session information.

        Returns
        -------
        dict
            Dictionary containing session details.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.info

        """
        return self._pyaedt_details

    def _init_design(self, project_name: str, design_name: str, solution_type: str = None):
        """Initializes a new design.

        Parameters
        ----------
        project_name : str
            The name of the project to create or load.
        design_name : str
            The name of the design to create or load.
        solution_type : str, optional
            The solution type for the design.
        """
        # calls the method from the application class
        self._init_from_design(
            project=project_name,
            design=design_name,
            solution_type=solution_type,
            version=settings.aedt_version,
            non_graphical=self._desktop_class.non_graphical,
            new_desktop=False,
            close_on_exit=self.close_on_exit,
            student_version=self.student_version,
            machine=self._desktop_class.machine,
            port=self._desktop_class.port,
        )

    @property
    def desktop_class(self) -> Desktop:
        """``Desktop`` class.

        Returns
        -------
        :class:`ansys.aedt.core.desktop.Desktop`

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.desktop_class

        """
        return self._desktop_class

    @property
    def project_datasets(self) -> dict[str, DataSet]:
        """Dictionary of project datasets.

        Returns
        -------
        dict[str, :class:`ansys.aedt.core.application.variables.DataSet`]
            Project datasets.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.project_datasets

        """
        if not self._project_datasets:
            self._project_datasets = self._get_project_datasets()
        return self._project_datasets

    @property
    def design_datasets(self) -> dict[str, DataSet]:
        """Dictionary of Design Datasets.

        Returns
        -------
        dict[str, :class:`ansys.aedt.core.application.variables.DataSet`]
            Design datasets.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.design_datasets

        """
        if not self._design_datasets:
            self._design_datasets = self._get_design_datasets()
        return self._design_datasets

    @property
    def boundaries(self) -> list[BoundaryObject]:
        """Design boundaries and excitations.

        Returns
        -------
        list[:class:`ansys.aedt.core.modules.boundary.common.BoundaryObject`]
            Boundaries available in design.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.boundaries

        """
        bb = []
        if self.oboundary and "GetBoundaries" in self.oboundary.__dir__():
            bb = list(self.oboundary.GetBoundaries())
        elif (
            self.oboundary
            and "GetAllBoundariesList" in self.oboundary.__dir__()
            and self.design_type == "HFSS 3D Layout Design"
        ):
            bb = list(self.oboundary.GetAllBoundariesList())
            bb = [elem for sublist in zip(bb, ["Port"] * len(bb)) for elem in sublist]
        elif "Boundaries" in self.get_oo_name(self.odesign):
            bb = self.get_oo_name(self.odesign, "Boundaries")
        bb = list(bb)
        if self.oboundary and "GetHybridRegions" in self.oboundary.__dir__():
            hybrid_regions = list(self.oboundary.GetHybridRegions())
            if self._aedt_version < "2025.2":
                for region in hybrid_regions:  # pragma: no cover
                    bb.append(region)
                    bb.append("FE-BI")
            else:
                bb.extend(hybrid_regions)
        current_excitations = []
        current_excitation_types = []
        if self.oboundary and "GetExcitations" in self.oboundary.__dir__():
            ee = list(self.oboundary.GetExcitations())
            current_excitations = [i.split(":")[0] for i in ee[::2]]
            current_excitation_types = ee[1::2]
            ff = [i.split(":")[0] for i in ee]
            bb.extend(ff)
            for i in set(current_excitation_types):
                if "GetExcitationsOfType" in self.oboundary.__dir__():
                    ports = list(self.oboundary.GetExcitationsOfType(i))
                    for p in ports:
                        bb.append(p)
                        bb.append(i)
        elif (
            self.oboundary
            and "Excitations" in self.get_oo_name(self.odesign)
            and self.design_type == "HFSS 3D Layout Design"
        ):
            ee = self.get_oo_name(self.odesign, "Excitations")
            ee = [elem for sublist in zip(ee, ["Port"] * len(ee)) for elem in sublist]
            current_excitations = ee[::2]
            current_excitation_types = ee[1::2]

        # Parameters and Motion definitions
        if self.design_type in ["Maxwell 3D", "Maxwell 2D"]:
            maxwell_parameters = list(self.get_oo_name(self.odesign, "Parameters"))
            for parameter in maxwell_parameters:
                bb.append(parameter)
                bb.append("MaxwellParameters")
            if "Model" in list(self.get_oo_name(self.odesign)):
                maxwell_model = list(self.get_oo_name(self.odesign, "Model"))
                for parameter in maxwell_model:
                    if self.get_oo_property_value(self.odesign, f"Model\\{parameter}", "Type") == "Band":
                        bb.append(parameter)
                        bb.append("MotionSetup")

        # Icepak definition
        elif self.design_type == "Icepak":
            othermal = self.get_oo_object(self.odesign, "Thermal")
            thermal_definitions = list(self.get_oo_name(othermal))
            for thermal in thermal_definitions:
                bb.append(thermal)
                bb.append(self.get_oo_property_value(othermal, thermal, "Type"))

            if self.modeler.components.items():
                for component in self.modeler.components.keys():
                    thermal_properties = self.get_oo_properties(self.oeditor, component)

                    is_icepak_component = True
                    if thermal_properties:
                        # Find if "Type" is one of the properties and if "Icepak" is not the last one
                        has_type_property = any("Type" in prop for prop in thermal_properties)
                        is_icepak_component = not has_type_property and thermal_properties[-1] != "Icepak"

                    if is_icepak_component and (self.design_properties or {}).get("BoundarySetup", {}).get(
                        "Boundaries"
                    ):
                        thermal_boundaries = self.design_properties["BoundarySetup"]["Boundaries"]
                        for component_boundary in thermal_boundaries:
                            if component_boundary not in bb and isinstance(
                                thermal_boundaries[component_boundary], dict
                            ):
                                boundarytype = thermal_boundaries[component_boundary]["BoundType"]
                                bb.append(component_boundary)
                                bb.append(boundarytype)

        if self.design_type == "Q3D Extractor" and self._aedt_version >= "2025.2":
            net_object = self.get_oo_object(self.odesign, "Nets")
            for net in self.get_oo_name(self.odesign, "Nets"):
                if net not in bb:
                    bb.append(net)
                    net_type = self.get_oo_property_value(net_object, net, "Type")
                    bb.append(net_type)

        current_boundaries = bb[::2]
        current_types = bb[1::2]
        # ``getattr`` evaluates each property once (``hasattr`` would evaluate it and then it would be re-read).
        excitation_names = getattr(self, "excitation_names", None)
        if excitation_names is not None:
            check_boundaries = list(current_boundaries[:]) + list(self.ports[:]) + excitation_names[:]
            net_names = getattr(self, "net_names", None)
            if net_names is not None:
                check_boundaries += net_names
            check_boundaries = set(check_boundaries)
            for k in list(self._boundaries.keys())[:]:
                if k not in check_boundaries:
                    del self._boundaries[k]
        for boundary, boundarytype in zip(current_boundaries, current_types):
            if boundary in self._boundaries and self._boundaries[boundary].props:
                continue
            if boundarytype == "MaxwellParameters":
                maxwell_parameter_type = self.get_oo_property_value(self.odesign, f"Parameters\\{boundary}", "Type")
                self._boundaries[boundary] = MaxwellParameters(
                    self, boundary, props={}, boundarytype=maxwell_parameter_type
                )
            elif boundarytype == "MotionSetup":
                maxwell_motion_type = self.get_oo_property_value(self.odesign, f"Model\\{boundary}", "Type")

                self._boundaries[boundary] = BoundaryObject(self, boundary, props={}, boundarytype=maxwell_motion_type)
            elif boundarytype == "Network":
                self._boundaries[boundary] = NetworkObject(self, boundary, props={})
            else:
                self._boundaries[boundary] = BoundaryObject(self, boundary, props={}, boundarytype=boundarytype)

        try:
            for k, v in zip(current_excitations, current_excitation_types):
                if k not in self._boundaries:
                    if self.design_type == "HFSS 3D Layout Design" and v == "Port":
                        self._boundaries[k] = BoundaryObject3dLayout(self, k, props=None, boundarytype=v)
                    else:
                        self._boundaries[k] = BoundaryObject(self, k, boundarytype=v)
        except Exception:
            self.logger.info("Failed to design boundary object.")
        return list(self._boundaries.values())

    @property
    def boundaries_by_type(self) -> dict[str, list[BoundaryObject]]:
        """Design boundaries by type.

        Returns
        -------
        dict[str, :class:`ansys.aedt.core.modules.boundary.common.BoundaryObject`]

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.boundaries_by_type

        """
        _dict_out = {}
        for bound in self.boundaries:
            if bound.type in _dict_out:
                _dict_out[bound.type].append(bound)
            else:
                _dict_out[bound.type] = [bound]
        return _dict_out

    @property
    def ports(self) -> list[str]:
        """Design excitations.

        Returns
        -------
        list
            Port names.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.ports

        """
        design_excitations = []

        if self.oboundary and "GetExcitations" in self.oboundary.__dir__():
            ee = list(self.oboundary.GetExcitations())
            current_types = ee[1::2]
            for i in set(current_types):
                new_port = []
                if "GetExcitationsOfType" in self.oboundary.__dir__():
                    new_port = list(self.oboundary.GetExcitationsOfType(i))
                if new_port:
                    design_excitations += new_port
                    current_types = current_types + [i] * len(new_port)
            return design_excitations

        elif (
            self.oboundary
            and "GetAllPortsList" in self.oboundary.__dir__()
            and self.design_type in ["HFSS 3D Layout Design"]
        ):
            return self.oboundary.GetAllPortsList()
        return []

    @property
    def odesktop(self) -> Desktop:
        """AEDT instance containing all projects and designs.

        Examples
        --------
        Get the COM object representing the desktop.

        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> hfss.odesktop
        <class 'win32com.client.CDispatch'>

        """
        return self.desktop_class.odesktop

    @pyaedt_function_handler()
    def __delitem__(self, key: str):
        """Implement destructor with array name or index."""
        del self._variable_manager[key]

    def _init_variables(self) -> None:
        self.__aedt_version = ""
        self._modeler = None
        self._post = None
        self._materials = None
        self._variable_manager = None
        self._mesh = None

    @property
    def settings(self) -> Settings:
        """Settings of the current Python/Pyaedt session.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.settings

        """
        return settings

    @property
    def logger(self) -> AedtLogger:
        """Logger for the design.

        Returns
        -------
        :class:`ansys.aedt.core.aedt_logger.AedtLogger`

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.logger

        """
        return self._logger

    @property
    def project_properties(self) -> dict[str, dict]:
        """Project properties.

        Returns
        -------
        dict
            Dictionary of the project properties.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.project_properties

        """
        if self.__t:
            self.__t.join()
        self.__t = None
        start = time.time()
        if self.project_timestamp_changed or (
            Path(self.project_file).exists()
            and Path(self.project_file).resolve() not in inner_project_settings.properties
        ):
            inner_project_settings.properties[Path(self.project_file).resolve()] = load_entire_aedt_file(
                self.project_file
            )
            self._logger.info(f"aedt file load time {time.time() - start}")
        elif (
            Path(self.project_file).resolve() not in inner_project_settings.properties
            and settings.remote_rpc_session
            and settings.remote_rpc_session.filemanager.pathexists(str(Path(self.project_file).resolve()))
        ):
            file_path = check_and_download_file(str(Path(self.project_file).resolve()))
            try:
                inner_project_settings.properties[Path(self.project_file).resolve()] = load_entire_aedt_file(file_path)
            except Exception:
                self._logger.info("Failed to load AEDT file.")
            else:
                self._logger.info(f"Time to load AEDT file: {time.time() - start}.")
        if Path(self.project_file).resolve() in inner_project_settings.properties:
            return inner_project_settings.properties[Path(self.project_file).resolve()]
        return {}

    @property
    def design_properties(self) -> dict[str, dict]:
        """Design properties.

        Returns
        -------
        dict
           Dictionary of the design properties.


        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.design_properties

        """
        try:
            if self._design_type.model_name in self.project_properties["AnsoftProject"]:
                designs = self.project_properties["AnsoftProject"][self._design_type.model_name]
                if isinstance(designs, list):
                    for design in designs:
                        if design["Name"] == self.design_name:
                            return design
                else:
                    if designs["Name"] == self.design_name:
                        return designs
        except Exception:
            return {}

    @property
    @deprecated_doc()
    @deprecated("Use `aedt_env_variable` instead.")
    def aedt_version_id(self) -> str:
        """AEDT version environment variable name.

        Returns the name of the environment variable associated with the current
        AEDT version (``"ANSYSEM_ROOT252"`` for version 2025.2).

        .. note::
            This property returns the environment variable **name**, not the actual
            AEDT version string. To get the version string, use
            :attr:`desktop_class.aedt_version_id` instead.

        Returns
        -------
        str
            Environment variable name for the AEDT installation path.

        See Also
        --------
        desktop_class.aedt_version_id : Returns the actual AEDT version string.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.aedt_version_id  # Returns environment variable name
        'ANSYSEM_ROOT252'
        >>> app.desktop_class.aedt_version_id  # Returns actual version
        '2025.2'

        """
        return self.aedt_env_variable

    @property
    def aedt_env_variable(self) -> str:
        """AEDT version environment variable name.

        Returns the name of the environment variable associated with the current
        AEDT version (``"ANSYSEM_ROOT252"`` for version 2025.2).

        .. note::
            This property returns the environment variable **name**, not the actual
            AEDT version string. To get the version string, use
            :attr:`desktop_class.aedt_version_id` instead.

        Returns
        -------
        str
            Environment variable name for the AEDT installation path.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.aedt_env_variable

        """
        return aedt_versions.get_version_env_variable(self._aedt_version, self.student_version)

    @property
    def _aedt_version(self) -> str:
        return self.desktop_class.aedt_version_id

    @property
    def design_name(self) -> str:
        """Design name.

        Returns
        -------
        str
            Name of the parent AEDT design.

        References
        ----------
        >>> oDesign.GetName
        >>> oDesign.RenameDesignInstance

        Examples
        --------
        Set the design name.

        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> hfss.design_name = "new_design"

        """
        if self._design_name:
            return self._design_name
        from ansys.aedt.core.generic.general_methods import _retry_ntimes

        if not self.odesign:
            return None
        self._design_name = _retry_ntimes(5, self.odesign.GetName)
        if ";" in self._design_name:
            self._design_name = self._design_name.split(";")[1]
        return self._design_name

    @design_name.setter
    def design_name(self, new_name: str) -> None:
        if ";" in new_name:
            new_name = new_name.split(";")[1]

        # If new_name is the name of an existing design, set the current
        # design to this design.
        if new_name in self.design_list:
            self.set_active_design(new_name)
        else:  # Otherwise rename the current design.
            self.odesign.RenameDesignInstance(self.design_name, new_name)
            timeout = 5.0
            timestep = 0.1
            while new_name not in [
                i.GetName() if ";" not in i.GetName() else i.GetName().split(";")[1]
                for i in list(self._oproject.GetDesigns())
            ]:
                time.sleep(timestep)
                timeout -= timestep
                if timeout < 0:
                    raise RuntimeError("Timeout reached while checking design renaming.")
            self._design_name = new_name

    @property
    def design_list(self) -> list[str]:
        """Design list.

        Returns
        -------
        list
            List of the designs.

        References
        ----------
        >>> oProject.GetTopDesignList()

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.design_list

        """
        deslist = list(self.oproject.GetTopDesignList())
        updateddeslist = []
        for el in deslist:
            m = re.search(r"[^;]+$", el)
            updateddeslist.append(m.group(0))
        return updateddeslist

    @property
    def design_type(self) -> str:
        """Design type.

        Options are ``"Circuit Design"``, ``"Circuit Netlist"``, ``"Emit"``, ``"HFSS"``,
        ``"HFSS 3D Layout Design"``, ``"Icepak"``, ``"Maxwell 2D"``,
        ``"Maxwell 3D"``, ``"Maxwell Circuit"``, ``"Mechanical"``, ``"ModelCreation"``,
        ``"Q2D Extractor"``, ``"Q3D Extractor"``, ``"RMxprt"``,
        and ``"Twin Builder"``.

        Returns
        -------
        str
            Type of the design. See above for a list of possible return values.


        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.design_type

        """
        return str(self._design_type)

    @property
    def project_name(self) -> str:
        """Project name.

        Returns
        -------
        str
            Name of the project.

        References
        ----------
        >>> oProject.GetName

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.project_name

        """
        if self._project_name and self._project_name in self.desktop_class.project_list:
            return self._project_name

        if not self.oproject:
            # If no active project is loaded, try to get the active project.
            self.oproject = None

        if self.oproject:
            try:
                self._project_name = self.oproject.GetName()
                self._project_path = None
                return self._project_name
            except Exception:
                return None
        else:
            return None

    @property
    def project_path(self) -> str:
        """Project path.

        Returns
        -------
        str
            Path to the project.

        References
        ----------
        >>> oProject.GetPath

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.project_path

        """
        if not self._project_path and self.oproject:
            try:
                self._project_path = self.oproject.GetPath()
            except Exception:
                # Project not saved yet, use temp directory
                self._project_path = self.temp_directory
        return self._project_path

    @property
    def project_time_stamp(self) -> int | float:
        """Return Project time stamp.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.project_time_stamp

        """
        if Path(self.project_file).exists():
            inner_project_settings.time_stamp = Path(self.project_file).stat().st_mtime
        else:
            inner_project_settings.time_stamp = 0
        return inner_project_settings.time_stamp

    @property
    def project_timestamp_changed(self) -> bool:
        """Return a bool if time stamp changed or not.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.project_timestamp_changed

        """
        old_time = inner_project_settings.time_stamp
        return old_time != self.project_time_stamp

    @property
    def project_file(self) -> str:
        """Project name and path.

        Returns
        -------
        str
            Full absolute name and path for the project.


        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.project_file

        """
        if self.project_path:
            return str(Path(self.project_path) / (self.project_name + ".aedt"))

    @property
    def lock_file(self) -> str:
        """Lock file.

        Returns
        -------
        str
            Full absolute name and path for the project's lock file.


        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.lock_file

        """
        if self.project_path:
            return str(Path(self.project_path) / (self.project_name + ".aedt.lock"))

    @property
    def results_directory(self) -> str:
        """Results directory.

        Returns
        -------
        str
            Full absolute path for the ``aedtresults`` directory.


        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.results_directory

        """
        if self.project_path:
            return str(Path(self.project_path) / (self.project_name + ".aedtresults"))

    @property
    def solution_type(self) -> str:
        """Solution type.

        Returns
        -------
        str
            Type of the solution.

        References
        ----------
        >>> oDesign.GetSolutionType
        >>> oDesign.SetSolutionType

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.solution_type

        """
        if self.design_solutions:
            return self.design_solutions.solution_type
        return None

    @solution_type.setter
    def solution_type(self, soltype: str) -> None:
        if self.design_solutions:
            if (
                self.design_type == "HFSS" and self.design_solutions.solution_type == "Terminal" and soltype == "Modal"
            ):  # pragma: no cover
                boundaries = self.boundaries
                for exc in boundaries:
                    if exc.type == "Terminal":
                        del self._boundaries[exc.name]
            self.design_solutions.solution_type = soltype

    @property
    def valid_design(self) -> bool:
        """Valid design.

        Returns
        -------
        bool
            ``True`` when the project and design exists, ``False`` otherwise.


        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.valid_design

        """
        if self._oproject and self._odesign:
            return True
        else:
            return False

    @property
    def personallib(self) -> str:
        """PersonalLib directory.

        Returns
        -------
        str
            Full absolute path for the ``PersonalLib`` directory.

        References
        ----------
        >>> oDesktop.GetPersonalLibDirectory

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.personallib

        """
        return self.desktop_class.personallib

    @property
    def userlib(self) -> str:
        """UserLib directory.

        Returns
        -------
        str
            Full absolute path for the ``UserLib`` directory.

        References
        ----------
        >>> oDesktop.GetUserLibDirectory

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.userlib

        """
        return self.desktop_class.userlib

    @property
    def syslib(self) -> str:
        """SysLib directory.

        Returns
        -------
        str
            Full absolute path for the ``SysLib`` directory.

        References
        ----------
        >>> oDesktop.GetLibraryDirectory

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.syslib

        """
        return self.desktop_class.syslib

    @property
    def src_dir(self) -> str:
        """Source directory for Python.

        Returns
        -------
        str
            Full absolute path for the ``python`` directory.


        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.src_dir

        """
        return str(Path(__file__).parent.resolve())

    @property
    def pyaedt_dir(self) -> str:
        """PyAEDT directory.

        Returns
        -------
        str
           Full absolute path for the ``pyaedt`` directory.


        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.pyaedt_dir

        """
        return str(Path(self.src_dir).parent.resolve())

    @property
    def library_list(self) -> list[str]:
        """Library list.

        Returns
        -------
        list
            List of libraries: ``[syslib, userlib, personallib]``.


        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.library_list

        """
        return [self.syslib, self.userlib, self.personallib]

    @property
    def temp_directory(self) -> str:
        """Path to the temporary directory.

        Returns
        -------
        str
            Full absolute path for the ``temp`` directory.


        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.temp_directory

        """
        return self.desktop_class.temp_directory

    @property
    def toolkit_directory(self) -> str:
        """Path to the toolkit directory.

        Returns
        -------
        str
            Full absolute path for the ``pyaedt`` directory for this project.
            If this directory does not exist, it is created.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.toolkit_directory

        """
        if self.project_name:
            name = self.project_name.replace(" ", "_")
        else:
            name = generate_unique_name("prj")
        toolkit_directory = Path(self.project_path) / (name + ".pyaedt")
        if settings.remote_rpc_session:
            toolkit_directory = self.project_path + "/" + name + ".pyaedt"
            try:
                settings.remote_rpc_session.filemanager.makedirs(toolkit_directory)
            except Exception:
                toolkit_directory = settings.remote_rpc_session.filemanager.temp_dir() + "/" + name + ".pyaedt"
        elif settings.remote_api or settings.remote_rpc_session:
            toolkit_directory = self.results_directory
        elif not Path(toolkit_directory).is_dir():
            try:
                os.makedirs(toolkit_directory)
            except FileNotFoundError:
                toolkit_directory = self.results_directory

        return toolkit_directory

    @property
    def working_directory(self) -> str:
        """Path to the working directory.

        Returns
        -------
        str
             Full absolute path for the project's working directory.
             If this directory does not exist, it is created.


        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.working_directory

        """
        if self.design_name:
            name = self.design_name.replace(" ", "_")
        else:
            name = generate_unique_name("prj")
        working_directory = (Path(self.toolkit_directory) / name).resolve()
        if settings.remote_rpc_session:
            working_directory = self.toolkit_directory + "/" + name
            settings.remote_rpc_session.filemanager.makedirs(working_directory)
        elif not Path(working_directory).is_dir():
            try:
                Path(working_directory).mkdir(parents=True, exist_ok=True)
            except FileNotFoundError:
                working_directory = Path(self.toolkit_directory) / (name + ".results")
        return str(working_directory)

    @property
    def default_solution_type(self) -> str:
        """Default solution type.

        Returns
        -------
        str
           Default for the solution type.


        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.default_solution_type

        """
        return self._design_type.solution_default

    @pyaedt_function_handler()
    def _find_design(self) -> tuple[str, str]:
        activedes = None
        warning_msg = ""
        names = self.get_oo_name(self.oproject)
        if names:
            valids = []
            for name in names:
                des = self.get_oo_object(self.oproject, name)
                des_type = None
                if hasattr(des, "GetDesignType"):
                    des_type = des.GetDesignType()
                if des_type == self.design_type or (
                    des_type == "RMxprt"
                    and self.design_type
                    in [
                        "RMxprt",
                        "ModelCreation",
                    ]
                ):
                    if self.design_type in [
                        "Circuit Design",
                        "Twin Builder",
                        "HFSS 3D Layout Design",
                        "EMIT",
                        "Q3D Extractor",
                        "RMxprt",
                        "ModelCreation",
                    ]:
                        valids.append(name)
                    elif not self._temp_solution_type:
                        valids.append(name)
                    elif self._temp_solution_type in des.GetSolutionType():
                        valids.append(name)
            if len(valids) > 1:
                try:
                    des_name = self.oproject.GetActiveDesign().GetName()
                except Exception:
                    des_name = None
                if des_name and des_name in valids:
                    activedes = self.oproject.GetActiveDesign().GetName()
                else:
                    activedes = valids[0]
                warning_msg = f"Active Design set to {valids[0]}"
            elif len(valids) == 1:
                activedes = valids[0]
                warning_msg = f"Active Design set to {valids[0]}"
            else:
                warning_msg = "No consistent unique design is present. Inserting a new design."

        # legacy support for version < 2021.2
        elif self.design_list:  # pragma: no cover
            self._odesign = self._oproject.GetDesign(self.design_list[0])
            if not self._check_design_consistency():
                count_consistent_designs = 0
                for des in self.design_list:
                    self._odesign = self.desktop_class.active_design(self.oproject, des, self.design_type)
                    if self._check_design_consistency():
                        count_consistent_designs += 1
                        activedes = des
                if count_consistent_designs != 1:
                    warning_msg = "No consistent unique design is present. Inserting a new design."
                else:
                    self.logger.info(f"Active Design set to {activedes}")
            else:
                activedes = self.design_list[0]
                warning_msg = f"Active design is set to {self.design_list[0]}"
        else:
            warning_msg = "No design is present. Inserting a new design."
        return activedes, warning_msg

    @property
    def odesign(self) -> _ODesign:
        """Design.

        Returns
        -------
        Design object

        References
        ----------
        >>> oProject.SetActiveDesign
        >>> oProject.InsertDesign

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.odesign

        """
        if settings.use_multi_desktop:  # pragma: no cover
            self.desktop_class.grpc_plugin.recreate_application(True)
            if self._design_name:
                self._odesign: _ODesign = self.oproject.SetActiveDesign(self._design_name)
        return cast(_ODesign, self._odesign)

    @odesign.setter
    def odesign(self, des_name) -> None:
        if des_name:
            if self._assert_consistent_design_type(des_name) == des_name:
                self._insert_design(self._design_type, design_name=des_name)
            self.design_solutions._odesign = self.odesign
            if self._temp_solution_type:
                self.design_solutions.solution_type = self._temp_solution_type
        else:
            activedes, warning_msg = self._find_design()
            if activedes:
                self._odesign = self._get_design_object(activedes)
                self.design_solutions._odesign = self.odesign

            else:
                self.logger.info(warning_msg)
                self._insert_design(self._design_type)
                self.design_solutions._odesign = self.odesign
                if self._temp_solution_type:
                    self.design_solutions.solution_type = self._temp_solution_type
        if self._ic_mode is not None and (
            self.solution_type == "HFSS3DLayout" or self.solution_type == "HFSS 3D Layout Design"
        ):
            self.set_oo_property_value(self.odesign, "Design Settings", "Design Mode/IC", self._ic_mode)
            if not self._skip_activation:
                self.desktop_class.active_design(self.oproject, des_name)
        self._design_name = None

    @property
    def oproject(self) -> _OProject:
        """Project property.

        Returns
        -------
        Project object

        References
        ----------
        >>> oDesktop.GetActiveProject
        >>> oDesktop.SetActiveProject
        >>> oDesktop.NewProject

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.oproject

        """
        if settings.use_multi_desktop:  # pragma: no cover
            self._desktop_class.grpc_plugin.recreate_application(True)
        return cast(_OProject, self._oproject)

    @oproject.setter
    def oproject(self, proj_name: str | None = None) -> None:
        if not proj_name:
            self._oproject = self.desktop_class.active_project()
            if self._oproject:
                self.logger.info(f"No project is defined. Project {self._oproject.GetName()} exists and has been read.")
        else:
            prj_list = self.desktop_class.project_list
            project_suffix = Path(proj_name).suffix
            if prj_list and proj_name in list(prj_list):
                self._oproject = self._get_project_object(proj_name)
                self._add_handler()
                self.logger.info("Project %s set to active.", proj_name)
            elif Path(proj_name).exists() or (
                settings.remote_rpc_session and settings.remote_rpc_session.filemanager.pathexists(proj_name)
            ):
                if project_suffix == ".aedtz":
                    p = Path(proj_name)
                    directory_name = p.parent
                    # If file is inside the installation directory
                    if directory_name.is_relative_to(Path(self.desktop_class.aedt_install_dir)):
                        directory_name = Path(self.desktop_class.global_project_directory)
                    save_to_file = available_file_name(directory_name / f"{p.stem}.aedt")
                    if str(p.stem) in self.desktop_class.project_list:
                        save_to_file = available_file_name(directory_name / f"{generate_unique_name(str(p.stem))}.aedt")
                    self.odesktop.RestoreProjectArchive(str(p), str(save_to_file), True, True)
                    time.sleep(0.5)
                    proj_name = save_to_file.stem
                    self._oproject = self.desktop_class.active_project(proj_name)
                    self._add_handler()
                    self.logger.info(f"Archive {proj_name} has been restored to project {self._oproject.GetName()}")

                elif project_suffix in {".def", ".aedb"}:
                    if project_suffix == ".def":
                        project = str(Path(proj_name).parent)[:-5] + ".aedt"
                    else:
                        project = proj_name[:-5] + ".aedt"
                    if Path(project).exists() and self.check_if_project_is_loaded(project):
                        pname = self.check_if_project_is_loaded(project)
                        self._oproject = self._get_project_object(pname)
                        self._add_handler()
                        self.logger.info("Project %s set to active.", pname)
                    elif Path(project).exists():
                        self.logger.info("AEDT project found. Loading it.")
                        self._oproject = self._open_project(project)
                    else:
                        oTool = self.odesktop.GetTool("ImportExport")
                        if project_suffix == ".def":
                            oTool.ImportEDB(proj_name)
                        else:
                            oTool.ImportEDB(str(Path(proj_name) / "edb.def"))
                        self._oproject = self.desktop_class.active_project()
                        self._oproject.Save()
                        self._add_handler()
                        self.logger.info(
                            "EDB folder %s has been imported to project %s", proj_name, self._oproject.GetName()
                        )
                elif self.check_if_project_is_loaded(proj_name, suffix=project_suffix):
                    pname = self.check_if_project_is_loaded(proj_name, suffix=project_suffix)
                    self._oproject = self._get_project_object(pname)
                    self._add_handler()
                    self.logger.info("Project %s set to active.", pname)
                else:
                    self._oproject = self._open_project(proj_name)
            elif settings.force_error_on_missing_project and ".aedt" in proj_name:
                raise Exception("Project doesn't exist. Check it and retry.")
            else:
                project_list = self.desktop_class.project_list
                self._oproject = self.odesktop.NewProject()
                if not self._oproject:
                    new_project_list = [i for i in self.desktop_class.project_list if i not in project_list]
                    if new_project_list:
                        self._oproject = self.desktop_class.active_project(new_project_list[0])
                if proj_name.endswith(".aedt"):
                    self._oproject.Rename(proj_name, True)
                elif not proj_name.endswith(".aedtz"):
                    self._oproject.Rename(str(Path(self.project_path) / (proj_name + ".aedt")), True)
                self._add_handler()
                self.logger.info("Project %s has been created.", self._oproject.GetName())
        if not self._oproject:
            project_list = self.desktop_class.project_list
            self._oproject = self.odesktop.NewProject()
            if not self._oproject:
                new_project_list = [i for i in self.desktop_class.project_list if i not in project_list]
                if new_project_list:
                    self._oproject = self.desktop_class.active_project(new_project_list[0])
            self._add_handler()
            self.logger.info("Project %s has been created.", self._oproject.GetName())
        self._project_name = None
        self._project_path = None

    def _get_project_object(self, name: str) -> _OProject | None:
        """Get a loaded project object, making it active in AEDT unless activation is skipped.

        Activation is skipped only while the application is initialized with
        ``settings.activate_on_init`` set to ``False``.

        """
        if not self._skip_activation:
            return self.desktop_class.active_project(name)
        project = next((p for p in self.odesktop.GetProjects() if p.GetName() == name), None)
        if project is None:
            self.logger.error(f"Project {name} is not loaded.")
        return project

    def _get_design_object(self, name: str) -> object | None:
        """Get a design object of the current project, making it active in AEDT unless activation is skipped.

        Activation is skipped only while the application is initialized with
        ``settings.activate_on_init`` set to ``False``.
        """
        if not self._skip_activation:
            return self.desktop_class.active_design(self.oproject, name, self.design_type)
        try:
            return self.oproject.GetDesign(name)
        except Exception:
            return None

    def _add_handler(self) -> None:
        if (
            not self._oproject
            or not settings.enable_local_log_file
            or settings.remote_api
            or settings.remote_rpc_session
        ):
            return
        for handler in self._global_logger._files_handlers:
            if f"pyaedt_{self._oproject.GetName()}.log" in str(handler):
                return
        self._logger = self._global_logger.add_file_logger(
            Path(self.toolkit_directory) / f"pyaedt_{self._oproject.GetName()}.log",
            project_name=self.project_name,
        )

    @pyaedt_function_handler()
    def _open_project(self, project_path: str) -> _OProject:
        """Open a project and ensure the active project object is resolved.

        This centralizes logic around calling ``oDesktop.OpenProject`` and
        handling cases where the method does not return the project object
        correctly by falling back to ``check_if_project_is_loaded``.

        Returns
        -------
        Project object

        References
        ----------
        >>> oDesktop.OpenProject

        """
        project_suffix = Path(project_path).suffix
        if project_suffix == ".aedt" and is_project_locked(project_path):
            if self._remove_lock:  # pragma: no cover
                self.logger.warning("Project is locked. Removing it and opening.")
                remove_project_lock(project_path)
            else:  # pragma: no cover
                raise RuntimeError("Project is locked. Close or remove the lock before proceeding.")

        self.odesktop.OpenProject(project_path)
        pname = self.check_if_project_is_loaded(project_path, suffix=project_suffix)
        if not pname:  # pragma: no cover
            raise Exception("Failed to open project due to unexpected reason. Check it and retry.")
        proj = self.desktop_class.active_project(str(pname))

        self._oproject = proj

        # In Linux there is a known issue when multiple designs are available (Circuit designs mainly),
        # that it is needed to close all windows.
        if not is_windows and settings.aedt_version:
            time.sleep(0.5)
            self.desktop_class.close_windows()

        # Ensure handlers and logging are set up for the opened project.
        self._add_handler()
        self.logger.info("Project %s has been opened.", self._oproject.GetName())
        return cast(_OProject, proj)

    @property
    def desktop_install_dir(self) -> str:
        """AEDT installation directory.

        Returns
        -------
        str
            AEDT installation directory.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.desktop_install_dir

        """
        return self._desktop_install_dir

    @pyaedt_function_handler()
    def remove_all_unused_definitions(self) -> bool:
        """Remove all unused definitions in the project.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.remove_all_unused_definitions()

        """
        self.oproject.RemoveAllUnusedDefinitions()
        return True

    @pyaedt_function_handler()
    def get_profile(self, name: str = None) -> Profiles:
        """Get profile information.

        Parameters
        ----------
        name : str
            Setup name. The default is ``None``, in which case all available setups are returned.

        Returns
        -------
        :class:`ansys.aedt.core.modules.profile.Profiles`
            Profile data when successful, ``False`` when failed.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.get_profile()

        """
        from ansys.aedt.core.modeler.cad.elements_3d import BinaryTreeNode

        if not name:
            name = self.setup_names
        if not isinstance(name, list):
            name = [name]

        profile_setups_obj = self.get_oo_object(self.odesign, "results/profile")

        profile_objs = {}
        if profile_setups_obj:
            profile_setup_names = self.get_oo_name(self.odesign, "results/profile")
            for n in name:
                for profile_setup_name in profile_setup_names:
                    if n in profile_setup_name:
                        profile_setup_obj = self.get_oo_object(profile_setups_obj, profile_setup_name)
                        if profile_setup_obj and self.get_oo_name(profile_setup_obj):
                            try:
                                profile_tree = BinaryTreeNode("profile", profile_setup_obj, app=self)
                                profile_objs[profile_setup_name] = profile_tree
                            except Exception as e:  # pragma: no cover
                                error_message = f"Exception type: {type(e).__name__}\n"
                                error_message += f"Message: {e}"
                                error_message += f"{profile_setup_name} profile could not be obtained."
                                self.logger.error(error_message)
            if profile_objs:
                if isinstance(profile_objs, dict):
                    profiles = Profiles(profile_objs)
                    for key, value in profiles.items():
                        if value.product in self.solution_type:
                            value.product = self.solution_type
                    # TODO: Need to pass self.props["SetupType"]?
                    return profiles
                else:  # pragma: no cover
                    raise Exception("Error retrieving solver profile.")
            else:
                return None
        else:  # pragma: no cover
            self.logger.error("Profile can not be obtained.")
            return False

    @pyaedt_function_handler()
    def get_oo_name(self, aedt_object: object, object_name: str = None) -> list[str]:
        """Return the object-oriented AEDT property names.

        Parameters
        ----------
        aedt_object : object
            AEDT Object on which search for property. It can be any oProperty (ex. oDesign).
        object_name : str, optional
            Path to the object list.

        Returns
        -------
        list
            Values returned by method if any.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.get_oo_name(app.odesign)

        """
        try:
            if object_name:
                return aedt_object.GetChildObject(object_name).GetChildNames()
            else:
                return aedt_object.GetChildNames()

        except Exception:
            return []

    @pyaedt_function_handler()
    def get_oo_object(self, aedt_object: object, object_name: str) -> _OChildObject:
        """Return the object-oriented AEDT Object.

        Parameters
        ----------
        aedt_object : object
            AEDT Object on which search for property. It can be any oProperty (ex. oDesign).
        object_name : str
            Path to the object list.

        Returns
        -------
        object
            AEDT object if any.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.get_oo_object(app.odesign, "Design Settings")

        """
        try:
            return aedt_object.GetChildObject(object_name)
        except Exception:
            return False

    @pyaedt_function_handler()
    def get_oo_properties(self, aedt_object: object, object_name: str) -> list[str]:
        """Return the Object-Oriented AEDT Object Properties.

        Parameters
        ----------
        aedt_object : object
            AEDT Object on which search for property. It can be any oProperty (ex. oDesign).
        object_name : str
            Path to the object list.

        Returns
        -------
        list
            Values returned by method if any.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.get_oo_properties(app.odesign, "Design Settings")

        """
        try:
            return aedt_object.GetChildObject(object_name).GetPropNames()
        except Exception:
            return []

    @pyaedt_function_handler()
    def get_oo_property_value(self, aedt_object: object, object_name: str, prop_name: str) -> str | float | bool:
        """Return the Object-Oriented AEDT Object Properties.

        Parameters
        ----------
        aedt_object : object
            AEDT Object on which search for property. It can be any oProperty (ex. oDesign).
        object_name : str
            Path to the object list.
        prop_name : str
            Property name.

        Returns
        -------
        str, float, bool
            ``True`` when successful, ``False`` when failed.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.get_oo_property_value(app.odesign, "Design Settings", "ModelDepth")

        """
        try:
            return aedt_object.GetChildObject(object_name).GetPropValue(prop_name)
        except Exception:
            return None

    @pyaedt_function_handler()
    def set_oo_property_value(self, aedt_object: object, object_name: str, prop_name: str, value: str) -> bool:
        """Change the property value of the object-oriented AEDT object.

        Parameters
        ----------
        aedt_object : object
            AEDT object to search for the property on. It can be any oProperty. For example, oDesign.
        object_name : str
            Path to the object list.
        prop_name : str
            Property name.
        value : str
            Property value.

        Returns
        -------
        bool
            Values returned by method if any.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.set_oo_property_value(app.odesign, "Design Settings", "ModelDepth", "1mm")

        """
        try:
            aedt_object.GetChildObject(object_name).SetPropValue(prop_name, value)
            return True
        except Exception:
            return False

    @pyaedt_function_handler()
    def export_profile(self, setup: str, variation: str = "", output_file: str = None) -> str:
        """Export a solution profile to a PROF file.

        Parameters
        ----------
        setup : str
            Setup name. For example, ``'Setup1'``.
        variation : str
            Variation string with values. For example, ``'radius=3mm'``.
        output_file : str, optional
            Full path to the PROF file. The default is ``None``, in which case
            the working directory is used.


        Returns
        -------
        str
            File path if created.

        References
        ----------
        >>> oDesign.ExportProfile

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.export_profile(setup="Setup1")

        """
        if not output_file:
            output_file = Path(self.working_directory) / (generate_unique_name("Profile") + ".prof")
        if not variation:
            val_str = []
            nominal_variation = self.available_variations.nominal_variation()
            for el, val in nominal_variation.items():
                val_str.append(f"{el}={val}")
            if self.design_type == "HFSS 3D Layout Design":
                variation = " ".join(val_str)
            else:
                variation = ",".join(val_str)
        if self.design_type == "2D Extractor":
            for s in self.setups:
                if s.name == setup:
                    if "CGDataBlock" in s.props:
                        output_file = Path(output_file).parent / (
                            Path(output_file).stem + "CG" + Path(output_file).suffix
                        )
                        self.odesign.ExportProfile(setup, variation, "CG", str(output_file), True)
                        self.logger.info(f"Exported Profile to file {output_file}")
                    if "RLDataBlock" in s.props:
                        output_file = Path(output_file).parent / (
                            Path(output_file).stem + "RL" + Path(output_file).suffix
                        )
                        self.odesign.ExportProfile(setup, variation, "RL", str(output_file), True)
                        self.logger.info(f"Exported Profile to file {output_file}")
                    break
        elif self.design_type == "Q3D Extractor":
            for s in self.setups:
                if s.name == setup:
                    if "Cap" in s.props:
                        output_file = Path(output_file).parent / (
                            Path(output_file).stem + "CG" + Path(output_file).suffix
                        )
                        self.odesign.ExportProfile(setup, variation, "CG", str(output_file), True)
                        self.logger.info(f"Exported Profile to file {output_file}")
                    if "AC" in s.props:
                        output_file = Path(output_file).parent / (
                            Path(output_file).stem + "ACRL" + Path(output_file).suffix
                        )
                        self.odesign.ExportProfile(setup, variation, "AC RL", str(output_file), True)
                        self.logger.info(f"Exported Profile to file {output_file}")
                    if "DC" in s.props:
                        output_file = Path(output_file).parent / (
                            Path(output_file).stem + "DC" + Path(output_file).suffix
                        )
                        self.odesign.ExportProfile(setup, variation, "DC RL", str(output_file), True)
                        self.logger.info(f"Exported Profile to file {output_file}")
                    break
        else:
            try:
                if isinstance(output_file, Path):
                    output_file = str(output_file)
                self.odesign.ExportProfile(setup, variation, output_file)
            except Exception:
                self.odesign.ExportProfile(setup, variation, output_file, True)
            self.logger.info(f"Exported Profile to file {output_file}")
        return str(output_file)

    @property
    def variable_manager(self) -> VariableManager:
        """Variable manager for creating and managing project design and postprocessing variables.

        Returns
        -------
        ansys.aedt.core.application.variables.VariableManager

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.variable_manager

        """
        return self._variable_manager

    @pyaedt_function_handler()
    def _arg_with_units(self, value, units=None):
        """Dimension argument.

        Parameters
        ----------
        value :

        units : optional
             The default is ``None``.

        Returns
        -------
        str
            String concatenating the value and unit.

        """
        if units is None:
            units = self.modeler.model_units
        if isinstance(value, str):
            try:
                float(value)
                val = f"{value}{units}"
            except Exception:
                val = value
        else:
            val = f"{value}{units}"
        return val

    @pyaedt_function_handler()
    def set_license_type(self, license_type: str = "Pool") -> bool:
        """Change the license type between ``"Pack"`` and ``"Pool"``.

        Parameters
        ----------
        license_type : str, optional
            Type of license type, which can be either ``"Pack"`` or ``"Pool"``.

        Returns
        -------
        bool
            ``True``.

            .. note::
               Because of an API limitation, the command returns ``True`` even when the key is wrong.

        References
        ----------
        >>> oDesktop.SetRegistryString

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.set_license_type()

        """
        try:
            self.odesktop.SetRegistryString("Desktop/Settings/ProjectOptions/HPCLicenseType", license_type)
            return True
        except Exception:
            return False

    @pyaedt_function_handler()
    def set_registry_key(self, name: str, value: str | int) -> bool:
        """Change a specific registry key to a new value.

        Parameters
        ----------
        name : str
            Full name of the AEDT registry key.
        value : str, int
            Value for the AEDT registry key.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oDesktop.SetRegistryString
        >>> oDesktop.SetRegistryInt

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.set_registry_key("Desktop/Settings/ProjectOptions/HPCLicenseType", "Pool")

        """
        if isinstance(value, str):
            try:
                self.odesktop.SetRegistryString(name, value)
                self.logger.info("Key %s correctly changed.", name)
                return True
            except Exception:
                self.logger.warning("Error setting up Key %s.", name)
                return False
        elif isinstance(value, int):
            try:
                self.odesktop.SetRegistryInt(name, value)
                self.logger.info("Key %s correctly changed.", name)
                return True
            except Exception:
                self.logger.warning("Error setting up Key %s.", name)
                return False
        else:
            self.logger.warning("Key value must be an integer or string.")
            return False

    @pyaedt_function_handler()
    def get_registry_key_string(self, name: str) -> str:
        """Get the value for the AEDT registry key if one exists.

        Parameters
        ----------
        name : str
            Full name of the AEDT registry key.

        Returns
        -------
        str
          Value for the AEDT registry key, otherwise ``''``.

        References
        ----------
        >>> oDesktop.GetRegistryString

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.get_registry_key_string("Desktop/Settings/ProjectOptions/HPCLicenseType")

        """
        return self.odesktop.GetRegistryString(name)

    @pyaedt_function_handler()
    def get_registry_key_int(self, name: str) -> int:
        """Get the value for the AEDT registry key if one exists.

        Parameters
        ----------
        name : str
            Full name of the AEDT registry key.

        Returns
        -------
        str
            Value for the AEDT registry key, otherwise ``0``.

        References
        ----------
        >>> oDesktop.GetRegistryInt

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.get_registry_key_int("Desktop/Settings/ProjectOptions/MaxNumberOfCores")

        """
        return self.odesktop.GetRegistryInt(name)

    @pyaedt_function_handler()
    def check_beta_option_enabled(self, beta_option: str) -> bool:
        """Check if a beta option is enabled.

        Parameters
        ----------
        beta_option : str
            Name of the beta option to check. For example, ``'SF43060_HFSS_PI'``.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oDesktop.GetRegistryString

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.check_beta_option_enabled("HFSS_beta")

        """
        limit = 100
        i = 0
        while limit > 0:
            a = self.get_registry_key_string(f"Desktop/Settings/ProjectOptions/EnabledBetaOptions/Item{i}")
            if a and a == beta_option:
                return True
            elif a:
                i += 1
                limit -= 1
            else:
                limit = 0
        return False

    @pyaedt_function_handler()
    def _is_object_oriented_enabled(self) -> bool:
        if self._aedt_version >= "2022.1":
            return True
        elif self.check_beta_option_enabled("SF159726_SCRIPTOBJECT"):
            return True
        else:
            try:
                self.oproject.GetChildObject("Variables")
                return True
            except Exception:
                return False

    @pyaedt_function_handler()
    def set_active_dso_config_name(self, product_name: str = "HFSS", config_name: str = "Local") -> bool:
        """Change a specific registry key to a new value.

        Parameters
        ----------
        product_name : str, optional
            Name of the tool to apply the active configuration to. The default is ``"HFSS"``.
        config_name : str, optional
            Name of the configuration to apply. The default is ``"Local"``.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oDesktop.SetRegistryString

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.set_active_dso_config_name(product_name="HFSS", config_name="Local")

        """
        try:
            self.set_registry_key(f"Desktop/ActiveDSOConfigurations/{product_name}", config_name)
            self.logger.info("Configuration Changed correctly to %s for %s.", config_name, product_name)
            return True
        except Exception:
            self.logger.warning("Error Setting Up Configuration %s for %s.", config_name, product_name)
            return False

    @pyaedt_function_handler()
    def set_registry_from_file(self, registry_file: str | Path, make_active: bool = True) -> bool:
        """Apply desktop registry settings from an ACT file.

        One way to get an ACF file is to export a configuration from the AEDT UI and then edit and reuse it.

        Parameters
        ----------
        registry_file : str or :class:`pathlib.Path`
            Full path to the ACF file.
        make_active : bool, optional
            Whether to set the imported configuration as active. The default is ``True``.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oDesktop.SetRegistryFromFile

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.set_registry_from_file(r"C:\\temp\\settings.acf")

        """
        registry_file = Path(registry_file)
        try:
            self.odesktop.SetRegistryFromFile(str(registry_file))
            if make_active:
                with open_file(registry_file, "r") as f:
                    for line in f:
                        stripped_line = line.strip()
                        if "ConfigName" in stripped_line:
                            config_name = stripped_line.split("=")
                        elif "DesignType" in stripped_line:
                            design_type = stripped_line.split("=")
                            break
                    if design_type and config_name:
                        self.set_active_dso_config_name(design_type[1], config_name[1])
            return True
        except Exception:
            return False

    @pyaedt_function_handler()
    def _optimetrics_variable_args(
        self,
        arg: list,
        optimetrics_type: str,
        variable_name: str,
        min_val: float | None = None,
        max_val: float | None = None,
        tolerance: float | None = None,
        probability: float | None = None,
        mean: float | None = None,
        enable: bool = True,
    ) -> None:
        """Optimetrics variable arguments.

        Parameters
        ----------
        arg :

        optimetrics_type :

        variable_name : str
            Name of the variable.
        min_val : optional
            Minimum value for the variable. The default is ``None``.
        max_val :  optional
            Maximum value for the variable. The default is ``None``.
        tolerance : optional
            The default is ``None``.
        probability : optional
            The default is ``None``.
        mean : optional
            The default is ``None``.
        enable : bool, optional
            The default is ``True``.

        Returns
        -------

        """
        if variable_name not in self.variable_manager.variables:
            self.logger.error(f"Variable {variable_name} does not exists.")
            return False
        if variable_name.startswith("$"):
            tab = "NAME:ProjectVariableTab"
            propserver = "ProjectVariables"
        else:
            tab = "NAME:LocalVariableTab"
            propserver = "LocalVariables"
            if self.design_type == "HFSS 3D Layout Design":
                if variable_name in self.odesign.GetProperties("DefinitionParameterTab", "LocalVariables"):
                    tab = "NAME:DefinitionParameterTab"
            elif self.design_type in ["Circuit Design", "Twin Builder"]:
                tab = "NAME:DefinitionParameterTab"
                propserver = f"Instance:{self._odesign.GetName()}"
        arg2 = ["NAME:" + optimetrics_type, "Included:=", enable]
        if min_val:
            arg2.append("Min:=")
            arg2.append(min_val)
        if max_val:
            arg2.append("Max:=")
            arg2.append(max_val)
        if tolerance:
            arg2.append("Tol:=")
            arg2.append(tolerance)
        if probability:
            arg2.append("Prob:=")
            arg2.append(probability)
        if mean:
            arg2.append("Mean:=")
            arg2.append(mean)
        arg3 = [tab, ["NAME:PropServers", propserver], ["NAME:ChangedProps", ["NAME:" + variable_name, arg2]]]
        arg.append(arg3)

    @pyaedt_function_handler()
    def activate_variable_statistical(
        self,
        name: str,
        minimum: float | None = None,
        maximum: float | None = None,
        tolerance: float | None = None,
        probability: float | None = None,
        mean: float | None = None,
    ) -> bool:
        """Activate statitistical analysis for a variable and optionally set up ranges.

        Parameters
        ----------
        name : str
            Name of the variable.
        minimum : optional
            Minimum value for the variable. The default is ``None``.
        maximum : optional
            Maximum value for the variable. The default is ``None``.
        tolerance : optional
            Tolerance value for the variable. The default is ``None``.
        probability : optional
            Probability value for the variable. The default is ``None``.
        mean :
            Mean value for the variable. The default is ``None``.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oDesign.ChangeProperty

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.activate_variable_statistical("width", minimum=1, maximum=5)

        """
        arg = ["NAME:AllTabs"]
        self._optimetrics_variable_args(arg, "Statistical", name, minimum, maximum, tolerance, probability, mean)
        if "$" in name:
            self.oproject.ChangeProperty(arg)
        else:
            self.odesign.ChangeProperty(arg)
        return True

    @pyaedt_function_handler()
    def activate_variable_optimization(
        self, name: str, minimum: float | None = None, maximum: float | None = None
    ) -> bool:
        """Activate optimization analysis for a variable and optionally set up ranges.

        Parameters
        ----------
        name : str
            Name of the variable.
        minimum : optional
            Minimum value for the variable. The default is ``None``.
        maximum : optional
            Maximum value for the variable. The default is ``None``.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oDesign.ChangeProperty

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.activate_variable_optimization("width", minimum=1, maximum=5)

        """
        arg = ["NAME:AllTabs"]
        self._optimetrics_variable_args(arg, "Optimization", name, minimum, maximum)
        if name.startswith("$"):
            self.oproject.ChangeProperty(arg)
        else:
            self.odesign.ChangeProperty(arg)
        return True

    @pyaedt_function_handler()
    def activate_variable_sensitivity(
        self, name: str, minimum: float | None = None, maximum: float | None = None
    ) -> bool:
        """Activate sensitivity analysis for a variable and optionally set up ranges.

        Parameters
        ----------
        name : str
            Name of the variable.
        minimum : optional
            Minimum value for the variable. The default is ``None``.
        maximum : optional
            Maximum value for the variable. The default is ``None``.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oDesign.ChangeProperty

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.activate_variable_sensitivity("width", minimum=1, maximum=5)

        """
        arg = ["NAME:AllTabs"]
        self._optimetrics_variable_args(arg, "Sensitivity", name, minimum, maximum)
        if "$" in name:
            self.oproject.ChangeProperty(arg)
        else:
            self.odesign.ChangeProperty(arg)
        return True

    @pyaedt_function_handler()
    def activate_variable_tuning(self, name: str, minimum: float | None = None, maximum: float | None = None) -> bool:
        """Activate tuning analysis for a variable and optionally set up ranges.

        Parameters
        ----------
        name : str
            Name of the variable.
        minimum : optional
            Minimum value for the variable. The default is ``None``.
        maximum : optional
            Maximum value for the variable. The default is ``None``.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oDesign.ChangeProperty

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.activate_variable_tuning("width", minimum=1, maximum=5)

        """
        arg = ["NAME:AllTabs"]
        self._optimetrics_variable_args(arg, "Tuning", name, minimum, maximum)
        if "$" in name:
            self.oproject.ChangeProperty(arg)
        else:
            self.odesign.ChangeProperty(arg)
        return True

    @pyaedt_function_handler()
    def deactivate_variable_statistical(self, name: str) -> bool:
        """Deactivate the statistical analysis for a variable.

        Parameters
        ----------
        name : str
            Name of the variable.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oDesign.ChangeProperty

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.deactivate_variable_statistical("width")

        """
        arg = ["NAME:AllTabs"]
        self._optimetrics_variable_args(arg, "Statistical", name, enable=False)
        if "$" in name:
            self.oproject.ChangeProperty(arg)
        else:
            self.odesign.ChangeProperty(arg)
        return True

    @pyaedt_function_handler()
    def deactivate_variable_optimization(self, name: str) -> bool:
        """Deactivate the optimization analysis for a variable.

        Parameters
        ----------
        name : str
            Name of the variable.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oDesign.ChangeProperty

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.deactivate_variable_optimization("width")

        """
        arg = ["NAME:AllTabs"]
        self._optimetrics_variable_args(arg, "Optimization", name, enable=False)
        if "$" in name:
            self.oproject.ChangeProperty(arg)
        else:
            self.odesign.ChangeProperty(arg)
        return True

    @pyaedt_function_handler()
    def deactivate_variable_sensitivity(self, name: str) -> bool:
        """Deactivate the sensitivity analysis for a variable.

        Parameters
        ----------
        name : str
            Name of the variable.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oDesign.ChangeProperty

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.deactivate_variable_sensitivity("width")

        """
        arg = ["NAME:AllTabs"]
        self._optimetrics_variable_args(arg, "Sensitivity", name, enable=False)
        if "$" in name:
            self.oproject.ChangeProperty(arg)
        else:
            self.odesign.ChangeProperty(arg)
        return True

    @pyaedt_function_handler()
    def deactivate_variable_tuning(self, name: str) -> bool:
        """Deactivate the tuning analysis for a variable.

        Parameters
        ----------
        name : str
            Name of the variable.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oDesign.ChangeProperty

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.deactivate_variable_tuning("width")

        """
        arg = ["NAME:AllTabs"]
        self._optimetrics_variable_args(arg, "Tuning", name, enable=False)
        if "$" in name:
            self.oproject.ChangeProperty(arg)
        else:
            self.odesign.ChangeProperty(arg)
        return True

    @pyaedt_function_handler()
    def hidden_variable(self, name: str | list, value: bool = True) -> bool:
        """Set the variable to a hidden or unhidden variable.

        Parameters
        ----------
        name : str or list
            One or more variable names.
        value : bool, optional
            Whether to hide the variable. The default is ``True``, in which case the variable
            is hidden. When ``False,`` the variable is unhidden.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oDesign.ChangeProperty

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> hfss["my_hidden_leaf"] = "15mm"
        >>> hfss.hidden_variable("my_hidden_leaf", True)

        """
        if not isinstance(name, list):
            self.variable_manager[name].hidden = value
        else:
            design_variables = ["NAME:ChangedProps"]
            project_variables = ["NAME:ChangedProps"]
            for name in name:
                if name in self.variable_manager.design_variable_names:
                    design_variables.append(["NAME:" + name, "Hidden:=", value])
                elif name in self.variable_manager.project_variable_names:
                    project_variables.append(["NAME:" + name, "Hidden:=", value])

            if len(design_variables) > 1:
                command = [
                    "NAME:AllTabs",
                    ["NAME:LocalVariableTab", ["NAME:PropServers", "LocalVariables"], design_variables],
                ]
                self.odesign.ChangeProperty(command)
            if len(project_variables) > 1:
                command = [
                    "NAME:AllTabs",
                    ["NAME:ProjectVariableTab", ["NAME:PropServers", "ProjectVariables"], project_variables],
                ]
                self.oproject.ChangeProperty(command)
        return True

    @pyaedt_function_handler()
    def read_only_variable(self, name: str, value: bool = True) -> bool:
        """Set the variable to a read-only or not read-only variable.

        Parameters
        ----------
        name : str
            Name of the variable.
        value : bool, optional
            Whether the variable is read-only. The default is ``True``, in which case
            the variable is read-only. When ``False``, the variable is not read-only.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oDesign.ChangeProperty

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> hfss["my_read_only_variable"] = "15mm"
        >>> hfss.make_read_only_variable("my_read_only_variable")

        """
        self.variable_manager[name].read_only = value
        return True

    @pyaedt_function_handler()
    def create_em_target_design(self, design: str, setup: str | None = None, design_setup: str | None = None) -> bool:
        """Create an EM Target design.

        Parameters
        ----------
        design : str
            Name of the target design. Possible choices are ``"Icepak"`` or ``"Mechanical"``.
        setup : str, optional
            Name of the EM setup to link to the target design.
            The default is ``None``, in which case the ``LastAdaptive`` setup is used.
        design_setup : str, optional
            For Icepak designs, specify ``"Forced"`` for forced convention or
            ``"Natural"`` for natural convention.
            The default is ``None``, in which case the ``"Forced"`` option is used.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oDesign.CreateEMLossTarget

        Examples
        --------
        >>> from ansys.aedt.core import Maxwell3d, Mechanical
        >>> from ansys.aedt.core.generic.aedt_constants import IcepakFeaConstants
        >>> m3d = Maxwell3d(version="2026.1")
        >>> # From 2026.1, Mechanical has been renamed to IcepakFEA.
        >>> # Pass the target design through the IcepakFeaConstants metaclass.
        >>> # This automatically selects the correct AEDT API design name.
        >>> m3d.create_em_target_design(design=IcepakFeaConstants.NAME)
        >>> mechanical = Mechanical(version="2026.1")
        >>> mechanical.release_desktop(False, False)

        """
        if self.design_type not in ["HFSS", "Maxwell 3D", "Q3D Extractor"]:
            raise AEDTRuntimeError("Source design type must be 'HFSS', 'Maxwell' or 'Mechanical'.")
        if not self.setups:
            raise AEDTRuntimeError("No setup in source design.")
        if design not in [DesignType.ICEPAK, DesignType.ICEPAKFEA]:
            raise AEDTRuntimeError("Design type must be 'Icepak' or 'Mechanical'.")
        design_setup_args = ["NAME:DesignSetup", "Sim Type:="]
        if design == "Icepak":
            design_setup = design_setup or "Forced"
            if design_setup not in ["Forced", "Natural"]:
                raise AEDTRuntimeError("Design setup must be 'Forced' or 'Natural'.")
            design_setup_args.append(design_setup)
        else:
            design = DesignType.ICEPAKFEA.NAME
        if not setup:
            setup = self.nominal_adaptive
        self.odesign.CreateEMLossTarget(design, setup, design_setup_args)
        return True

    @pyaedt_function_handler()
    def _get_boundaries_data(self):
        """Retrieve boundary data.

        Returns
        -------
        list[:class:`ansys.aedt.core.modules.boundary.common.BoundaryObject`]
        """
        boundaries = []
        if self.design_properties and "BoundarySetup" in self.design_properties:
            for ds in self.design_properties["BoundarySetup"]["Boundaries"]:
                try:
                    if isinstance(self.design_properties["BoundarySetup"]["Boundaries"][ds], dict):
                        if (
                            self.design_properties["BoundarySetup"]["Boundaries"][ds]["BoundType"] == "Network"
                            and self.design_type == "Icepak"
                        ):
                            boundaries.append(
                                NetworkObject(self, ds, self.design_properties["BoundarySetup"]["Boundaries"][ds])
                            )
                        else:
                            boundaries.append(
                                BoundaryObject(
                                    self,
                                    ds,
                                    self.design_properties["BoundarySetup"]["Boundaries"][ds],
                                    self.design_properties["BoundarySetup"]["Boundaries"][ds]["BoundType"],
                                )
                            )
                except Exception:
                    self.logger.debug("Failed to retrieve boundary data from 'BoundarySetup'.")
        if self.design_properties and "MaxwellParameterSetup" in self.design_properties:
            for ds in self.design_properties["MaxwellParameterSetup"]["MaxwellParameters"]:
                try:
                    param = "MaxwellParameters"
                    setup = "MaxwellParameterSetup"
                    if isinstance(self.design_properties[setup][param][ds], dict):
                        boundaries.append(
                            MaxwellParameters(
                                self,
                                ds,
                                self.design_properties["MaxwellParameterSetup"]["MaxwellParameters"][ds],
                                self.design_properties["MaxwellParameterSetup"]["MaxwellParameters"][ds][
                                    "MaxwellParameterType"
                                ],
                            )
                        )
                except Exception:
                    self.logger.debug("Failed to retrieve boundary data from 'MaxwellParameterSetup'.")
        if self.design_properties and "ModelSetup" in self.design_properties:
            if "MotionSetupList" in self.design_properties["ModelSetup"]:
                for ds in self.design_properties["ModelSetup"]["MotionSetupList"]:
                    try:
                        motion_list = "MotionSetupList"
                        setup = "ModelSetup"
                        # check moving part
                        if isinstance(self.design_properties[setup][motion_list][ds], dict):
                            boundaries.append(
                                BoundaryObject(
                                    self,
                                    ds,
                                    self.design_properties["ModelSetup"]["MotionSetupList"][ds],
                                    self.design_properties["ModelSetup"]["MotionSetupList"][ds]["MotionType"],
                                )
                            )
                    except Exception:
                        self.logger.debug("Failed to retrieve boundary data from 'ModelSetup'.")
        if self.design_type in ["HFSS 3D Layout Design"]:
            for port in self.oboundary.GetAllPortsList():
                bound = self._update_port_info(port)
                if bound:
                    boundaries.append(bound)
        return boundaries

    @pyaedt_function_handler()
    def _get_boundaries_object(self):
        """Retrieve boundary objects.

        Returns
        -------
        list
            Boundary objects.
        """
        boundaries = []
        boundaries_names = list(self.get_oo_name(self.odesign, "Boundaries"))
        if boundaries_names:
            boundaries = self.get_oo_object(self.odesign, "Boundaries")

        return boundaries

    @pyaedt_function_handler()
    def _get_ds_data(self, name: str, data):
        """Parameters
        ----------
        name :

        data :


        Returns
        -------

        """
        units = data["DimUnits"]
        numcol = len(units)
        x = []
        y = []
        z = None
        v = None
        if numcol > 2:
            z = []
            v = []
        if "Coordinate" in data:
            for el in data["Coordinate"]:
                x.append(el["CoordPoint"][0])
                y.append(el["CoordPoint"][1])
                if numcol > 2:
                    z.append(el["CoordPoint"][2])
                    v.append(el["CoordPoint"][3])
        else:
            new_list = [data["Points"][i : i + numcol] for i in range(0, len(data["Points"]), numcol)]
            for el in new_list:
                x.append(el[0])
                y.append(el[1])
                if numcol > 2:
                    z.append(el[2])
                    v.append(el[3])
        if numcol == 2:
            return DataSet(self, name, x, y, z, v, units[0], units[1])
        else:
            return DataSet(self, name, x, y, z, v, units[0], units[1], units[2], units[3])

    @pyaedt_function_handler()
    def _get_project_datasets(self):
        """"""
        datasets = {}
        try:
            for ds in self.project_properties["AnsoftProject"]["ProjectDatasets"]["DatasetDefinitions"]:
                data = self.project_properties["AnsoftProject"]["ProjectDatasets"]["DatasetDefinitions"][ds][
                    "Coordinates"
                ]
                datasets[ds] = self._get_ds_data(ds, data)
        except Exception:
            self.logger.debug("Failed to retrieve project data sets.")
        return datasets

    @pyaedt_function_handler()
    def _get_design_datasets(self):
        """"""
        datasets = {}
        try:
            for ds in self.design_properties["ModelSetup"]["DesignDatasets"]["DatasetDefinitions"]:
                data = self.design_properties["ModelSetup"]["DesignDatasets"]["DatasetDefinitions"][ds]["Coordinates"]
                datasets[ds] = self._get_ds_data(ds, data)
        except Exception:
            self.logger.debug("Failed to retrieve design data sets.")
        return datasets

    @pyaedt_function_handler()
    def close_desktop(self) -> bool:
        """Close AEDT and release it.
        This is the same as calling, `design.desktop_class.close_desktop()`.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.


        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.close_desktop()

        """
        self.desktop_class.close_desktop()
        return True

    @pyaedt_function_handler()
    def autosave_disable(self) -> bool:
        """Disable autosave in AEDT.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oDesktop.EnableAutoSave

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.autosave_disable()

        """
        self.odesktop.EnableAutoSave(False)
        return True

    @pyaedt_function_handler()
    def autosave_enable(self) -> bool:
        """Enable autosave in AEDT.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oDesktop.EnableAutoSave

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.autosave_enable()

        """
        self.odesktop.EnableAutoSave(True)
        return True

    @pyaedt_function_handler()
    def release_desktop(self, close_projects: bool = True, close_desktop: bool = True) -> bool:
        """Release AEDT.

        Parameters
        ----------
        close_projects : bool, optional
            Whether to close all projects. The default is ``True``.
        close_desktop : bool, optional
            Whether to close AEDT after releasing it. The default is ``True``.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.


        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.release_desktop()

        """
        if close_desktop:
            self.desktop_class.close_desktop()
        else:
            self.desktop_class.release_desktop(close_projects, False)
        props = [a for a in dir(self) if not a.startswith("__")]
        for a in props:
            self.__dict__.pop(a, None)

        self._desktop_class = None
        gc.collect()
        return True

    @pyaedt_function_handler()
    def generate_temp_project_directory(self, name: str) -> str | bool:
        """Generate a unique directory string to save a project to.

        This method creates a directory for storage of a project in the ``temp`` directory
        of the AEDT installation because this location is guaranteed to exist. If the ``name``
        parameter is defined, a subdirectory is added within the ``temp`` directory and a
        hash suffix is added to ensure that this directory is empty and has a unique name.

        Parameters
        ----------
        name : str
            Base name of the subdirectory to create in the ``temp`` directory.

        Returns
        -------
        str
            Base name of the created subdirectory.

        Examples
        --------
        >>> m3d = Maxwell3d()
        >>> proj_directory = m3d.generate_temp_project_directory("Example")

        """
        base_path = self.temp_directory

        if not isinstance(name, str):
            self.logger.error("Input argument 'subdir' must be a string")
            return False
        dir_name = generate_unique_name(name)
        project_dir = Path(base_path) / dir_name
        try:
            if not Path(project_dir).exists():
                Path(project_dir).mkdir()
            return project_dir
        except OSError:
            return False

    @pyaedt_function_handler()
    def load_project(
        self, file_name: str, design: str | None = None, close_active: bool = False, set_active: bool = False
    ) -> bool:
        """Open an AEDT project based on a project and optional design.

        Parameters
        ----------
        file_name : str
            Full path of the project to load.
        design : str, optional
            Design name. The default is ``None``.
        close_active : bool, optional
            Whether to close the active project. The default is ``False``.
        set_active : bool, optional
            Whether to save the active project. The default is ``False``.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oDesktop.OpenProject

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.load_project(r"C:\\temp\\project.aedt")

        """
        proj = self.odesktop.OpenProject(file_name)
        if close_active and self.oproject:
            self._close_edb()
            self.close_project(self.project_name, save=set_active)
        if proj:
            self._init_design(project_name=proj.GetName(), design_name=design)
            return True
        else:
            return False

    @pyaedt_function_handler()
    def _close_edb(self) -> None:
        if self.design_type == "HFSS 3D Layout Design":  # pragma: no cover
            if self.modeler and self.modeler._edb:
                self.modeler._edb.close()

    @pyaedt_function_handler()
    def create_dataset1d_design(
        self, name: str, x: list, y: list, x_unit: str = "", y_unit: str = "", sort: bool = True
    ) -> DataSet:
        """Create a design dataset.

        Parameters
        ----------
        name : str
            Name of the dataset (without a prefix for a project dataset).
        x : list
            List of X-axis values for the dataset.
        y : list
            List of Y-axis values for the dataset.
        x_unit : str, optional
            Units for the X axis. The default is ``""``.
        y_unit : str, optional
            Units for the Y axis. The default is ``""``.
        sort : bool, optional
            Sort dataset. The default is ``True``.

        Returns
        -------
        :class:`ansys.aedt.core.application.variables.DataSet`

        References
        ----------
        >>> oProject.AddDataset
        >>> oDesign.AddDataset

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.create_dataset1d_design("curve1", [0, 1, 2], [10, 20, 30], x_unit="GHz")

        """
        return self.create_dataset(name, x, y, is_project_dataset=False, x_unit=x_unit, y_unit=y_unit, sort=sort)

    @pyaedt_function_handler()
    def create_dataset1d_project(
        self, name: str, x: list, y: list, x_unit: str = "", y_unit: str = "", sort: bool = True
    ) -> DataSet:
        """Create a project dataset.

        Parameters
        ----------
        name : str
            Name of dataset (without a prefix for a project dataset).
        x : list
            List of X-axis values for the dataset.
        y : list
            List of Y-axis values for the dataset.
        x_unit : str, optional
            Units for the X axis. The default is ``""``.
        y_unit : str, optional
            Units for the Y axis. The default is ``""``.
        sort : bool, optional
            Sort dataset. The default is ``True``.

        Returns
        -------
        :class:`ansys.aedt.core.application.variables.DataSet`
            Dataset object when the dataset is created, ``False`` otherwise.

        References
        ----------
        >>> oProject.AddDataset
        >>> oDesign.AddDataset

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.create_dataset1d_project("curve1", [0, 1, 2], [10, 20, 30], x_unit="GHz")

        """
        return self.create_dataset(name, x, y, is_project_dataset=True, x_unit=x_unit, y_unit=y_unit, sort=sort)

    @pyaedt_function_handler()
    def create_dataset3d(
        self,
        name: str,
        x: list,
        y: list,
        z: list | None = None,
        v: list | None = None,
        x_unit: str = "",
        y_unit: str = "",
        z_unit: str = "",
        v_unit: str = "",
        is_project_dataset: bool = True,
        sort: bool = True,
    ) -> DataSet:
        """Create a 3D dataset.

        Parameters
        ----------
        name : str
            Name of the dataset (without a prefix for a project dataset).
        x : list
            List of X-axis values for the dataset.
        y : list
            List of Y-axis values for the dataset.
        z : list, optional
            List of Z-axis values for a 3D dataset only. The default is ``None``.
        v : list, optional
            List of V-axis values for a 3D dataset only. The default is ``None``.
        x_unit : str, optional
            Units for the X axis. The default is ``""``.
        y_unit : str, optional
            Units for the Y axis. The default is ``""``.
        z_unit : str, optional
            Units for the Z axis for a 3D dataset only. The default is ``""``.
        v_unit : str, optional
            Units for the V axis for a 3D dataset only. The default is ``""``.
        is_project_dataset : bool, optional
            Whether it is a project data set. The default is ``True``.
        sort : bool, optional
            Sort dataset. The default is ``True``.

        Returns
        -------
        :class:`ansys.aedt.core.application.variables.DataSet`
            Dataset object when the dataset is created, ``False`` otherwise.

        References
        ----------
        >>> oDesign.AddDataset

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.create_dataset3d("dataset3d", [0, 1], [0, 1], [0, 1], [1, 2], x_unit="mm")

        """
        if name[0] == "$":
            name = name[1:]
            is_project_dataset = True
        if self.design_type != "Maxwell 3D" and self.design_type != "Icepak":
            is_project_dataset = True

        return self.create_dataset(
            name=name,
            x=x,
            y=y,
            z=z,
            v=v,
            is_project_dataset=is_project_dataset,
            x_unit=x_unit,
            y_unit=y_unit,
            z_unit=z_unit,
            v_unit=v_unit,
            sort=sort,
        )

    @pyaedt_function_handler()
    def import_dataset1d(
        self,
        input_file: str | Path,
        name: str = None,
        is_project_dataset: bool = True,
        sort: bool = True,
    ) -> DataSet:
        """Import a 1D dataset.

        Parameters
        ----------
        input_file : str or :class:`pathlib.Path`
            Full path and name for the TAB file.
        name : str, optional
            Name of the dataset. The default is the file name.
        is_project_dataset : bool, optional
            Whether it is a project data set. The default is ``True``.
        sort : bool, optional
            Sort dataset. The default is ``True``.

        Returns
        -------
        :class:`ansys.aedt.core.application.variables.DataSet`

        References
        ----------
        >>> oProject.AddDataset
        >>> oDesign.AddDataset

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.import_dataset1d(r"C:\\temp\\dataset.csv")

        """
        in_file = Path(input_file)
        if in_file.is_file():
            with in_file.open(encoding="utf-8") as f:
                lines = f.read().splitlines()
            header = lines[0]
            points = lines[1:]

            header_list = header.split("\t")
            units = ["", ""]
            cont = 0
            for h in header_list:
                result = re.search(r"\[([A-Za-z0-9_]+)\]", h)
                if result:
                    units[cont] = result.group(1)
                cont += 1

            xlist = []
            ylist = []
            for item in points:
                xlist.append(float(item.split()[0]))
                ylist.append(float(item.split()[1]))

            if not name:
                name = input_file.stem

            if name[0] == "$":
                name = name[1:]
                is_project_dataset = True

            return self.create_dataset(
                name, xlist, ylist, is_project_dataset=is_project_dataset, x_unit=units[0], y_unit=units[1], sort=sort
            )
        else:
            raise FileNotFoundError(f"Input file '{in_file}' does not exist.")

    @pyaedt_function_handler()
    def import_dataset3d(
        self,
        input_file: str | Path,
        name: str = None,
        encoding: str = "utf-8-sig",
        is_project_dataset: bool = True,
        sort: bool = True,
    ) -> DataSet:
        """Import a 3D dataset.

        Parameters
        ----------
        input_file : str or :class:`pathlib.Path`
            Full path and name for the tab/csv/xlsx file.
        name : str, optional
            Name of the dataset. The default is the file name.
        encoding : str, optional
            File encoding to be provided for csv.
        is_project_dataset : bool, optional
            Whether it is a project data set. The default is ``True``.
        sort : bool, optional
            Sort dataset. The default is ``True``.

        Returns
        -------
        :class:`ansys.aedt.core.application.variables.DataSet`

        References
        ----------
        >>> oProject.AddDataset

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.import_dataset3d(r"C:\\temp\\dataset.tab")

        """
        path = Path(input_file)
        file_extension = path.suffix.lstrip(".").lower()

        xlist = []
        ylist = []
        zlist = []
        vlist = []

        # Only Maxwell and Icepak enable design datasets
        if not is_project_dataset and self.design_type not in ["Maxwell 3D", "Icepak"]:
            self.logger.warning("Only Maxwell and Icepak enable design datasets. Setting is_project_dataset=True")
            is_project_dataset = True

        if file_extension == "xlsx":
            self.logger.warning("You need pandas and openpyxl library installed for reading excel files")
            lines = read_xlsx(path)
            if list(lines):
                header = str([lines.columns[i] for i in range(len(lines.columns))])
                xlist = list((lines.iloc[:, 0]).array)
                ylist = list((lines.iloc[:, 1]).array)
                zlist = list((lines.iloc[:, 2]).array)
                vlist = list((lines.iloc[:, 3]).array)
            else:
                self.logger.error("Pandas is not installed. Either install pandas or save the file as .csv or .tab.")
                return False

        elif file_extension == "csv":
            lines = read_csv(path, encoding)
            header = " ".join(lines[0])
            for row in lines[1:]:
                xlist.append(float(row[0]))
                ylist.append(float(row[1]))
                zlist.append(float(row[2]))
                vlist.append(float(row[3]))

        elif file_extension == "tab":
            lines = read_tab(path)
            header = lines[0]
            for item in lines[1:]:
                cols = item.split()
                xlist.append(float(cols[0]))
                ylist.append(float(cols[1]))
                zlist.append(float(cols[2]))
                vlist.append(float(cols[3]))

        header_list = header.split()
        units = ["", "", "", ""]
        cont = 0
        for h in header_list:
            result = re.search(r"\[([A-Za-z0-9_]+)\]", h)
            if result:
                units[cont] = result.group(1)
            cont += 1

        if not name:
            name = path.stem

        if not is_project_dataset and name.startswith("$"):
            name = name.removeprefix("$")
            self.logger.warning("Design dataset names don't have the $ prefix. Removing $ from dataset name. ")

        if name.startswith("$"):
            name = name.removeprefix("$")
            is_project_dataset = True

        return self.create_dataset(
            name,
            xlist,
            ylist,
            zlist,
            vlist,
            is_project_dataset=is_project_dataset,
            x_unit=units[0],
            y_unit=units[1],
            z_unit=units[2],
            v_unit=units[3],
            sort=sort,
        )

    @pyaedt_function_handler()
    def create_dataset(
        self,
        name: str,
        x: list,
        y: list,
        z: list = None,
        v: list = None,
        is_project_dataset: bool = True,
        x_unit: str = "",
        y_unit: str = "",
        z_unit: str = "",
        v_unit: str = "",
        sort: bool = True,
    ) -> DataSet | bool:
        """Create a dataset.

        Parameters
        ----------
        name : str
            Name of the dataset (without a prefix for a project dataset).
        x : list
            List of X-axis values for the dataset.
        y : list
            List of Y-axis values for the dataset.
        z : list, optional
            List of Z-axis values for a 3D dataset only. The default is ``None``.
        v : list, optional
            List of V-axis values for a 3D dataset only. The default is ``None``.
        is_project_dataset : bool, optional
            Whether it is a project data set. The default is ``True``.
        x_unit : str, optional
            Units for the X axis. The default is ``""``.
        y_unit : str, optional
            Units for the Y axis. The default is ``""``.
        z_unit : str, optional
            Units for the Z axis for a 3D dataset only. The default is ``""``.
        v_unit : str, optional
            Units for the V axis for a 3D dataset only. The default is ``""``.
        sort : bool, optional
            Sort dataset. The default is ``True``.

        Returns
        -------
        :class:`ansys.aedt.core.application.variables.DataSet`
            Dataset object when the dataset is created, ``False`` otherwise.

        References
        ----------
        >>> oProject.AddDataset
        >>> oDesign.AddDataset

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.create_dataset("curve1", [0, 1], [10, 20], x_unit="GHz")

        """
        if not self.dataset_exists(name, is_project_dataset):
            if is_project_dataset:
                name = "$" + name
            ds = DataSet(self, name, x, y, z, v, x_unit, y_unit, z_unit, v_unit, sort)
        else:
            self.logger.warning("Dataset %s already exists", name)
            return False
        ds.create()
        if is_project_dataset:
            self.project_datasets[name] = ds
        else:
            self.design_datasets[name] = ds
        self.logger.info("Dataset %s created successfully.", name)
        return ds

    @pyaedt_function_handler()
    def dataset_exists(self, name: str, is_project_dataset: bool = True) -> bool:
        """Check if a dataset exists.

        Parameters
        ----------
        name : str
            Name of the dataset (without a prefix for a project dataset).
        is_project_dataset : bool, optional
            Whether it is a project data set. The default is ``True``.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.


        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.dataset_exists("curve1")

        """
        if is_project_dataset and "$" + name in self.project_datasets:
            self.logger.info("Dataset %s$ exists.", name)
            return True
        elif not is_project_dataset and name in self.design_datasets:
            self.logger.info("Dataset %s exists.", name)
            return True
        self.logger.info("Dataset %s doesn't exist.", name)
        return False

    @pyaedt_function_handler()
    def change_design_settings(self, settings: dict) -> bool:
        """Set Design Settings.

        Parameters
        ----------
        settings : dict
            Dictionary of settings with value to apply.

        Returns
        -------
        bool

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.change_design_settings({"Perform Minimal validation": True})

        """
        arg = ["NAME:Design Settings Data"]
        for key, value in settings.items():
            if "SkewSliceTable" not in key:
                arg.append(key + ":=")
                arg.append(value)
            else:
                arg_skew = [key]
                if isinstance(value, list):
                    for v in value:
                        arg_skew.append(v)
                arg.append(arg_skew)
        self.odesign.SetDesignSettings(arg)
        return True

    @pyaedt_function_handler()
    def change_automatically_use_causal_materials(self, lossy_dielectric: bool = True) -> bool:
        """Enable or disable the automatic use of causal materials for lossy dielectrics.

        Parameters
        ----------
        lossy_dielectric : bool, optional
            Whether to enable causal materials.
            The default is ``True``.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oDesign.SetDesignSettings

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.change_automatically_use_causal_materials()

        """
        if lossy_dielectric:
            self.logger.info("Enabling Automatic use of causal materials")
        else:
            self.logger.info("Disabling Automatic use of causal materials")
        return self.change_design_settings({"Calculate Lossy Dielectrics": lossy_dielectric})

    @pyaedt_function_handler()
    def change_material_override(self, material_override: bool = True) -> bool:
        """Enable or disable the material override in the project.

        Parameters
        ----------
        material_override : bool, optional
            Whether to enable the material override.
            The default is ``True``.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oDesign.SetDesignSettings

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.change_material_override()

        """
        if material_override:
            self.logger.info("Enabling Material Override")
        else:
            self.logger.info("Disabling Material Override")
        return self.change_design_settings({"Allow Material Override": material_override})

    @pyaedt_function_handler()
    def change_validation_settings(
        self, entity_check_level: str = "Strict", ignore_unclassified: bool = False, skip_intersections: bool = False
    ):
        """Update the validation design settings.

        Parameters
        ----------
        entity_check_level : str, optional
            Entity check level. The default is ``"Strict"``.
            Options are ``"Strict"``, ``"Basic"``, ``"Warning Only"``, ``"None"``.
        ignore_unclassified : bool, optional
            Whether to ignore unclassified elements. The default is ``False``.
        skip_intersections : bool, optional
            Whether to skip intersections. The default is ``False``.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oDesign.SetDesignSettings

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.change_validation_settings(entity_check_level="Strict", ignore_unclassified=True)

        """
        self.logger.info("Changing the validation design settings")
        self.odesign.SetDesignSettings(
            ["NAME:Design Settings Data"],
            [
                "NAME:Model Validation Settings",
                "EntityCheckLevel:=",
                entity_check_level,
                "IgnoreUnclassifiedObjects:=",
                ignore_unclassified,
                "SkipIntersectionChecks:=",
                skip_intersections,
            ],
        )
        return True

    @pyaedt_function_handler()
    def clean_proj_folder(self, directory: str | Path = None, name: str = None) -> bool:
        """Delete a project folder.

        Parameters
        ----------
        directory : str or :class:`pathlib.Path`, optional
            Name of the directory. The default is ``None``, in which case the active project is
            deleted from the ``aedtresults`` directory.
        name : str, optional
            Name of the project. The default is ``None``, in which case the data for the
            active project is deleted.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.


        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.clean_proj_folder()

        """
        if name is None:
            name = self.project_name
        if directory is None:
            directory = self.results_directory
        self.logger.info("Cleanup folder %s from project %s", directory, name)

        input_dir_path = Path(directory)
        if input_dir_path.exists():
            shutil.rmtree(input_dir_path, True)
            if not input_dir_path.exists():
                input_dir_path.mkdir()
        self.logger.info("Project Directory cleaned")
        return True

    @pyaedt_function_handler()
    def copy_project(self, destination: str, name: str) -> bool:
        """Copy the project to another destination.

        .. note::
           This method saves the project before copying it.

        Parameters
        ----------
        destination : str
            Path to save a copy of the project to.
        name : str
            Name to give the project in the new destination.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oProject.SaveAs

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.copy_project(r"C:\\temp", "BackupProject")

        """
        self.logger.info("Copy AEDT Project ")
        self.oproject.Save()
        self.oproject.SaveAs(str(Path(destination) / (name + ".aedt")), True)
        return True

    @pyaedt_function_handler()
    def create_new_project(self, name: str) -> bool:
        """Create a project within AEDT.

        Parameters
        ----------
        name :
            Name of the project.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oDesktop.NewProject

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.create_new_project("MyProject")

        """
        self.logger.info("Creating new Project ")
        prj = self.odesktop.NewProject(name)
        prj_name = prj.GetName()
        self.oproject = prj_name
        self.odesign = None
        return True

    @pyaedt_function_handler()
    def close_project(self, name: str = None, save: bool = True) -> bool:
        """Close an AEDT project.

        Parameters
        ----------
        name : str, optional
            Name of the project. The default is ``None``, in which case the
            active project is closed.
        save : bool, optional
            Whether to save the project before closing it. The default is
            ``True``.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oDesktop.CloseProject

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.close_project(save=True)

        """
        legacy_name = self.project_name
        if name and name not in self.desktop_class.project_list:
            self.logger.warning("Project named '%s' was not found.", name)
            return False
        if not name:
            name = self.project_name
            if self.design_type == "HFSS 3D Layout Design":
                self._close_edb()

        self.logger.info(f"Closing the AEDT Project {name}")
        oproj = self.desktop_class.active_project(name)

        proj_path = oproj.GetPath()
        if not name:
            name = oproj.GetName()

        proj_file = Path(proj_path) / (name + ".aedt")
        if save:
            oproj.Save()
        if name == legacy_name:
            self._global_logger.remove_file_logger(name)
            self._logger = self._global_logger
        if name == legacy_name:
            self._init_variables()
            self._oproject = None
            self._odesign = None
            self.logger.odesign = None
            self.logger.oproject = None
            self.design_solutions._odesign = None
            AedtObjects.__init__(self, self._desktop_class, is_inherithed=True)
            self.odesktop.CloseProject(name)

        else:
            self.odesktop.CloseProject(name)
            self.desktop_class.active_project(legacy_name)

        i = 0
        timeout = 10
        while True:
            if not (Path(proj_path) / (name + ".aedt.lock")).exists():
                self.logger.info(f"Project {name} closed correctly")
                break
            elif i > timeout:
                self.logger.warning("Lock File still exists.")
                break
            else:
                i += 0.2
                time.sleep(0.2)

        if proj_file and str(Path(proj_file)) in inner_project_settings.properties:
            del inner_project_settings.properties[str(Path(proj_file))]
        return True

    @pyaedt_function_handler()
    def delete_design(self, name: str = None, fallback_design: str = None) -> bool:
        """Delete a design from the current project.

        .. warning::
           This method does not work from the toolkit.

        Parameters
        ----------
        name : str, optional
            Name of the design. The default is ``None``, in which case
            the active design is deleted.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oProject.DeleteDesign

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.delete_design("HFSSDesign1")

        """
        if not name:
            name = self.design_name
        self.oproject.DeleteDesign(name)
        if name != self.design_name:
            return True
        if fallback_design and (
            fallback_design in [x for i in list(self._oproject.GetDesigns()) for x in (i.GetName(), i.GetName()[2:])]
        ):
            try:
                self.set_active_design(fallback_design)
            except Exception:
                if is_windows:
                    self._init_variables()
                self._odesign = None
                self.logger.odesign = None
                self.design_solutions._odesign = None
                AedtObjects.__init__(self, self._desktop_class, project=self.oproject, is_inherithed=True)
                return False
        else:
            if is_windows:
                self._init_variables()
            self._odesign = None
            self.logger.odesign = None
            self.design_solutions._odesign = None
            AedtObjects.__init__(self, self._desktop_class, project=self.oproject, is_inherithed=True)
        return True

    @pyaedt_function_handler()
    def delete_separator(self, name: str) -> bool:
        """Delete a separator from either the active project or a design.

        Parameters
        ----------
        name : str
            Name of the separator.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oProject.ChangeProperty
        >>> oDesign.ChangeProperty

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.delete_separator("$MySeparator")

        """
        return self._variable_manager.delete_separator(name)

    @pyaedt_function_handler()
    def delete_variable(self, name: str) -> bool:
        """Delete a variable.

        Parameters
        ----------
        name :
            Name of the variable.

        References
        ----------
        >>> oProject.ChangeProperty
        >>> oDesign.ChangeProperty

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.delete_variable("width")

        """
        return self.variable_manager.delete_variable(name)

    @pyaedt_function_handler()
    def delete_unused_variables(self) -> bool:
        """Delete design and project unused variables.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.delete_unused_variables()

        """
        return self.variable_manager.delete_unused_variables()

    @pyaedt_function_handler()
    def insert_design(self, name: str = None, solution_type: str = None) -> str:
        """Add a design of a specified type.

        The default design type is taken from the derived application class.

        Parameters
        ----------
        name : str, optional
            Name of the design. The default is ``None``, in which case the
            default design name is ``<Design-Type>Design<_index>``. If the
            given or default design name is in use, then an underscore and
            index is added to ensure that the design name is unique.
            The inserted object is assigned to the ``Design`` object.
        solution_type : str, optional
            Solution type to apply to the design. The default is
            ``None``, in which case the default type is applied.

        Returns
        -------
        str
            Name of the design.

        References
        ----------
        >>> oProject.InsertDesign

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.insert_design(name="HFSSDesign1")

        """
        self._close_edb()
        return self._init_design(
            project_name=self.project_name if self.project_name else generate_unique_name("Project"),
            design_name=name,
            solution_type=solution_type if solution_type else self.solution_type,
        )

    def _insert_design(self, design_type, design_name=None):
        design_type = str(design_type)
        if design_type not in self.design_solutions.design_types:
            raise ValueError(f"Design type of insert '{design_type}' is invalid.")

        # self.save_project() ## Commented because it saves a Projectxxx.aedt when launched on an empty Desktop
        unique_design_name = self._generate_unique_design_name(design_name)

        if design_type == DesignType.RMXPRT.NAME:
            new_design = self._oproject.InsertDesign("RMxprt", unique_design_name, "Inner-Rotor Induction Machine", "")
        elif design_type == DesignType.MODELCREATION.NAME:
            new_design = self._oproject.InsertDesign(
                "RMxprt", unique_design_name, "Model Creation Inner-Rotor Induction Machine", ""
            )
        elif design_type == DesignType.ICEPAK.NAME:
            new_design = self._oproject.InsertDesign("Icepak", unique_design_name, "SteadyState TemperatureAndFlow", "")
        elif design_type == DesignType.CIRCUIT.NAME:
            new_design = self._oproject.InsertDesign(design_type, unique_design_name, "None", "")
        else:
            if design_type == DesignType.HFSS.NAME and self._aedt_version < "2021.2":
                new_design = self._oproject.InsertDesign(design_type, unique_design_name, "DrivenModal", "")
            elif design_type == DesignType.HFSS.NAME and self._aedt_version < "2024.1":
                new_design = self._oproject.InsertDesign(design_type, unique_design_name, "HFSS Modal Network", "")
            else:
                new_design = self._oproject.InsertDesign(
                    design_type, unique_design_name, self.default_solution_type, ""
                )
        if not is_windows and settings.aedt_version and self.design_type == DesignType.CIRCUIT.NAME:
            time.sleep(1)
            self.desktop_class.close_windows()
        if new_design is None:  # pragma: no cover
            new_design = self.desktop_class.active_design(self.oproject, unique_design_name, self.design_type)
            if new_design is None:
                self.logger.error("Failed to create design.")
                return
        self.logger.info("Added design '%s' of type %s.", unique_design_name, design_type)
        name = new_design.GetName()
        self._odesign = new_design
        return name

    @pyaedt_function_handler()
    def _generate_unique_design_name(self, design_name):
        """Generate an unique design name.

        Parameters
        ----------
        design_name : str
            Name of the design.


        Returns
        -------
        str
            Name of the design.

        """
        design_index = 0
        suffix = ""
        if not design_name:
            char_set = string.ascii_uppercase + string.digits
            name = "".join(secrets.choice(char_set) for _ in range(3))
            design_name = str(self._design_type) + "_" + name
        while design_name in self.design_list:
            if design_index:
                design_name = design_name[0 : -len(suffix)]
            design_index += 1
            suffix = "_" + str(design_index)
            design_name += suffix
        return design_name

    @pyaedt_function_handler()
    def _generate_unique_project_name(self):
        """Generate an unique project name.

        Returns
        -------
        str
            Unique project name in the form ``"Project_<unique_name>.aedt".

        """
        char_set = string.ascii_uppercase + string.digits
        name = "".join(secrets.choice(char_set) for _ in range(3))
        proj_name = "Project_" + name + ".aedt"
        return proj_name

    @pyaedt_function_handler()
    def rename_design(self, name: str, save: bool = True) -> bool:
        """Rename the active design.

        Parameters
        ----------
        name : str
            New name of the design.
        save : bool, optional
            Save project after the duplication is completed. If ``False``, pyaedt objects like boundaries will not be
            available.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oDesign.RenameDesignInstance

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.rename_design("HFSSDesignRenamed")

        """
        self._odesign.RenameDesignInstance(self.design_name, name)
        self._design_name = None
        if save:
            self.oproject.Save()
            self._project_dictionary = None
        return True

    @pyaedt_function_handler()
    def copy_design_from(
        self, project: Path | str, design: str, save_project: bool = True, set_active_design: bool = True
    ) -> str:
        """Copy a design from a project into the active project.

        Parameters
        ----------
        project : pathlib.Path or str
            Full path and name for the project containing the design to copy.
            The active design is maintained.
        design : str
            Name of the design to copy into the active design. If a design with this
            name is already present in the destination project, AEDT automatically
            changes the name.
        save_project : bool, optional
            Save the project after the design has been copied. Default value is `True`.
        set_active_design : bool, optional
            Set the design active after it has been copied. Default value is `True`.

        Returns
        -------
        str
           Name of the copied design name when successful or ``None`` when failed.
           Failure is generally a result of the name specified for ``design_name``
           not existing in the project specified for ``project_fullname``.

        References
        ----------
        >>> oProject.CopyDesign
        >>> oProject.Paste

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.copy_design_from(r"C:\\temp\\source_project.aedt", "HFSSDesign1")

        """
        self.save_project()
        project = Path(project)
        # open the origin project
        if project.exists():
            proj_from = self.odesktop.OpenProject(str(project))
            proj_from_name = proj_from.GetName()
        else:
            return None
        # check if the requested design exists in the origin project
        if design not in [x for i in list(proj_from.GetDesigns()) for x in (i.GetName(), i.GetName()[2:])]:
            return None
        # copy the source design
        proj_from.CopyDesign(design)
        # paste in the destination project and get the name
        self._oproject.Paste()
        self._oproject.SetActiveDesign(design)
        new_designname = self.desktop_class.active_design(self._oproject, design_type=self.design_type).GetName()
        if (
            self.desktop_class.active_design(self._oproject, design_type=self.design_type).GetDesignType()
            == "HFSS 3D Layout Design"
        ):
            new_designname = new_designname[2:]  # name is returned as '2;EMDesign3'
        # close the source project
        self.odesktop.CloseProject(proj_from_name)
        if save_project:
            self.save_project()
        if set_active_design:
            self._close_edb()
            self._init_design(project_name=self.project_name, design_name=new_designname)
            self.set_active_design(new_designname)
        # return the pasted design name
        return new_designname

    @pyaedt_function_handler()
    def duplicate_design(self, name: str, save_after_duplicate: bool = True) -> bool:
        """Copy a design to a new name.

        The new name consists of the original
        design name plus a suffix of ``MMode`` and a running index
        as necessary to allow for multiple calls.

        Parameters
        ----------
        name : str
            Name of the design to copy.
        save_after_duplicate : bool, optional
            Save project after the duplication is completed. If ``False``, pyaedt objects like boundaries will not be
            available.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oProject.CopyDesign
        >>> oProject.Paste

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.duplicate_design("HFSSDesignCopy")

        """
        active_design = self.design_name
        design_list = self.design_list
        self._oproject.CopyDesign(active_design)
        self._oproject.Paste()
        newname = name
        ind = 1
        while newname in self.design_list:
            newname = name + "_" + str(ind)
            ind += 1
        actual_name = [i for i in self.design_list if i not in design_list]
        self.odesign = actual_name[0]
        self.design_name = newname
        self._close_edb()
        AedtObjects.__init__(self, self._desktop_class, self.oproject, self.odesign, is_inherithed=True)
        if save_after_duplicate:
            self.oproject.Save()
            self._project_dictionary = None
        return True

    @pyaedt_function_handler()
    def export_design_preview_to_jpg(self, output_file: str | Path) -> bool:
        """Export design preview image to a JPG file.

        Parameters
        ----------
        output_file : str
            Full path and name for the JPG file.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.export_design_preview_to_jpg(r"C:\\temp\\preview.jpg")

        """
        design_info = self.project_properties["ProjectPreview"]["DesignInfo"]
        if not isinstance(design_info, dict):
            # there are multiple designs, find the right one
            # is self.design_name guaranteed to be there?
            design_info = [design for design in design_info if design["DesignName"] == self.design_name][0]
        image_data_str = design_info["Image64"]
        with open_file(output_file, "wb") as f:
            if sys.version_info.major == 2:
                bytestring = bytes(image_data_str).decode("base64")
            else:
                bytestring = base64.decodebytes(image_data_str.encode("ascii"))
            f.write(bytestring)
        return True

    @pyaedt_function_handler()
    def export_variables_to_csv(
        self,
        output_file: str | Path,
        export_project_variables: bool = True,
        export_design_properties: bool = True,
    ) -> bool:
        """Export design properties, project variables, or both to a CSV file.

        Parameters
        ----------
        output_file : str or :class:`pathlib.Path`
            Full path and name for the CSV file.
        export_project_variables : bool, optional
            Whether to export project variables. The default is ``True``.
        export_design_properties : bool, optional
            Whether to export design properties. The default is ``True``.


        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oProject.GetProperties
        >>> oDesign.GetProperties
        >>> oProject.GetVariableValue
        >>> oDesign.GetVariableValue

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.export_variables_to_csv(r"C:\\temp\\variables.csv")

        """
        output_file = Path(output_file)
        varnames = []
        desnames = []
        if export_project_variables:
            varnames = self.oproject.GetProperties("ProjectVariableTab", "ProjectVariables")
        if export_design_properties:
            desnames = self.odesign.GetProperties("LocalVariableTab", "LocalVariables")
            if self.design_type in ["HFSS 3D Layout Design", "Circuit Design"]:
                desnames.extend(self.odesign.GetProperties("DefinitionParameterTab", "LocalVariables"))
        list_full = [["Name", "Value"]]
        for el in varnames:
            value = self.oproject.GetVariableValue(el)
            list_full.append([el, value])
        for el in desnames:
            value = self.odesign.GetVariableValue(el)
            list_full.append([el, value])
        return write_csv(str(output_file), list_full)

    @pyaedt_function_handler()
    def read_design_data(self, input_file: str | Path | None = None) -> dict | list | None:
        """Read back the design data as a dictionary.

        Parameters
        ----------
        input_file : str or :class:`pathlib.Path`
            Full path and name for the .json file containing the design data.

        Returns
        -------
        dict
            Dictionary of design data.

        Examples
        --------
        After generating design data and storing it as .json file, retrieve it as a dictionary.

        >>> from ansys.aedt.core import Maxwell2d
        >>> m2d = Maxwell2d(solution_type="Transient")
        >>> m2d["width"] = "10mm"
        >>> m2d["height"] = "15mm"
        >>> m2d.modeler.create_rectangle(origin=[0, 0, 0], sizes=["width", "height"])
        >>> m2d.generate_design_data()
        >>> data = m2d.read_design_data()
        >>> m2d.release_desktop(True, True)

        """
        if not input_file:
            input_file = Path(self.working_directory) / "design_data.json"
            if not input_file.is_file():
                return None
        return read_configuration_file(input_file)

    @pyaedt_function_handler()
    def save_project(self, file_name: str | Path = None, overwrite: bool = True, refresh_ids: bool = False) -> bool:
        """Save the project and add a message.

        Parameters
        ----------
        file_name : str or pathlib.Path, optional
            Full path and project name. The default is ````None``.
        overwrite : bool, optional
            Whether to overwrite the existing project. The default is ``True``.
        refresh_ids : bool, optional
            Whether to refresh object IDs after saving the project.
            The default is ``False``.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oProject.Save
        >>> oProject.SaveAs

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.save_project(r"C:\\temp\\project_copy.aedt")

        """
        if file_name:
            file_parent_dir = Path(file_name).parent.resolve()
            if settings.remote_rpc_session and not settings.remote_rpc_session.filemanager.pathexists(
                str(file_parent_dir)
            ):
                settings.remote_rpc_session.filemanager.makedirs(str(file_parent_dir))
            elif not settings.remote_rpc_session and not file_parent_dir.is_dir():
                file_parent_dir.mkdir(parents=True, exist_ok=True)
            self.oproject.SaveAs(str(file_name), overwrite)
            self._add_handler()
        else:
            self.oproject.Save()
        if refresh_ids:
            self.modeler.refresh_all_ids()
            self.modeler._refresh_all_ids_wrapper()
        self._project_name = None
        self._project_path = None
        msg_text = f"Project {self.project_name} Saved correctly"
        self.logger.info(msg_text)
        return True

    @pyaedt_function_handler()
    def archive_project(
        self,
        project_path: str | Path = None,
        include_external_files: bool = True,
        include_results_file: bool = True,
        additional_files: list = None,
        notes: str = "",
    ) -> bool:
        """Archive the AEDT project and add a message.

        Parameters
        ----------
        project_path : str, optional
            Full path and project name. The default is ``None``.
        include_external_files : bool, optional
            Whether to include external files in the archive. The default is ``True``.
        include_results_file : bool, optional
            Whether to include simulation results files in the archive. The default is ``True``.
        additional_files : list, optional
            List of additional files to add to the archive.
            The default is ``None`` in which case an empty list is set.
        notes : str, optional
            Simulation notes to add to the archive. The default is ``""``.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oProject.Save
        >>> oProject.SaveProjectArchive

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.archive_project(r"C:\\temp\\project_archive.aedtz")

        """
        additional_files = [] if additional_files is None else additional_files
        msg_text = f"Saving {self.project_name} Project"
        self.logger.info(msg_text)
        if not project_path:
            project_path = Path(self.project_path) / (self.project_name + ".aedtz")
        self.oproject.Save()
        self.oproject.SaveProjectArchive(
            str(project_path), include_external_files, include_results_file, additional_files, notes
        )
        return True

    @pyaedt_function_handler()
    def delete_project(self, name: str) -> bool:
        """Delete a project.

        Parameters
        ----------
        name : str
            Name of the project.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oDesktop.DeleteProject

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.delete_project("MyProject")

        """
        if self.project_name == name:
            raise ValueError("You cannot delete the active project.")
        self.odesktop.DeleteProject(name)
        return True

    @pyaedt_function_handler()
    def set_active_design(self, name: str) -> bool:
        """Change the active design to another design.

        Parameters
        ----------
        name :
            Name of the design to make active.

        References
        ----------
        >>> oProject.SetActiveDesign

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.set_active_design("HFSSDesign1")

        """
        self._close_edb()
        self._init_design(project_name=self.project_name, design_name=name)
        return True

    @pyaedt_function_handler()
    def validate_simple(self, log_file: str | Path = None) -> int:
        """Validate a design.

        Parameters
        ----------
        log_file : str or :class:`pathlib.Path`, optional
            Name of the log file to save validation information to.
            The default is ``None``.

        Returns
        -------
        int
            ``1`` when successful, ``0`` when failed.

        References
        ----------
        >>> oDesign.ValidateDesign

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.validate_simple()

        """
        if log_file:
            return self._odesign.ValidateDesign(str(log_file))
        else:
            return self._odesign.ValidateDesign()

    @pyaedt_function_handler()
    def get_evaluated_value(self, name: str, units: str = None) -> float:
        """Retrieve the evaluated value of a design property or project variable in SI units if no unit is provided.

        Parameters
        ----------
        name : str
            Name of the design property or project variable.
        units : str, optional
            Name of the unit to use for rescaling. The default is ``None``,
            in which case SI units are applied by default.

        Returns
        -------
        float
            Evaluated value of the design property or project variable in SI units.

        References
        ----------
        >>> oDesign.GetNominalVariation
        >>> oDesign.GetVariationVariableValue

        Examples
        --------
        >>> M3D = Maxwell3d()
        >>> M3D["p1"] = "10mm"
        >>> M3D["p2"] = "20mm"
        >>> M3D["p3"] = "P1 * p2"
        >>> eval_p3 = M3D.get_evaluated_value("p3")

        """
        val = None
        var_obj = None
        if "$" in name:
            app = self._oproject
            var_obj = self.get_oo_object(app, f"Variables/{name}")

        else:
            app = self._odesign
            if self.design_type in ["Circuit Design", "Twin Builder", "HFSS 3D Layout Design"]:
                if name in self.get_oo_name(app, f"Instance:{self._odesign.GetName()}"):
                    var_obj = self.get_oo_object(app, f"Instance:{self._odesign.GetName()}/{name}")
                elif name in self.get_oo_name(app, "Variables"):
                    var_obj = self.get_oo_object(app, f"Variables/{name}")
                elif name in self.get_oo_object(app, "DefinitionParameters").GetPropNames():
                    val = self.get_oo_object(app, "DefinitionParameters").GetPropSIValue(name)
            elif self.design_type in ["Maxwell Circuit"]:
                return None
            else:
                var_obj = self.get_oo_object(app, f"Variables/{name}")
        if var_obj:
            val = var_obj.GetPropValue("SIValue")
        elif not val:
            try:
                variation_string = self._odesign.GetNominalVariation()
                val = self._odesign.GetVariationVariableValue(variation_string, name)  # pragma: no cover
            except Exception:
                val_units = app.GetVariableValue(name)
                val, original_units = decompose_variable_value(val_units)
                try:
                    if original_units:
                        scale = AEDT_UNITS[unit_system(original_units)][original_units]
                        if isinstance(scale, tuple):  # pragma: no cover
                            val = scale[0](val, True)
                        else:
                            val = val * scale
                except (ValueError, KeyError, TypeError, AttributeError):  # pragma: no cover
                    return val_units
        try:
            if units:
                scale = AEDT_UNITS[unit_system(units)][units]
                if isinstance(scale, tuple):  # pragma: no cover
                    return scale[0](val, True)
                else:
                    return val / scale
            return float(val)
        except (ValueError, KeyError, TypeError, AttributeError):  # pragma: no cover
            return val

    @pyaedt_function_handler()
    def evaluate_expression(self, expression: str) -> float | str | None:
        """Evaluate a valid string expression and return the numerical value in SI units.

        This method evaluates mathematical expressions containing design variables, project variables,
        units, and mathematical operations. It handles various expression types including:
        - Simple numeric values, for example ``"42"``.
        - Values with units, for example ``"10mm"``.
        - Mathematical expressions, for example ``"34mm*sqrt(2)"`` or ``"pi/2"``.
        - Variable references, for example ``"$var1"``.
        - PWL (Piecewise Linear) dataset references.
        - Combined expressions, for example ``"$G1*p2/34"``.

        Parameters
        ----------
        expression : str
            A valid string expression for a design property or project variable.

        Returns
        -------
        float or str or None
            Evaluated value for the string expression in SI units.
            - Returns ``float`` for successfully evaluated numeric expressions
            - Returns ``str`` for PWL dataset references or invalid expressions
            - Returns ``None`` if evaluation fails completely

        Notes
        -----
        The method attempts multiple strategies to evaluate the expression:

        * Direct variable lookup if the expression is a variable name.
        * Check for PWL dataset references.
        * Try direct numeric conversion.
        * Create a temporary internal variable to leverage AEDT's expression evaluator.

        For expressions containing project variables (prefixed with ``$``), AEDT restrictions apply.
        Project variables cannot reference design variables.

        The method uses an internal variable named ``"pyaedt_evaluator"`` for complex evaluations.
        All results are returned in SI units regardless of the input unit system.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> hfss = Hfss()
        >>> hfss["width"] = "10mm"
        >>> hfss["height"] = "20mm"
        >>> # Evaluate simple numeric value
        >>> result = hfss.evaluate_expression("42")  # Returns 42.0
        >>> # Evaluate value with units
        >>> result = hfss.evaluate_expression("10mm")  # Returns 0.01 (in meters)
        >>> # Evaluate expression with variables
        >>> result = hfss.evaluate_expression("width*height")  # Returns 0.0002 (in m^2)
        >>> # Evaluate mathematical expression
        >>> result = hfss.evaluate_expression("sqrt(width^2 + height^2)")

        """
        # Fast path: plain numeric values cannot be variable names, so skip the variable lookup.
        if isinstance(expression, (int, float)) and not isinstance(expression, bool):
            return float(expression)
        if isinstance(expression, str) and expression[:1] and not (expression[0].isalpha() or expression[0] in "$_"):
            try:
                return float(expression)
            except ValueError:
                pass

        # Strategy 1: Direct variable lookup
        # If the expression is exactly a variable name, return its SI value directly
        variables = self._variable_manager.variables
        if expression in variables:
            return variables[expression].si_value

        # Strategy 2: Check for PWL (Piecewise Linear) dataset references
        # PWL expressions reference datasets and should be returned as-is
        elif "pwl" in str(expression):
            for ds in self.project_datasets:
                if ds in expression:
                    return expression
            for ds in self.design_datasets:
                if ds in expression:
                    return expression

        # Strategy 3: Try direct numeric conversion
        # If the expression is a simple number, convert and return it
        try:
            return float(expression)
        except ValueError:
            pass

        # Strategy 4: Use AEDT's internal expression evaluator
        # Create a temporary internal variable with the expression and retrieve its evaluated value
        try:
            # Determine variable type based on expression content
            # Project variables (with $) require special handling
            variable_name = "$pyaedt_evaluator" if "$" in expression else "pyaedt_evaluator"

            try:
                # Attempt to create the internal evaluator variable
                result = self._variable_manager.set_variable(
                    variable_name, expression=expression, read_only=True, hidden=True, description="Internal_Evaluator"
                )

                if not result and "$" in expression:
                    # AEDT restriction: Project variables cannot contain design variables
                    # Fallback to design variable if project variable creation fails
                    self.logger.debug("Project variable creation failed. Attempting with design variable as fallback.")
                    variable_name = "pyaedt_evaluator"
                    result = self._variable_manager.set_variable(
                        variable_name,
                        expression=expression,
                        read_only=True,
                        hidden=True,
                        description="Internal_Evaluator",
                    )

                if result:
                    # Successfully created the variable, extract its evaluated SI value
                    eval_value = self._variable_manager.variables[variable_name].si_value
                    return eval_value
                else:  # pragma: no cover
                    raise AEDTRuntimeError(
                        f"Failed to create internal evaluator variable with expression: {expression}"
                    )

            except GrpcApiError as e:
                # If an exception happened during variable creation,
                # check if it was due to using a project variable with design variable references
                if "$" in expression and not settings.release_on_exception:
                    # Retry with design variable if project variable failed
                    self.logger.debug(f"Retrying with design variable. Original error: {str(e)}")
                    variable_name = "pyaedt_evaluator"
                    result = self._variable_manager.set_variable(
                        variable_name,
                        expression=expression,
                        read_only=True,
                        hidden=True,
                        description="Internal_Evaluator",
                    )
                    if result:
                        eval_value = self._variable_manager.variables[variable_name].si_value
                        return eval_value
                    raise AEDTRuntimeError(
                        f"Failed to create internal evaluator variable with expression: {expression}"
                    ) from e
                else:  # pragma: no cover
                    raise

        except Exception as e:  # pragma: no cover
            # Final fallback: log warning and return the original expression
            self.logger.warning(
                f"Unable to evaluate expression '{expression}'. Error: {str(e)}. Returning expression as-is."
            )
            return expression

    @pyaedt_function_handler()
    def design_variation(self, variation: str = None) -> str:
        """Generate a string to specify a desired variation.

        This method converts an input string defining a desired solution variation into a valid
        string taking into account all existing design properties and project variables, including
        dependent (non-sweep) properties.

        This is needed because the standard method COM function ``GetVariationVariableValue``
        does not work for obtaining values of dependent (non-sweep) variables.
        Using the object-oriented scripting model, which is a beta feature, could make this redundant in
        future releases.

        Parameters
        ----------
        variation : str, optional
            Variation string. For example, ``"p1=1mm"`` or ``"p2=3mm"``.

        Returns
        -------
        str
            String specifying the desired variation.

        References
        ----------
        >>> oDesign.GetNominalVariation

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.design_variation("width=10mm")

        """
        nominal = self._odesign.GetNominalVariation()
        if variation:
            # decompose the nominal variation into a dictionary of name[value]
            nominal_dict = variation_string_to_dict(nominal)

            # decompose the desired variation into a dictionary of name[value]
            var_dict = variation_string_to_dict(variation)

            # set the values of the desired variation in the active design
            for key, value in var_dict.items():
                self[key] = value

            # get the desired variation values
            nominal = self._odesign.GetNominalVariation()

            # Reset the nominal values in the active design
            for key in var_dict:
                self[key] = nominal_dict[key]

        return nominal

    @pyaedt_function_handler()
    def _assert_consistent_design_type(self, des_name):
        if des_name in self.design_list:
            self._odesign = self._get_design_object(des_name)
            dtype = self._odesign.GetDesignType()
            if dtype not in ["RMxprt", "ModelCreation"]:
                if dtype != self._design_type:
                    raise ValueError(f"Specified design is not of type {self._design_type}.")
            elif self._design_type not in [DesignType.RMXPRT.NAME, DesignType.MODELCREATION.NAME]:
                raise ValueError(f"Specified design is not of type {self._design_type}.")

            return True
        elif ":" in des_name:
            try:
                self._odesign = self._get_design_object(des_name)
                return True
            except Exception:
                return des_name
        else:
            return des_name

    @pyaedt_function_handler()
    def _check_solution_consistency(self) -> bool:
        """Check solution consistency."""
        if self.design_type in ["Circuit Design", "Twin Builder", "HFSS 3D Layout Design", "EMIT", "Q3D Extractor"]:
            return True
        self.design_solutions._odesign = self._odesign
        if self.design_solutions and self.design_solutions.solution_type:
            return self.design_solutions.solution_type in self._odesign.GetSolutionType()
        else:
            return True

    @pyaedt_function_handler()
    def _check_design_consistency(self):
        """"""
        consistent = False
        destype = self._odesign.GetDesignType()
        if destype == self._design_type:
            consistent = self._check_solution_consistency()
        return consistent

    @pyaedt_function_handler()
    def add_from_toolkit(self, toolkit: type, draw: bool = False, **kwargs) -> Any:
        """Add a new toolkit to the current application.

        Parameters
        ----------
        toolkit :
            Application object from ``"ansys.aedt.toolkits"``.


        Returns
        -------
            Application-created object.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.add_from_toolkit("Antenna Toolkit")

        """
        app = toolkit(self, **kwargs)
        if draw:
            app.init_model()
            app.model_hfss()
            app.setup_hfss()
        return app

    @pyaedt_function_handler()
    def check_if_project_is_loaded(self, input_file: str | Path, suffix: str = ".aedt") -> str | bool:
        """Check if a project path is already loaded in active Desktop.

        Parameters
        ----------
        input_file : str
            Project path to check in active desktop.
        suffix : str, optional
            Suffix to add to the project name if it is already loaded in active desktop.

        Returns
        -------
        str
            Project name if loaded in Desktop.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.check_if_project_is_loaded("MyProject")

        """
        for p in self.odesktop.GetProjects():
            if (Path(p.GetPath()) / (p.GetName() + suffix)).resolve() == Path(input_file).resolve():
                return p.GetName()
            elif Path(input_file).stem == p.GetName():
                return p.GetName()
        return False

    @pyaedt_function_handler()
    def set_temporary_directory(self, path: str | Path) -> bool:
        """Set temporary directory path.

        Parameters
        ----------
        path : str or :class:`pathlib.Path`
            Temporary directory path.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oDesktop.SetTempDirectory()

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.set_temporary_directory(r"C:\\temp\\pyaedt")

        """
        path = Path(path)
        self.desktop_class.temp_directory = path
        return True

    @pyaedt_function_handler()
    def edit_notes(self, text: str) -> bool:
        """Edit notes.

        Notes are used to document aspects of designs only.

        Parameters
        ----------
        text : str
            Text to be added in the design notes.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oDesign.EditNotes()

        Examples
        --------
        >>> from ansys.aedt.core import Maxwell3d
        >>> m3d = Maxwell3d()
        >>> m3d.edit_notes("This is an example.")

        """
        if not isinstance(text, str):
            self.logger.error("Input type of edit_notes is not valid.")
            return False
        self.odesign.EditNotes(text)
        return True

    @classmethod
    def __init_desktop_from_design(cls, *args, **kwargs):
        """Internal instantiation of the ``Desktop`` class."""
        Desktop._invoked_from_design = True
        return Desktop(*args, **kwargs)


class DesignSettings(PyAedtBase):
    """Get design settings for the current AEDT app.

    References
    ----------
    >>> oDesign.GetChildObject("Design Settings")

    Examples
    --------
    >>> from ansys.aedt.core import Hfss
    >>> app = Hfss()
    >>> app.design_settings

    """

    def __init__(self, app) -> None:
        self._app: Any = app
        self.manipulate_inputs: DesignSettingsManipulation | None = None
        self.manipulate_inputs: DesignSettingsManipulation | None = None

    def __repr__(self) -> str:
        lines = ["{"]
        for prop in self.available_properties:
            lines.append(f"\t{prop}: {self.design_settings.GetPropValue(prop)}")
        lines.append("}")
        return "\n".join(lines)

    def __setitem__(self, key: str, value: Any) -> bool | None:
        value = _units_assignment(value)
        if key in self.available_properties:
            if self.manipulate_inputs is not None:
                value = self.manipulate_inputs.execute(key, value)
            key_choices = f"{key}/Choices"
            if key_choices in self.design_settings.GetPropNames():
                value_choices = self.design_settings.GetPropValue(key_choices)
                if value not in value_choices:
                    self._app.logger.error(
                        f"{value} is not a valid choice. Possible choices are: {', '.join(value_choices)}"
                    )
                    return False
            self.design_settings.SetPropValue(key, value)
        else:
            self._app.logger.error(f"{key} property is not available in design settings.")

    def __getitem__(self, key: str) -> Any | None:
        if key in self.available_properties:
            return self.design_settings.GetPropValue(key)
        else:
            self._app.logger.error(f"{key} property is not available in design settings.")
            return None

    def __contains__(self, item: str) -> bool:
        return item in self.available_properties

    @property
    def design_settings(self) -> Any | None:
        """Design settings.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.design_settings.design_settings

        """
        try:
            return self._app.odesign.GetChildObject("Design Settings")
        except GrpcApiError:  # pragma: no cover
            self._app.logger.error("Failed to retrieve design settings.")
            return None

    @property
    def available_properties(self) -> list[str]:
        """Available properties names for the current design.

        Examples
        --------
        >>> from ansys.aedt.core import Hfss
        >>> app = Hfss()
        >>> app.design_settings.available_properties

        """
        return [prop for prop in self.design_settings.GetPropNames() if not prop.endswith("/Choices")]


class DesignSettingsManipulation(PyAedtBase):
    """Provide design settings manipulation."""

    @abstractmethod
    def execute(self, k: str, v: Any) -> Any:
        pass
