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

"""The module contains these Maxwell classes: ``Maxwell``, ``Maxwell2d``, and ``Maxwell3d``."""

from __future__ import annotations

import sys

if sys.version_info >= (3, 13):
    from warnings import deprecated
else:
    from typing_extensions import deprecated
import copy
from pathlib import Path
import re
import time
from typing import TYPE_CHECKING
from typing import Optional

from ansys.aedt.core.application.analysis_3d import FieldAnalysis3D
from ansys.aedt.core.base import PyAedtBase
from ansys.aedt.core.generic.aedt_constants import Setups
from ansys.aedt.core.generic.constants import Gravity
from ansys.aedt.core.generic.constants import SolutionsMaxwell2D
from ansys.aedt.core.generic.constants import SolutionsMaxwell3D
from ansys.aedt.core.generic.file_utils import generate_unique_name
from ansys.aedt.core.generic.file_utils import write_configuration_file
from ansys.aedt.core.generic.general_methods import _merge_props
from ansys.aedt.core.generic.general_methods import is_linux
from ansys.aedt.core.generic.general_methods import pyaedt_function_handler
from ansys.aedt.core.generic.numbers_utils import decompose_variable_value
from ansys.aedt.core.generic.settings import settings
from ansys.aedt.core.internal.checks import deprecated_doc
from ansys.aedt.core.internal.checks import min_aedt_version
from ansys.aedt.core.internal.errors import AEDTRuntimeError
from ansys.aedt.core.internal.errors import GrpcApiError
from ansys.aedt.core.maxwellcircuit import MaxwellCircuit
from ansys.aedt.core.mixins import CreateBoundaryMixin
from ansys.aedt.core.modeler.cad.elements_3d import FacePrimitive
from ansys.aedt.core.modules.boundary.common import BoundaryObject
from ansys.aedt.core.modules.solve_setup import SetupMaxwell

if TYPE_CHECKING:
    from ansys.aedt.core.modeler.cad.object_3d import Object3d
from ansys.aedt.core.modeler.geometry_operators import GeometryOperators
from ansys.aedt.core.modules.boundary.maxwell_boundary import MatrixACMagnetic
from ansys.aedt.core.modules.boundary.maxwell_boundary import MatrixACMagneticAPhi
from ansys.aedt.core.modules.boundary.maxwell_boundary import MatrixElectric
from ansys.aedt.core.modules.boundary.maxwell_boundary import MatrixMagnetostatic
from ansys.aedt.core.modules.boundary.maxwell_boundary import MaxwellForce
from ansys.aedt.core.modules.boundary.maxwell_boundary import MaxwellLayoutForce
from ansys.aedt.core.modules.boundary.maxwell_boundary import MaxwellMatrix
from ansys.aedt.core.modules.boundary.maxwell_boundary import MaxwellMatrixSchema
from ansys.aedt.core.modules.boundary.maxwell_boundary import MaxwellParameters
from ansys.aedt.core.modules.boundary.maxwell_boundary import MaxwellTorque
from ansys.aedt.core.modules.setup_templates import SetupKeys


class Maxwell(CreateBoundaryMixin, PyAedtBase):
    """Provide maxwell."""

    def __init__(self) -> None:
        pass

    @property
    def symmetry_multiplier(self):
        """Symmetry multiplier.

        References
        ----------
        >>> oModule.GetSymmetryMultiplier()

        Examples
        --------
        Model half of a motor and get the symmetry multiplier applied to all input quantities.

        >>> from ansys.aedt.core import Maxwell2d
        >>> m2d = Maxwell2d(solution_type="TransientXY")
        >>> m2d.change_symmetry_multiplier(2)
        True
        >>> m2d.symmetry_multiplier
        2

        """
        return int(self.omodelsetup.GetSymmetryMultiplier())

    @property
    def windings(self):
        """Windings.

        References
        ----------
        >>> oModule.GetExcitationsOfType("Winding Group")

        Examples
        --------
        >>> from ansys.aedt.core import Maxwell2d
        >>> m2d = Maxwell2d(solution_type="TransientZ")
        >>> terminal = m2d.modeler.create_rectangle(origin=[0, 0, 0], sizes=[10, 5])
        >>> winding = m2d.assign_winding(assignment=terminal.name, current=3, name="PhaseA")
        >>> m2d.windings
        ['PhaseA']

        """
        windings = self.oboundary.GetExcitationsOfType("Winding Group")
        return list(windings)

    @property
    @deprecated_doc(version="2.0.0")
    @deprecated("Use `working_directory` property instead.")
    def design_file(self):  # pragma: no cover
        """Design file.

        Examples
        --------
        Generate the design data and get the path of the JSON file where it is stored.

        >>> from ansys.aedt.core import Maxwell2d
        >>> m2d = Maxwell2d(solution_type="TransientXY")
        >>> design_file = m2d.generate_design_data()
        >>> json_file = m2d.design_file
        >>> json_file.name

        """
        design_file = Path(self.working_directory) / "design_data.json"
        return design_file

    @pyaedt_function_handler()
    def change_symmetry_multiplier(self, value: int | None = 1):
        """Set the design symmetry multiplier to a specified value.

        The symmetry multiplier is automatically applied to all input quantities.
        Available only in AC Magnetic (Eddy Current) and Transient solvers.

        Parameters
        ----------
        value : int, optional
            Value to use as the Design Symmetry Multiplier coefficient. The default value is ``1``.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oDesign.SetDesignSettings

        Examples
        --------
        Set the design symmetry multiplier.

        >>> from ansys.aedt.core import Maxwell3d
        >>> m3d = Maxwell3d(solution_type="Transient")
        >>> m3d.change_symmetry_multiplier(value=3)
        >>> m3d.release_desktop()

        """
        return self.change_design_settings({"Multiplier": value})

    @pyaedt_function_handler()
    def change_inductance_computation(
        self, compute_transient_inductance: bool | None = True, incremental_matrix: bool | None = False
    ) -> bool:
        """Enable the inductance computation for the transient analysis and set the incremental matrix.

        Parameters
        ----------
        compute_transient_inductance : bool, optional
            Whether to enable the inductance calculation for the transient analysis.
            The default is ``True``.
        incremental_matrix : bool, optional
            Whether to set the inductance calculation to ``Incremental`` if
            ``compute_transient_inductance=True``. The default is ``False``,
            in which case the ``Apparent`` inductance calculation is enabled.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oDesign.SetDesignSettings

        Examples
        --------
        Set ``Incremental`` as inductance calculation.

        >>> from ansys.aedt.core import Maxwell3d
        >>> m3d = Maxwell3d(solution_type="Transient")
        >>> m3d.change_inductance_computation(compute_transient_inductance=True, incremental_matrix=True)
        >>> m3d.release_desktop()

        """
        return self.change_design_settings(
            {"ComputeTransientInductance": compute_transient_inductance, "ComputeIncrementalMatrix": incremental_matrix}
        )

    @pyaedt_function_handler()
    def apply_skew(
        self,
        skew_type: str | None = "Continuous",
        skew_part: str | None = "Rotor",
        skew_angle: str | None = "1",
        skew_angle_unit: str | None = "deg",
        number_of_slices: int | None = 2,
        custom_slices_skew_angles: list | None = None,
    ) -> bool:
        """Apply skew to 2D model.

        Parameters
        ----------
        skew_type : str, optional
            Skew type.
            Possible choices are ``Continuous``, ``Step``, ``V-Shape``, ``User Defined``.
            The default value is ``Continuous``.
        skew_part : str, optional
            Part to skew.
            Possible choices are ``Rotor`` or ``Stator``.
            The default value is ``Rotor``.
        skew_angle : str, optional
            Skew angle.
            The default value is ``1``.
        skew_angle_unit : str, optional
            Skew angle unit.
            Possible choices are ``deg``, ``rad``, ``degsec``, ``degmin``.
            The default value is ``deg``.
        number_of_slices : str, optional
            Number of slices to split the selected part into.
            The default value is ``2``.
        custom_slices_skew_angles : list, optional
            List of custom angles to apply to slices.
            Only available if skew_type is ``User Defined``.
            The length of this list must be equal to number_of_slices.
            The default value is ``None``.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        Examples
        --------
        Create a rotor as a simple circle and apply skew. To apply skew you must set motion first.

        >>> from ansys.aedt.core import Maxwell2d
        >>> m2d = Maxwell2d(solution_type="TransientXY")
        >>> m2d.modeler.create_circle([0, 0, 0], 20, name="Rotor")
        >>> m2d.modeler.create_circle([0, 0, 0], 21, name="Circle_outer")
        >>> band = m2d.assign_rotate_motion("Circle_outer", positive_limit=300, mechanical_transient=True)
        >>> m2d.apply_skew(skew_part="Rotor", skew_angle="3", number_of_slices="5")
        >>> m2d.release_desktop()

        """
        if skew_type not in ("Continuous", "Step", "V-Shape", "User Defined"):
            raise ValueError("Invalid skew type.")
        if skew_part not in ("Rotor", "Stator"):
            raise ValueError("Invalid skew part.")
        if skew_angle_unit not in ("deg", "rad", "degsec", "degmin"):
            raise ValueError("Invalid skew angle unit.")
        if skew_type != "User Defined":
            arg = {
                "UseSkewModel": True,
                "SkewType": skew_type,
                "SkewPart": skew_part,
                "SkewAngle": f"{skew_angle}{skew_angle_unit}",
                "NumberOfSlices": number_of_slices,
            }
            return self.change_design_settings(arg)
        else:
            if not custom_slices_skew_angles or len(custom_slices_skew_angles) != int(number_of_slices):
                raise ValueError("Please provide skew angles for each slice.")
            arg_slice_table = {"NAME:SkewSliceTable": []}
            slice_length = decompose_variable_value(self.design_properties["ModelDepth"])[0] / int(number_of_slices)
            for i in range(int(number_of_slices)):
                arg_slice_info = []
                arg_slice_info.append("NAME:OneSliceInfo")
                arg_slice_info.append("SkewAngle:=")
                arg_slice_info.append(str(custom_slices_skew_angles[i]))
                arg_slice_info.append("SliceLength:=")
                arg_slice_info.append(str(slice_length))
                arg_slice_table["NAME:SkewSliceTable"].append(arg_slice_info)
            props = {
                "UseSkewModel": True,
                "SkewType": skew_type,
                "SkewPart": skew_part,
                "SkewAngleUnit": skew_angle_unit,
                "NumberOfSlices": number_of_slices,
            }
            props.update(arg_slice_table)
            return self.change_design_settings(props)

    @pyaedt_function_handler()
    def set_core_losses(self, assignment: list | str, core_loss_on_field: bool | None = False) -> bool:
        """Whether to enable core losses for a set of objects.

        For ``EddyCurrent`` and ``Transient`` solver designs, core losses calculations
        may be included in the simulation on any object that has a corresponding
        core loss definition (with core loss coefficient settings) in the material library.

        Parameters
        ----------
        assignment : list, str
            List of object to apply core losses to.
        core_loss_on_field : bool, optional
            Whether to enable ``Consider core loss effect on field`` for the given list. The default is
            ``False``.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oModule.SetCoreLoss

        Examples
        --------
        Set core losses in Maxwell 3D.

        >>> from ansys.aedt.core import Maxwell3d
        >>> m3d = Maxwell3d()
        >>> m3d.set_core_losses(assignment=["PQ_Core_Bottom", "PQ_Core_Top"], core_loss_on_field=True)
        >>> m3d.release_desktop()

        """
        maxwell_solutions = SolutionsMaxwell3D
        if self.solution_type not in (
            maxwell_solutions.EddyCurrent,
            maxwell_solutions.ACMagnetic,
            maxwell_solutions.ACMagneticAPhi,
            maxwell_solutions.Transient,
            maxwell_solutions.TransientAPhi,
        ):
            raise AEDTRuntimeError(
                "Core losses is only available with `EddyCurrent`, `ACMagnetic` and `Transient` solutions."
            )

        assignment = self.modeler.convert_to_selections(assignment, True)
        self.oboundary.SetCoreLoss(assignment, core_loss_on_field)
        return True

    @pyaedt_function_handler()
    def assign_matrix(
        self,
        args: MaxwellMatrixSchema,
    ) -> MaxwellParameters:
        """Assign sources to a matrix.

        This is the unified method for matrix assignment in Maxwell 2D and 3D.
        The method automatically selects the correct internal assignment routine
        depending on the design's ``solution_type``.

        Supported solution types:

        * ``Electrostatic``
        * ``AC Conduction``
        * ``DC Conduction``
        * ``AC Magnetic``
        * ``AC Magnetic with DC`` (Maxwell 3D only)
        * ``AC Magnetic A-Phi``
        * ``Magnetostatic``


        Parameters
        ----------
        args : MaxwellMatrixSchema
            Structured argument container describing the sources to assign.
            Can be one of: :class:`MatrixElectric`, :class:`MatrixACMagnetic`,
            :class:`MatrixACMagneticAPhi`, or :class:`MatrixMagnetostatic`.
            The expected dataclass type depends on the active solver:

            * **Electric solvers** (Electrostatic, AC Conduction, DC Conduction):
            :class:`MatrixElectric`

                - ``signal_sources``: list
                - ``ground_sources``: list
                - ``matrix_name``: str (optional)

            * **AC Magnetic and AC Magnetic with DC solvers**:
            :class:`MatrixACMagnetic`

                - ``sources``: list or dict
                - ``matrix_name``: str (optional)

            * **AC Magnetic A-Phi**:
            :class:`MatrixACMagneticAPhi`

                - ``rl_sources``: dict
                - ``gc_sources``: dict
                - ``matrix_name``: str (optional)

            * **Magnetostatic**:
            :class:`MatrixMagnetostatic`

                - ``sources``: dict
                - ``group_sources``: dict
                - ``branches_number``: int
                - ``matrix_name``: str (optional)


        Returns
        -------
        :class:`ansys.aedt.core.modules.boundary.MaxwellParameters`
            MaxwellParameters object.

        References
        ----------
        >>> oModule.AssignMatrix

        Examples
        --------
        Setup a Maxwell 2D model in Electrostatic (valid for all electric solvers).

        >>> from ansys.aedt.core import Maxwell2d
        >>> from ansys.aedt.core.generic.constants import SolutionsMaxwell2D
        >>> m2d = Maxwell2d(version="2026.1", solution_type=SolutionsMaxwell2D.ElectroStaticXY)
        >>> rectangle1 = m2d.modeler.create_rectangle([0.5, 1.5, 0], [2.5, 5], name="Sheet1")
        >>> rectangle2 = m2d.modeler.create_rectangle([9, 1.5, 0], [2.5, 5], name="Sheet2")
        >>> rectangle3 = m2d.modeler.create_rectangle([16.5, 1.5, 0], [2.5, 5], name="Sheet3")
        >>> voltage1 = m2d.assign_voltage([rectangle1], amplitude=1, name="Voltage1")
        >>> voltage2 = m2d.assign_voltage([rectangle2], amplitude=1, name="Voltage2")
        >>> voltage3 = m2d.assign_voltage([rectangle3], amplitude=1, name="Voltage3")

        Define matrix assignments by instantiating the MaxwellElectric class.

        >>> from ansys.aedt.core.modules.boundary.maxwell_boundary import MatrixElectric
        >>> matrix_args = MatrixElectric(
        ...     signal_sources=[voltage1.name, voltage2.name],
        ...     ground_sources=[voltage3.name],
        ...     matrix_name="test_matrix",
        ... )

        Assign matrix. The method returns a MaxwellParameters object.

        >>> matrix = m2d.assign_matrix(matrix_args)
        >>> m2d.release_desktop()

        Setup a Maxwell 3D model in AC Magnetic A-Phi.

        >>> from ansys.aedt.core import Maxwell3d
        >>> from ansys.aedt.core.generic.constants import SolutionsMaxwell3D
        >>> from ansys.aedt.core.modules.boundary.maxwell_boundary import MatrixACMagneticAPhi
        >>> from ansys.aedt.core.modules.boundary.maxwell_boundary import RLSourceACMagneticAPhi
        >>> from ansys.aedt.core.modules.boundary.maxwell_boundary import GCSourceACMagneticAPhi
        >>> m3d = Maxwell3d(version="2026.1", solution_type=SolutionsMaxwell3D.ACMagneticAPhi)
        >>> box1 = m3d.modeler.create_box([0.5, 1.5, 0.5], [2.5, 5, 5], name="Sheet1", material="copper")
        >>> box2 = m3d.modeler.create_box([9, 1.5, 0.5], [2.5, 5, 5], name="Sheet2", material="copper")
        >>> box3 = m3d.modeler.create_box([16.5, 1.5, 0.5], [2.5, 5, 5], name="Sheet3", material="copper")
        >>> current1 = m3d.assign_current([box1.top_face_z], amplitude=1, name="Current1")
        >>> current2 = m3d.assign_current([box2.top_face_z], amplitude=1, name="Current2")
        >>> current3 = m3d.assign_current([box1.bottom_face_z], amplitude=1, name="Current3", swap_direction=True)
        >>> current4 = m3d.assign_current([box2.bottom_face_z], amplitude=1, name="Current4", swap_direction=True)

        Define matrix assignments by instantiating the MatrixACMagneticAPhi class.

        >>> rl_source = RLSourceACMagneticAPhi(
        ...     signal_sources=[current1.name],
        ...     ground_sources=[current3.name],
        ... )
        >>> gc_source = GCSourceACMagneticAPhi(
        ...     signal_sources=[current2.name],
        ...     ground_sources=[current4.name],
        ... )

        >>> matrix_args = MatrixACMagneticAPhi(
        ...     rl_sources=[rl_source],
        ...     gc_sources=[gc_source],
        ...     matrix_name="test_matrix",
        ... )

        Assign matrix. The method returns a MaxwellParameters object.

        >>> matrix = m3d.assign_matrix(matrix_args)
        >>> m3d.release_desktop(True, True)

        Setup a Maxwell 3D model in AC Magnetic with DC. The matrix is assigned as in AC Magnetic:
        it holds the small-signal resistance and inductance at the DC operating point.

        >>> from ansys.aedt.core import Maxwell3d
        >>> from ansys.aedt.core.modules.boundary.maxwell_boundary import MatrixACMagnetic
        >>> from ansys.aedt.core.modules.boundary.maxwell_boundary import SourceACMagnetic
        >>> m3d = Maxwell3d(version="2026.1", solution_type=SolutionsMaxwell3D.ACMagneticwithDC)
        >>> coil = m3d.modeler.create_torus(
        ...     origin=[0.0, 0.0, 0.0], major_radius=1.0, minor_radius=0.1, axis="Z", name="coil", material="copper"
        ... )
        >>> coil.section(plane="XZ")
        >>> terminal, other_side = m3d.modeler.separate_bodies(assignment=f"{coil.name}_Section1")
        >>> m3d.modeler.delete(assignment=other_side.name)
        >>> winding = m3d.assign_winding(winding_type="Current", current=0.5, dc_current=3, name="biased")
        >>> coil_terminal = m3d.assign_coil(assignment=[terminal.name], conductors_number=1, name="Coil_terminal")
        >>> m3d.add_winding_coils(assignment=winding.name, coils=[coil_terminal.name])

        Define matrix assignments by instantiating the MatrixACMagnetic class.

        >>> matrix_args = MatrixACMagnetic(
        >>>                 signal_sources=[SourceACMagnetic(name=winding.name)],
        >>>                 matrix_name="test_matrix",
        >>>             )

        Assign matrix. The method returns a MaxwellParameters object.

        >>> matrix = m3d.assign_matrix(matrix_args)
        >>> m3d.release_desktop(True, True)

        """
        dispatcher = {
            SolutionsMaxwell3D.ElectroStatic: (self.__assign_matrix_electric_solvers, MatrixElectric),
            SolutionsMaxwell3D.ACConduction: (self.__assign_matrix_electric_solvers, MatrixElectric),
            SolutionsMaxwell3D.DCConduction: (self.__assign_matrix_electric_solvers, MatrixElectric),
            SolutionsMaxwell3D.Magnetostatic: (self.__assign_matrix_magnetostatic, MatrixMagnetostatic),
            SolutionsMaxwell3D.ACMagnetic: (self.__assign_matrix_ac_magnetic, MatrixACMagnetic),
            SolutionsMaxwell3D.ACMagneticwithDC: (self.__assign_matrix_ac_magnetic, MatrixACMagnetic),
            SolutionsMaxwell3D.ACMagneticAPhi: (
                self.__assign_matrix_ac_magnetic_aphi,
                MatrixACMagneticAPhi,
            ),
        }

        if self.solution_type not in dispatcher:
            raise AEDTRuntimeError(f"Matrix assignment for {self.solution_type} is not available.")

        handler, schema = dispatcher[self.solution_type]

        if not isinstance(args, schema):
            raise TypeError(
                f"Invalid argument type. Expected an instance of {schema.__name__} for {self.solution_type},"
                f"got {type(args).__name__} instead."
            )

        if not getattr(args, "matrix_name", None):
            args.matrix_name = generate_unique_name("Matrix")

        return handler(args)

    @pyaedt_function_handler()
    def __assign_matrix_electric_solvers(self, args: MatrixElectric) -> MaxwellParameters:
        """Assign a matrix to the source selection for ``Electrostatic``,``DC Conduction`` and ``AC Conduction``.

        Parameters
        ----------
        args : MatrixElectric
            Arguments for the matrix assignment.

        Returns
        -------
        :class:`ansys.aedt.core.modules.boundary.MaxwellParameters`
            MaxwellParameters object.

        References
        ----------
        >>> oModule.AssignMatrix
        """
        matrix_name = args.matrix_name
        props = {"MatrixEntry": {"MatrixEntry": []}, "GroundSources": ""}
        for s in args.signal_sources:
            prop = {"Source": s, "NumberOfTurns": "1"}
            props["MatrixEntry"]["MatrixEntry"].append(prop)
        for g in args.ground_sources:
            props["GroundSources"] += g + ","
        return self._create_boundary(matrix_name, props, "Matrix", schema=args)

    @pyaedt_function_handler()
    def __assign_matrix_ac_magnetic(self, args: MatrixACMagnetic) -> MaxwellParameters:
        """Assign a matrix to the source selection for ``AC Magnetic`` and ``AC Magnetic with DC``.

        Parameters
        ----------
        args : MatrixACMagnetic
            Arguments for the matrix assignment.

        Returns
        -------
        :class:`ansys.aedt.core.modules.boundary.MaxwellParameters`
            MaxwellParameters object.

        References
        ----------
        >>> oModule.AssignMatrix

        """
        props = {"MatrixEntry": {"MatrixEntry": []}}
        if self.design_type == "Maxwell 2D":
            for source in args.signal_sources:
                prop = {"Source": source.name, "ReturnPath": source.return_path}
                props["MatrixEntry"]["MatrixEntry"].append(prop)
        else:
            for source in args.signal_sources:
                prop = {"Source": source.name}
                props["MatrixEntry"]["MatrixEntry"].append(prop)
        return self._create_boundary(args.matrix_name, props, "Matrix", args)

    @pyaedt_function_handler()
    def __assign_matrix_ac_magnetic_aphi(self, args: MatrixACMagneticAPhi) -> MaxwellParameters:
        """Assign a matrix to the source selection for``AC Magnetic APhi``.

        Parameters
        ----------
        args : MatrixACMagneticAPhi
            Arguments for the matrix assignment.

        Returns
        -------
        :class:`ansys.aedt.core.modules.boundary.MaxwellParameters`
            MaxwellParameters object.

        References
        ----------
        >>> oModule.AssignMatrix

        """
        # 3D only
        props = {"RLMatrix": {}, "GCMatrix": {}}
        rl_props = {"MatrixEntry": {"MatrixEntry": []}, "GroundSources": ""}
        for rl_source in args.rl_sources:
            for signal_source in rl_source.signal_sources:
                prop = {"Source": signal_source, "NumberOfTurns": "1"}
                rl_props["MatrixEntry"]["MatrixEntry"].append(prop)
            for ground_source in rl_source.ground_sources:
                rl_props["GroundSources"] += ground_source + ","
        props["RLMatrix"] = rl_props
        gc_props = {"MatrixEntry": {"MatrixEntry": []}, "GroundSources": ""}
        for gc_source in args.gc_sources:
            for signal_source in gc_source.signal_sources:
                prop = {"Source": signal_source, "NumberOfTurns": "1"}
                gc_props["MatrixEntry"]["MatrixEntry"].append(prop)
            for ground_source in gc_source.ground_sources:
                gc_props["GroundSources"] += ground_source + ","
        props["GCMatrix"] = gc_props
        return self._create_boundary(args.matrix_name, props, "Matrix", args)

    @pyaedt_function_handler()
    def __assign_matrix_magnetostatic(self, args: MatrixMagnetostatic) -> MaxwellParameters:
        """Assign a matrix to the source selection for ``Magnetostatic``.

        Parameters
        ----------
        args : MatrixMagnetostatic
            Arguments for the matrix assignment.

        Returns
        -------
        :class:`ansys.aedt.core.modules.boundary.MaxwellParameters`
            MaxwellParameters object.

        References
        ----------
        >>> oModule.AssignMatrix

        """
        props = {"MatrixEntry": {"MatrixEntry": []}, "MatrixGroup": []}
        if self.design_type == "Maxwell 2D":
            for source in args.signal_sources:
                prop = {"Source": source.name, "NumberOfTurns": source.turns_number, "ReturnPath": source.return_path}
                props["MatrixEntry"]["MatrixEntry"].append(prop)
            for group in args.group_sources:
                sources_str = ",".join(group.source_names)
                if not group.name:
                    group.name = generate_unique_name("Group_Sources")
                prop = {"GroupName": group.name, "NumberOfBranches": group.branches_number, "Sources": sources_str}
                props["MatrixGroup"].append(prop)
        else:
            for source in args.signal_sources:
                prop = {"Source": source.name, "NumberOfTurns": source.turns_number}
                props["MatrixEntry"]["MatrixEntry"].append(prop)
            for group in args.group_sources:
                sources_str = ",".join(group.source_names)
                prop = {"GroupName": group.name, "NumberOfBranches": group.branches_number, "Sources": sources_str}
                props["MatrixGroup"].append(prop)
        return self._create_boundary(args.matrix_name, props, "Matrix", args)

    @pyaedt_function_handler()
    def eddy_effects_on(
        self,
        assignment: list | str,
        enable_eddy_effects: bool | None = True,
        enable_displacement_current: bool | None = True,
    ) -> bool:
        """Assign eddy effects on a list of objects.

        Available only for AC Magnetic (Eddy Current) and Transient solvers.
        For Eddy Current solvers only, you must specify the displacement current on the model objects.

        Parameters
        ----------
        assignment : list, str
            List of objects to assign eddy effects to.
        enable_eddy_effects : bool, optional
            Whether to activate eddy effects. The default is ``True``.
        enable_displacement_current : bool, optional
            Whether to activate the displacement current. The default is ``True``.
            Valid only for Eddy Current / AC Magnetic solvers.

        Returns
        -------
        bool
            ``True`` when successful and ``False`` when failed.

        References
        ----------
        >>> oModule.SetEddyEffect

        Examples
        --------
        Set eddy effects on an object in Transient solver.

        >>> from ansys.aedt.core import Maxwell3d
        >>> m3d = Maxwell3d(solution_type="Transient")
        >>> box = m3d.modeler.create_box(origin=[0, 0, 0], sizes=[10, 10, 10], name="cube", material="Copper")
        >>> m3d.eddy_effects_on(assignment=box.name, enable_eddy_effects=True, enable_displacement_current=False)
        >>> m3d.release_desktop()

        """
        solid_objects_names = self.get_all_conductors_names()
        if not solid_objects_names:
            raise AEDTRuntimeError("No conductors defined in active design.")
        assignment = self.modeler.convert_to_selections(assignment, True)

        maxwell_solutions = SolutionsMaxwell3D

        EddyVector = ["NAME:EddyEffectVector"]
        # ACMagneticAPhi (3D only)
        if self.solution_type == maxwell_solutions.ACMagneticAPhi:
            # Only set the global displacement current flag
            EddyVector += ["Displacement Current:=", enable_displacement_current]

        # Other 3D solvers
        elif self.modeler._is3d:
            # Global rule: disable displacement if eddy effects are disabled
            if not enable_eddy_effects:
                enable_displacement_current = False

            supports_disp = self.solution_type in [
                maxwell_solutions.EddyCurrent,
                maxwell_solutions.ACMagnetic,
                maxwell_solutions.TransientAPhi,
            ]

            for obj in solid_objects_names:
                if obj in assignment:
                    eddy = enable_eddy_effects
                    disp = enable_displacement_current
                else:
                    eddy = bool(self.oboundary.GetEddyEffect(obj))
                    if supports_disp:
                        disp = bool(self.oboundary.GetDisplacementCurrent(obj))

                args = [
                    "NAME:Data",
                    "Object Name:=",
                    obj,
                    "Eddy Effect:=",
                    eddy,
                ]

                # Include displacement if not Transient T-Omega
                if supports_disp and self.solution_type != maxwell_solutions.Transient:
                    args += ["Displacement Current:=", disp]

                EddyVector.append(args)
        # 2D solvers
        else:
            for obj in solid_objects_names:
                eddy = enable_eddy_effects if obj in assignment else bool(self.oboundary.GetEddyEffect(obj))
                EddyVector.append(
                    [
                        "NAME:Data",
                        "Object Name:=",
                        obj,
                        "Eddy Effect:=",
                        eddy,
                    ]
                )
        self.oboundary.SetEddyEffect(["NAME:Eddy Effect Setting", EddyVector])
        return True

    @pyaedt_function_handler()
    def setup_y_connection(self, assignment: list | None = None) -> bool:
        """Set up the Y connection.

        Parameters
        ----------
        assignment : list, optional
            List of windings. For example, ``["PhaseA", "PhaseB", "PhaseC"]``.
            The default is ``None``, in which case the design has no Y connection.

        Returns
        -------
        bool
            ``True`` when successful and ``False`` when failed.

        References
        ----------
        >>> oModule.SetupYConnection

        Examples
        --------
        Create three copper coils in a Maxwell 2D transient design, assign a stranded voltage
        winding to each phase, and connect the three phases in a Y (star) configuration.

        >>> from ansys.aedt.core import Maxwell2d
        >>> m2d = Maxwell2d(solution_type="TransientXY")
        >>> phases = ["PhaseA", "PhaseB", "PhaseC"]
        >>> for i, phase in enumerate(phases):
        ...     coil = m2d.modeler.create_rectangle(
        ...         origin=[i * 20, 0, 0], sizes=[10, 5], material="copper", name=f"Coil_{phase}"
        ...     )
        ...     m2d.assign_winding(
        ...         assignment=coil.name,
        ...         winding_type="Voltage",
        ...         is_solid=False,
        ...         resistance=0.1,
        ...         voltage=230,
        ...         phase=i * 120,
        ...         name=phase,
        ...     )
        >>> m2d.setup_y_connection(phases)

        Remove the Y connection from the design.

        >>> m2d.setup_y_connection()
        >>> m2d.desktop_class.close_desktop()

        """
        if self.solution_type not in [
            SolutionsMaxwell3D.Transient,
            SolutionsMaxwell2D.TransientXY,
            SolutionsMaxwell2D.TransientZ,
        ]:
            raise AEDTRuntimeError("Y connections only available for Transient solutions.")

        if assignment:
            connection = ["NAME:YConnection", "Windings:=", ",".join(assignment)]
            assignment = ["NAME:YConnection", connection]
            self.oboundary.SetupYConnection(assignment)
        else:
            self.oboundary.SetupYConnection()
        return True

    @pyaedt_function_handler()
    @min_aedt_version("2025.2")
    def setup_pwm_excitation(
        self,
        assignment: list[str],
        dc_bus_voltage: float | str = "100V",
        output_voltage_frequency: float | str = "100Hz",
        switching_frequency: float | str = "10000Hz",
        phase: float | str = "0deg",
        modulation_index: float = 1.0,
        reference_phase_voltage: float | str | None = "50V",
        min_time_step: float | str = "1us",
        max_time_step: float | str | None = None,
        connection_type: str = "YConnection",
        preview_end_time: float | str = "0.01s",
    ) -> bool:
        """Set up a space vector pulse width modulation (SVPWM) voltage excitation on windings.

        The generated waveform represents the phase-neutral voltage of a three-phase inverter.
        This method is valid for both Maxwell 2D and Maxwell 3D transient designs.

        Method valid from AEDT 2025.2.

        .. note::
           To set up an SVPWM winding excitation, the windings must already exist and their
           winding type must be set to ``"PWM Voltage"``. For example, use
           ``assign_winding(winding_type="PWM Voltage", ...)``.
           This excitation is available only for the transient solution type.
           When ``connection_type="YConnection"``, the windings must first be connected
           in a Y (star) configuration with the
           :meth:`setup_y_connection <ansys.aedt.core.maxwell.Maxwell.setup_y_connection>` method.

        Parameters
        ----------
        assignment : list
            Names of the windings to apply the excitation to. At least three windings
            of the ``"PWM Voltage"`` type must be given.
        dc_bus_voltage : float or str, optional
            Voltage available at the main DC bus as input to the inverter.
            If a float is given, the unit is volts. The default is ``"100V"``.
        output_voltage_frequency : float or str, optional
            Fundamental frequency of the reference signal and of the PWM output voltage.
            It must be consistent with the motor speed. If a float is given, the unit is hertz.
            The default is ``"100Hz"``.
        switching_frequency : float or str, optional
            Carrier signal frequency used to generate the PWM switching signal.
            If a float is given, the unit is hertz. The default is ``"10000Hz"``.
        phase : float or str, optional
            Phase delay angle of the reference signal. If a float is given, the unit
            is degrees. The default is ``"0deg"``.
        modulation_index : float, optional
            Ratio between the reference signal and the carrier signal. Valid range is
            ``0 < modulation_index <= 1.1547``. Variables are not supported.
            This value is used only when ``reference_phase_voltage`` is ``None``.
            The default is ``1.0``.
        reference_phase_voltage : float, str, or None, optional
            Reference phase voltage. When given, AEDT computes the modulation index as
            ``reference_phase_voltage / (dc_bus_voltage / 2)``. If ``None``,
            ``modulation_index`` is used instead. If a float is given, the unit is volts.
            The default is ``"50V"``.
        min_time_step : float or str, optional
            Rate at which the carrier and reference signals are compared to generate the
            switching signals. The recommended value is ``1/(100 * switching_frequency)``
            or smaller. If a float is given, the unit is seconds. The default is ``"1us"``.
        max_time_step : float, str, or None, optional
            Largest time step used to generate the switching signal. If ``None``,
            no maximum time step is used. If a float is given, the unit is seconds.
            The default is ``None``.
        connection_type : str, optional
            Winding connection type. Options are ``"YConnection"`` and ``"DeltaConnection"``.
            For ``"YConnection"``, call ``setup_y_connection`` on the same windings first.
            The default is ``"YConnection"``.
        preview_end_time : float or str, optional
            End time of the dataset preview. If a float is given, the unit is seconds.
            The default is ``"0.01s"``.

        Returns
        -------
        bool
            ``True`` when successful.

        References
        ----------
        >>> oModule.SetupPWMExcitation

        Examples
        --------
        Create three copper coils in a Maxwell 2D transient design, assign a ``"PWM Voltage"``
        winding to each phase, connect the phases in a Y configuration, and set up the
        SVPWM excitation.

        >>> from ansys.aedt.core import Maxwell2d
        >>> m2d = Maxwell2d(solution_type="TransientXY")
        >>> phases = ["PhaseA", "PhaseB", "PhaseC"]
        >>> for i, phase in enumerate(phases):
        ...     coil = m2d.modeler.create_rectangle(
        ...         origin=[i * 20, 0, 0], sizes=[10, 5], material="copper", name=f"Coil_{phase}"
        ...     )
        ...     m2d.assign_winding(
        ...         assignment=coil.name, winding_type="PWM Voltage", is_solid=False, resistance=0.1, name=phase
        ...     )
        >>> m2d.setup_y_connection(phases)
        >>> m2d["BusDC"] = "400V"
        >>> m2d.setup_pwm_excitation(
        ...     assignment=phases,
        ...     dc_bus_voltage="BusDC",
        ...     output_voltage_frequency="50Hz",
        ...     switching_frequency="10kHz",
        ...     phase="30deg",
        ...     reference_phase_voltage="100V",
        ...     min_time_step="1us",
        ...     max_time_step="10us",
        ...     connection_type="YConnection",
        ... )
        >>> m2d.desktop_class.close_desktop()

        """
        if self.solution_type not in (
            SolutionsMaxwell3D.Transient,
            SolutionsMaxwell2D.TransientXY,
            SolutionsMaxwell2D.TransientZ,
        ):
            raise AEDTRuntimeError("PWM excitations are only available for Transient solutions.")

        if isinstance(assignment, str):
            assignment = [assignment]
        if len(assignment) < 3:
            raise ValueError("At least three windings must be assigned to a PWM excitation.")

        excitations = self.design_excitations
        for winding in assignment:
            if winding not in excitations:
                raise AEDTRuntimeError(f"Winding '{winding}' does not exist in the design.")
            if excitations[winding].props.get("Type", "") != "PWM Voltage":
                raise AEDTRuntimeError(f"Winding '{winding}' must be of type 'PWM Voltage'.")

        if connection_type not in ("YConnection", "DeltaConnection"):
            raise ValueError("Connection type must be either 'YConnection' or 'DeltaConnection'.")
        if not 0 < modulation_index <= 1.1547:
            raise ValueError("Modulation index must be greater than 0 and less than or equal to 1.1547.")

        use_reference_voltage = reference_phase_voltage is not None
        dc_bus_voltage = self.value_with_units(dc_bus_voltage, "V")
        if use_reference_voltage:
            reference_phase_voltage = self.value_with_units(reference_phase_voltage, "V")
        else:
            # AEDT rejects a null reference voltage, so pass the value consistent with the modulation index.
            reference_phase_voltage = f"{modulation_index}*({dc_bus_voltage})/2"
        use_max_time_step = max_time_step is not None
        min_time_step = self.value_with_units(min_time_step, "s")
        if use_max_time_step:
            max_time_step = self.value_with_units(max_time_step, "s")
        else:
            max_time_step = f"10*{min_time_step}"

        props = [
            "NAME:PWMExcitation",
            "Windings:=",
            ",".join(assignment),
            "DCBusVoltage:=",
            dc_bus_voltage,
            "ModulationIndex:=",
            modulation_index,
            "OutputVoltageFrequency:=",
            self.value_with_units(output_voltage_frequency, "Hz"),
            "SwitchingFrequency:=",
            self.value_with_units(switching_frequency, "Hz"),
            "Phase:=",
            self.value_with_units(phase, "deg"),
            "ModulationIndexType:=",
            0 if use_reference_voltage else 1,
            "ReferencePhaseVoltage:=",
            reference_phase_voltage,
            "MinTimeStep:=",
            min_time_step,
            "MaxTimeStep:=",
            max_time_step,
            "WindingConnectionType:=",
            connection_type,
            "UseMaxTimeStep:=",
            use_max_time_step,
            "PreviewEndTime:=",
            self.value_with_units(preview_end_time, "s"),
        ]
        try:
            self.oboundary.SetupPWMExcitation(props)
        except GrpcApiError as e:
            msg = "Failed to set up the PWM excitation."
            if connection_type == "YConnection":
                msg += " Make sure the windings are Y-connected with the 'setup_y_connection' method."
            raise AEDTRuntimeError(msg) from e
        return True

    @pyaedt_function_handler()
    def assign_current(
        self,
        assignment: list | str,
        amplitude: int | float | str | None = 1,
        phase: str | None = "0deg",
        solid: bool | None = True,
        swap_direction: bool | None = False,
        name: str | None = None,
        excitation_model: str = "Single Potential",
    ) -> BoundaryObject:
        """Assign current excitation.

        Parameters
        ----------
        assignment : list, str
            List of objects to assign the current excitation to.
        amplitude : float or str, optional
            Current amplitude. The default is ``1A``.
        phase : str, optional
            Current phase.
            The default is ``"0deg"``.
        solid : bool, optional
            Specifies the type of conductor, which can be solid or stranded.
            The default is ``True``, which means the conductor is solid``.
            When ``False``, it means the conductor is stranded.
        swap_direction : bool, optional
            Reference direction of the current flow.
            The default is ``False`` which means that current is pointing into the terminal.
        name : str, optional
            Name of the current excitation.
            The default is ``None`` in which case a generic name will be given.
        excitation_model : str, optional
            The excitation model to apply for this current excitation. Valid only for A-Phi solvers.
            Possible choices are ``"Single Potential"``, ``"Double Potentials"``, and
            ``"Double Potentials with Ground"``.
            The default is ``Single Potential``.
        swap_direction : bool, optional
            Whether to swap the direction of the voltage drop. Valid only for A-Phi solvers. The default is ``False``.
        phase : float, optional
            Voltage phase. Valid only for the A-Phi AC magnetic solver. The default is ``0``.

        Returns
        -------
        :class:`ansys.aedt.core.modules.boundary.common.BoundaryObject`
            Boundary object.

        References
        ----------
        >>> oModule.AssignCurrent

        Examples
        --------
        >>> from ansys.aedt.core import Maxwell3d
        >>> m3d = Maxwell3d(solution_type="ElectroDCConduction")
        >>> cylinder = m3d.modeler.create_cylinder("X", [0, 0, 0], 10, 100, 250)
        >>> current = m3d.assign_current(cylinder.top_face_x.id, amplitude="2mA")
        >>> m3d.release_desktop()

        """
        if isinstance(amplitude, (int, float)):
            amplitude = str(amplitude) + "A"

        if not name:
            name = generate_unique_name("Current")

        assignment = self.modeler.convert_to_selections(assignment, True)
        maxwell_solutions = SolutionsMaxwell3D
        if self.is3d:
            if type(assignment[0]) is int:
                props = dict(
                    {
                        "Faces": assignment,
                        "Current": amplitude,
                    }
                )
            else:
                props = dict(
                    {
                        "Objects": assignment,
                        "Current": amplitude,
                    }
                )
            if self.solution_type not in (
                maxwell_solutions.Magnetostatic,
                maxwell_solutions.DCConduction,
                maxwell_solutions.ElectricTransient,
                maxwell_solutions.TransientAPhiFormulation,
                maxwell_solutions.ElectroDCConduction,
                maxwell_solutions.TransientAPhi,
            ):
                props["Phase"] = phase

            if self.solution_type not in (
                maxwell_solutions.DCConduction,
                maxwell_solutions.ElectricTransient,
                maxwell_solutions.ElectroDCConduction,
                maxwell_solutions.ACMagneticAPhi,
            ):
                props["IsSolid"] = solid
            props["Point out of terminal"] = swap_direction

            if self.solution_type in [maxwell_solutions.ACMagneticAPhi, maxwell_solutions.TransientAPhi]:
                props["CurrentExcitationModel"] = excitation_model

        else:
            if type(assignment[0]) is str:
                props = {"Objects": assignment, "Current": amplitude, "IsPositive": swap_direction}
                if self.solution_type in [maxwell_solutions.EddyCurrent, maxwell_solutions.ACMagnetic]:
                    props["Phase"] = phase
            else:
                raise ValueError("Input must be a 2D object.")
        return self._create_boundary(name, props, "Current")

    @pyaedt_function_handler()
    def assign_translate_motion(
        self,
        assignment: str,
        coordinate_system: str | None = "Global",
        axis: str | None = "Z",
        positive_movement: bool | None = True,
        start_position: int | str | None = 0,
        periodic_translate: bool | None = True,
        negative_limit: int | str | None = 0,
        positive_limit: int | str | None = 0,
        velocity: int | str | None = 0,
        mechanical_transient: bool | None = False,
        mass: int | str | None = 1,
        damping: int | None = 0,
        load_force: int | str | None = 0,
        motion_name: str | None = None,
    ) -> BoundaryObject | bool:
        """Assign a translation motion to an object container.

        For both rotational and translational problems, the band objects must always enclose all the moving objects.

        Parameters
        ----------
        assignment : str
            Object container.
        coordinate_system : str, optional
            Coordinate system name. The default is ``"Global"``.
        axis : str or int, optional
            Coordinate system axis. The default is ``"Z"``.
            It can be a ``ansys.aedt.core.generic.constants.Axis`` enumerator value.
        positive_movement : bool, optional
            Whether movement is positive. The default is ``True``.
        start_position : float or str, optional
            Starting position of the movement. The default is ``0``. If a float
            value is used, default modeler units are applied.
        periodic_translate : bool, optional
            Whether movement is periodic. The default is ``False``.
        negative_limit : float or str, optional
            Negative limit of the movement. The default is ``0``. If a float
            value is used, the default modeler units are applied.
        positive_limit : float or str, optional
            Positive limit of the movement. The default is ``0``. If a float
            value is used, the default modeler units are applied.
        velocity : float or str, optional
            Initial velocity.
            The default is ``0``. If a float value is used, "m_per_sec" units are applied.
        mechanical_transient : bool, optional
            Whether to consider the mechanical movement. The default is ``False``.
        mass : float or str, optional
            Mechanical mass. The default is ``1``. If a float value is used, "Kg" units
            are applied.
        damping : float, optional
            Damping factor. The default is ``0``.
        load_force : float or str, optional
            Load force is positive if it's applied in the same direction as the moving vector and negative
            in the opposite direction.
            The default is ``0``. If a float value is used, "newton" units are applied.
        motion_name : str, optional
            Motion name. The default is ``None``.

        Returns
        -------
        :class:`ansys.aedt.core.modules.boundary.common.BoundaryObject` or ``False``
            Boundary object or bool if not successful.

        References
        ----------
        >>> oModule.AssignBand

        Examples
        --------
        Assign translation motion to a band cointaing all moving objects.

        >>> from ansys.aedt.core import Maxwell3d
        >>> m3d = Maxwell3d(solution_type="Transient")
        >>> m3d.modeler.create_box([0, 0, 0], [10, 10, 10], name="Inner_Box")
        >>> m3d.modeler.create_box([0, 0, 0], [30, 20, 20], name="Outer_Box")
        >>> m3d.assign_translate_motion("Outer_Box", velocity=1, mechanical_transient=True)
        >>> m3d.release_desktop()

        """
        if self.solution_type != SolutionsMaxwell3D.Transient:
            raise AEDTRuntimeError("Motion applies only to the Transient setup.")

        if not motion_name:
            motion_name = generate_unique_name("Motion")
        object_list = self.modeler.convert_to_selections(assignment, True)
        props = dict(
            {
                "Move Type": "Translate",
                "Coordinate System": coordinate_system,
                "PostProcessing Coordinate System": coordinate_system,
                "Axis": GeometryOperators.cs_axis_str(axis),
                "Is Positive": positive_movement,
                "InitPos": self._arg_with_units(start_position),
                "TranslatePeriodic": periodic_translate,
                "NegativePos": self._arg_with_units(negative_limit),
                "PositivePos": self._arg_with_units(positive_limit),
                "Consider Mechanical Transient": mechanical_transient,
                "Velocity": self._arg_with_units(velocity, "m_per_sec"),
                "Mass": self._arg_with_units(mass, "Kg"),
                "Damping": str(damping),
                "Load Force": self._arg_with_units(load_force, "newton"),
                "Objects": object_list,
            }
        )
        return self._create_boundary(motion_name, props, "Band")

    @pyaedt_function_handler()
    def assign_rotate_motion(
        self,
        assignment: str,
        coordinate_system: str | None = "Global",
        axis: str | int | Gravity | None = "Z",
        positive_movement: bool | None = True,
        start_position: int | str | float | None = 0,
        has_rotation_limits: bool | None = True,
        negative_limit: int | str | float | None = 0,
        positive_limit: int | str | float | None = 360,
        non_cylindrical: bool | None = False,
        mechanical_transient: bool | None = False,
        angular_velocity: int | float | str | None = "0rpm",
        inertia: float | None = 1,
        damping: float | None = 0,
        load_torque: int | float | str | None = "0newton",
    ) -> BoundaryObject:
        """Assign a rotation motion to an object container.

        For both rotational and translational problems, the band objects must always enclose all the moving objects.

        Parameters
        ----------
        assignment : str,
            Object container.
        coordinate_system : str, optional
            Coordinate system name. The default is ``"Global"``.
        axis : str or int, optional
            Coordinate system axis. The default is ``"Z"``.
            It can be a ``ansys.aedt.core.generic.constants.Axis`` enumerator value.
        positive_movement : bool, optional
            Whether the movement is positive. The default is ``True``.
        start_position : float or str, optional
            Starting position of the movement. The default is ``0``. If a float value
            is used, "deg" units are applied.
        has_rotation_limits : bool, optional
            Whether there is a limit in rotation. The default is ``False``.
        negative_limit : float or str, optional
            Negative limit of the movement. The default is ``0``. If a float value is
            used, "deg" units are applied.
        positive_limit : float or str, optional
            Positive limit of the movement. The default is ``360``. If a float value is used,
            "deg" units are applied.
        non_cylindrical : bool, optional
            Whether to consider non-cylindrical rotation. The default is ``False``.
        angular_velocity : float or str, optional
            Movement velocity. The default is ``"0rpm"``. If a float value is used,
            "rpm" units are applied.
        mechanical_transient : bool, optional
            Whether to consider mechanical movement. The default is ``False``.
        inertia : float, optional
            Mechanical inertia. The default is ``1``.
        damping : float, optional
            Damping factor. The default is ``0``.
        load_torque : float or str, optional
            Load torque sign is determined based on the moving vector, using the right-hand rule.
            The default is ``"0NewtonMeter"``. If a float value is used "NewtonMeter" units are applied.

        Returns
        -------
        :class:`ansys.aedt.core.modules.boundary.common.BoundaryObject`
            Boundary object.

        References
        ----------
        >>> oModule.AssignBand

        Examples
        --------
        Assign rotational motion to a band containing all moving objects.

        >>> from ansys.aedt.core import Maxwell2d
        >>> m2d = Maxwell2d(solution_type="TransientXY")
        >>> m2d.modeler.create_circle(origin=[0, 0, 0], radius=10, name="Circle_inner")
        >>> m2d.modeler.create_circle(origin=[0, 0, 0], radius=30, name="Circle_outer")
        >>> bound = m2d.assign_rotate_motion(assignment="Circle_outer", positive_limit=180)
        >>> m2d.release_desktop()

        """
        if self.solution_type != SolutionsMaxwell3D.Transient:
            raise AEDTRuntimeError("Motion applies only to the Transient setup.")

        names = list(self.omodelsetup.GetMotionSetupNames())
        motion_name = "MotionSetup" + str(len(names) + 1)
        object_list = self.modeler.convert_to_selections(assignment, True)
        props = dict(
            {
                "Move Type": "Rotate",
                "Coordinate System": coordinate_system,
                "Axis": GeometryOperators.cs_axis_str(axis),
                "Is Positive": positive_movement,
                "InitPos": self._arg_with_units(start_position, "deg"),
                "HasRotateLimit": has_rotation_limits,
                "NegativePos": self._arg_with_units(negative_limit, "deg"),
                "PositivePos": self._arg_with_units(positive_limit, "deg"),
                "NonCylindrical": non_cylindrical,
                "Consider Mechanical Transient": mechanical_transient,
                "Angular Velocity": self._arg_with_units(angular_velocity, "rpm"),
                "Moment of Inertia": str(inertia),
                "Damping": str(damping),
                "Load Torque": self._arg_with_units(load_torque, "NewtonMeter"),
                "Objects": object_list,
            }
        )
        return self._create_boundary(motion_name, props, "Band")

    @pyaedt_function_handler()
    def assign_voltage(
        self,
        assignment: list,
        amplitude: float | None = 1,
        name: str | None = None,
        excitation_model: str = "Single Potential",
        initial_current: float | None = 0,
        swap_direction: bool | None = False,
        phase: float | None = 0,
        has_initial_current: bool | None = False,
    ) -> BoundaryObject:
        """Assign a voltage excitation to a list of faces or edges in Maxwell 2D or a list of objects in Maxwell 2D.

        Parameters
        ----------
        assignment : list
            List of faces, objects or edges to assign a voltage excitation to.
        amplitude : float, optional
            Voltage amplitude in mV. The default is ``1``.
        name : str, optional
            Name of the excitation.
            If not provided, a random name with prefix ``Voltage`` will be generated.
        excitation_model : str, optional
            The excitation model to apply for this current excitation. Valid only A-Phi solvers.
            Possible choices are ``"Single Potential"``, ``"Double Potentials"``, and
            ``"Double Potentials with Ground"``.
            The default is ``"Single Potential"``.
        initial_current : float, optional
            The excitation's initial current. Only valid for Transient A-Phi solver.
            The default is ``0``.
        swap_direction : bool, optional
            Whether to swap the direction of the voltage drop. Valid only for A-Phi solvers. The default is ``False``.
        phase : float, optional
            The excitation phase. Only valid for AC solvers.
            The default is ``0``.
        has_initial_current : bool, optional
            Whether the excitation has an initial current.
            The default is ``False``.

        Returns
        -------
        :class:`ansys.aedt.core.modules.boundary.common.BoundaryObject`
            Boundary object.
            ``False`` when failed.

        References
        ----------
        >>> oModule.AssignVoltage

        Examples
        --------
        Create a region in Maxwell 2D and assign voltage to its edges.

        >>> from ansys.aedt.core import Maxwell2d
        >>> m2d = Maxwell2d(version="2026.1", solution_type="ElectrostaticZ")
        >>> region_id = m2d.modeler.create_region(pad_value=[500, 50, 50])
        >>> voltage = m2d.assign_voltage(assignment=region_id.edges, amplitude=0, name="GRD")
        >>> m2d.release_desktop()

        Create a region in Maxwell 3D and assign voltage to its edges.

        >>> from ansys.aedt.core import Maxwell3d
        >>> m3d = Maxwell3d(version="2026.1", solution_type="Electrostatic")
        >>> region_id = m3d.modeler.create_box([0, 0, 0], [10, 10, 10])
        >>> voltage = m3d.assign_voltage(assignment=region_id.faces, amplitude=0, name="GRD")
        >>> m3d.release_desktop()

        """
        if isinstance(amplitude, (int, float)):
            amplitude = f"{amplitude}mV"

        if isinstance(initial_current, (int, float)):
            initial_current = f"{initial_current}A"

        name = name or generate_unique_name("Voltage")
        assignment = self.modeler.convert_to_selections(assignment, True)
        is_maxwell_2d = self.design_type == "Maxwell 2D"
        object_names_set = set(self.modeler.object_names)
        assignment_key = "Edges" if is_maxwell_2d else "Faces"
        voltage_boundary_type = "Voltage"

        props = {"Voltage" if not is_maxwell_2d else "Value": amplitude, "Objects": [], assignment_key: []}

        if self.solution_type == SolutionsMaxwell3D.TransientAPhi:
            voltage_boundary_type = "VoltageAPhi"
            props.pop("Voltage")
            props["VoltageAPhi"] = amplitude
            props["VoltageAPhiInitialCurrent"] = initial_current
            props["VoltageAPhiHasInitialCurrent"] = has_initial_current
            props["VoltageAPhiExcitationModel"] = excitation_model
            props["VoltageAPhi_Point_out_of_terminal"] = swap_direction

        elif self.solution_type == SolutionsMaxwell3D.ACMagneticAPhi:
            props["phase"] = phase
            props["VoltageAPhi_Point_out_of_terminal"] = swap_direction
            props["VoltageAPhiExcitationModel"] = excitation_model

        for element in assignment:
            if isinstance(element, str) and element in object_names_set:
                props["Objects"].append(element)
            else:
                props[assignment_key].append(element)

        return self._create_boundary(name, props, voltage_boundary_type)

    @pyaedt_function_handler()
    def assign_voltage_drop(
        self,
        assignment: list,
        amplitude: float | None = 1,
        swap_direction: bool | None = False,
        name: str | None = None,
    ):
        """Assign a voltage drop across a list of faces to a specific value.

        The voltage drop applies only to sheet objects. It is available only for Magnetostatic 3D.

        Parameters
        ----------
        assignment : list
            List of faces to assign a voltage drop to.
        amplitude : float, optional
            Voltage amplitude in mV. The default is ``1``.
        swap_direction : bool, optional
            Whether to swap the direction. The default value is ``False``.
        name : str, optional
            Name of the excitation.
            If not provided, a random name with prefix ``VoltageDrop`` will be generated.

        Returns
        -------
        :class:`ansys.aedt.core.modules.boundary.common.BoundaryObject`
            Boundary object.
            ``False`` when failed.

        References
        ----------
        >>> oModule.AssignVoltageDrop

        Examples
        --------
        Create a cylinder in Maxwell 3D and assign voltage drop to one of its face.

        >>> from ansys.aedt.core import Maxwell3d
        >>> m3d = Maxwell3d(solution_type="Magnetostatic")
        >>> cylinder = m3d.modeler.create_cylinder(origin=[0, 0, 0], radius=5, height=15, orientation="Z")
        >>> m3d.assign_voltage_drop(assignment=cylinder.top_face_z, amplitude="1V", name="Volt", swap_direction=False)
        >>> m3d.release_desktop()

        """
        if isinstance(amplitude, (int, float)):
            amplitude = str(amplitude) + "mV"

        if not name:
            name = generate_unique_name("VoltageDrop")
        assignment = self.modeler.convert_to_selections(assignment, True)

        props = dict({"Faces": assignment, "Voltage Drop": amplitude, "Point out of terminal": swap_direction})
        return self._create_boundary(name, props, "VoltageDrop")

    @pyaedt_function_handler()
    def assign_floating(
        self, assignment: list, charge_value: int | float | None = 0, name: str | None = None
    ) -> BoundaryObject:
        """Assign floating excitation to model conductors at unknown potentials
        and specify the total charge on the conductor.

        Parameters
        ----------
        assignment : list of int, :class:`ansys.aedt.core.modeler.cad.object3d.Object3d`,
                    :class:`ansys.aedt.core.modeler.elements_3d.FacePrimitive` or str
            List of objects or faces to assign the excitation to.
        charge_value : int, float, optional
            Charge value in Coloumb.
            If not provided, The default is ``0``.
        name : str, optional
            Name of the excitation.
            If not provided, a random name with prefix "Floating" will be generated.

        Returns
        -------
        :class:`ansys.aedt.core.modules.Boundary.BoundaryObject`
            Boundary object.
            ``False`` when failed.

        References
        ----------
        >>> oModule.AssignFloating

        Examples
        --------
        Assign a floating excitation for a Maxwell 2D Electrostatic design.

        >>> from ansys.aedt.core import Maxwell2d
        >>> m2d = Maxwell2d(version="2026.1")
        >>> m2d.solution_type = SolutionsMaxwell2D.ElectroStaticXY
        >>> rect = m2d.modeler.create_rectangle([0, 0, 0], [3, 1], name="Rectangle1")
        >>> floating = m2d.assign_floating(assignment=rect, charge_value=3, name="floating_test")
        >>> m2d.release_desktop()

        Assign a floating excitation for a Maxwell 3D Electrostatic design providing an object.

        >>> from ansys.aedt.core import Maxwell3d
        >>> m3d = Maxwell3d(version="2026.1")
        >>> m3d.solution_type = SolutionsMaxwell3D.ElectroStatic
        >>> box = m3d.modeler.create_box([0, 0, 0], [10, 10, 10], name="Box1")
        >>> floating = m3d.assign_floating(assignment=box, charge_value=3)

        Assign a floating excitation providing a list of faces.

        >>> floating1 = m3d.assign_floating(assignment=[box.faces[0], box.faces[1]], charge_value=3)
        >>> m3d.release_desktop()

        """
        if self.solution_type not in (SolutionsMaxwell3D.ElectroStatic, SolutionsMaxwell3D.ElectricTransient):
            raise AEDTRuntimeError(
                "Assign floating excitation is only valid for electrostatic or electric transient solvers."
            )

        if not isinstance(assignment, list):
            assignment = [assignment]

        if isinstance(charge_value, (int, float)):
            charge_value = str(charge_value)

        if self.is3d and all([isinstance(a, FacePrimitive) for a in assignment]):
            assignment_type = "Faces"
        else:
            assignment_type = "Objects"

        assignment = self.modeler.convert_to_selections(assignment, True)

        props = dict({assignment_type: assignment, "Value": charge_value})

        if not name:
            name = generate_unique_name("Floating")

        return self._create_boundary(name, props, "Floating")

    @pyaedt_function_handler()
    def assign_winding(
        self,
        assignment: list | None = None,
        winding_type: str | None = "Current",
        is_solid: bool | None = True,
        current: float | None = 1,
        resistance: float | None = 0,
        inductance: float | None = 0,
        voltage: float | None = 0,
        parallel_branches: int | None = 1,
        phase: float | None = 0,
        name: str | None = None,
        dc_current: float | str | None = None,
        dc_voltage: float | str | None = None,
    ) -> BoundaryObject | bool:
        """Assign a winding to a Maxwell design.

        Parameters
        ----------
        assignment : list, optional
            List of faces to create the coil terminal on.
            The default is ``None``.
        winding_type : str, optional
            Type of the winding. Options are ``"Current"``, ``"Voltage"``,
            ``"External"``, and ``"PWM Voltage"``. The default is ``"Current"``.
        is_solid : bool, optional
            Whether the winding is the solid type. The default is ``True``. If ``False``,
            the winding is the stranded type.
        current : float, optional
            Value of the current in amperes. The default is ``1``.
        resistance : float, optional
            Resistance in ohms. The default is ``0``.
        inductance : float, optional
            Inductance in Henry (H). The default is ``0``.
        voltage : float, optional
            Voltage value. The default is ``0``.
        parallel_branches : int, optional
            Number of parallel branches. The default is ``1``.
        phase : float, optional
            Value of the phase delay in degrees. The default is ``0``.
        name : str, optional
            Name of the winding. The default is ``None``,
            in which case a random name with prefix ``Winding`` will be generated.
        dc_current : float or str, optional
            DC current of a ``"Current"`` winding, in amperes when a number.
            Only for AC Magnetic designs that include DC fields (``"AC Magnetic with DC"``).
            The default is ``None``, in which case no DC current is set.
        dc_voltage : float or str, optional
            DC voltage of a ``"Voltage"`` winding, in volts when a number.
            Only for AC Magnetic designs that include DC fields (``"AC Magnetic with DC"``).
            The default is ``None``, in which case no DC voltage is set.

        Returns
        -------
        :class:`ansys.aedt.core.modules.boundary.common.BoundaryObject`
            Bounding object for the winding, otherwise only the bounding object.
            ``False`` when failed.

        References
        ----------
        >>> oModule.AssignWindingGroup

        Examples
        --------
        Assign a winding for a Maxwell 2D Transient design.

        >>> from ansys.aedt.core import Maxwell2d
        >>> m2d = Maxwell2d(solution_type="TransientZ")
        >>> for i, name in enumerate(["PhaseA", "PhaseB", "PhaseC"]):
        ...     rect = m2d.modeler.create_rectangle([i * 20, 0, 0], [10, 10], material="copper")
        ...     m2d.assign_winding(rect.name, winding_type="PWM Voltage", is_solid=False, resistance=1, name=name)
        >>> m2d.desktop_class.close_desktop()

        Assign a winding with a DC current to a Maxwell 3D AC Magnetic design that includes DC fields.

        >>> from ansys.aedt.core import Maxwell3d
        >>> m3d = Maxwell3d(solution_type="AC Magnetic with DC")
        >>> coil = m3d.modeler.create_torus(
        ...     origin=[0.0, 0.0, 0.0], major_radius=1.0, minor_radius=0.1, axis="Z", name="coil", material="copper"
        ... )
        >>> coil.section(plane="XZ")
        >>> terminal, other_side = m3d.modeler.separate_bodies(assignment=f"{coil.name}_Section1")
        >>> m3d.modeler.delete(assignment=other_side.name)
        >>> winding = m3d.assign_winding(winding_type="Current", current=0.5, dc_current=3, name="biased")
        >>> coil_terminal = m3d.assign_coil(assignment=[terminal.name], conductors_number=1, name="Coil_terminal")
        >>> m3d.add_winding_coils(assignment=winding.name, coils=[coil_terminal.name])
        >>> m3d.desktop_class.close_desktop()

        """
        if not name:
            name = generate_unique_name("Winding")

        props = dict(
            {
                "Type": winding_type,
                "IsSolid": is_solid,
                "Current": self.value_with_units(current, "A"),
                "Resistance": self.value_with_units(resistance, "ohm"),
                "Inductance": self.value_with_units(inductance, "H"),
                "Voltage": self.value_with_units(voltage, "V"),
                "ParallelBranchesNum": str(parallel_branches),
                "Phase": self.value_with_units(phase, "deg"),
            }
        )

        if dc_current is not None or dc_voltage is not None:
            if self.solution_type != SolutionsMaxwell3D.ACMagneticwithDC:
                raise AEDTRuntimeError(
                    "DC values of a winding are only available with `AC Magnetic with DC` solutions."
                )
            if winding_type == "Current" and dc_voltage is None:
                props["DC Current"] = self.value_with_units(dc_current, "A")
            elif winding_type == "Voltage" and dc_current is None:
                props["DC Voltage"] = self.value_with_units(dc_voltage, "V")
            else:
                raise AEDTRuntimeError(
                    "A `Current` winding takes `dc_current` and a `Voltage` winding takes `dc_voltage`."
                )
        bound = self._create_boundary(name, props, "Winding")
        if bound:
            if assignment is None:
                assignment = []
            if type(assignment) is not list:
                assignment = [assignment]
            coil_names = []
            for coil in assignment:
                c = self.assign_coil(coil)
                if c:
                    coil_names.append(c.name)

            if coil_names:
                self.add_winding_coils(bound.name, coil_names)
            return bound
        return False

    @pyaedt_function_handler()
    def add_winding_coils(self, assignment: str, coils: list) -> bool:
        """Add coils to the winding.

        Parameters
        ----------
        assignment : str
            Name of the winding.
        coils : list
            List of the coil names.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oModule.AddWindingTerminals
        >>> oModule.AddWindingCoils

        Examples
        --------
        Add a coil to the winding for a Maxwell 2D Transient design.

        >>> from ansys.aedt.core import Maxwell2d
        >>> m2d = Maxwell2d(solution_type="TransientZ")
        >>> terminal = m2d.modeler.create_rectangle(origin=[0, 0, 0], sizes=[10, 5])
        >>> coil = m2d.assign_coil(assignment=terminal.name, conductors_number=5)
        >>> winding = m2d.assign_winding(current=3, is_solid=False)
        >>> m2d.add_winding_coils(assignment=winding.name, coils=coil.name)
        >>> m2d.release_desktop()

        """
        if self.modeler._is3d:
            self.oboundary.AddWindingTerminals(assignment, coils)
        else:
            self.oboundary.AddWindingCoils(assignment, coils)
        return True

    @pyaedt_function_handler()
    def assign_coil(
        self,
        assignment: list,
        conductors_number: int | None = 1,
        polarity: str | None = "Positive",
        name: str | None = None,
    ) -> BoundaryObject | bool:
        """Assign coils to a list of objects or face IDs.

        Parameters
        ----------
        assignment : list
            List of objects, objects name or face IDs.
        conductors_number : int, optional
            Number of conductors. The default is ``1``.
        polarity : str, optional
            Type of the polarity. The default is ``"Positive"``.
        name : str, optional
            Name of the coil. The default is ``None``,
            in which case a random name with prefix "Coil" will be generated.

        Returns
        -------
        :class:`ansys.aedt.core.modules.boundary.common.BoundaryObject`
            Bounding object for the winding, otherwise only the bounding object.
            ``False`` when failed.

        References
        ----------
        >>> oModule.AssignCoil

        Examples
        --------
        Assign coil terminal to an object for a Maxwell 2D Transient design.

        >>> from ansys.aedt.core import Maxwell2d
        >>> m2d = Maxwell2d(solution_type="TransientZ")
        >>> terminal = m2d.modeler.create_rectangle(origin=[0, 0, 0], sizes=[10, 5])
        >>> coil = m2d.assign_coil(assignment=[terminal], conductors_number=5, name="Coil")
        >>> m2d.release_desktop()

        """
        if polarity.lower() == "positive":
            point = False
        else:
            point = True

        assignment = self.modeler.convert_to_selections(assignment, True)

        if not name:
            name = generate_unique_name("Coil")

        if isinstance(assignment[0], str):
            if self.modeler._is3d:
                props = dict(
                    {"Objects": assignment, "Conductor number": str(conductors_number), "Point out of terminal": point}
                )
                bound_type = "CoilTerminal"
            else:
                props = dict(
                    {
                        "Objects": assignment,
                        "Conductor number": str(conductors_number),
                        "PolarityType": polarity.lower(),
                    }
                )
                bound_type = "Coil"
        else:
            if self.modeler._is3d:
                props = dict(
                    {"Faces": assignment, "Conductor number": str(conductors_number), "Point out of terminal": point}
                )
                bound_type = "CoilTerminal"
            else:
                raise AEDTRuntimeError("Face Selection is not allowed in Maxwell 2D. Provide a 2D object.")

        return self._create_boundary(name, props, bound_type)

    @pyaedt_function_handler()
    def assign_force(
        self,
        assignment: list,
        coordinate_system: str | None = "Global",
        is_virtual: bool | None = True,
        force_name: str | None = None,
    ) -> MaxwellForce:
        """Assign a force to one or more objects.

        Force assignment can be calculated based upon the solver type.
        For 3D solvers the available solution types are: ``Magnetostatic``,
        ``Electrostatic``, ``Eddy Current``, ``Transient`` and ``Electric Transient``.
        For 2D solvers the available solution types are: ``Magnetostatic``,
        ``Electrostatic``, ``Eddy Current`` and ``Transient``.

        Parameters
        ----------
        assignment : str, list
            One or more objects to assign the force to.
        coordinate_system : str, optional
            Name of the reference coordinate system. The default is ``"Global"``.
        is_virtual : bool, optional
            Whether the force is virtual. The default is ``True.``
        force_name : str, optional
            Name of the force. The default is ``None``, in which case the default
            name is used.

        Returns
        -------
        MaxwellForce
            MaxwellForce object when successful.

        Raises
        ------
        AEDTRuntimeError
            If the method in creating the boundary fails.

        References
        ----------
        >>> oModule.AssignForce

        Examples
        --------
        Assign virtual force to a magnetic object:

        >>> from ansys.aedt.core import Maxwell3d
        >>> m3d = Maxwell3d()
        >>> iron_object = m3d.modeler.create_box([0, 0, 0], [2, 10, 10], name="iron")
        >>> magnet_object = m3d.modeler.create_box([10, 0, 0], [2, 10, 10], name="magnet")
        >>> m3d.assign_material(iron_object, "iron")
        >>> m3d.assign_material(magnet_object, "NdFe30")
        >>> force = m3d.assign_force([iron_object.name], is_virtual=True, force_name="force_iron")

        Assign Lorentz force to a conductor:

        >>> conductor1 = m3d.modeler.create_box([0, 0, 0], [1, 1, 10], name="conductor1")
        >>> conductor2 = m3d.modeler.create_box([10, 0, 0], [1, 1, 10], name="conductor2")
        >>> m3d.assign_material(conductor1, "copper")
        >>> m3d.assign_material(conductor2, "copper")
        >>> force2 = m3d.assign_force([conductor1.name], is_virtual=False, force_name="force_copper")
        >>> m3d.release_desktop()

        """
        if self.solution_type in (SolutionsMaxwell3D.ACConduction, SolutionsMaxwell3D.DCConduction):
            raise AEDTRuntimeError("Solution type has no 'Matrix' parameter.")

        assignment = self.modeler.convert_to_selections(assignment, True)
        if not force_name:
            force_name = generate_unique_name("Force")
        if self.design_type == "Maxwell 3D":
            prop = dict(
                {
                    "Name": force_name,
                    "Reference CS": coordinate_system,
                    "Is Virtual": is_virtual,
                    "Objects": assignment,
                }
            )
        else:
            prop = dict(
                {
                    "Name": force_name,
                    "Reference CS": coordinate_system,
                    "Objects": assignment,
                }
            )
        return self._create_boundary(force_name, prop, "Force")

    @pyaedt_function_handler()
    def assign_torque(
        self,
        assignment: list,
        coordinate_system: str | None = "Global",
        is_positive: bool | None = True,
        is_virtual: bool | None = True,
        axis: str | None = "Z",
        torque_name: str | None = None,
    ) -> MaxwellTorque:
        """Assign a torque to one or more objects.

        Torque assignment can be calculated based upon the solver type.
        For 3D solvers the available solution types are: ``Magnetostatic``,
        ``Electrostatic``, ``Eddy Current``, ``Transient`` and ``Electric Transient``.
        For 2D solvers the available solution types are: ``Magnetostatic``,
        ``Electrostatic``, ``Eddy Current`` and ``Transient``.

        Parameters
        ----------
        assignment : str or list
           One or more objects to assign the torque to.
        coordinate_system : str, optional
            Name of the reference coordinate system. The default is ``"Global"``.
        is_positive : bool, optional
            Whether the torque is positive. The default is ``True``.
        is_virtual : bool, optional
            Whether the torque is virtual. The default is ``True``.
        axis : str, optional
            Axis to apply the torque to. The default is ``"Z"``.
        torque_name : str, optional
            Name of the torque. The default is ``None``, in which
            case the default name is used.

        Returns
        -------
        MaxwellTorque
            MaxwellTorque object when successful.

        Raises
        ------
        AEDTRuntimeError
            If the method in creating the boundary fails.

        References
        ----------
        >>> oModule.AssignTorque

        Examples
        --------
        Assign virtual torque to an object:

        >>> from ansys.aedt.core import Maxwell3d
        >>> m3d = Maxwell3d(solution_type="Transient")
        >>> cylinder = m3d.modeler.create_cylinder(origin=[0, 0, 0], orientation="Z", radius=3, height=21)
        >>> m3d.assign_torque(assignment=[cylinder.name], axis="Z", is_virtual=True, torque_name="torque")
        >>> m3d.release_desktop()

        """
        if self.solution_type in (SolutionsMaxwell3D.ACConduction, SolutionsMaxwell3D.DCConduction):
            raise AEDTRuntimeError("Solution Type has not Matrix Parameter")

        if self.solution_type == SolutionsMaxwell3D.Transient:
            is_virtual = True
        assignment = self.modeler.convert_to_selections(assignment, True)
        if not torque_name:
            torque_name = generate_unique_name("Torque")
        if self.design_type == "Maxwell 3D":
            prop = dict(
                {
                    "Name": torque_name,
                    "Is Virtual": is_virtual,
                    "Coordinate System": coordinate_system,
                    "Axis": axis,
                    "Is Positive": is_positive,
                    "Objects": assignment,
                }
            )
        else:
            prop = dict(
                {
                    "Name": torque_name,
                    "Coordinate System": coordinate_system,
                    "Is Positive": is_positive,
                    "Objects": assignment,
                }
            )
        return self._create_boundary(torque_name, prop, "Torque")

    @pyaedt_function_handler()
    def solve_inside(self, name: str, activate: bool | None = True) -> bool:
        """Solve inside to generate a solution inside an object.

        With this method, Maxwell will create a mesh inside the object and generate the solution from the mesh.
        In Maxwell, by default when an object is created ``solve inside`` is already enabled.

        Parameters
        ----------
        name : str
            Name of the object to generate the solution into.

        activate : bool, optional
            The default value is ``True``.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oEditor.ChangeProperty

        Examples
        --------
        Disable ``solve inside`` of an object.

        >>> from ansys.aedt.core import Maxwell3d
        >>> m3d = Maxwell3d(version="2026.1", solution_type="Transient", new_desktop=False)
        >>> cylinder = m3d.modeler.create_cylinder(origin=[0, 0, 0], orientation="Z", radius=3, height=21)
        >>> m3d.solve_inside(name=cylinder.name, activate=False)
        >>> m3d.release_desktop()

        """
        self.modeler[name].solve_inside = activate
        return True

    @pyaedt_function_handler()
    def set_initial_angle(self, motion_setup: str, angle: float) -> bool:
        """Set the initial angle for motion setup.

        Parameters
        ----------
        motion_setup : str
            Name of the motion setup.
        angle : float
            Value of the angle in degrees.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oDesign.ChangeProperty

        Examples
        --------
        Set the initial angle in a motion setup.

        >>> from ansys.aedt.core import Maxwell2d
        >>> m2d = Maxwell2d(solution_type="TransientXY")
        >>> m2d.modeler.create_circle(origin=[0, 0, 0], radius=20, name="Inner")
        >>> m2d.modeler.create_circle(origin=[0, 0, 0], radius=21, name="Outer")
        >>> bound = m2d.assign_rotate_motion(assignment="Outer", negative_limit=0, positive_limit=300)
        >>> m2d.set_initial_angle(motion_setup=bound.name, angle=5)
        >>> m2d.release_desktop()

        """
        self.odesign.ChangeProperty(
            [
                "NAME:AllTabs",
                [
                    "NAME:Maxwell2D",
                    ["NAME:PropServers", "ModelSetup:" + motion_setup],
                    ["NAME:ChangedProps", ["NAME:Initial Position", "Value:=", angle]],
                ],
            ]
        )
        return True

    @pyaedt_function_handler()
    def assign_symmetry(self, assignment: list, symmetry_name: str | None = None, is_odd: bool | None = True) -> bool:
        """Assign symmetry boundary.

        This boundary condition defines a plane of geometric or magnetic symmetry in a structure.
        Assign it only to the outer edges or surfaces of the problem region in 2D and 3D respectiveley.

        Parameters
        ----------
        assignment : list
            List IDs or :class:`ansys.aedt.core.modeler.elements_3d.EdgePrimitive` or
            :class:`ansys.aedt.core.modeler.elements_3d.FacePrimitive`.
        symmetry_name : str, optional
            Name of the symmetry.
        is_odd : bool, optional
            Type of the symmetry. The default is ``True`,` in which case the H field
            is tangential to the boundary. If ``False``, the H field is normal to
            the boundary.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oModule.AssignSymmetry

        Examples
        --------
        Create a rectangle and assign symmetry boundary to one of its edges.

        >>> from ansys.aedt.core import Maxwell2d
        >>> m2d = Maxwell2d()
        >>> rect = m2d.modeler.create_rectangle(origin=[0, 0, 0], sizes=[10, 30])
        >>> m2d.assign_symmetry(assignment=rect.top_edge_x, symmetry_name="symmetry1")
        >>> m2d.release_desktop()

        """
        if symmetry_name is None:
            symmetry_name = generate_unique_name("Symmetry")

        prop = {}
        if assignment:
            if self.design_type == "Maxwell 2D":
                assignment = self.modeler.convert_to_selections(assignment, True)
                prop = dict({"Name": symmetry_name, "Edges": assignment, "IsOdd": is_odd})
            else:
                assignment = self.modeler.convert_to_selections(assignment, True)
                prop = dict({"Name": symmetry_name, "Faces": assignment, "IsOdd": is_odd})
        else:
            raise ValueError("At least one edge must be provided.")
        return self._create_boundary(symmetry_name, prop, "Symmetry")

    @pyaedt_function_handler()
    def assign_current_density(
        self,
        assignment: list,
        current_density_name: str | None = None,
        phase: str | None = "0deg",
        current_density_x: str | None = "0",
        current_density_y: str | None = "0",
        current_density_z: str | None = "0",
        current_density_2d: str | None = "0",
        coordinate_system: str | None = "Global",
        coordinate_system_type: str | None = "Cartesian",
    ) -> bool:
        """Assign current density to a single or list of entities.

        For 3D design this method specifies the x-, y-, and z-components of the current density in a conduction path.

        Parameters
        ----------
        assignment : list
            Objects to assign the current to.
        current_density_name : str, optional
            Current density name.
            If no name is provided a random name is generated.
        phase : str, optional
            Current density phase.
            Available units are 'deg', 'degmin', 'degsec' and 'rad'.
            Default value is 0deg.
        current_density_x : str, optional
            Current density X coordinate value for 3D design.
            Default value is 0 A/m2.
        current_density_y : str, optional
            Current density Y coordinate value for 3D design.
            Default value is 0 A/m2.
        current_density_z : str, optional
            Current density Z coordinate value for 3D design.
            Default value is 0 A/m2.
        current_density_2d : str, optional
            Current density 2D value for 2D design.
            Default value is 0 A/m2.
        coordinate_system : str, optional
            Coordinate system name.
            Default value is 'Global'.
        coordinate_system_type : str, optional
            Coordinate system cartesian.
            Possible values can be ``"Cartesian"``, ``"Cylindrical"``, and ``"Spherical"``.
            Default value is ``"Cartesian"``.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oModule.AssignCurrentDensity

        Examples
        --------
        Assign current density to an object in Magnetostatic 2D.

        >>> from ansys.aedt.core import Maxwell2d
        >>> m2d = Maxwell2d(solution_type="Magnetostatic")
        >>> coil = m2d.modeler.create_rectangle(origin=[0, 0, 0], sizes=[10, 5])
        >>> m2d.assign_current_density(assignment=[coil], current_density_2d="5", current_density_name="J")
        >>> m2d.release_desktop()

        """
        maxwell_solutions = SolutionsMaxwell3D

        if self.solution_type not in (
            maxwell_solutions.EddyCurrent,
            maxwell_solutions.ACMagnetic,
            maxwell_solutions.Magnetostatic,
            maxwell_solutions.Transient,
        ):
            raise AEDTRuntimeError(
                "Current density can only be applied to `Eddy Current`, `ACMagnetic`, `Magnetostatic`,"
                " and 2D Transient solution types."
            )
        if re.compile(r"(\d+)\s*(\w+)").match(phase).groups()[1] not in ["deg", "degmin", "degsec", "rad"]:
            raise ValueError("Invalid phase unit.")
        if coordinate_system_type not in ("Cartesian", "Cylindrical", "Spherical"):
            raise ValueError("Invalid coordinate system.")

        if current_density_name is None:
            current_density_name = generate_unique_name("CurrentDensity")
        objects_list = self.modeler.convert_to_selections(assignment, True)

        try:
            if self.modeler._is3d:
                if self.solution_type == maxwell_solutions.Transient:
                    raise AEDTRuntimeError(
                        "Current density can only be applied to Eddy Current or Magnetostatic solution types."
                    )

                common_props = {
                    "Objects": objects_list,
                    "CurrentDensityX": current_density_x,
                    "CurrentDensityY": current_density_y,
                    "CurrentDensityZ": current_density_z,
                    "CoordinateSystem Name": coordinate_system,
                    "CoordinateSystem Type": coordinate_system_type,
                }

                if len(objects_list) > 1:
                    current_density_group_names = []
                    for x in range(0, len(objects_list)):
                        current_density_group_names.append(current_density_name + f"_{str(x + 1)}")
                    bound_props = {"items": current_density_group_names}
                    if self.solution_type in [maxwell_solutions.EddyCurrent, maxwell_solutions.ACMagnetic]:
                        common_props["Phase"] = phase
                    bound_props[current_density_group_names[0]] = common_props.copy()
                    bound_name = current_density_group_names[0]
                    bound_type = "CurrentDensityGroup"
                else:
                    if self.solution_type in [maxwell_solutions.EddyCurrent, maxwell_solutions.ACMagnetic]:
                        common_props["Phase"] = phase
                    bound_props = common_props
                    bound_name = current_density_name
                    bound_type = "CurrentDensity"
            else:
                common_props = {
                    "Objects": objects_list,
                    "Value": current_density_2d,
                    "CoordinateSystem": "",
                }
                if len(objects_list) > 1:
                    current_density_group_names = []
                    for x in range(0, len(objects_list)):
                        current_density_group_names.append(current_density_name + f"_{str(x + 1)}")
                    bound_props = {"items": current_density_group_names}
                    if self.solution_type in [maxwell_solutions.EddyCurrent, maxwell_solutions.ACMagnetic]:
                        common_props["Phase"] = phase
                    bound_props[current_density_group_names[0]] = common_props.copy()
                    bound_name = current_density_group_names[0]
                    bound_type = "CurrentDensityGroup"
                else:
                    if self.solution_type in [maxwell_solutions.EddyCurrent, maxwell_solutions.ACMagnetic]:
                        common_props["Phase"] = phase
                    bound_props = common_props
                    bound_name = current_density_name
                    bound_type = "CurrentDensity"

            return self._create_boundary(bound_name, bound_props, bound_type)
        except Exception:
            raise AEDTRuntimeError("Couldn't assign current density to desired list of objects.")

    @pyaedt_function_handler()
    def assign_radiation(self, assignment: list, radiation: str | None = None) -> BoundaryObject | bool:
        """Assign radiation boundary to one or more objects.

        Radiation assignment can be calculated based upon the solver type.
        Available solution type is: ``Eddy Current``.

        Parameters
        ----------
        assignment : str, list
            One or more objects to assign the radiation to.
        radiation : str, optional
            Name of the force. The default is ``None``, in which case the default
            name is used.

        Returns
        -------
        :class:`ansys.aedt.core.modules.boundary.common.BoundaryObject`
            Radiation objects. If the method fails to execute it returns ``False``.

        References
        ----------
        >>> oModule.Radiation

        Examples
        --------
        Assign radiation boundary to one box and one face:

        >>> from ansys.aedt.core import Maxwell3d
        >>> m3d = Maxwell3d()
        >>> box1 = m3d.modeler.create_box([0, 0, 0], [2, 10, 10])
        >>> box2 = m3d.modeler.create_box([10, 0, 0], [2, 10, 10])
        >>> m3d.assign_radiation([box1, box2.faces[0]])
        >>> m3d.release_desktop()

        """
        maxwell_solutions = SolutionsMaxwell3D
        if self.solution_type not in [maxwell_solutions.EddyCurrent, maxwell_solutions.ACMagnetic]:
            raise AEDTRuntimeError("Excitation applicable only to Eddy Current or AC Magnetic solution types.")
        if not radiation:
            radiation = generate_unique_name("Radiation")
        elif radiation in self.modeler.get_boundaries_name():
            radiation = generate_unique_name(radiation)

        listobj = self.modeler.convert_to_selections(assignment, True)
        props = {"Objects": [], "Faces": []}
        for sel in listobj:
            if isinstance(sel, str):
                props["Objects"].append(sel)
            elif isinstance(sel, int):
                props["Faces"].append(sel)
        return self._create_boundary(radiation, props, "Radiation")

    @pyaedt_function_handler()
    def enable_harmonic_force(
        self,
        assignment: list,
        force_type: int | None = 0,
        window_function: str | None = "Rectangular",
        use_number_of_last_cycles: bool | None = True,
        last_cycles_number: int | None = 1,
        calculate_force: str | None = "Harmonic",
    ) -> bool:
        """Enable the harmonic force calculation for the transient analysis.

        Parameters
        ----------
        assignment : list
            List of object names for force calculations.
        force_type : int, optional
            Force type. Options are ``0`` for objects, ``1`` for surface, and ``2`` for volumetric.
        window_function : str, optional
            Windowing function. Default is ``"Rectangular"``.
            Available options are: ``"Rectangular"``, ``"Tri"``, ``"Van Hann"``, ``"Hamming"``,
            ``"Blackman"``, ``"Lanczos"``, ``"Welch"``.
        use_number_of_last_cycles : bool, optional
            Use number of last cycles for force calculations. Default is ``True``.
        last_cycles_number : int, optional
            Defines the number of cycles to compute if `use_number_of_last_cycle` is ``True``.
        calculate_force : str, optional
            How to calculate force. The default is ``"Harmonic"``.
            Options are ``"Harmonic"`` and ``"Transient"``.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> odesign.EnableHarmonicForceCalculation

        Examples
        --------
        Enable harmonic force in Maxwell 3D for magnetic transient solver.

        >>> from ansys.aedt.core import Maxwell3d
        >>> m3d = Maxwell3d(solution_type="Transient")
        >>> cylinder = m3d.modeler.create_cylinder(origin=[0, 0, 0], orientation="Z", radius=3, height=21)
        >>> m3d.enable_harmonic_force(assignment=cylinder.name)
        >>> m3d.release_desktop()

        """
        if self.solution_type != SolutionsMaxwell3D.Transient:
            raise AEDTRuntimeError("This methods work only with Maxwell Transient Analysis.")

        assignment = self.modeler.convert_to_selections(assignment, True)
        self.odesign.EnableHarmonicForceCalculation(
            [
                "EnabledObjects:=",
                assignment,
                "ForceType:=",
                force_type,
                "WindowFunctionType:=",
                window_function,
                "UseNumberOfLastCycles:=",
                use_number_of_last_cycles,
                "NumberOfLastCycles:=",
                last_cycles_number,
                "StartTime:=",
                "0s",
                "UseNumberOfCyclesForStopTime:=",
                True,
                "NumberOfCyclesForStopTime:=",
                1,
                "StopTime:=",
                "0.01s",
                "OutputFreqRangeType:=",
                "Use All",
                "CaculateForceType:=",
                calculate_force + " Force",
            ]
        )
        return True

    @pyaedt_function_handler()
    def enable_harmonic_force_on_layout_component(
        self,
        assignment: str,
        nets: dict,
        force_type: int | None = 0,
        window_function: str | None = "Rectangular",
        use_number_of_last_cycles: bool | None = True,
        last_cycles_number: int | None = 1,
        calculate_force: str | None = "Harmonic",
        start_time: str | None = "0s",
        stop_time: str | None = "2ms",
        use_number_of_cycles_for_stop_time: bool | None = True,
        number_of_cycles_for_stop_time: int | None = 1,
        include_no_layer: bool | None = True,
    ) -> bool:
        # type: (str, dict, int, str,bool, int, str, str, str, bool, int, bool) -> bool
        """Enable the harmonic force calculation for the transient analysis.

        Parameters
        ----------
        assignment : str
            Name of layout component to apply harmonic forces to.
        nets : dict
            Dictionary containing nets and layers to enable harmonic forces on.
        force_type : int, optional
            Force Type. ``0`` for Objects, ``1`` for Surface, ``2`` for volumetric.
        window_function : str, optional
            Windowing function. Default is ``"Rectangular"``.
            Available options are: ``"Rectangular"``, ``"Tri"``, ``"Van Hann"``, ``"Hamming"``,
            ``"Blackman"``, ``"Lanczos"``, ``"Welch"``.
        use_number_of_last_cycles : bool, optional
            Use number Of last cycles for force calculations. Default is ``True``.
        last_cycles_number : int, optional
            Defines the number of cycles to compute if `use_number_of_last_cycle` is ``True``.
        calculate_force : str, optional
            How to calculate force. The default is ``"Harmonic"``.
            Options are ``"Harmonic"`` and ``"Transient"``.
        start_time : str, optional
            Harmonic Force Start Time. Default is ``"0s"``.
        stop_time : str, optional
            Harmonic Force Stop Time. Default is ``"2ms"``.
        use_number_of_cycles_for_stop_time : bool, optional
            Use number of cycles for force stop time calculations. Default is ``True``.
        number_of_cycles_for_stop_time : int, optional
            Number of cycles for force stop time calculations. Default is ``1``.
        include_no_layer : bool, optional
            Whether to include ``"<no-layer>"`` layer or not (used for vias). Default is ``True``.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> odesign.EnableHarmonicForceCalculation

        Examples
        --------
        Enable the harmonic force calculation on alternate layers of the first two nets
        of the ``"LC1_1"`` layout component.

        >>> from ansys.aedt.core import Maxwell3d
        >>> m3d = Maxwell3d(project="C:/Temp/layout_component.aedt", solution_type="TransientAPhiFormulation")
        >>> component = m3d.modeler.components["LC1_1"]
        >>> layers = list(component.layers.keys())
        >>> nets = list(component.nets.keys())
        >>> m3d.enable_harmonic_force_on_layout_component(
        ...     assignment=component.name,
        ...     nets={nets[0]: layers[1::2], nets[1]: layers[1::2]},
        ...     force_type=2,
        ...     calculate_force="Harmonic",
        ...     start_time="10us",
        ...     stop_time="20us",
        ... )
        True

        """
        maxwell_solutions = SolutionsMaxwell3D
        if self.solution_type not in [
            maxwell_solutions.TransientAPhiFormulation,
            maxwell_solutions.TransientAPhi,
            maxwell_solutions.EddyCurrent,
            maxwell_solutions.ACMagnetic,
        ]:
            raise AEDTRuntimeError(
                "This methods work only with Maxwell TransientAPhiFormulation Analysis and EddyCurrent or "
                "AC Magnetic solution types."
            )

        args = [
            "ForceType:=",
            force_type,
            "WindowFunctionType:=",
            window_function,
            "UseNumberOfLastCycles:=",
            use_number_of_last_cycles,
            "NumberOfLastCycles:=",
            last_cycles_number,
            "StartTime:=",
            start_time,
            "UseNumberOfCyclesForStopTime:=",
            use_number_of_cycles_for_stop_time,
            "NumberOfCyclesForStopTime:=",
            number_of_cycles_for_stop_time,
            "StopTime:=",
            stop_time,
            "OutputFreqRangeType:=",
            "Use All",
            "CaculateForceType:=",
            calculate_force + " Force",
        ]
        args2 = [
            "NAME:NetsAndLayersChoices",
            [
                "NAME:" + assignment,
                [
                    "NAME:NetLayerSetMap",
                ],
            ],
        ]
        for net, layers in nets.items():
            if include_no_layer:
                args2[1][1].append(["Name:" + net, "LayerSet:=", ["<no-layer>"] + layers])
            else:
                args2[1][1].append(["Name:" + net, "LayerSet:=", layers])
        args.append(args2)
        self.odesign.EnableHarmonicForceCalculation(args)
        return True

    @pyaedt_function_handler()
    def export_element_based_harmonic_force(
        self,
        output_directory: str | None = None,
        setup: str | None = None,
        start_frequency: float | None = None,
        stop_frequency: float | None = None,
        number_of_frequency: int | None = None,
    ) -> str:
        """Export an element-based harmonic force data to a .csv file.

        This method requires enabling element-based harmonic force before solving the model.

        Parameters
        ----------
        output_directory : str, optional
            Path for the output directory. If ``None`` pyaedt working dir will be used.
        setup : str, optional
            Name of the solution setup. If ``None``, the nominal setup is used.
        start_frequency : float, optional
            When a float is entered the Start-Stop Frequency approach is used.
        stop_frequency : float, optional
            When a float is entered, the Start-Stop Frequency approach is used.
        number_of_frequency : int, optional
            When a number is entered, the number of frequencies approach is used.

        Returns
        -------
        str
            Path to the export directory.

        References
        ----------
        >>> odesign.ExportElementBasedHarmonicForce

        Examples
        --------
        The following example shows how to set and export element based (volumetric) harmonic force.

        >>> from ansys.aedt.core import Maxwell3d
        >>> m3d = Maxwell3d(solution_type="Transient")
        >>> coil = m3d.modeler.create_rectangle(
        ...     orientation="XZ", origin=[70, 0, -11], sizes=[11, 110], name="Coil", material="copper"
        ... )
        >>> coil.sweep_around_axis(axis="Z")
        >>> terminal = m3d.modeler.create_rectangle(
        ...     orientation="XZ", origin=[70, 0, -11], sizes=[11, 110], name="Coil_terminal"
        ... )
        >>> steel = m3d.modeler.create_rectangle(
        ...     orientation="XZ", origin=[181, 0, -11], sizes=[11, 55], name="steel", material="steel_1008"
        ... )
        >>> steel.sweep_around_axis(axis="Z")
        >>> region = m3d.modeler.create_region()
        >>> m3d.assign_winding(assignment=terminal.name, is_solid=False, current="100*cos(2*PI*50*time)")
        >>> # Enable element based volumetric harmonic force and solve the model.
        >>> m3d.enable_harmonic_force(assignment=steel.name, force_type=2, calculate_force="Harmonic")
        >>> setup = m3d.create_setup()
        >>> setup.props["StopTime"] = "2/50s"
        >>> setup.props["TimeStep"] = "1/500s"
        >>> m3d.analyze(setup=setup.name, use_auto_settings=False)
        >>> # Export element based harmonic force in a .csv file.
        >>> m3d.export_element_based_harmonic_force()
        >>> m3d.release_desktop()

        """
        if self.solution_type not in (
            SolutionsMaxwell3D.Transient,
            SolutionsMaxwell3D.TransientAPhi,
            SolutionsMaxwell3D.TransientAPhiFormulation,
        ):
            raise AEDTRuntimeError("This methods work only with Maxwell Transient Analysis.")

        if not output_directory:
            output_directory = self.working_directory
        if not setup:
            setup = self.setups[0].name
        freq_option = 1
        f1 = -1
        f2 = -1
        if start_frequency and stop_frequency:
            freq_option = 2
            f1 = start_frequency
            f2 = stop_frequency
        elif number_of_frequency:
            freq_option = 3
            f1 = number_of_frequency
        self.odesign.ExportElementBasedHarmonicForce(output_directory, setup, freq_option, f1, f2)
        return output_directory

    @pyaedt_function_handler()
    def create_external_circuit(self, circuit_design: str | None = None) -> MaxwellCircuit | bool:
        """Create the external circuit including all the windings of type ``External`` in the Maxwell design.

        Parameters
        ----------
        circuit_design : str, optional
            Name of the created circuit design.
            If not provided the design name + ``_ckt`` is used.

        Returns
        -------
        :class:`ansys.aedt.core.maxwellcircuit.MaxwellCircuit`
            MaxwellCircuit object if successful, ``False`` otherwise.

        Examples
        --------
        >>> from ansys.aedt.core import Maxwell2d
        >>> m2d = Maxwell2d(solution_type="Transient")
        >>> coil = m2d.modeler.create_circle([0, 0, 0], 10, name="Coil1")
        >>> m2d.assign_winding(assignment=[coil.name], winding_type="External", name="Winding1")
        >>> cir = m2d.create_external_circuit(circuit_design="maxwell_circuit")
        >>> m2d.release_desktop()

        """
        maxwell_solutions = SolutionsMaxwell3D
        if self.solution_type not in (
            maxwell_solutions.EddyCurrent,
            maxwell_solutions.ACMagnetic,
            maxwell_solutions.Transient,
        ):
            raise AEDTRuntimeError(
                "External circuit excitation for windings is available only for Eddy Current, AC Magnetic "
                "and Transient solution types."
            )

        if not circuit_design:
            circuit_design = self.design_name + "_ckt"

        from ansys.aedt.core.maxwellcircuit import MaxwellCircuit

        circuit = MaxwellCircuit(design=circuit_design)

        wdg_keys = ["Winding", "Winding Group"]
        wdgs = []
        for wdg_key in wdg_keys:
            if wdg_key in self.excitations_by_type.keys():
                [wdgs.append(w) for w in self.excitations_by_type[wdg_key]]
        if not wdgs:
            raise AEDTRuntimeError("No windings in the Maxwell design.")

        external_wdgs = [w for w in wdgs if w.props["Type"] == "External"]

        for w in external_wdgs:
            circuit.modeler.schematic.create_winding(name=w.name)

        return circuit

    @pyaedt_function_handler()
    def edit_external_circuit(
        self, netlist_file_path: str, schematic_design_name: str | None = None, parameters: dict | None = None
    ) -> bool:
        """Edit the external circuit for the winding and allow editing of the circuit parameters.

        Parameters
        ----------
        netlist_file_path : str
            Path to the circuit netlist file.
        schematic_design_name : str, optional
            Name of the schematic design.
        parameters : dict, optional
            Name and value of the circuit parameters.
            Parameters must be provided as a dictionary, where the key is the parameter name
            and the value is the parameter value.
            If the dictionary is provided, the ``netlist_file_path`` parameter is automatically
            set to an empty string.
            The default is ``None``.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oboundary.EditExternalCircuit

        Examples
        --------
        After creating a Maxwell circuit, export the netlist file and then import it to Maxwell 2D.

        >>> from ansys.aedt.core import Maxwell2d
        >>> m2d = Maxwell2d(solution_type="Transient")
        >>> coil = m2d.modeler.create_circle([0, 0, 0], 10, name="Coil1")
        >>> m2d.assign_winding(assignment=[coil.name], winding_type="External", name="Winding1")
        >>> # Create a Maxwell circuit.
        >>> circuit = m2d.create_external_circuit(circuit_design="circuit_maxwell")
        >>> windings = [
        ...     circuit.modeler.schematic.components[k]
        ...     for k in list(circuit.modeler.schematic.components.keys())
        ...     if circuit.modeler.schematic.components[k].parameters["Info"] == "Winding"
        ... ]
        >>> circuit.modeler.schematic_units = "mil"
        >>> r = circuit.modeler.schematic.create_resistor(name="R", value="1Ohm", location=[1000, 0])
        >>> v = circuit.modeler.schematic.create_component(
        ...     component_library="Sources", component_name="VSin", location=[2000, -1000], angle=0
        ... )
        >>> g = circuit.modeler.schematic.create_gnd([2000, -1300], angle=0)
        >>> windings[0].pins[1].connect_to_component(r.pins[0], use_wire=True)
        >>> r.pins[1].connect_to_component(v.pins[1], use_wire=True)
        >>> windings[0].pins[0].connect_to_component(v.pins[0], use_wire=True)
        >>> # Define the path where to export the netlist and import it in Maxwell 2D.
        >>> netlist_path = "C:/Temp/netlist.sph"
        >>> circuit.export_netlist_from_schematic(output_file=netlist_path)
        >>> m2d.edit_external_circuit(netlist_file_path=netlist_path, schematic_design_name="circuit_maxwell")
        >>> m2d.release_desktop()

        """
        sources_array, sources_type_array = [], []
        if schematic_design_name:
            if schematic_design_name not in self.design_list:
                raise AEDTRuntimeError(f"Schematic design '{schematic_design_name}' is not in design list.")

            odesign = self.desktop_class.active_design(self.oproject, schematic_design_name)
            oeditor = odesign.SetActiveEditor("SchematicEditor")

            if is_linux and settings.aedt_version == "2024.1":  # pragma: no cover
                time.sleep(1)
                self.desktop_class.close_windows()

            for comp in oeditor.GetAllComponents():
                if "Voltage Source" in oeditor.GetPropertyValue("ComponentTab", comp, "Description"):
                    name = oeditor.GetPropertyValue("PassedParameterTab", comp, "Name")
                    if not name:
                        comp_id = "V" + comp.split("@")[1].split(";")[1]
                    else:
                        comp_id = "V" + name
                elif "Current Source" in oeditor.GetPropertyValue("ComponentTab", comp, "Description"):
                    name = oeditor.GetPropertyValue("PassedParameterTab", comp, "Name")
                    if not name:
                        comp_id = "I" + comp.split("@")[1].split(";")[1]
                    else:
                        comp_id = "I" + name
                else:
                    continue

                sources_array.append(comp_id)
                refdes = oeditor.GetPropertyValue("ComponentTab", comp, "RefDes")
                comp_instance = oeditor.GetCompInstanceFromRefDes(refdes)

                if "DC" in oeditor.GetPropertyValue("ComponentTab", comp, "Description"):
                    sources_type_array.append(1)
                else:
                    source_type = comp_instance.GetPropHost().GetText("Type")
                    sources_type_array.append({"TIME": 1, "POS": 2, "SPEED": 3}.get(source_type, 0))

        names = []
        values = []
        if parameters:
            names, values = list(parameters.keys()), list(parameters.values())

        self.oboundary.EditExternalCircuit(netlist_file_path, sources_array, sources_type_array, names, values)
        return True

    @pyaedt_function_handler()
    def create_setup(self, name: str = "MySetupAuto", setup_type: int | str | None = None, **kwargs) -> SetupMaxwell:
        """Create an analysis setup for Maxwell 3D or 2D.

        Parameters
        ----------
        name : str, optional
            Name of the setup. The default is ``"MySetupAuto"``.
        setup_type : int, str, optional
            Type of the setup. Depending on the solution type, options are
            ``"AC Conduction"``, ``"DC Conduction"``, ``"EddyCurrent"``, ``"AC Magnetic"``
            ``"Electric Transient"``, ``"Electrostatic"``, ``"Magnetostatic"``,
            and ``Transient"``.
        **kwargs : dict, optional
            Available keys depend on the setup chosen.
            For more information, see :doc:`../SetupTemplatesMaxwell`.

        Returns
        -------
        :class:`ansys.aedt.core.modules.solve_setup.SetupMaxwell`
            Setup object.

        References
        ----------
        >>> oModule.InsertSetup

        Examples
        --------
        >>> from ansys.aedt.core import Maxwell3d
        >>> m3d = Maxwell3d(solution_type="EddyCurrent")
        >>> setup = m3d.create_setup(name="My_Setup", MaximumPasses=10, PercentError=2)
        >>> setup.props["Frequency"] = "50Hz"
        >>> setup.update()
        True

        Create a transient setup with a custom stop time and time step.

        >>> m3d.solution_type = "Transient"
        >>> transient_setup = m3d.create_setup(name="Transient_Setup")
        >>> transient_setup.props["StopTime"] = "20ms"
        >>> transient_setup.props["TimeStep"] = "0.5ms"
        >>> transient_setup.update()
        True

        """
        setup_keys = SetupKeys.get_setup_templates()
        setup_names_available = [name for name in dir(Setups) if not name.startswith("_")]

        if setup_type is not None and isinstance(setup_type, str) and setup_type in setup_names_available:
            setup_type = getattr(Setups, setup_type)
        else:
            setup_type = self.design_solutions.default_setup

        if not name:
            name = self.generate_unique_setup_name("MySetupAuto")
        elif name in self.setup_names:
            name = self.generate_unique_setup_name(name)
            self.logger.warning(f"Name already exists. New name assigned is {name}.")

        props = copy.deepcopy(setup_keys[setup_type])

        setup = SetupMaxwell(app=self, name=name, props=props)

        if "props" in kwargs:
            _merge_props(props, kwargs.pop("props"))
        for arg_name, arg_value in kwargs.items():
            if props[arg_name] is not None:
                props[arg_name] = arg_value

        result = setup.create()

        if not isinstance(result, SetupMaxwell):  # pragma: no cover
            raise RuntimeError("Failed to create setup.")

        return result

    @pyaedt_function_handler()
    def export_matrix(
        self,
        matrix_name: str,
        output_file: str | Path,
        setup: str | None = None,
        is_post_processed: bool | None = False,
        default_adaptive: str | None = "LastAdaptive",
        is_format_default: bool | None = True,
        width: int | None = 12,
        precision: int | None = 6,
        is_exponential: bool | None = False,
        use_independent_nominal_values: bool | None = True,
    ) -> bool:
        """Export matrix after solving.

        This method exports matrix data from the Matrix tab in the Solutions window to a .txt file.

        Parameters
        ----------
        matrix_name : str
            Matrix name to be exported.
        output_file : or :class:`pathlib.Path`
            Output file path to export matrix file to.
            Extension must be ``.txt``.
        is_format_default : bool, optional
            Whether the exported format is default or not.
            If False the custom format is set (no exponential).
        width : int, optional
            Column width.
        precision : int, optional
            Decimal precision number.
        is_exponential : bool, optional
            Whether the format number is exponential or not.
        setup : str, optional
            Name of the setup.
            If not provided, the active setup is used.
        default_adaptive : str, optional
            Adaptive setup name.
            The default is ``"LastAdaptive"``.
        is_post_processed : bool, optional
            Boolean to check if it is post processed.
            The default value is ``False``.
        use_independent_nominal_values : bool, optional
            Whether to use independent nominal values when retrieving variations.
            The default value is ``True``.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oanalysis.ExportSolnData

        Examples
        --------
        The following example shows how to export capacitance matrix from an Electrostatic solution.

        >>> from ansys.aedt.core import Maxwell3d
        >>> m3d = Maxwell3d(version="2026.1", solution_type="Electrostatic", new_desktop=False)
        >>> up_plate = m3d.modeler.create_box(origin=[0, 0, 3], sizes=[25, 25, 2], material="pec")
        >>> gap = m3d.modeler.create_box(origin=[0, 0, 2], sizes=[25, 25, 1], material="vacuum")
        >>> down_plate = m3d.modeler.create_box(origin=[0, 0, 0], sizes=[25, 25, 2], material="pec")
        >>> voltage1 = m3d.assign_voltage(assignment=down_plate.name, amplitude="0V", name="voltage1")
        >>> voltage2 = m3d.assign_voltage(assignment=up_plate.name, amplitude="1V", name="voltage2")
        >>> # Assign the matrix and analyze
        >>> from ansys.aedt.core.modules.boundary.maxwell_boundary import MatrixElectric
        >>> matrix_args = MatrixElectric(
        ...     signal_sources=[voltage2.name], ground_sources=[voltage1.name], matrix_name="Matrix"
        ... )
        >>> matrix = m3d.assign_matrix(matrix_args)
        >>> setup = m3d.create_setup()
        >>> setup.analyze()
        >>> # Export the capacitance matrix after solving
        >>> from pathlib import Path
        >>> m3d.export_matrix(matrix_name=matrix.name, output_file=Path(m3d.working_directory) / "C_matrix.txt")
        >>> m3d.release_desktop()

        """
        matrix_names_list = [matrix.name for matrix in self.boundaries if isinstance(matrix, MaxwellParameters)]
        if not matrix_names_list:
            raise AEDTRuntimeError("Matrix list is empty, can't export a valid matrix.")
        if matrix_name not in matrix_names_list:
            raise AEDTRuntimeError("Matrix name doesn't exist, provide an existing matrix name.")

        if Path(output_file).suffix != ".txt":
            raise AEDTRuntimeError("File extension must be .txt")

        analysis_setup = f"{setup} : {default_adaptive}" if setup else self.nominal_adaptive

        nominal_values = self.available_variations.nominal_variation(
            dependent_params=not use_independent_nominal_values
        )

        variations = " ".join(f"{k}=\\'{v}\\'" for k, v in nominal_values.items()) if nominal_values else ""

        try:
            if not is_format_default:
                self.oanalysis.ExportSolnData(
                    analysis_setup,
                    matrix_name,
                    is_post_processed,
                    variations,
                    str(output_file),
                    -1,
                    is_format_default,
                    width,
                    precision,
                    is_exponential,
                )
            else:
                self.oanalysis.ExportSolnData(
                    analysis_setup,
                    matrix_name,
                    is_post_processed,
                    variations,
                    str(output_file),
                )
        except Exception as e:
            raise AEDTRuntimeError("Solutions are empty. Solve before exporting.") from e

        return True

    @pyaedt_function_handler()
    # NOTE: Extend Mixin behaviour to handle Maxwell parameters
    def _create_boundary(self, name, props, boundary_type, schema=None):
        # Non Maxwell parameters cases
        if boundary_type not in ("Force", "Torque", "Matrix", "LayoutForce"):
            return super()._create_boundary(name, props, boundary_type)

        if boundary_type == "Matrix":
            bound = MaxwellMatrix(self, name, props, schema=schema)
        elif boundary_type == "Force":
            bound = MaxwellForce(self, name, props)
        elif boundary_type == "Torque":
            bound = MaxwellTorque(self, name, props)
        elif boundary_type == "LayoutForce":
            bound = MaxwellLayoutForce(self, name, props)

        result = bound.create()
        if result:
            self._boundaries[bound.name] = bound
            self.logger.info(f"Boundary {boundary_type} {name} has been created.")
            return bound
        raise AEDTRuntimeError(f"Failed to create boundary {boundary_type} {name}")


class Maxwell3d(Maxwell, FieldAnalysis3D, PyAedtBase):
    """Provides the Maxwell 3D app interface.

    This class allows you to connect to an existing Maxwell 3D design or create a
    new Maxwell 3D design if one does not exist.

    Parameters
    ----------
    project : str, optional
        Name of the project to select or the full path to the project
        or AEDTZ archive to open. The default is ``None``, in which
        case an attempt is made to get an active project. If no
        projects are present, an empty project is created.
    design : str, optional
        Name of the design to select. The default is ``None``, in
        which case an attempt is made to get an active design. If no
        designs are present, an empty design is created.
    solution_type : str, optional
        Solution type to apply to the design. The default is
        ``None``, in which case the default type is applied.
    setup : str, optional
        Name of the setup to use as the nominal. The default is
        ``None``, in which case the active setup is used or
        nothing is used.
    version : str, int, float, optional
        Version of AEDT to use. The default is ``None``, in which case
        the active version or latest installed version is used. This
        parameter is ignored when a script is launched within AEDT.
        Examples of input values are ``261``, ``26.1``, ``2026.1``, ``"2026.1"``.
    non_graphical : bool, optional
        Whether to launch AEDT in non-graphical mode. The default
        is ``False``, in which case AEDT is launched in graphical
        mode. This parameter is ignored when a script is launched within
        AEDT.
    new_desktop : bool, optional
        Whether to launch an instance of AEDT in a new thread, even if
        another instance of the ``version`` is active on the
        machine. The default is ``False``. This parameter is ignored
        when a script is launched within AEDT.
    close_on_exit : bool, optional
        Whether to release AEDT on exit. The default is ``False``.
    student_version : bool, optional
        Whether to open the AEDT student version. The default is
        ``False``. This parameter is ignored when a script is launched
        within AEDT.
    machine : str, optional
        Machine name to connect the oDesktop session to. This works only in 2022 R2
        or later. The remote server must be up and running with the command
        `"ansysedt.exe -grpcsrv portnum"`. If the machine is `"localhost"`, the
        server also starts if not present.
    port : int, optional
        Port number on which to start the oDesktop communication on an already existing server.
        This parameter is ignored when a new server is created. It works only in 2022 R2 or later.
        The remote server must be up and running with the command `"ansysedt.exe -grpcsrv portnum"`.
    aedt_process_id : int, optional
        Process ID for the instance of AEDT to point PyAEDT at. The default is
        ``None``. This parameter is only used when ``new_desktop = False``.
    remove_lock : bool, optional
        Whether to remove lock to project before opening it or not.
        The default is ``False``, which means to not unlock
        the existing project if needed and raise an exception.

    Examples
    --------
    Create an instance of Maxwell 3D and open the specified
    project, which is named ``mymaxwell.aedt``.

    >>> from ansys.aedt.core import Maxwell3d
    >>> m3d = Maxwell3d("mymaxwell.aedt")
    PyAEDT INFO: Added design ...

    Create an instance of Maxwell 3D using the 2025 R1 release and open
    the specified project, which is named ``mymaxwell2.aedt``.

    >>> m3d = Maxwell3d(version="2026.1", project="mymaxwell2.aedt")
    PyAEDT INFO: Added design ...

    """

    @pyaedt_function_handler()
    def __init__(
        self,
        project: str | None = None,
        design: str | None = None,
        solution_type: str | None = None,
        setup: str | None = None,
        version: str | None = None,
        non_graphical: bool | None = False,
        new_desktop: bool | None = False,
        close_on_exit: bool | None = False,
        student_version: bool | None = False,
        machine: str | None = "",
        port: int | None = 0,
        aedt_process_id: int | None = None,
        remove_lock: bool | None = False,
    ) -> None:
        """Initialize the ``Maxwell`` class."""
        self.is3d = True
        FieldAnalysis3D.__init__(
            self,
            "MAXWELL3D",
            project,
            design,
            solution_type,
            setup,
            version,
            non_graphical,
            new_desktop,
            close_on_exit,
            student_version,
            machine,
            port,
            aedt_process_id,
            remove_lock=remove_lock,
        )
        Maxwell.__init__(self)

    def _init_from_design(self, *args, **kwargs) -> None:
        self.__init__(**kwargs)

    @pyaedt_function_handler()
    def assign_insulating(self, assignment: str | int, insulation: str | None = None) -> BoundaryObject | bool:
        """Create an insulating boundary condition.

        This boundary condition is used to model very thin sheets of perfectly insulating material between
        touching conductors. Current cannot cross an insulating boundary.

        Parameters
        ----------
        assignment : str or int
            Objects or faces to apply the insulating boundary to.
        insulation : str, optional
            Name of the insulation. The default is ``None``, in which case a unique name is assigned.

        Returns
        -------
        :class:`ansys.aedt.core.modules.boundary.common.BoundaryObject`
            Boundary object if successful, ``False`` otherwise.

        References
        ----------
        >>> oModule.AssignInsulating

        Examples
        --------
        Create a box and assign insulating boundary to it.

        >>> from ansys.aedt.core import Maxwell3d
        >>> m3d = Maxwell3d()
        >>> insulated_box = m3d.modeler.create_box([50, 0, 50], [294, 294, 19], name="InsulatedBox")
        >>> insulating_assignment = m3d.assign_insulating(assignment=insulated_box, insulation="InsulatingExample")
        >>> m3d.release_desktop()

        """
        maxwell_solutions = SolutionsMaxwell3D
        if self.solution_type not in (
            maxwell_solutions.Magnetostatic,
            maxwell_solutions.EddyCurrent,
            maxwell_solutions.ACMagnetic,
            maxwell_solutions.Transient,
            maxwell_solutions.TransientAPhi,
            maxwell_solutions.TransientAPhiFormulation,
            maxwell_solutions.DCConduction,
            maxwell_solutions.ACConduction,
            maxwell_solutions.ElectroDCConduction,
        ):
            raise AEDTRuntimeError(f"This method does not work with solution type '{self.solution_type}'")

        if not insulation:
            insulation = generate_unique_name("Insulation")
        elif insulation in self.modeler.get_boundaries_name():
            insulation = generate_unique_name(insulation)

        listobj = self.modeler.convert_to_selections(assignment, True)
        props = {"Objects": [], "Faces": []}
        for sel in listobj:
            if isinstance(sel, str):
                props["Objects"].append(sel)
            elif isinstance(sel, int):
                props["Faces"].append(sel)
        return self._create_boundary(insulation, props, "Insulating")

    @pyaedt_function_handler()
    def assign_impedance(
        self,
        assignment: str,
        material_name: str | None = None,
        permeability: float = 0.0,
        conductivity: float | None = None,
        non_linear_permeability: bool | None = False,
        impedance: float | None = None,
    ):
        """Create an impedance boundary condition for Transient or Eddy Current solvers.

        This boundary condition is used to simulate the effect of induced currents in a conductor without
        explicitly computing them.

        Parameters
        ----------
        assignment : str
            Faces or objects to apply the impedance boundary to.
        material_name : str, optional
            Material name. The default is ``None``. If other than ``None``, material properties values are extracted
            from the named material in the list of materials available. The default value is ``None``.
        permeability : float, optional
            Permeability of the material.The default value is ``0.0``.
        conductivity : float, optional
            Conductivity of the material. The default value is ``None``.
        non_linear_permeability : bool, optional
            If the option ``material_name`` is activated, the permeability can either be linear or not.
            The default value is ``False``.
        impedance : str, optional
            Name of the impedance. The default is ``None``, in which case a unique name is assigned.

        Returns
        -------
        :class:`ansys.aedt.core.modules.boundary.common.BoundaryObject`
            Boundary object if successful, ``False`` otherwise.

        References
        ----------
        >>> oModule.AssignImpedance

        Examples
        --------
        Create a box and assign impedance boundary to the faces.

        >>> from ansys.aedt.core import Maxwell3d
        >>> m3d = Maxwell3d()
        >>> shield = m3d.modeler.create_box([-50, -50, -50], [294, 294, 19], name="shield")
        >>> shield_faces = m3d.modeler.select_allfaces_fromobjects(["shield"])
        >>> impedance_assignment = m3d.assign_impedance(assignment=shield_faces, impedance="ShieldImpedance")
        >>> m3d.release_desktop()

        """
        maxwell_solutions = SolutionsMaxwell3D
        if self.solution_type not in (
            maxwell_solutions.Transient,
            maxwell_solutions.EddyCurrent,
            maxwell_solutions.ACMagnetic,
        ):
            raise AEDTRuntimeError(f"This method does not work with solution type '{self.solution_type}'")

        if not impedance:
            impedance = generate_unique_name("Impedance")
        elif impedance in self.modeler.get_boundaries_name():
            impedance = generate_unique_name(impedance)

        listobj = self.modeler.convert_to_selections(assignment, True)
        props = {"Objects": [], "Faces": []}
        for sel in listobj:
            if isinstance(sel, str):
                props["Objects"].append(sel)
            elif isinstance(sel, int):
                props["Faces"].append(sel)

        if material_name is not None:
            props["UseMaterial"] = True
            props["MaterialName"] = material_name
            props["IsPermeabilityNonlinear"] = non_linear_permeability
            if conductivity is not None:
                props["Conductivity"] = conductivity
        else:
            props["UseMaterial"] = False
            props["Permeability"] = permeability
            props["Conductivity"] = conductivity
        return self._create_boundary(impedance, props, "Impedance")

    @pyaedt_function_handler()
    def assign_current_density_terminal(
        self, assignment: list[int] | list[FacePrimitive], current_density_name: str | None = None
    ) -> bool:
        """Assign current density terminal to a single or list of entities for an Eddy Current or Magnetostatic solver.

        Parameters
        ----------
        assignment : list of int or :class:`ansys.aedt.core.modeler.elements_3d.FacePrimitive`
            Faces or sheet objects to assign the current density terminal to.
        current_density_name : str, optional
            Current density name.
            If no name is provided a random name is generated.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oModule.AssignCurrentDensityTerminal

        Examples
        --------
        Create a box and assign current density terminal to one of its face in Eddy Current.

        >>> from ansys.aedt.core import Maxwell3d
        >>> m3d = Maxwell3d(solution_type="EddyCurrent")
        >>> box = m3d.modeler.create_box(origin=[0, 0, 0], sizes=[25, 25, 2])
        >>> m3d.assign_current_density_terminal(assignment=box.faces[0], current_density_name="J_terminal")
        >>> m3d.release_desktop()

        """
        maxwell_solutions = SolutionsMaxwell3D
        if self.solution_type not in (
            maxwell_solutions.EddyCurrent,
            maxwell_solutions.ACMagnetic,
            maxwell_solutions.Magnetostatic,
        ):
            raise AEDTRuntimeError(
                "Current density can only be applied to Eddy Current, AC Magnetic and Magnetostatic solution types."
            )

        try:
            if current_density_name is None:
                current_density_name = generate_unique_name("CurrentDensity")

            objects_list = self.modeler.convert_to_selections(assignment, True)

            if self.modeler._is3d:
                bound_objects = {"Faces": objects_list}
            else:
                bound_objects = {"Objects": objects_list}
            if len(objects_list) > 1:
                current_density_group_names = []
                for x in range(0, len(objects_list)):
                    current_density_group_names.append(current_density_name + f"_{str(x + 1)}")
                bound_name = current_density_group_names[0]
                props = {"items": current_density_group_names, bound_name: bound_objects}
                bound_type = "CurrentDensityTerminalGroup"
            else:
                props = bound_objects
                bound_name = current_density_name
                bound_type = "CurrentDensityTerminal"

            boundary = self._create_boundary(bound_name, props, bound_type)
            if boundary:
                return True
        except GrpcApiError as e:
            raise AEDTRuntimeError("Current density terminal could not be assigned.") from e
        return False

    @pyaedt_function_handler()
    def get_conduction_paths(self) -> dict:
        """Get a dictionary of all conduction paths with relative objects. It works from AEDT 23R1.

        Returns
        -------
        dict
            Dictionary of all conduction paths with relative objects.

        References
        ----------
        >>> oboundary.GetConductionPathObjects

        Examples
        --------
        >>> from ansys.aedt.core import Maxwell3d
        >>> m3d = Maxwell3d()
        >>> m3d.modeler.create_box(origin=[0, 0, 0], sizes=[10, 10, 1], name="box1", material="copper")
        >>> m3d.modeler.create_box(origin=[0, 0, 0], sizes=[-10, 10, 1], name="box2", material="copper")
        >>> m3d.modeler.create_box(origin=[-50, -50, -50], sizes=[1, 1, 1], name="box3", material="copper")
        >>> cond_path = m3d.get_conduction_paths()
        >>> m3d.release_desktop()

        """
        conduction_paths = {}

        try:
            paths = list(self.oboundary.GetConductionPaths())
            for path in paths:
                conduction_paths[path] = list(self.oboundary.GetConductionPathObjects(path))
            return conduction_paths
        except Exception:
            return conduction_paths

    @pyaedt_function_handler()
    def assign_master_slave(
        self,
        independent: int | FacePrimitive,
        dependent: int | FacePrimitive,
        u_vector_origin_coordinates_master: list,
        u_vector_pos_coordinates_master: list,
        u_vector_origin_coordinates_slave: list,
        u_vector_pos_coordinates_slave: list,
        reverse_master: bool | None = False,
        reverse_slave: bool | None = False,
        same_as_master: bool | None = True,
        bound_name: str | None = None,
    ) -> tuple[BoundaryObject, BoundaryObject] | bool:
        """Assign dependent and independent boundary conditions to two faces of the same object.

        Parameters
        ----------
        independent : int
            ID of the master entity.
        dependent : int
            ID of the slave entity.
        u_vector_origin_coordinates_master : list
            Master's list of U vector origin coordinates.
        u_vector_pos_coordinates_master : list
            Master's list of U vector position coordinates.
        u_vector_origin_coordinates_slave : list
            Slave's list of U vector origin coordinates.
        u_vector_pos_coordinates_slave : list
            Slave's list of U vector position coordinates.
        reverse_master : bool, optional
            Whether to reverse the master edge to the V direction. The default is ``False``.
        reverse_slave : bool, optional
            Whether to reverse the master edge to the U direction. The default is ``False``.
        same_as_master : bool, optional
            Whether the B-Field of the slave edge and master edge are the same. The default is ``True``.
        bound_name : str, optional
            Name of the master boundary. The default is ``None``, in which case the default name
            is used. The name of the slave boundary has a ``_dep`` suffix.

        Returns
        -------
        :class:`ansys.aedt.core.modules.boundary.common.BoundaryObject`,
        :class:`ansys.aedt.core.modules.boundary.common.BoundaryObject`
            Master and slave objects. If the method fails to execute it returns ``False``.

        References
        ----------
        >>> oModule.AssignIndependent
        >>> oModule.AssignDependent

        Examples
        --------
        >>> from ansys.aedt.core import Maxwell3d
        >>> m3d = Maxwell3d()
        >>> box = m3d.modeler.create_box(origin=[0, 0, 0], sizes=[10, 10, 1], material="copper")
        >>> master, slave = m3d.assign_master_slave(
        ...     independent=box.faces[1],
        ...     dependent=box.faces[5],
        ...     u_vector_origin_coordinates_master=["0mm", "0mm", "0mm"],
        ...     u_vector_pos_coordinates_master=["10mm", "0mm", "0mm"],
        ...     u_vector_origin_coordinates_slave=["10mm", "0mm", "0mm"],
        ...     u_vector_pos_coordinates_slave=["10mm", "10mm", "0mm"],
        ... )
        >>> m3d.release_desktop()

        """
        try:
            independent = self.modeler.convert_to_selections(independent, True)
            dependent = self.modeler.convert_to_selections(dependent, True)
            if not bound_name:
                bound_name_m = generate_unique_name("Independent")
                bound_name_s = generate_unique_name("Dependent")
            else:
                bound_name_m = bound_name
                bound_name_s = bound_name + "_dep"
            list_coordinates = [
                u_vector_origin_coordinates_master,
                u_vector_origin_coordinates_slave,
                u_vector_pos_coordinates_master,
                u_vector_pos_coordinates_slave,
            ]
            if any(not isinstance(coordinates, list) for coordinates in list_coordinates):
                raise ValueError("Please provide a list of coordinates for U vectors.")
            for coordinates in list_coordinates:
                if any(not isinstance(x, str) for x in coordinates):
                    raise ValueError("Elements of coordinates system must be strings in the form of ``value+unit``.")
            if any(len(coordinates) != 3 for coordinates in list_coordinates):
                raise ValueError("Vector must contain 3 elements for x, y, and z coordinates.")
            u_master_vector_coordinates = dict(
                {
                    "Coordinate System": "Global",
                    "Origin": u_vector_origin_coordinates_master,
                    "UPos": u_vector_pos_coordinates_master,
                }
            )
            master_props = dict(
                {"Faces": independent, "CoordSysVector": u_master_vector_coordinates, "ReverseV": reverse_master}
            )
            master = self._create_boundary(bound_name_m, master_props, "Independent")
            if master:
                u_slave_vector_coordinates = dict(
                    {
                        "Coordinate System": "Global",
                        "Origin": u_vector_origin_coordinates_slave,
                        "UPos": u_vector_pos_coordinates_slave,
                    }
                )

                slave_props = dict(
                    {
                        "Faces": dependent,
                        "CoordSysVector": u_slave_vector_coordinates,
                        "ReverseU": reverse_slave,
                        "Independent": bound_name_m,
                        "RelationIsSame": same_as_master,
                    }
                )
                slave = self._create_boundary(bound_name_s, slave_props, "Dependent")
                if slave:
                    return master, slave
        except GrpcApiError as e:
            raise AEDTRuntimeError("Slave boundary could not be created.") from e
        return False

    @pyaedt_function_handler()
    def assign_flux_tangential(self, assignment: list, flux_name: str | None = None) -> BoundaryObject | bool:
        # type : (list, str = None) -> from ansys.aedt.core.modules.boundary.common.BoundaryObject
        """Assign a flux tangential boundary for Transient and AC Magnetic A-Phi solvers.

        Parameters
        ----------
        assignment : list
            List of objects to assign the flux tangential boundary condition to.
        flux_name : str, optional
            Name of the flux tangential boundary. The default is ``None``,
            in which case a random name is automatically generated.

        Returns
        -------
        :class:`ansys.aedt.core.modules.boundary.common.BoundaryObject`
            Boundary object if successful, ``False`` otherwise.

        References
        ----------
        >>> oModule.AssignFluxTangential

        Examples
        --------
        Create a box and assign a flux tangential boundary to one of its faces.

        >>> from ansys.aedt.core import Maxwell3d
        >>> m3d = Maxwell3d(solution_type="AC Magnetic APhi")
        >>> box = m3d.modeler.create_box([50, 0, 50], [294, 294, 19], name="Box")
        >>> flux_tangential = m3d.assign_flux_tangential(box.top_face_z, "FluxExample")
        >>> m3d.release_desktop()

        """
        maxwell_solutions = SolutionsMaxwell3D

        if self.solution_type not in [
            maxwell_solutions.TransientAPhiFormulation,
            maxwell_solutions.TransientAPhi,
            maxwell_solutions.EddyCurrent,
            maxwell_solutions.ACMagnetic,
            maxwell_solutions.ACMagneticAPhi,
        ]:
            raise AEDTRuntimeError(
                "Flux tangential boundary can only be assigned to a transient APhi and AC Magnetic solution types."
            )

        assignment = self.modeler.convert_to_selections(assignment, True)

        if not flux_name:
            flux_name = generate_unique_name("FluxTangential")
        elif flux_name in self.modeler.get_boundaries_name():
            flux_name = generate_unique_name(flux_name)

        props = {"NAME": flux_name, "Faces": []}
        for sel in assignment:
            props["Faces"].append(sel)
        return self._create_boundary(flux_name, props, "FluxTangential")

    @pyaedt_function_handler()
    def assign_layout_force(
        self,
        net_layers: dict,
        component_name: str,
        coordinate_system: str | None = "Global",
        force_name: str | None = None,
        include_no_layer: bool | None = True,
    ) -> bool:
        # type: (dict, str, str, str, bool) -> bool
        """Assign the layout force to a component in a Transient A-Phi solver.

        To access layout component features the Beta option has to be enabled first.

        Parameters
        ----------
        net_layers : dict
            Each <net, layer> pair represents the objects in the intersection of the corresponding net and layer.
            The layer name is from the list of layer names. The net name is the dictionary's key.
        component_name : str
            Name of the 3D component to assign the layout force to.
        coordinate_system : str, optional
            Reference coordinate system.
            If not provided, the global one is used.
        force_name : str, optional
            Name of the layout force.
            If not provided a random name will be generated.
        include_no_layer : bool, optional
            Whether to include ``"<no-layer>"`` layer or not (used for vias). Default is ``True``.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oModule.AssignLayoutForce

        Examples
        --------
        Open a Maxwell 3D design that contains the ``"LC1_1"`` layout component.

        >>> from ansys.aedt.core import Maxwell3d
        >>> m3d = Maxwell3d(project="C:/Temp/layout_component.aedt", solution_type="TransientAPhiFormulation")

        List the nets and layers available in the layout component.

        >>> component = m3d.modeler.components["LC1_1"]
        >>> layers = list(component.layers.keys())
        >>> nets = list(component.nets.keys())

        Map each net to the layers to compute the force on, and assign the layout force.

        >>> nets_layers = {
        ...     "<no-net>": ["<no-layer>", "TOP", "UNNAMED_000", "UNNAMED_002"],
        ...     "GND": ["BOTTOM", "Region", "UNNAMED_010", "UNNAMED_012"],
        ...     "V3P3_S5": ["LYR_1", "LYR_2", "UNNAMED_006", "UNNAMED_008"],
        ... }
        >>> m3d.assign_layout_force(net_layers=nets_layers, component_name="LC1_1")
        True
        >>> m3d.release_desktop()

        """
        if component_name not in self.modeler.user_defined_component_names:
            raise AEDTRuntimeError("Provided component name doesn't exist in current design.")

        for key in net_layers.keys():
            if not isinstance(net_layers[key], list):
                net_layers[key] = list(net_layers[key])

        if not force_name:
            force_name = generate_unique_name("Layout_Force")

        nets_layers_props = None
        for key, valy in net_layers.items():
            layers = valy[:]
            if include_no_layer:
                layers = layers[:] + ["<no-layer>"]
            if nets_layers_props:
                nets_layers_props.append(dict({key: dict({"LayerSet": layers})}))
            else:
                nets_layers_props = [dict({key: dict({"LayerSet": layers})})]

        props = dict(
            {
                "Reference CS": coordinate_system,
                "NetsAndLayersChoices": dict({component_name: dict({"NetLayerSetMap": nets_layers_props})}),
            }
        )
        return self._create_boundary(force_name, props, "LayoutForce")

    @pyaedt_function_handler()
    def assign_tangential_h_field(
        self,
        assignment: list[int] | Object3d,
        x_component_real: float | str = 0,
        x_component_imag: float | str = 0,
        y_component_real: float | str = 0,
        y_component_imag: float | str = 0,
        coordinate_system: str | None = "Global",
        origin: list | None = None,
        u_pos: list | None = None,
        reverse: bool | None = False,
        bound_name: str | None = None,
    ) -> BoundaryObject | bool:
        """Assign a tangential H field boundary to a list of faces.

        Available for Maxwell 3D Magnetostatic and AC Magnetic (Eddy Current).

        Parameters
        ----------
        assignment : list of int  or :class:`ansys.aedt.core.modeler.cad.object_3d.Object3d`
            List of objects to assign an end connection to.
        x_component_real : float, str, optional
            X component value real part. The default is ``0``.
        x_component_imag : float, str, optional
            X component value imaginary part. The default is ``0``.
        y_component_real : float, str, optional
            Y component value real part. The default is ``0``.
        y_component_imag : float, str, optional
            Y component value imaginary part. The default is ``0``.
        coordinate_system : str, optional
            Coordinate system to use for the UV vector.
        origin : list, optional
            Origin of the UV vector.
            The default is ``None`, in which case the bottom left vertex is used.
        u_pos : list, optional
            Direction of the U vector.
            The default is ``None``, in which case the top left vertex is used.
        reverse : bool, optional
            Whether the vector is reversed. The default is ``False``.
        bound_name : str, optional
            Name of the end connection boundary.
            The default is ``None``, in which case the default name is used.

        Returns
        -------
        :class:`ansys.aedt.core.modules.boundary.common.BoundaryObject`
            Newly created object when successful, ``False`` when failed.

        References
        ----------
        >>> oModule.AssignTangentialHField

        Examples
        --------
        Create a box and assign a tangential H field boundary to one of its faces.

        >>> from ansys.aedt.core import Maxwell3d
        >>> m3d = Maxwell3d(solution_type="Magnetostatic")
        >>> box = m3d.modeler.create_box(origin=[0, 0, 0], sizes=[10, 10, 10])
        >>> m3d.assign_tangential_h_field(
        ...     assignment=box.bottom_face_x,
        ...     x_component_real=1,
        ...     x_component_imag=0,
        ...     y_component_real=2,
        ...     y_component_imag=0,
        ...     bound_name="H_tangential",
        ... )
        >>> m3d.release_desktop()

        """
        maxwell_solutions = SolutionsMaxwell3D
        if self.solution_type not in (
            maxwell_solutions.EddyCurrent,
            maxwell_solutions.ACMagnetic,
            maxwell_solutions.Magnetostatic,
        ):
            raise AEDTRuntimeError(
                "Tangential H Field is applicable only to Magnetostatic and EddyCurrent or AC Magnetic solution types."
            )

        assignment = self.modeler.convert_to_selections(assignment, True)
        if not bound_name:
            bound_name = generate_unique_name("TangentialHField")
        props = dict(
            {
                "Faces": assignment,
            }
        )
        if isinstance(assignment[0], str):
            props = dict(
                {
                    "Objects": assignment,
                }
            )
        props["ComponentXReal"] = x_component_real
        if self.solution_type in [maxwell_solutions.EddyCurrent, maxwell_solutions.ACMagnetic]:
            props["ComponentXImag"] = x_component_imag
            props["ComponentYImag"] = y_component_imag
        props["ComponentYReal"] = y_component_real
        if not origin and isinstance(assignment[0], int):
            edges = self.modeler.get_face_edges(assignment[0])
            origin = self.oeditor.GetEdgePositionAtNormalizedParameter(edges[0], 0)
            if not u_pos:
                u_pos = self.oeditor.GetEdgePositionAtNormalizedParameter(edges[0], 1)

        props["CoordSysVector"] = dict({"Coordinate System": coordinate_system, "Origin": origin, "UPos": u_pos})
        props["ReverseV"] = reverse
        return self._create_boundary(bound_name, props, "Tangential H Field")

    @pyaedt_function_handler()
    def assign_zero_tangential_h_field(
        self, assignment: list[int] | Object3d, boundary: str | None = None
    ) -> BoundaryObject | bool:
        """Assign a zero tangential H field boundary to a list of faces.

        Parameters
        ----------
        assignment : list of int or :class:`ansys.aedt.core.modeler.cad.object_3d.Object3d`
            List of objects to assign an end connection to.
        boundary : str, optional
            Name of the end connection boundary. The default is ``None``, in which case the
            default name is used.

        Returns
        -------
        :class:`ansys.aedt.core.modules.boundary.common.BoundaryObject`
            Newly created object. ``False`` if it fails.

        References
        ----------
        >>> oModule.AssignZeroTangentialHField

        Examples
        --------
        Create a box and assign a zero tangential H field boundary to one of its faces.

        >>> from ansys.aedt.core import Maxwell3d
        >>> m3d = Maxwell3d(solution_type="EddyCurrent")
        >>> box = m3d.modeler.create_box(origin=[0, 0, 0], sizes=[10, 10, 10])
        >>> m3d.assign_zero_tangential_h_field(box.top_face_z)
        >>> m3d.release_desktop()

        """
        maxwell_solutions = SolutionsMaxwell3D
        if self.solution_type not in [maxwell_solutions.EddyCurrent, maxwell_solutions.ACMagnetic]:
            raise AEDTRuntimeError(
                "Tangential H Field is applicable only to EddyCurrent or AC Magnetic solution types."
            )

        assignment = self.modeler.convert_to_selections(assignment, True)
        if not boundary:
            boundary = generate_unique_name("ZeroTangentialHField")
        props = dict(
            {
                "Faces": assignment,
            }
        )
        return self._create_boundary(boundary, props, "Zero Tangential H Field")

    @pyaedt_function_handler()
    def assign_resistive_sheet(
        self,
        assignment: list[int] | Object3d,
        resistance: str | None = "1ohm",
        name: str | None = None,
        non_linear: bool | None = False,
        anode_a: str | None = "300000000",
        anode_b: str | None = "5",
        anode_c: str | None = "110000000000000",
        anode_d: str | None = "2",
        cathode_a: str | None = "300000000",
        cathode_b: str | None = "10",
        cathode_c: str | None = "110000000000000",
        cathode_d: str | None = "2",
    ) -> BoundaryObject | bool:
        """Assign a resistive sheet boundary between two conductors.

        Available for Maxwell 3D Magnetostatic, Eddy Current and Transient designs.
        For 3D Magnetostatic designs, the user can specify the nonlinear anode and cathode coefficients.
        To understand the nonlinear relationship used by AEDT between the conductivity and current density,
        please refer to Maxwell Help guide.

        Parameters
        ----------
        assignment : list of int or :class:`ansys.aedt.core.modeler.cad.object_3d.Object3d`
            List of objects to assign an end connection to.
        resistance : str, optional
            Resistance value with unit.
            For 3D Magnetostatic designs if non_linear is ``True``, it is not available.
            The default is ``1ohm``.
        name : str, optional
            Name of the boundary. The default is ``None``, in which case the default name is used.
        non_linear: bool, optional
            Whether the boundary is non-linear. The default is ``False``.
            Valid for 3D Magnetostatic designs only.
        anode_a : str, optional
            Anode a value that corresponds to the a coefficient in the non-linear relationship
            between conductivity and current density.
            The default value is ``"300000000"``.
        anode_b : str, optional
            Anode b value that corresponds to the b coefficient in the non-linear relationship
            between conductivity and current density.
            The default value is ``"10"``.
        anode_c : str, optional
            Anode c value that corresponds to the c coefficient in the non-linear relationship
            between conductivity and current density.
            The default value is ``"110000000000000"``.
        anode_d : str, optional
            Anode d value that corresponds to the d coefficient in the non-linear relationship
            between conductivity and current density.
            The default value is ``"2"``.
        cathode_a : str, optional
            Cathode a value that corresponds to the a coefficient in the non-linear relationship
            between conductivity and current density.
            The default value is ``"300000000"``.
        cathode_b : str, optional
            Cathode b value that corresponds to the b coefficient in the non-linear relationship
            between conductivity and current density.
            The default value is ``"10"``.
        cathode_c : str, optional
            Cathode c value that corresponds to the c coefficient in the non-linear relationship
            between conductivity and current density.
            The default value is ``"110000000000000"``.
        cathode_d : str, optional
            Cathode d value that corresponds to the d coefficient in the non-linear relationship
            between conductivity and current density.
            The default value is ``"2"``.

        Returns
        -------
        :class:`ansys.aedt.core.modules.boundary.common.BoundaryObject`
            Newly created object. ``False`` if it fails.

        References
        ----------
        >>> oModule.AssignResistiveSheet

        Examples
        --------
        >>> import ansys.aedt.core
        >>> from ansys.aedt.core.generic.constants import SolutionsMaxwell3D
        >>> m3d = ansys.aedt.core.Maxwell3d(solution_type="Transient")
        >>> my_box = m3d.modeler.create_box(origin=[0, 0, 0], sizes=[0.4, -1, 0.8], material="copper")
        >>> resistive_face = my_box.faces[0]
        >>> bound = m3d.assign_resistive_sheet(assignment=resistive_face, resistance="3ohm")
        >>> m3d.solution_type = SolutionsMaxwell3D.Magnetostatic
        >>> bound = m3d.assign_resistive_sheet(assignment=resistive_face, non_linear=True)
        >>> m3d.release_desktop()

        """
        maxwell_solutions = SolutionsMaxwell3D
        if self.solution_type not in (
            maxwell_solutions.EddyCurrent,
            maxwell_solutions.ACMagnetic,
            maxwell_solutions.Transient,
            maxwell_solutions.TransientAPhi,
            maxwell_solutions.Magnetostatic,
        ):
            raise AEDTRuntimeError(
                "Resistive sheet is applicable only to ``ACMagnetic``, ``Transient``,"
                " and ``Magnetostatic`` solution types."
            )

        assignment = self.modeler.convert_to_selections(assignment, True)

        if not name:
            name = generate_unique_name("ResistiveSheet")

        listobj = self.modeler.convert_to_selections(assignment, True)

        props = {"Objects": [], "Faces": []}
        for sel in listobj:
            if isinstance(sel, str):
                props["Objects"].append(sel)
            elif isinstance(sel, int):
                props["Faces"].append(sel)

        if self.solution_type in (
            maxwell_solutions.EddyCurrent,
            maxwell_solutions.ACMagnetic,
            maxwell_solutions.Transient,
            maxwell_solutions.TransientAPhi,
        ):
            props["Resistance"] = resistance
        elif self.solution_type == maxwell_solutions.Magnetostatic:
            props["Nonlinear"] = non_linear
            props["AnodeParA"] = anode_a
            props["AnodeParB"] = anode_b
            props["AnodeParC"] = anode_c
            props["AnodeParD"] = anode_d
            props["CathodeParA"] = cathode_a
            props["CathodeParB"] = cathode_b
            props["CathodeParC"] = cathode_c
            props["CathodeParD"] = cathode_d

        return self._create_boundary(name, props, "ResistiveSheet")

    @pyaedt_function_handler()
    @min_aedt_version("2025.1")
    def set_permeability_computation(self, assignment: list | str) -> bool:
        """Set the objects whose permeability is computed from the DC fields.

        In an AC Magnetic design that includes DC fields (``"AC Magnetic with DC"``), the
        permeability of these objects in the AC part is computed from the DC solution.
        AEDT selects every object with a nonlinear B-H material by default; this method
        replaces that selection.

        Parameters
        ----------
        assignment : list or str
            Objects whose permeability is computed from the DC fields.
            An empty list clears the selection.

        Returns
        -------
        bool
            ``True`` when successful.

        References
        ----------
        >>> oModule.SetPermeabilityComputation

        Examples
        --------
        Compute the permeability of a steel core from the DC fields.

        >>> from ansys.aedt.core import Maxwell3d
        >>> m3d = Maxwell3d(solution_type="AC Magnetic with DC")
        >>> core = m3d.modeler.create_cylinder(
        ...     orientation="Z", origin=[0, 0, 0], radius=1.4, height=0.6, material="steel_1008"
        ... )
        >>> m3d.set_permeability_computation(assignment=[core.name])
        >>> m3d.desktop_class.close_desktop()

        Disable permeability computation in steel core.

        >>> from ansys.aedt.core import Maxwell3d
        >>> m3d = Maxwell3d(solution_type="AC Magnetic with DC")
        >>> core = m3d.modeler.create_cylinder(
        ...     orientation="Z", origin=[0, 0, 0], radius=1.4, height=0.6, material="steel_1008"
        ... )
        >>> m3d.set_permeability_computation(assignment=[])
        >>> m3d.desktop_class.close_desktop()
        """
        maxwell_solutions = SolutionsMaxwell3D
        if self.solution_type != maxwell_solutions.ACMagneticwithDC:
            raise AEDTRuntimeError("Permeability computation is only available with `AC Magnetic with DC` solutions.")
        objects = self.modeler.convert_to_selections(assignment, True) if assignment else []
        missing = [obj for obj in objects if obj not in self.modeler.object_names]
        if missing:
            raise AEDTRuntimeError(f"Objects not found in the design: {missing}.")
        self.oboundary.SetPermeabilityComputation(["NAME:MuLinkSrcObjs", "Objs:=", objects])
        return True

    @pyaedt_function_handler()
    def order_coil_terminals(self, winding_name: str, list_of_terminals: list[str]) -> bool:
        """Order coil terminals

        Create custom connection order amongst different turns in a Winding definition.
        Note that this feature is only available in the A-Phi formulation.

        Parameters
        ----------
        winding_name : str
            Name of Winding in AEDT

        list_of_terminals: lst of str
            List of coil terminals names in the intended connection order. The terminal names are strings.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oModule.OrderCoilTerminals

        Examples
        --------
        >>> from ansys.aedt.core.generic.constants import Axis
        >>> from ansys.aedt.core import Maxwell3d
        >>> m3d = Maxwell3d(solution_type="TransientAPhiFormulation")
        >>> winding = "Winding1"
        >>> c1 = m3d.modeler.create_cylinder(
        ...     orientation=Axis.Z, origin=[-3, 0, 0], radius=1, height=10, name="Cylinder1", material="copper"
        ... )
        >>> c2 = m3d.modeler.create_cylinder(
        ...     orientation=Axis.Z, origin=[0, 0, 0], radius=1, height=10, name="Cylinder2", material="copper"
        ... )
        >>> c3 = m3d.modeler.create_cylinder(
        ...     orientation=Axis.Z, origin=[3, 0, 0], radius=1, height=10, name="Cylinder3", material="copper"
        ... )
        >>> coil = m3d.assign_coil(assignment=[c1.top_face_z], name="CoilTerminal1")
        >>> coil = m3d.assign_coil(assignment=[c1.bottom_face_z], name="CoilTerminal2", polarity="Negative")
        >>> coil = m3d.assign_coil(assignment=[c2.top_face_z], name="CoilTerminal3", polarity="Negative")
        >>> coil = m3d.assign_coil(assignment=[c2.bottom_face_z], name="CoilTerminal4")
        >>> coil = m3d.assign_coil(assignment=[c3.top_face_z], name="CoilTerminal5")
        >>> coil = m3d.assign_coil(assignment=[c3.bottom_face_z], name="CoilTerminal6", polarity="Negative")
        >>> winding_bound = m3d.assign_winding(is_solid=True, current=1.0, name=winding)
        >>> initial_connection_order = [
        ...     "CoilTerminal1",
        ...     "CoilTerminal2",
        ...     "CoilTerminal3",
        ...     "CoilTerminal4",
        ...     "CoilTerminal5",
        ...     "CoilTerminal6",
        ... ]
        >>> m3d.add_winding_coils(assignment=winding, coils=initial_connection_order)
        >>> updated_connection_order = [
        ...     "CoilTerminal1",
        ...     "CoilTerminal2",
        ...     "CoilTerminal4",
        ...     "CoilTerminal3",
        ...     "CoilTerminal5",
        ...     "CoilTerminal6",
        ... ]
        >>> m3d.order_coil_terminals(winding_name=winding, list_of_terminals=updated_connection_order)

        """
        maxwell_solutions = SolutionsMaxwell3D
        if self.solution_type not in [maxwell_solutions.TransientAPhi, maxwell_solutions.TransientAPhiFormulation]:
            raise AEDTRuntimeError("Only available in Transient A-Phi Formulation solution type.")

        self.oboundary.OrderCoilTerminals(["Name:" + winding_name, *list_of_terminals])
        return True

    @pyaedt_function_handler()
    def assign_sink(self, assignment: list | str, name: str | None = None) -> BoundaryObject | bool:
        """Assign sink excitation. Available only in 3D electric solvers but electrostatic.

        Parameters
        ----------
        assignment : list, str
            List of objects to assign the current excitation to.
        name : str, optional
            Name of the current excitation.
            The default is ``None`` in which case a generic name will be given.

        Returns
        -------
        :class:`ansys.aedt.core.modules.boundary.common.BoundaryObject`
            Boundary object.

        References
        ----------
        >>> oModule.AssignSink

        Examples
        --------
        >>> from ansys.aedt.core import Maxwell3d
        >>> m3d = Maxwell3d(solution_type="ElectroDCConduction")
        >>> cylinder = m3d.modeler.create_cylinder("X", [0, 0, 0], 10, 100, 250)
        >>> sink = m3d.assign_sink(cylinder.top_face_x.id)
        >>> m3d.release_desktop()

        """
        if not name:
            name = generate_unique_name("Sink")

        assignment = self.modeler.convert_to_selections(assignment, True)
        maxwell_solutions = SolutionsMaxwell3D
        if not self.is3d or self.solution_type not in (
            maxwell_solutions.DCConduction,
            maxwell_solutions.ElectroDCConduction,
            maxwell_solutions.ACConduction,
            maxwell_solutions.ElectricTransient,
        ):
            raise AEDTRuntimeError(
                "Option available only in 3D DCConduction, 3D ElectroDCConduction, "
                "3D ACConduction and Electric Transient."
            )

        props = dict(
            {
                "Faces": assignment,
            }
        )

        return self._create_boundary(name, props, "Sink")


class Maxwell2d(Maxwell, FieldAnalysis3D, PyAedtBase):
    """Provides the Maxwell 2D app interface.

    This class allows you to connect to an existing Maxwell 2D design or create a
    new Maxwell 2D design if one does not exist.

    Parameters
    ----------
    project : str, optional
        Name of the project to select or the full path to the project
        or AEDTZ archive to open. The default is ``None``, in which
        case an attempt is made to get an active project. If no
        projects are present, an empty project is created.
    design : str, optional
        Name of the design to select. The default is ``None``, in
        which case an attempt is made to get an active design. If no
        designs are present, an empty design is created.
    solution_type : str, optional
        Solution type to apply to the design. The default is
        ``None``, in which case the default type is applied.
    setup : str, optional
        Name of the setup to use as the nominal. The default is
        ``None``, in which case the active setup is used or
        nothing is used.
    version : str, int, float, optional
        Version of AEDT to use. The default is ``None``, in which case
        the active version or latest installed version is used.
        This parameter is ignored when a script is launched within AEDT.
        Examples of input values are ``261``, ``26.1``, ``2026.1``, ``"2026.1"``.
    non_graphical : bool, optional
        Whether to launch AEDT in non-graphical mode. The default
        is ``False``, in which case AEDT is launched in graphical mode.
        This parameter is ignored when a script is launched within AEDT.
    new_desktop : bool, optional
        Whether to launch an instance of AEDT in a new thread, even if
        another instance of the ``version`` is active on the
        machine. The default is ``False``. This parameter is ignored when
        a script is launched within AEDT.
    close_on_exit : bool, optional
        Whether to release AEDT on exit. The default is ``False``.
    student_version : bool, optional
        Whether to open the AEDT student version. The default is ``False``.
        This parameter is ignored when a script is launched within AEDT.
    machine : str, optional
        Machine name to connect the oDesktop session to. This works only in 2022 R2
        or later. The remote server must be up and running with the command
        `"ansysedt.exe -grpcsrv portnum"`. If the machine is `"localhost"`,
        the server also starts if not present.
    port : int, optional
        Port number of which to start the oDesktop communication on an already existing
        server. This parameter is ignored when creating a new server. It works only in 2022
        R2 or later. The remote server must be up and running with the command `"ansysedt.exe -grpcsrv portnum"`.
    aedt_process_id : int, optional
        Process ID for the instance of AEDT to point PyAEDT at. The default is
        ``None``. This parameter is only used when ``new_desktop = False``.
    remove_lock : bool, optional
        Whether to remove lock to project before opening it or not.
        The default is ``False``, which means to not unlock
        the existing project if needed and raise an exception.

    Examples
    --------
    Create an instance of Maxwell 2D and connect to an existing
    Maxwell 2D design or create a new Maxwell 2D design if one does
    not exist.

    >>> from ansys.aedt.core import Maxwell2d
    >>> m2d = Maxwell2d()

    Create an instance of Maxwell 2D and link to a project named
    ``projectname``. If this project does not exist, create one with
    this name.

    >>> m2d = Maxwell2d(project="projectname")

    Create an instance of Maxwell 2D and link to a design named
    ``designname`` in a project named ``projectname``.

    >>> m2d = Maxwell2d(project="projectname", design="designname")

    Create a Maxwell 2D transient design in the XY plane with a model depth of 100 mm.

    >>> m2d = Maxwell2d(project="motor", design="transient_xy", solution_type="TransientXY", version="2026.1")
    >>> m2d.model_depth = "100mm"

    """

    @pyaedt_function_handler()
    def __init__(
        self,
        project: str | None = None,
        design: str | None = None,
        solution_type: str | None = None,
        setup: str | None = None,
        version: str | None = None,
        non_graphical: bool | None = False,
        new_desktop: bool | None = False,
        close_on_exit: bool | None = False,
        student_version: bool | None = False,
        machine: str | None = "",
        port: int | None = 0,
        aedt_process_id: int | None = None,
        remove_lock: bool | None = False,
    ) -> None:
        self.is3d = False
        FieldAnalysis3D.__init__(
            self,
            "MAXWELL2D",
            project,
            design,
            solution_type,
            setup,
            version,
            non_graphical,
            new_desktop,
            close_on_exit,
            student_version,
            machine,
            port,
            aedt_process_id,
            remove_lock=remove_lock,
        )
        Maxwell.__init__(self)

    def _init_from_design(self, *args, **kwargs) -> None:
        self.__init__(**kwargs)

    @property
    def geometry_mode(self):
        """Geometry mode.

        References
        ----------
        >>> oDesign.GetGeometryMode

        Examples
        --------
        >>> from ansys.aedt.core import Maxwell2d
        >>> m2d = Maxwell2d(solution_type="TransientXY")
        >>> m2d.geometry_mode
        'XY'
        >>> m2d.solution_type = "TransientZ"
        >>> m2d.geometry_mode
        'about Z'

        """
        return self.odesign.GetGeometryMode()

    @property
    def xy_plane(self) -> bool:
        """Maxwell 2D plane between ``True`` and ``False``.

        Examples
        --------
        Switch a magnetostatic design from the cylindrical (about Z) to the Cartesian (XY) plane.

        >>> from ansys.aedt.core import Maxwell2d
        >>> m2d = Maxwell2d(solution_type="MagnetostaticZ")
        >>> m2d.xy_plane
        False
        >>> m2d.xy_plane = True
        >>> m2d.xy_plane
        True

        """
        return self.design_solutions.xy_plane

    @xy_plane.setter
    def xy_plane(self, value: bool = True) -> None:
        self.design_solutions.xy_plane = value

    @property
    def model_depth(self):
        """Model depth.

        Examples
        --------
        Set the model depth of an XY design and read it back.

        >>> from ansys.aedt.core import Maxwell2d
        >>> m2d = Maxwell2d(solution_type="TransientXY")
        >>> m2d.model_depth = "100mm"
        >>> m2d.model_depth
        '100mm'

        """
        design_settings = self.design_settings
        if "ModelDepth" in design_settings:
            value_str = design_settings["ModelDepth"]
            return value_str
        else:
            return None

    @model_depth.setter
    def model_depth(self, value) -> None:
        """Set model depth.

        Examples
        --------
        A number is interpreted in the model units.

        >>> from ansys.aedt.core import Maxwell2d
        >>> m2d = Maxwell2d(solution_type="TransientXY")
        >>> m2d.modeler.model_units = "mm"
        >>> m2d.model_depth = 50
        >>> m2d.model_depth
        '50mm'

        """
        if isinstance(value, float) or isinstance(value, int):
            value = self.value_with_units(value, self.modeler.model_units)
        self.change_design_settings({"ModelDepth": value})

    @pyaedt_function_handler()
    def generate_design_data(self, line_filter: Optional = None, object_filter: Optional = None) -> Path:
        """Generate a generic set of design data and store it in the extension directory in a ``design_data.json`` file.

        Parameters
        ----------
        line_filter : optional
            The default is ``None``.
        object_filter : optional
            The default is ``None``.

        Returns
        -------
        pathlib.Path
            Path to the generated ``design_data.json`` file.

        Examples
        --------
        Create a parametric rectangle, generate design data and store it as .json file.

        >>> from ansys.aedt.core import Maxwell2d
        >>> m2d = Maxwell2d(solution_type="Transient")
        >>> m2d["width"] = "10mm"
        >>> m2d["height"] = "15mm"
        >>> m2d.modeler.create_rectangle(origin=[0, 0, 0], sizes=["width", "height"])
        >>> m2d.generate_design_data()

        """

        def convert(obj):
            if isinstance(obj, bool):
                return str(obj).lower()
            if isinstance(obj, (list, tuple)):
                return [convert(item) for item in obj]
            if isinstance(obj, dict):
                return {convert(key): convert(value) for key, value in obj.items()}
            return obj

        solid_bodies = self.modeler.solid_bodies
        if object_filter:
            solid_ids = [i for i, j in self.modeler._object_names_to_ids.items() if j.name in object_filter]
        else:
            solid_ids = [i for i in list(self.modeler._object_names_to_ids.keys())]
        self.design_data = {
            "Project Directory": self.project_path,
            "Working Directory": self.working_directory,
            "Library Directories": self.library_list,
            "Dimension": self.modeler.dimension,
            "GeoMode": self.geometry_mode,
            "ModelUnits": self.modeler.model_units,
            "Symmetry": self.symmetry_multiplier,
            "ModelDepth": self.model_depth,
            "ObjectList": solid_ids,
            "LineList": self.modeler.vertex_data_of_lines(line_filter),
            "VarList": self.variable_manager.variable_names,
            "Setups": self.setup_names,
            "MaterialProperties": self.get_object_material_properties(solid_bodies),
        }

        design_file = Path(self.working_directory) / "design_data.json"
        write_configuration_file(self.design_data, design_file)
        return design_file

    @pyaedt_function_handler()
    def assign_balloon(
        self, assignment: list, boundary: str | None = None, is_voltage: bool | None = False
    ) -> BoundaryObject | bool:
        """Assign a balloon boundary to a list of edges.

        Parameters
        ----------
        assignment : list
            List of edges.
        boundary : str, optional
            Name of the boundary. The default is ``None``, in which
            case the default name is used.
        is_voltage: bool, optional
            Whether the boundary is of type voltage or not. The default is ``False``.
            This option is valid for Electrostatic solvers only.

        Returns
        -------
        :class:`ansys.aedt.core.modules.boundary.common.BoundaryObject`
            Boundary object. If the method fails to execute it returns ``False``.

        References
        ----------
        >>> oModule.AssignBalloon

        Examples
        --------
        Set balloon boundary condition in Maxwell 2D.

        >>> from ansys.aedt.core import Maxwell2d
        >>> m2d = Maxwell2d()
        >>> region_id = m2d.modeler.create_region()
        >>> region_edges = region_id.edges
        >>> balloon = m2d.assign_balloon(assignment=region_edges)
        >>> m2d.release_desktop()

        """
        assignment = self.modeler.convert_to_selections(assignment, True)

        if not boundary:
            boundary = generate_unique_name("Balloon")
        props = {"Edges": assignment}
        if self.solution_type == "Electrostatic":
            props["IsOfTypeVoltage"] = is_voltage
        else:
            self.logger.warning("Balloon boundary with type voltage is only valid for Electrostatic solvers.")
        return self._create_boundary(boundary, props, "Balloon")

    @pyaedt_function_handler()
    def assign_vector_potential(
        self, assignment: list, vector_value: float | None = 0, boundary: str | None = None
    ) -> BoundaryObject | bool:
        """Assign a vector potential boundary condition to specified edges.

        This method is valid for Maxwell 2D Eddy Current, Magnetostatic, and Transient solvers.

        Parameters
        ----------
        assignment : list
            List of edge names or edge IDs to assign a vector to.
        vector_value : float, optional
            Value of the vector. The default is ``0``.
        boundary : str, optional
            Name of the boundary. The default is ``None``, in which
            case the default name is used.

        Returns
        -------
        :class:`ansys.aedt.core.modules.boundary.common.BoundaryObject`
            Vector Potential Object. ``False`` if it fails.

        References
        ----------
        >>> oModule.AssignVectorPotential

        Examples
        --------
        Set vector potential to zero at the boundary edges in Maxwell 2D.

        >>> from ansys.aedt.core import Maxwell2d
        >>> m2d = Maxwell2d(solution_type="Magnetostatic")
        >>> region_id = m2d.modeler.create_region()
        >>> region_edges = region_id.edges
        >>> vector_potential = m2d.assign_vector_potential(assignment=region_edges)
        >>> m2d.release_desktop()

        """
        assignment = self.modeler.convert_to_selections(assignment, True)

        if not boundary:
            boundary = generate_unique_name("Vector")
        if type(assignment[0]) is str:
            props2 = dict({"Objects": assignment, "Value": str(vector_value), "CoordinateSystem": ""})
        else:
            props2 = dict({"Edges": assignment, "Value": str(vector_value), "CoordinateSystem": ""})

        return self._create_boundary(boundary, props2, "Vector Potential")

    @pyaedt_function_handler()
    def assign_master_slave(
        self,
        independent: int,
        dependent: int,
        reverse_master: bool | None = False,
        reverse_slave: bool | None = False,
        same_as_master: bool | None = True,
        boundary: str | None = None,
    ) -> tuple[BoundaryObject, BoundaryObject] | bool:
        """Assign dependent and independent boundary conditions to two edges of the same object.

        Parameters
        ----------
        independent : int
            ID of the master edge.
        dependent : int
            ID of the slave edge.
        reverse_master : bool, optional
            Whether to reverse the master edge to the V direction. The default is ``False``.
        reverse_slave : bool, optional
            Whether to reverse the master edge to the U direction. The default is ``False``.
        same_as_master : bool, optional
            Whether the B-Field of the slave edge and master edge are the same. The default is ``True``.
        boundary : str, optional
            Name of the master boundary. The default is ``None``, in which case the default name
            is used. The name of the slave boundary has a ``_dep`` suffix.

        Returns
        -------
        :class:`ansys.aedt.core.modules.boundary.common.BoundaryObject`,
        :class:`ansys.aedt.core.modules.boundary.common.BoundaryObject`
            Master and slave objects. If the method fails to execute it returns ``False``.

        References
        ----------
        >>> oModule.AssignIndependent
        >>> oModule.AssignDependent

        Examples
        --------
        Create a rectangle, assign dependent and independent boundary conditions to its two edges.

        >>> from ansys.aedt.core import Maxwell2d
        >>> m2d = Maxwell2d()
        >>> m2d.modeler.create_rectangle([1, 1, 1], [3, 1], name="Rectangle1", material="copper")
        >>> mas, slave = m2d.assign_master_slave(
        ...     independent=m2d.modeler["Rectangle1"].edges[0].id, dependent=m2d.modeler["Rectangle1"].edges[2].id
        ... )
        >>> m2d.release_desktop()

        """
        try:
            independent = self.modeler.convert_to_selections(independent, True)
            dependent = self.modeler.convert_to_selections(dependent, True)
            if not boundary:
                bound_name_m = generate_unique_name("Independent")
                bound_name_s = generate_unique_name("Dependent")
            else:
                bound_name_m = boundary
                bound_name_s = boundary + "_dep"
            master_props = dict({"Edges": independent, "ReverseV": reverse_master})
            master = self._create_boundary(bound_name_m, master_props, "Independent")
            if master:
                slave_props = dict(
                    {
                        "Edges": dependent,
                        "ReverseU": reverse_slave,
                        "Independent": bound_name_m,
                        "SameAsMaster": same_as_master,
                    }
                )
                slave = self._create_boundary(bound_name_s, slave_props, "Dependent")
                if slave:
                    return master, slave
        except GrpcApiError as e:
            raise AEDTRuntimeError("Slave boundary could not be created.") from e
        return False

    @pyaedt_function_handler()
    def assign_end_connection(
        self,
        assignment: list[int] | str | Object3d,
        resistance: str | float | None = 0,
        inductance: str | float | None = 0,
        boundary: str | None = None,
    ) -> BoundaryObject | bool:
        """Assign an end connection to a list of objects.

        Available only for Maxwell 2D AC Magnetic (Eddy Current) and Transient solvers.

        Parameters
        ----------
        assignment : list of int or str or :class:`ansys.aedt.core.modeler.cad.object_3d.Object3d`
            List of objects to assign an end connection to.
        resistance : float or str, optional
            Resistance value. If float is provided, the units are assumed to be ohms.
            The default value is ``0``,
        inductance : float or str, optional
            Inductance value. If a float is provided, the units are assumed to Henry (H).
            The default value is ``0``.
        boundary : str, optional
            Name of the end connection boundary. The default is ``None``, in which case the
            default name is used.

        Returns
        -------
        :class:`ansys.aedt.core.modules.boundary.common.BoundaryObject`
            Newly created object. ``False`` if it fails.

        References
        ----------
        >>> oModule.AssignEndConnection

        Examples
        --------
        Create two rectangles and assign end connection excitation to them.

        >>> from ansys.aedt.core import Maxwell2d
        >>> m2d = Maxwell2d(solution_type="TransientZ")
        >>> rect1 = m2d.modeler.create_rectangle([0, 0, 0], [5, 5], material="aluminum")
        >>> rect2 = m2d.modeler.create_rectangle([15, 20, 0], [5, 5], material="aluminum")
        >>> bound = m2d.assign_end_connection(assignment=[rect1, rect2])
        >>> m2d.release_desktop()

        """
        maxwell_solutions = SolutionsMaxwell3D
        if self.solution_type not in (
            maxwell_solutions.EddyCurrent,
            maxwell_solutions.ACMagnetic,
            maxwell_solutions.Transient,
        ):
            raise AEDTRuntimeError("Excitation applicable only to Transient and Eddy Current or AC Magnetic Solver.")
        if len(assignment) < 2:
            raise AEDTRuntimeError("At least 2 objects are needed.")

        assignment = self.modeler.convert_to_selections(assignment, True)
        if not boundary:
            boundary = generate_unique_name("EndConnection")

        props = dict(
            {
                "Objects": assignment,
                "ResistanceValue": self.value_with_units(resistance, "ohm"),
                "InductanceValue": self.value_with_units(inductance, "H"),
            }
        )
        return self._create_boundary(boundary, props, "EndConnection")
