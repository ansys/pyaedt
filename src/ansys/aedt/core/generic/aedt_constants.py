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

from __future__ import absolute_import

from ansys.aedt.core.generic.constants import DynamicMeta
from ansys.aedt.core.generic.constants import Setups


class HfssConstants(metaclass=DynamicMeta):
    """Provide HFSS constants."""

    NAME = "HFSS"
    """Name."""
    model_name = "HFSSModel"
    """Value for model name."""
    solution_default = "HFSS Terminal Network"
    """Value for solution default."""
    solution_types = {
        "Modal": {
            "name": "HFSS Modal Network",
            "options": None,
            "report_type": "Modal Solution Data",
            "default_setup": Setups.HFSSDrivenDefault,
            "default_adaptive": "LastAdaptive",
            "intrinsics": ["Freq", "Phase"],
        },
        "Terminal": {
            "name": "HFSS Terminal Network",
            "options": None,
            "report_type": "Terminal Solution Data",
            "default_setup": Setups.HFSSDrivenDefault,
            "default_adaptive": "LastAdaptive",
            "intrinsics": ["Freq", "Phase"],
        },
        "DrivenModal": {
            "name": "DrivenModal",
            "options": None,
            "report_type": "Modal Solution Data",
            "default_setup": Setups.HFSSDrivenDefault,
            "default_adaptive": "LastAdaptive",
            "intrinsics": ["Freq", "Phase"],
        },
        "DrivenTerminal": {
            "name": "DrivenTerminal",
            "options": None,
            "report_type": "Terminal Solution Data",
            "default_setup": Setups.HFSSDrivenDefault,
            "default_adaptive": "LastAdaptive",
            "intrinsics": ["Freq", "Phase"],
        },
        "Transient Network": {
            "name": "Transient Network",
            "options": None,
            "report_type": "Terminal Solution Data",
            "default_setup": Setups.HFSSTransient,
            "default_adaptive": "Transient",
            "intrinsics": ["Time"],
        },
        "Transient Composite": {
            "name": "Transient Composite",
            "options": None,
            "report_type": "Terminal Solution Data",
            "default_setup": Setups.HFSSTransient,
            "default_adaptive": "Transient",
            "intrinsics": ["Time"],
        },
        "Transient": {
            "name": "Transient",
            "options": None,
            "report_type": "Terminal Solution Data",
            "default_setup": Setups.HFSSTransient,
            "default_adaptive": "Transient",
            "intrinsics": ["Time"],
        },
        "Eigenmode": {
            "name": "Eigenmode",
            "options": None,
            "report_type": "EigenMode Parameters",
            "default_setup": Setups.HFSSEigen,
            "default_adaptive": "LastAdaptive",
            "intrinsics": ["Phase"],
        },
        "Characteristic": {
            "name": "Characteristic Mode",
            "options": None,
            "report_type": "Characteristic Mode Data",
            "default_setup": Setups.HFSSCMA,
            "default_adaptive": "LastAdaptive",
        },
        "Characteristic Mode": {
            "name": "Characteristic Mode",
            "options": None,
            "report_type": "Characteristic Mode Data",
            "default_setup": Setups.HFSSCMA,
            "default_adaptive": "LastAdaptive",
        },
        "SBR+": {
            "name": "SBR+",
            "options": None,
            "report_type": "Modal Solution Data",
            "default_setup": Setups.HFSSSBR,
            "default_adaptive": "Sweep",
            "intrinsics": ["Freq", "Phase"],
        },
    }
    """Value for solution types."""
    mesher = "MeshSetup"
    """Value for mesher."""
    default_material = "vacuum"
    """Value for default material."""
    report_templates = [
        "Modal Solution Data",
        "Terminal Solution Data",
        "Eigenmode Parameters",
        "Fields",
        "Far Fields",
        "Emissions",
        "Near Fields",
        "Antenna Parameters",
    ]
    """Value for report templates."""
    property_tabs = {"boundary": "HfssTab", "excitation": "HfssTab", "setup": "HfssTab", "mesh": "MeshSetupTab"}
    """Value for property tabs."""


class Q3dConstants(metaclass=DynamicMeta):
    """Provide Q 3 d constants."""

    NAME = "Q3D Extractor"
    """Name."""
    model_name = "Q3DModel"
    """Value for model name."""
    solution_default = "Q3D Extractor"
    """Value for solution default."""
    solution_types = {
        "Q3D Extractor": {
            "name": None,
            "options": None,
            "report_type": "Matrix",
            "default_setup": Setups.Matrix,
            "default_adaptive": "LastAdaptive",
            "intrinsics": ["Freq", "Phase"],
        }
    }
    """Value for solution types."""
    mesher = "MeshSetup"
    """Value for mesher."""
    default_material = "copper"
    """Value for default material."""
    report_templates = ["Matrix", "CG Fields", "DC R/L Fields", "AC R/L Fields"]
    """Value for report templates."""
    property_tabs = {"boundary": "Q3D", "excitation": "Q3D", "setup": "General", "mesh": "Q3D"}
    """Value for property tabs."""


class Extractor2dConstants(metaclass=DynamicMeta):
    """Provide extractor 2 d constants."""

    NAME = "2D Extractor"
    """Name."""
    model_name = "2DExtractorModel"
    """Value for model name."""
    solution_default = "Open"
    """Value for solution default."""
    solution_types = {
        "Open": {
            "name": "Open",
            "options": None,
            "report_type": "Matrix",
            "default_setup": Setups.Open,
            "default_adaptive": "LastAdaptive",
            "intrinsics": ["Freq", "Phase"],
        },
        "Closed": {
            "name": "Closed",
            "options": None,
            "report_type": "Matrix",
            "default_setup": Setups.Close,
            "default_adaptive": "LastAdaptive",
            "intrinsics": ["Freq", "Phase"],
        },
    }
    """Value for solution types."""
    mesher = "MeshSetup"
    """Value for mesher."""
    default_material = "copper"
    """Value for default material."""
    report_templates = ["Matrix", "CG Fields", "RL Fields"]
    """Value for report templates."""
    property_tabs = {"boundary": "2DExtractor", "excitation": "2DExtractor", "setup": "General", "mesh": "2DExtractor"}
    """Value for property tabs."""


class IcepakConstants(metaclass=DynamicMeta):
    """Provide icepak constants."""

    NAME = "Icepak"
    """Name."""
    model_name = "IcepakModel"
    """Value for model name."""
    solution_default = "SteadyState"
    """Value for solution default."""
    solution_types = {
        "SteadyState": {
            "name": "SteadyState",
            "options": "TemperatureAndFlow",
            "report_type": "Monitor",
            "default_setup": Setups.SteadyTemperatureAndFlow,
            "default_adaptive": "SteadyState",
        },
        "Transient": {
            "name": "Transient",
            "options": "TemperatureAndFlow",
            "report_type": "Monitor",
            "default_setup": Setups.TransientTemperatureAndFlow,
            "default_adaptive": "Transient",
        },
    }
    """Value for solution types."""
    mesher = "MeshRegion"
    """Value for mesher."""
    default_material = "air"
    """Value for default material."""
    report_templates = ["Monitor", "Fields"]
    """Value for report templates."""
    property_tabs = {"boundary": "Icepak", "excitation": "Icepak", "setup": "Icepak", "mesh": "Icepak"}
    """Value for property tabs."""


class IcepakFeaConstants(metaclass=DynamicMeta):
    """Provide icepak fea constants."""

    NAME = "IcepakFEA"
    """Name."""
    model_name = "IcepakFEAModel"
    """Value for model name."""
    solution_default = "Thermal"
    """Value for solution default."""
    solution_types = {
        "Thermal": {
            "name": "Thermal",
            "options": None,
            "report_type": "Fields",
            "default_setup": Setups.MechTerm,
            "default_adaptive": "Solution",
        },
        "Steady-State Thermal": {
            "name": "Steady-State Thermal",
            "options": None,
            "report_type": "Fields",
            "default_setup": Setups.MechTerm,
            "default_adaptive": "Solution",
        },
        "Transient Thermal": {
            "name": "Transient Thermal",
            "options": None,
            "report_type": "Fields",
            "default_setup": Setups.MechTransientThermal,
            "default_adaptive": "Solution",
        },
        "Modal": {
            "name": "Modal",
            "options": None,
            "report_type": None,
            "default_setup": Setups.MechModal,
            "default_adaptive": None,
        },
        "Structural": {
            "name": "Structural",
            "options": None,
            "report_type": "Fields",
            "default_setup": Setups.MechStructural,
            "default_adaptive": "Solution",
        },
    }
    """Value for solution types."""
    mesher = "MeshSetup"
    """Value for mesher."""
    default_material = "copper"
    """Value for default material."""
    report_templates = ["Standard", "Fields"]
    """Value for report templates."""
    __versioned = {
        version: {"NAME": "Mechanical", "model_name": "MechanicalModel"}
        for version in ["2025.2", "2025.1", "2024.2", "2024.1", "2023.2", "2023.1", "2022.2"]
    }
    property_tabs = {"boundary": "IcepakFEA", "excitation": "IcepakFEA", "setup": "IcepakFEA", "mesh": "IcepakFEA"}
    """Value for property tabs."""


class Hfss3dLayoutConstants(metaclass=DynamicMeta):
    """Provide HFSS 3d layout constants."""

    NAME = "HFSS 3D Layout Design"
    """Name."""

    model_name = "PlanarEMCircuit"
    """Value for model name."""
    solution_default = "HFSS3DLayout"
    """Value for solution default."""
    solution_types = {
        "HFSS3DLayout": {
            "name": None,
            "options": None,
            "report_type": "Standard",
            "default_setup": Setups.HFSS3DLayout,
            "default_adaptive": "LastAdaptive",
            "intrinsics": ["Freq", "Phase"],
        },
        "SiwaveDC3DLayout": {
            "name": None,
            "options": None,
            "report_type": "Standard",
            "default_setup": Setups.SiwaveDC3DLayout,
            "default_adaptive": None,
        },
        "SiwaveAC3DLayout": {
            "name": None,
            "options": None,
            "report_type": "Standard",
            "default_setup": Setups.SiwaveAC3DLayout,
            "default_adaptive": None,
            "intrinsics": ["Freq"],
        },
        "LNA3DLayout": {
            "name": None,
            "options": None,
            "report_type": "Standard",
            "default_setup": Setups.LNA3DLayout,
            "default_adaptive": None,
            "intrinsics": ["Freq"],
        },
    }
    """Value for solution types."""
    mesher = "SolveSetups"
    """Value for mesher."""
    default_material = "copper"
    """Value for default material."""
    report_templates = ["Standard", "Fields", "Spectrum"]
    """Value for report templates."""


class TwinbuilderConstants(metaclass=DynamicMeta):
    """Provide Twinbuilder constants."""

    NAME = "Twin Builder"
    """Name."""

    model_name = "SimplorerCircuit"
    """Value for model name."""
    solution_default = "TwinbuilderTR"
    """Value for solution default."""
    solution_types = {
        "TwinbuilderTR": {
            "name": None,
            "options": None,
            "report_type": "Standard",
            "default_setup": Setups.TwinbuilderTR,
            "default_adaptive": None,
            "intrinsics": ["Time"],
        },
        "TwinbuilderAC": {
            "name": None,
            "options": None,
            "report_type": "Standard",
            "default_setup": Setups.TwinbuilderAC,
            "default_adaptive": None,
            "intrinsics": ["Freq"],
        },
        "TwinbuilderDC": {
            "name": None,
            "options": None,
            "report_type": "Standard",
            "default_setup": Setups.TwinbuilderDC,
            "default_adaptive": None,
        },
    }
    """Value for solution types."""
    report_templates = ["Standard", "Spectrum"]
    """Value for report templates."""


class RmxprtConstants(metaclass=DynamicMeta):
    """Provide RMxprt constants."""

    NAME = "RMxprtSolution"
    """Name."""

    model_name = "RMxprtDesign"
    """Value for model name."""
    solution_default = "GRM"
    """Value for solution default."""
    solution_types = {
        "GRM": {
            "name": "GRM",
            "options": None,
            "report_type": None,
            "default_setup": Setups.GRM,
            "default_adaptive": "Performance",
        },
        "IRIM": {
            "name": "IRIM",
            "options": None,
            "report_type": None,
            "default_setup": Setups.GRM,
            "default_adaptive": "Performance",
        },
        "ORIM": {
            "name": "ORIM",
            "options": None,
            "report_type": None,
            "default_setup": Setups.GRM,
            "default_adaptive": "Performance",
        },
        "SRIM": {
            "name": "SRIM",
            "options": None,
            "report_type": None,
            "default_setup": Setups.GRM,
            "default_adaptive": "Performance",
        },
        "WRIM": {
            "name": "WRIM",
            "options": None,
            "report_type": None,
            "default_setup": Setups.GRM,
            "default_adaptive": "Performance",
        },
        "DFIG": {
            "name": "DFIG",
            "options": None,
            "report_type": None,
            "default_setup": Setups.DFIG,
            "default_adaptive": "Performance",
        },
        "AFIM": {
            "name": "AFIM",
            "options": None,
            "report_type": None,
            "default_setup": Setups.GRM,
            "default_adaptive": "Performance",
        },
        "HM": {
            "name": "HM",
            "options": None,
            "report_type": None,
            "default_setup": Setups.GRM,
            "default_adaptive": "Performance",
        },
        "RFSM": {
            "name": "RFSM",
            "options": None,
            "report_type": None,
            "default_setup": Setups.GRM,
            "default_adaptive": "Performance",
        },
        "RASM": {
            "name": "RASM",
            "options": None,
            "report_type": None,
            "default_setup": Setups.GRM,
            "default_adaptive": "Performance",
        },
        "RSM": {
            "name": "RSM",
            "options": None,
            "report_type": None,
            "default_setup": Setups.GRM,
            "default_adaptive": "Performance",
        },
        "ISM": {
            "name": "ISM",
            "options": None,
            "report_type": None,
            "default_setup": Setups.GRM,
            "default_adaptive": "Performance",
        },
        "APSM": {
            "name": "APSM",
            "options": None,
            "report_type": None,
            "default_setup": Setups.GRM,
            "default_adaptive": "Performance",
        },
        "IBDM": {
            "name": "IBDM",
            "options": None,
            "report_type": None,
            "default_setup": Setups.GRM,
            "default_adaptive": "Performance",
        },
        "ABDM": {
            "name": "ABDM",
            "options": None,
            "report_type": None,
            "default_setup": Setups.GRM,
            "default_adaptive": "Performance",
        },
        "TPIM": {
            "name": "TPIM",
            "options": None,
            "report_type": None,
            "default_setup": Setups.TPIM,
            "default_adaptive": "Performance",
        },
        "SPIM": {
            "name": "SPIM",
            "options": None,
            "report_type": None,
            "default_setup": Setups.SPIM,
            "default_adaptive": "Performance",
        },
        "TPSM": {
            "name": "SYNM",
            "options": None,
            "report_type": None,
            "default_setup": Setups.TPSM,
            "default_adaptive": "Performance",
        },
        "BLDC": {
            "name": "BLDC",
            "options": None,
            "report_type": None,
            "default_setup": Setups.BLDC,
            "default_adaptive": "Performance",
        },
        "ASSM": {
            "name": "ASSM",
            "options": None,
            "report_type": None,
            "default_setup": Setups.ASSM,
            "default_adaptive": "Performance",
        },
        "PMDC": {
            "name": "PMDC",
            "options": None,
            "report_type": None,
            "default_setup": Setups.PMDC,
            "default_adaptive": "Performance",
        },
        "SRM": {
            "name": "SRM",
            "options": None,
            "report_type": None,
            "default_setup": Setups.SRM,
            "default_adaptive": "Performance",
        },
        "LSSM": {
            "name": "LSSM",
            "options": None,
            "report_type": None,
            "default_setup": Setups.LSSM,
            "default_adaptive": "Performance",
        },
        "UNIM": {
            "name": "UNIM",
            "options": None,
            "report_type": None,
            "default_setup": Setups.UNIM,
            "default_adaptive": "Performance",
        },
        "DCM": {
            "name": "DCM",
            "options": None,
            "report_type": None,
            "default_setup": Setups.DCM,
            "default_adaptive": "Performance",
        },
        "CPSM": {
            "name": "CPSM",
            "options": None,
            "report_type": None,
            "default_setup": Setups.CPSM,
            "default_adaptive": "Performance",
        },
        "NSSM": {
            "name": "NSSM",
            "options": None,
            "report_type": None,
            "default_setup": Setups.NSSM,
            "default_adaptive": "Performance",
        },
    }
    """Value for solution types."""
    report_templates = []
    """Value for report templates."""


class Maxwell3dConstants(metaclass=DynamicMeta):
    """Provide maxwell 3 d constants."""

    NAME = "Maxwell 3D"
    """Name."""

    model_name = "Maxwell3DModel"
    """Value for model name."""
    solution_default = "Magnetostatic"
    """Value for solution default."""
    solution_types = {
        "Magnetostatic": {
            "name": "Magnetostatic",
            "options": None,
            "report_type": "Magnetostatic",
            "default_setup": Setups.Magnetostatic,
            "default_adaptive": "LastAdaptive",
        },
        "EddyCurrent": {
            "name": "EddyCurrent",
            "options": None,
            "report_type": "EddyCurrent",
            "default_setup": Setups.EddyCurrent,
            "default_adaptive": "LastAdaptive",
            "intrinsics": ["Freq", "Phase"],
        },
        "AC Magnetic": {
            "name": "AC Magnetic",
            "options": None,
            "report_type": "AC Magnetic",
            "default_setup": Setups.EddyCurrent,
            "default_adaptive": "LastAdaptive",
            "intrinsics": ["Freq", "Phase"],
        },
        "AC Magnetic APhi": {
            "name": "AC Magnetic APhi",
            "options": None,
            "report_type": "AC Magnetic",
            "default_setup": Setups.EddyCurrent,
            "default_adaptive": "LastAdaptive",
            "intrinsics": ["Freq", "Phase"],
        },
        "DCBiasedEddyCurrent": {
            "name": "DCBiasedEddyCurrent",
            "options": None,
            "report_type": "EddyCurrent",
            "default_setup": Setups.DCBiasedEddyCurrent,
            "default_adaptive": "LastAdaptive",
            "intrinsics": ["Freq", "Phase"],
        },
        "AC Magnetic with DC": {
            "name": "DCBiasedEddyCurrent",
            "options": None,
            "report_type": "EddyCurrent",
            "default_setup": Setups.DCBiasedEddyCurrent,
            "default_adaptive": "LastAdaptive",
            "intrinsics": ["Freq", "Phase"],
        },
        "Transient": {
            "name": "Transient",
            "options": None,
            "report_type": "Transient",
            "default_setup": Setups.MaxwellTransient,
            "default_adaptive": "Transient",
            "intrinsics": ["Time"],
        },
        "TransientAPhiFormulation": {
            "name": "TransientAPhiFormulation",
            "options": None,
            "report_type": "Transient",
            "default_setup": Setups.MaxwellTransient,
            "default_adaptive": "Transient",
            "intrinsics": ["Time"],
        },
        "Transient APhi": {
            "name": "Transient APhi",
            "options": None,
            "report_type": "Transient",
            "default_setup": Setups.MaxwellTransient,
            "default_adaptive": "Transient",
            "intrinsics": ["Time"],
        },
        "Electrostatic": {
            "name": "Electrostatic",
            "options": None,
            "report_type": "Electrostatic",
            "default_setup": Setups.Electrostatic,
            "default_adaptive": "LastAdaptive",
        },
        "ACConduction": {
            "name": "ACConduction",
            "options": None,
            "report_type": None,
            "default_setup": Setups.ACConduction,
            "default_adaptive": "LastAdaptive",
            "intrinsics": ["Freq", "Phase"],
        },
        "AC Conduction": {
            "name": "ACConduction",
            "options": None,
            "report_type": None,
            "default_setup": Setups.ACConduction,
            "default_adaptive": "LastAdaptive",
            "intrinsics": ["Freq", "Phase"],
        },
        "DCConduction": {
            "name": "DCConduction",
            "options": None,
            "report_type": None,
            "default_setup": Setups.DCConduction,
            "default_adaptive": "LastAdaptive",
        },
        "DC Conduction": {
            "name": "DCConduction",
            "options": None,
            "report_type": None,
            "default_setup": Setups.DCConduction,
            "default_adaptive": "LastAdaptive",
        },
        "ElectroDCConduction": {
            "name": "ElectroDCConduction",
            "options": None,
            "report_type": None,
            "default_setup": Setups.ElectrostaticDC,
            "default_adaptive": "LastAdaptive",
        },
        "Electric DC Conduction": {
            "name": "Electric DC Conduction",
            "options": None,
            "report_type": None,
            "default_setup": Setups.ElectroDCConduction,
            "default_adaptive": "LastAdaptive",
        },
        "ElectricTransient": {
            "name": "ElectricTransient",
            "options": None,
            "report_type": None,
            "default_setup": Setups.ElectricTransient,
            "default_adaptive": "Transient",
            "intrinsics": ["Time"],
        },
        "Electric Transient": {
            "name": "ElectricTransient",
            "options": None,
            "report_type": None,
            "default_setup": Setups.ElectricTransient,
            "default_adaptive": "Transient",
            "intrinsics": ["Time"],
        },
    }
    """Value for solution types."""
    mesher = "MeshSetup"
    """Value for mesher."""
    default_material = "vacuum"
    """Value for default material."""
    report_templates = [
        "Transient",
        "EddyCurrent",
        "Magnetostatic",
        "Electrostatic",
        "DCConduction",
        "ElectroDCConduction",
        "ElectricTransient",
        "Fields",
        "Spectrum",
    ]
    """Value for report templates."""
    property_tabs = {
        "boundary": "Maxwell3D",
        "excitation": "Maxwell3D",
        "setup": ["General", "Convergence", "Solver"],
        "mesh": "Maxwell3D",
    }
    """Value for property tabs."""


class Maxwell2dConstants(metaclass=DynamicMeta):
    """Provide maxwell 2 d constants."""

    NAME = "Maxwell 2D"
    """Name."""

    model_name = "Maxwell2DModel"
    """Value for model name."""
    solution_default = "Magnetostatic"
    """Value for solution default."""
    solution_types = {
        "Magnetostatic": {
            "name": "Magnetostatic",
            "options": "XY",
            "report_type": "Magnetostatic",
            "default_setup": Setups.Magnetostatic,
            "default_adaptive": "LastAdaptive",
        },
        "EddyCurrent": {
            "name": "EddyCurrent",
            "options": "XY",
            "report_type": "EddyCurrent",
            "default_setup": Setups.EddyCurrent,
            "default_adaptive": "LastAdaptive",
            "intrinsics": ["Freq", "Phase"],
        },
        "AC Magnetic": {
            "name": "EddyCurrent",
            "options": "XY",
            "report_type": "EddyCurrent",
            "default_setup": Setups.EddyCurrent,
            "default_adaptive": "LastAdaptive",
            "intrinsics": ["Freq", "Phase"],
        },
        "Transient": {
            "name": "Transient",
            "options": "XY",
            "report_type": "Transient",
            "default_setup": Setups.MaxwellTransient,
            "default_adaptive": "Transient",
            "intrinsics": ["Time"],
        },
        "Electrostatic": {
            "name": "Electrostatic",
            "options": "XY",
            "report_type": "Electrostatic",
            "default_setup": Setups.Electrostatic,
            "default_adaptive": "LastAdaptive",
        },
        "DCConduction": {
            "name": "DCConduction",
            "options": "XY",
            "report_type": "DCConduction",
            "default_setup": Setups.DCConduction,
            "default_adaptive": "LastAdaptive",
        },
        "DC Conduction": {
            "name": "DCConduction",
            "options": "XY",
            "report_type": "DC Conduction",
            "default_setup": Setups.DCConduction,
            "default_adaptive": "LastAdaptive",
        },
        "ACConduction": {
            "name": "ACConduction",
            "options": "XY",
            "report_type": "ACConduction",
            "default_setup": Setups.ACConduction,
            "default_adaptive": "LastAdaptive",
            "intrinsics": ["Freq", "Phase"],
        },
        "AC Conduction": {
            "name": "ACConduction",
            "options": "XY",
            "report_type": "AC Conduction",
            "default_setup": Setups.ACConduction,
            "default_adaptive": "LastAdaptive",
            "intrinsics": ["Freq", "Phase"],
        },
    }
    """Value for solution types."""
    mesher = "MeshSetup"
    """Value for mesher."""
    default_material = "vacuum"
    """Value for default material."""
    report_templates = [
        "Transient",
        "EddyCurrent",
        "Magnetostatic",
        "Electrostatic",
        "ElectricTransient",
        "ElectroDCConduction",
        "Fields",
        "Spectrum",
    ]
    """Value for report templates."""
    property_tabs = {
        "boundary": "Maxwell2D",
        "excitation": "Maxwell2D",
        "setup": ["General", "Convergence", "Solver"],
        "mesh": "Maxwell2D",
    }
    """Value for property tabs."""


class EmitConstants(metaclass=DynamicMeta):
    """Provide EMIT constants."""

    NAME = "EMIT"
    """Name."""

    model_name = "EMIT"
    """Value for model name."""
    solution_default = "EMIT"
    """Value for solution default."""
    solution_types = {
        "EMIT": {"name": None, "options": None, "report_type": None, "default_setup": None, "default_adaptive": None}
    }
    """Value for solution types."""
    report_templates = []
    """Value for report templates."""


class ModelCreationConstants(metaclass=DynamicMeta):
    """Provide model creation constants."""

    NAME = "ModelCreation"
    """Name."""

    model_name = "RMxprtDesign"
    """Value for model name."""
    solution_default = "GRM"
    """Value for solution default."""
    solution_types = {
        "GRM": {
            "name": "GRM",
            "options": None,
            "report_type": None,
            "default_setup": Setups.GRM,
            "default_adaptive": None,
        },
        "IRIM": {
            "name": "IRIM",
            "options": None,
            "report_type": None,
            "default_setup": Setups.GRM,
            "default_adaptive": None,
        },
        "ORIM": {
            "name": "ORIM",
            "options": None,
            "report_type": None,
            "default_setup": Setups.GRM,
            "default_adaptive": None,
        },
        "SRIM": {
            "name": "SRIM",
            "options": None,
            "report_type": None,
            "default_setup": Setups.GRM,
            "default_adaptive": None,
        },
        "WRIM": {
            "name": "WRIM",
            "options": None,
            "report_type": None,
            "default_setup": Setups.GRM,
            "default_adaptive": None,
        },
        "DFIG": {
            "name": "DFIG",
            "options": None,
            "report_type": None,
            "default_setup": Setups.GRM,
            "default_adaptive": None,
        },
        "AFIM": {
            "name": "AFIM",
            "options": None,
            "report_type": None,
            "default_setup": Setups.GRM,
            "default_adaptive": None,
        },
        "HM": {
            "name": "HM",
            "options": None,
            "report_type": None,
            "default_setup": Setups.GRM,
            "default_adaptive": None,
        },
        "RFSM": {
            "name": "RFSM",
            "options": None,
            "report_type": None,
            "default_setup": Setups.GRM,
            "default_adaptive": None,
        },
        "RASM": {
            "name": "RASM",
            "options": None,
            "report_type": None,
            "default_setup": Setups.GRM,
            "default_adaptive": None,
        },
        "RSM": {
            "name": "RSM",
            "options": None,
            "report_type": None,
            "default_setup": Setups.GRM,
            "default_adaptive": None,
        },
        "ISM": {
            "name": "ISM",
            "options": None,
            "report_type": None,
            "default_setup": Setups.GRM,
            "default_adaptive": None,
        },
        "APSM": {
            "name": "APSM",
            "options": None,
            "report_type": None,
            "default_setup": Setups.GRM,
            "default_adaptive": None,
        },
        "IBDM": {
            "name": "IBDM",
            "options": None,
            "report_type": None,
            "default_setup": Setups.GRM,
            "default_adaptive": None,
        },
        "ABDM": {
            "name": "ABDM",
            "options": None,
            "report_type": None,
            "default_setup": Setups.GRM,
            "default_adaptive": None,
        },
    }
    """Value for solution types."""
    report_templates = []
    """Value for report templates."""


class MaxwellCircuitConstants(metaclass=DynamicMeta):
    """Provide maxwell circuit constants."""

    NAME = "Maxwell Circuit"
    """Name."""
    model_name = "MaxCirCircuit"
    """Value for model name."""
    solution_default = ""
    """Value for solution default."""
    solution_types = {
        "Maxwell Circuit": {
            "name": "Maxwell Circuit",
            "options": None,
            "report_type": None,
            "default_setup": None,
            "default_adaptive": None,
        }
    }
    """Value for solution types."""
    report_templates = []
    """Value for report templates."""


class CircuitConstants(metaclass=DynamicMeta):
    """Provide circuit constants."""

    NAME = "Circuit Design"
    """Name."""
    model_name = "NexximCircuit"
    """Value for model name."""
    solution_default = "NexximLNA"
    """Value for solution default."""
    solution_types = {
        "NexximLNA": {
            "name": None,
            "options": None,
            "report_type": "Standard",
            "default_setup": Setups.NexximLNA,
            "default_adaptive": None,
            "intrinsics": ["Freq"],
        },
        "NexximDC": {
            "name": None,
            "options": None,
            "report_type": "Standard",
            "default_setup": Setups.NexximDC,
            "default_adaptive": None,
        },
        "NexximTransient": {
            "name": None,
            "options": None,
            "report_type": "Standard",
            "default_setup": Setups.NexximTransient,
            "default_adaptive": None,
            "intrinsics": ["Time"],
        },
        "NexximVerifEye": {
            "name": None,
            "options": None,
            "report_type": "Standard",
            "default_setup": Setups.NexximVerifEye,
            "default_adaptive": None,
            "intrinsics": ["Time"],
        },
        "NexximQuickEye": {
            "name": None,
            "options": None,
            "report_type": "Standard",
            "default_setup": Setups.NexximQuickEye,
            "default_adaptive": None,
            "intrinsics": ["Time"],
        },
        "NexximAMI": {
            "name": None,
            "options": None,
            "report_type": "Standard",
            "default_setup": Setups.NexximAMI,
            "default_adaptive": None,
            "intrinsics": ["Time"],
        },
        "NexximOscillatorRSF": {
            "name": None,
            "options": None,
            "report_type": "Standard",
            "default_setup": Setups.NexximOscillatorRSF,
            "default_adaptive": None,
            "intrinsics": ["Freq"],
        },
        "NexximOscillator1T": {
            "name": None,
            "options": None,
            "report_type": "Standard",
            "default_setup": Setups.NexximOscillator1T,
            "default_adaptive": None,
            "intrinsics": ["Freq"],
        },
        "NexximOscillatorNT": {
            "name": None,
            "options": None,
            "report_type": "Standard",
            "default_setup": Setups.NexximOscillatorNT,
            "default_adaptive": None,
            "intrinsics": ["Freq"],
        },
        "NexximHarmonicBalance1T": {
            "name": None,
            "options": None,
            "report_type": "Standard",
            "default_setup": Setups.NexximHarmonicBalance1T,
            "default_adaptive": None,
            "intrinsics": ["Freq"],
        },
        "NexximHarmonicBalanceNT": {
            "name": None,
            "options": None,
            "report_type": "Standard",
            "default_setup": Setups.NexximHarmonicBalanceNT,
            "default_adaptive": None,
            "intrinsics": ["Freq"],
        },
        "NexximSystem": {
            "name": None,
            "options": None,
            "report_type": "Standard",
            "default_setup": Setups.NexximSystem,
            "default_adaptive": None,
            "intrinsics": ["Time"],
        },
        "NexximTVNoise": {
            "name": None,
            "options": None,
            "report_type": "Standard",
            "default_setup": Setups.NexximTVNoise,
            "default_adaptive": None,
            "intrinsics": ["Freq"],
        },
        "HSPICE": {
            "name": None,
            "options": None,
            "report_type": "Standard",
            "default_setup": Setups.HSPICE,
            "default_adaptive": None,
            "intrinsics": ["Time"],
        },
        "TR": {
            "name": None,
            "options": None,
            "report_type": "Standard",
            "default_setup": Setups.NexximTransient,
            "default_adaptive": None,
            "intrinsics": ["Time"],
        },
    }
    """Value for solution types."""
    report_templates = ["Standard", "Eye Diagram", "Statistical Eye", "Spectrum", "EMIReceiver"]
    """Value for report templates."""


class CircuitNetlistConstants(metaclass=DynamicMeta):
    """Provide circuit netlist constants."""

    NAME = "Circuit Netlist"
    """Name."""

    model_name = "NexximNetlist"
    """Value for model name."""
    solution_default = ""
    """Value for solution default."""
    solution_types = {
        "NexximLNA": {
            "name": "LNA",
            "options": None,
            "report_type": "Netlist",
            "default_setup": Setups.NexximLNA,
            "default_adaptive": None,
            "intrinsics": ["Freq"],
        },
        "NexximDC": {
            "name": "DC",
            "options": None,
            "report_type": "Netlist",
            "default_setup": Setups.NexximDC,
            "default_adaptive": None,
        },
        "NexximTransient": {
            "name": "TRAN",
            "options": None,
            "report_type": "Netlist",
            "default_setup": Setups.NexximTransient,
            "default_adaptive": None,
            "intrinsics": ["Time"],
        },
        "NexximVerifEye": {
            "name": None,
            "options": None,
            "report_type": "Standard",
            "default_setup": Setups.NexximVerifEye,
            "default_adaptive": None,
            "intrinsics": ["Time"],
        },
        "NexximQuickEye": {
            "name": None,
            "options": None,
            "report_type": "Standard",
            "default_setup": Setups.NexximQuickEye,
            "default_adaptive": None,
            "intrinsics": ["Time"],
        },
        "NexximAMI": {
            "name": None,
            "options": None,
            "report_type": "Standard",
            "default_setup": Setups.NexximAMI,
            "default_adaptive": None,
            "intrinsics": ["Time"],
        },
        "NexximOscillatorRSF": {
            "name": None,
            "options": None,
            "report_type": "Standard",
            "default_setup": Setups.NexximOscillatorRSF,
            "default_adaptive": None,
            "intrinsics": ["Freq"],
        },
        "NexximOscillator1T": {
            "name": None,
            "options": None,
            "report_type": "Standard",
            "default_setup": Setups.NexximOscillator1T,
            "default_adaptive": None,
            "intrinsics": ["Freq"],
        },
        "NexximOscillatorNT": {
            "name": None,
            "options": None,
            "report_type": "Standard",
            "default_setup": Setups.NexximHarmonicBalanceNT,
            "default_adaptive": None,
            "intrinsics": ["Freq"],
        },
        "NexximHarmonicBalance1T": {
            "name": None,
            "options": None,
            "report_type": "Standard",
            "default_setup": Setups.NexximHarmonicBalance1T,
            "default_adaptive": None,
            "intrinsics": ["Freq"],
        },
        "NexximHarmonicBalanceNT": {
            "name": None,
            "options": None,
            "report_type": "Standard",
            "default_setup": Setups.NexximHarmonicBalanceNT,
            "default_adaptive": None,
            "intrinsics": ["Freq"],
        },
        "NexximSystem": {
            "name": None,
            "options": None,
            "report_type": "Standard",
            "default_setup": Setups.NexximSystem,
            "default_adaptive": None,
            "intrinsics": ["Time"],
        },
        "NexximTVNoise": {
            "name": None,
            "options": None,
            "report_type": "Standard",
            "default_setup": Setups.NexximTVNoise,
            "default_adaptive": None,
            "intrinsics": ["Freq"],
        },
        "HSPICE": {
            "name": None,
            "options": None,
            "report_type": "Standard",
            "default_setup": Setups.HSPICE,
            "default_adaptive": None,
            "intrinsics": ["Time"],
        },
        "TR": {
            "name": None,
            "options": None,
            "report_type": "Standard",
            "default_setup": Setups.NexximTransient,
            "default_adaptive": None,
            "intrinsics": ["Time"],
        },
    }
    """Value for solution types."""
    report_templates = ["Standard", "Eye Diagram", "Statistical Eye", "Spectrum", "EMIReceiver"]
    """Value for report templates."""


class DesignType(metaclass=DynamicMeta):
    """Design Type class.

    Examples
    --------
    >>> from ansys.aedt.core.generic.aedt_constants import DesignType
    >>> DesignType.HFSS

    """

    (
        HFSS,
        Q3D,
        EXTRACTOR2D,
        ICEPAK,
        ICEPAKFEA,
        CIRCUIT,
        HFSS3DLAYOUT,
        TWINBUILDER,
        RMXPRT,
        MAXWELL3D,
        MAXWELL2D,
        EMIT,
        MODELCREATION,
        MAXWELLCIRCUIT,
        CIRCUITNETLIST,
    ) = (
        HfssConstants,
        Q3dConstants,
        Extractor2dConstants,
        IcepakConstants,
        IcepakFeaConstants,
        CircuitConstants,
        Hfss3dLayoutConstants,
        TwinbuilderConstants,
        RmxprtConstants,
        Maxwell3dConstants,
        Maxwell2dConstants,
        EmitConstants,
        ModelCreationConstants,
        MaxwellCircuitConstants,
        CircuitNetlistConstants,
    )
