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

import os
from pathlib import Path
import zipfile

import pytest

from ansys.aedt.core import Hfss
from ansys.aedt.core import Icepak
from ansys.aedt.core import Maxwell3d
from ansys.aedt.core import MaxwellCircuit
from ansys.aedt.core import get_pyaedt_app
from ansys.aedt.core.application.aedt_objects import AedtObjects
from ansys.aedt.core.application.design import DesignSettings
from ansys.aedt.core.extensions import customize_automation_tab
from ansys.aedt.core.generic.general_methods import is_linux
from ansys.aedt.core.generic.general_methods import settings
from ansys.aedt.core.internal.load_aedt_file import get_designs
from tests import TESTS_GENERAL_PATH
from tests.conftest import DESKTOP_VERSION

TEST_SUBFOLDER = "T01"
COAXIAL_PROJECT = "Coax_HFSS_231"


@pytest.fixture
def coaxial(add_app_example):
    app = add_app_example(project=COAXIAL_PROJECT, subfolder=TEST_SUBFOLDER)
    yield app
    app.close_project(save=False)


@pytest.fixture
def unzip_aedtz(test_tmp_dir):
    """Fixture to unzip .aedtz files into test_tmp_dir."""

    def _unzip_if_needed(example_name):
        if str(example_name).endswith(".aedtz"):
            # Extract to test_tmp_dir
            base_name = os.path.splitext(os.path.basename(example_name))[0]
            with zipfile.ZipFile(example_name, "r") as zip_ref:
                zip_ref.extractall(test_tmp_dir)

            # Find the extracted .aedt file (it might be in a subdirectory like $ProjectDir)
            for root, dirs, files in os.walk(test_tmp_dir):
                for file in files:
                    if file.endswith(".aedt") and file.startswith(base_name):
                        return os.path.join(root, file)

            # Fallback to expected location if not found
            unzipped_name = test_tmp_dir / (base_name + ".aedt")
            return str(unzipped_name)
        return example_name

    return _unzip_if_needed


@pytest.fixture
def aedt_app(add_app):
    app = add_app(application=Hfss)
    yield app
    app.close_project(save=False)


@pytest.fixture
def maxwell_app(add_app):
    app = add_app(application=Maxwell3d)
    yield app
    app.close_project(app.project_name, save=False)


def test_design_name(aedt_app) -> None:
    design_names = ["myname", "design2"]
    aedt_app.design_name = design_names[0]  # Change the design name.
    assert aedt_app.design_name == design_names[0]
    aedt_app.insert_design(design_names[1])  # Insert a new design
    assert aedt_app.design_name == design_names[1]
    aedt_app.design_name = design_names[0]  # Change current design back.
    assert len(aedt_app.design_list) == 2  # Make sure there are still 2 designs.
    assert aedt_app.design_list[0] in design_names  # Make sure the name is correct.
    aedt_app.delete_design(design_names[1])  # Delete the 2nd design
    assert len(aedt_app.design_list) == 1


def test_design_properties(aedt_app) -> None:
    assert aedt_app.aedt_env_variable
    assert aedt_app.valid_design
    assert aedt_app.clean_proj_folder()
    assert aedt_app.desktop_class.install_path
    assert Path(aedt_app.lock_file).is_file()
    assert aedt_app.design_type == "HFSS"
    mylist = aedt_app.design_list
    assert len(mylist) == 1
    assert Path(aedt_app.results_directory).exists()

    assert aedt_app.oboundary
    assert aedt_app.oanalysis
    assert aedt_app.odesktop
    assert aedt_app.logger
    assert aedt_app.variable_manager
    assert aedt_app.materials
    assert aedt_app
    assert aedt_app.info
    assert aedt_app.odefinition_manager
    assert aedt_app.omaterial_manager


def test_desktop_class_path(aedt_app) -> None:
    assert Path(aedt_app.desktop_class.project_path()).exists()
    assert Path(aedt_app.desktop_class.project_path(aedt_app.project_name)).exists()

    assert len(aedt_app.desktop_class.design_list(aedt_app.project_name)) == 1
    assert aedt_app.desktop_class.design_type() == "HFSS"
    assert aedt_app.desktop_class.design_type(aedt_app.project_name, aedt_app.design_name) == "HFSS"
    assert aedt_app.desktop_class.src_dir.exists()
    assert aedt_app.desktop_class.pyaedt_dir.exists()


def test_copy_project(aedt_app, test_tmp_dir) -> None:
    new_name = "new_file"
    assert aedt_app.copy_project(test_tmp_dir, new_name)
    new_proj_path = test_tmp_dir / (new_name + ".aedt")
    assert new_proj_path.is_file()
    assert aedt_app.copy_project(test_tmp_dir, COAXIAL_PROJECT)


def test_use_causal_material(aedt_app) -> None:
    assert aedt_app.change_automatically_use_causal_materials(True)
    assert aedt_app.change_automatically_use_causal_materials(False)


def test_solution_type(aedt_app) -> None:
    aedt_app.solution_type = "Terminal"
    assert "Terminal" in aedt_app.solution_type


def test_libs(aedt_app) -> None:
    assert Path(aedt_app.personallib).exists()
    assert Path(aedt_app.userlib).exists()
    assert Path(aedt_app.syslib).exists()
    assert Path(aedt_app.temp_directory).exists()
    assert Path(aedt_app.toolkit_directory).exists()
    assert Path(aedt_app.working_directory).exists()


def test_set_objects_temperature_deformation(coaxial) -> None:
    assert coaxial.modeler.set_objects_deformation(["inner"])
    ambient_temp = 22
    objects = [o for o in coaxial.modeler.solid_names if coaxial.modeler[o].is_model]
    assert coaxial.modeler.set_objects_temperature(objects, ambient_temperature=ambient_temp, create_project_var=True)


def test_change_material_override(aedt_app) -> None:
    assert aedt_app.change_material_override(True)
    assert aedt_app.change_material_override(False)


def test_change_validation_settings(aedt_app) -> None:
    assert aedt_app.change_validation_settings()
    assert aedt_app.change_validation_settings(ignore_unclassified=True, skip_intersections=True)


def test_variables(aedt_app) -> None:
    aedt_app["test"] = "1mm"
    val = aedt_app["test"]
    assert val == "1mm"
    del aedt_app["test"]
    assert "test" not in aedt_app.variable_manager.variables


def test_designs(aedt_app) -> None:
    with pytest.raises(ValueError):  # Make sure a ValueError ir raised.
        aedt_app._insert_design(design_name="invalid", design_type="invalid")
    assert aedt_app._insert_design(design_name="TestTransient", design_type="HFSS") == "TestTransient"
    aedt_app.delete_design("TestTransient")


def test_get_nominal_variation(coaxial) -> None:
    assert coaxial.get_nominal_variation() != {} or coaxial.get_nominal_variation() is not None
    assert isinstance(coaxial.get_nominal_variation(), dict)
    assert isinstance(coaxial.get_nominal_variation(with_values=True), dict)
    assert coaxial.get_nominal_variation(with_values=True) != {}


def test_duplicate_design(coaxial) -> None:
    original_design_name = coaxial.design_name
    coaxial.insert_design("NewDesign")
    coaxial.duplicate_design("non_valid1", save_after_duplicate=False)
    coaxial.duplicate_design("myduplicateddesign")
    assert "myduplicateddesign" in coaxial.design_list
    assert "non_valid1" in coaxial.design_list
    for design_name in coaxial.design_list:  # Revert app to original state while testing.
        n_designs = len(coaxial.design_list)
        if not design_name == original_design_name:  # Delete all designs except the original.
            coaxial.delete_design(design_name, fallback_design=original_design_name)
            assert len(coaxial.design_list) == n_designs - 1
    assert coaxial.design_name == original_design_name
    assert len(coaxial.design_list) == 1


def test_copy_design_from(coaxial, test_tmp_dir) -> None:
    original_design_name = coaxial.design_name
    original_project_name = coaxial.project_name
    origin = test_tmp_dir / (original_project_name + ".aedt")
    destin = test_tmp_dir / "destin.aedt"
    coaxial.duplicate_design("ditto")
    coaxial.save_project(file_name=destin)
    coaxial.save_project(file_name=origin, refresh_ids=True)

    new_design = coaxial.copy_design_from(destin, "ditto")  # Copies the design "ditto" into the current project.
    assert new_design in coaxial.design_list
    for design_name in coaxial.design_list:  # Revert app to original state while testing.
        if not design_name == original_design_name:  # Delete all designs except the original.
            coaxial.delete_design(design_name, fallback_design=original_design_name)
    assert coaxial.design_name == original_design_name
    assert len(coaxial.design_list) == 1


def test_copy_example(aedt_app, unzip_aedtz):
    example_name = aedt_app.desktop_class.get_example("5G_SIW_Aperture_Antenna")
    example_name_to_use = unzip_aedtz(example_name)
    design = get_designs(example_name_to_use)[0]
    from ansys.aedt.core.generic.file_utils import remove_project_lock

    remove_project_lock(example_name_to_use)
    aedt_app.copy_design_from(example_name_to_use, design)
    assert aedt_app.design_name == design
    assert not aedt_app.desktop_class.get_example("fake")


def test_design_name_setter(aedt_app) -> None:
    original_name = aedt_app.design_name
    aedt_app.design_name = "dummy"
    assert aedt_app.design_name == "dummy"
    aedt_app.design_name = original_name
    assert aedt_app.design_name == original_name


def test_export_proj_var(aedt_app, test_tmp_dir) -> None:
    aedt_app.export_variables_to_csv(test_tmp_dir / "my_variables.csv")
    assert Path(test_tmp_dir / "my_variables.csv").exists()


def test_create_design_dataset(aedt_app) -> None:
    x = [1, 100]
    y = [1000, 980]
    ds1 = aedt_app.create_dataset1d_design("Test_DataSet", x, y)
    assert ds1.name == "Test_DataSet"
    assert ds1.add_point(10, 999)
    assert ds1.add_point(12, 1500)
    assert ds1.remove_point_from_x(100)
    assert aedt_app.dataset_exists("Test_DataSet", is_project_dataset=False)
    assert not aedt_app.dataset_exists("Test_DataSet", is_project_dataset=True)


def test_create_project_dataset(aedt_app) -> None:
    x = [1, 100]
    y = [1000, 980]
    ds2 = aedt_app.create_dataset1d_project("Test_DataSet", x, y)
    assert ds2.name == "$Test_DataSet"
    assert aedt_app.dataset_exists("Test_DataSet", is_project_dataset=True)
    assert ds2.delete()
    assert not aedt_app.dataset_exists("Test_DataSet", is_project_dataset=True)
    ds3 = aedt_app.create_dataset1d_project("Test_DataSet2", x, y, sort=False)
    assert ds3.name == "$Test_DataSet2"


def test_create_3dproject_dataset(aedt_app) -> None:
    x = [1, 100]
    y = [1000, 980]
    z = [800, 200]
    v = [10, 20]
    vunits = "cel"
    ds3 = aedt_app.create_dataset3d("Test_DataSet3D", x, y, z, v, v_unit=vunits)
    assert ds3.name == "$Test_DataSet3D"
    ds3.sort = False
    ds3.v = [50, 200]
    assert ds3.update()
    ds30 = aedt_app.create_dataset3d("Test_DataSet3D1", x, y, z, v, v_unit=vunits, is_project_dataset=False)
    assert ds30.name == "$Test_DataSet3D1"
    ds31 = aedt_app.create_dataset3d("$Test_DataSet3D2", x, y, z, v, v_unit=vunits, is_project_dataset=False)
    assert ds31.name == "$Test_DataSet3D2"


def test_edit_existing_dataset(coaxial) -> None:
    ds = coaxial.project_datasets["$AluminumconductivityTH0"]
    xl = len(ds.x)
    assert ds.add_point(300, 0.8)
    assert len(ds.x) == xl + 1


def test_import_dataset1d(aedt_app) -> None:
    filename = TESTS_GENERAL_PATH / "example_models" / TEST_SUBFOLDER / "ds_1d.tab"
    ds4 = aedt_app.import_dataset1d(filename)
    assert ds4.name == "$ds_1d"
    ds5 = aedt_app.import_dataset1d(filename, name="dataset_test", is_project_dataset=False)
    assert ds5.name == "dataset_test"
    ds6 = aedt_app.import_dataset1d(filename, name="$dataset_test2")
    assert ds6.name == "$dataset_test2"
    ds7 = aedt_app.import_dataset1d(filename)
    assert not ds7
    assert ds4.delete()
    assert aedt_app.import_dataset1d(filename)
    assert ds5.delete()
    with pytest.raises(FileNotFoundError):
        aedt_app.import_dataset1d(TESTS_GENERAL_PATH / "example_models" / TEST_SUBFOLDER / "dummy.tab")


def test_import_dataset3d(aedt_app) -> None:
    filename = TESTS_GENERAL_PATH / "example_models" / TEST_SUBFOLDER / "Dataset_3D.tab"
    ds8 = aedt_app.import_dataset3d(filename)
    assert ds8.name == "$Dataset_3D"
    filename = TESTS_GENERAL_PATH / "example_models" / TEST_SUBFOLDER / "Dataset_3D.csv"
    ds8 = aedt_app.import_dataset3d(filename, name="dataset_csv")
    assert ds8.name == "$dataset_csv"
    assert ds8.delete()
    ds10 = aedt_app.import_dataset3d(filename, name="$dataset_test")
    assert ds10.zunit == "mm"
    filename = TESTS_GENERAL_PATH / "example_models" / TEST_SUBFOLDER / "Dataset_3D.csv"
    ds8 = aedt_app.import_dataset3d(filename, name="dataset_csv", encoding="utf-8-sig")
    assert ds8.name == "$dataset_csv"


def test_import_dataset3d_maxwell(maxwell_app) -> None:
    """Test project-level and design-level datasets with Maxwell 3D."""
    # Project level tests
    filename_tab = TESTS_GENERAL_PATH / "example_models" / TEST_SUBFOLDER / "Dataset_3D.tab"
    filename_csv = TESTS_GENERAL_PATH / "example_models" / TEST_SUBFOLDER / "Dataset_3D.csv"

    ds8 = maxwell_app.import_dataset3d(filename_tab)
    assert ds8.name == "$Dataset_3D"
    ds8 = maxwell_app.import_dataset3d(filename_csv, name="dataset_csv")
    assert ds8.name == "$dataset_csv"
    assert ds8.delete()
    ds10 = maxwell_app.import_dataset3d(filename_csv, name="$dataset_test")
    assert ds10.zunit == "mm"
    ds8 = maxwell_app.import_dataset3d(filename_csv, name="dataset_csv", encoding="utf-8-sig")
    assert ds8.name == "$dataset_csv"
    # Design level tests (only Maxwell 3D and Icepak support these)
    ds = maxwell_app.import_dataset3d(filename_csv, name="$csv_design_dataset", is_project_dataset=False)
    assert ds.name == "csv_design_dataset"
    ds = maxwell_app.import_dataset3d(filename_csv, name="csv_design_dataset_2", is_project_dataset=False)
    assert ds.name == "csv_design_dataset_2"
    ds = maxwell_app.import_dataset3d(filename_tab, name="$tab_design_dataset", is_project_dataset=False)
    assert ds.name == "tab_design_dataset"
    ds = maxwell_app.import_dataset3d(filename_tab, name="tab_design_dataset_2", is_project_dataset=False)
    assert ds.name == "tab_design_dataset_2"


@pytest.mark.skipif(True, reason="openpyxl not installed")
def test_import_dataset3d_xlsx(aedt_app) -> None:
    filename = TESTS_GENERAL_PATH / "example_models" / TEST_SUBFOLDER / "Dataset_3D.xlsx"
    ds9 = aedt_app.import_dataset3d(filename, name="myExcel")
    assert ds9.name == "$myExcel"


def test_get_3dComponents_properties(aedt_app) -> None:
    assert len(aedt_app.components3d) > 0
    props = aedt_app.get_component_variables("Dipole_Antenna_DM")
    assert len(props) == 3


@pytest.mark.skipif(is_linux, reason="Not needed in Linux.")
def test_generate_temp_project_directory(aedt_app) -> None:
    proj_dir1 = aedt_app.generate_temp_project_directory("Example")
    assert Path(proj_dir1).exists()
    proj_dir2 = aedt_app.generate_temp_project_directory("")
    assert Path(proj_dir2).exists()
    proj_dir4 = aedt_app.generate_temp_project_directory(34)
    assert not proj_dir4


def test_test_archive(add_app, test_tmp_dir, coaxial) -> None:
    aedtz_proj = test_tmp_dir / "test.aedtz"
    assert coaxial.archive_project(aedtz_proj)
    assert aedtz_proj.exists()


def test_autosave(aedt_app) -> None:
    assert aedt_app.autosave_enable()
    assert aedt_app.autosave_disable()


def test_change_type(aedt_app) -> None:
    assert aedt_app.set_license_type("Pack")
    assert aedt_app.set_license_type("Pool")


def test_change_registry_from_file(aedt_app) -> None:
    assert aedt_app.set_registry_from_file(TESTS_GENERAL_PATH / "example_models" / TEST_SUBFOLDER / "Test.acf")


def test_odesktop(aedt_app) -> None:
    assert str(type(aedt_app.odesktop)) in [
        "<class 'win32com.client.CDispatch'>",
        "<class 'PyDesktopPlugin.AedtObjWrapper'>",
        "<class 'ansys.aedt.core.internal.grpc_plugin.AedtObjWrapper'>",
        "<class 'ansys.aedt.core.internal.grpc_plugin_dll_class.AedtObjWrapper'>",
    ]


def test_get_pyaedt_app(aedt_app) -> None:
    app = get_pyaedt_app(aedt_app.project_name, aedt_app.design_name)
    assert app.design_type == "HFSS"


def test_change_registry_key(desktop) -> None:
    assert not desktop.change_registry_key("test_key_string", "test_string")
    assert not desktop.change_registry_key("test_key_int", 2)
    assert not desktop.change_registry_key("test_key", 2.0)


def test_object_oriented(coaxial) -> None:
    coaxial["my_oo_variable"] = "15mm"
    assert coaxial.get_oo_name(coaxial.oproject, "Variables")
    assert coaxial.get_oo_name(coaxial.odesign, "Variables")
    assert not coaxial.get_oo_name(coaxial.odesign, "Variables1")
    assert coaxial.get_oo_object(coaxial.oproject, "Variables")
    assert not coaxial.get_oo_object(coaxial.oproject, "Variables1")
    assert coaxial.get_oo_properties(coaxial.oproject, "Variables\\$height")
    assert coaxial.get_oo_property_value(coaxial.oproject, "Variables\\$height", "Value") == "10mm"


def test_make_hidden_variable(aedt_app) -> None:
    aedt_app["my_hidden_variable"] = "15mm"
    assert aedt_app.hidden_variable("my_hidden_variable")
    aedt_app.hidden_variable("my_hidden_variable", False)
    assert aedt_app.hidden_variable(["my_oo_variable", "$dim", "my_hidden_variable"])
    aedt_app.hidden_variable(["my_oo_variable", "$dim"], False)


def test_make_read_only_variable(aedt_app) -> None:
    aedt_app["my_read_only_variable"] = "15mm"
    assert aedt_app.read_only_variable("my_read_only_variable")


def test_aedt_object(aedt_app) -> None:
    aedt_obj = AedtObjects()
    assert aedt_obj._odesign
    assert aedt_obj._oproject
    aedt_obj = AedtObjects(aedt_app._desktop_class, aedt_app.oproject, aedt_app.odesign)
    assert aedt_obj._odesign == aedt_app.odesign


def test_force_project_path_disable(aedt_app) -> None:
    settings.force_error_on_missing_project = True
    assert settings.force_error_on_missing_project
    exception_raised = False
    try:
        Hfss("c:/dummy/test.aedt", version=DESKTOP_VERSION)
    except Exception as e:
        exception_raised = True
        assert e.args[0] == "Project doesn't exist. Check it and retry."
    assert exception_raised
    settings.force_error_on_missing_project = False


def test_toolkit(aedt_app, test_tmp_dir) -> None:
    assert customize_automation_tab.available_toolkits()
    file = test_tmp_dir / "test.py"
    with open(file, "w") as f:
        f.write("import ansys.aedt.core\n")
    assert customize_automation_tab.add_script_to_menu(name="test_toolkit", script_file=str(file))
    assert customize_automation_tab.remove_script_from_menu(desktop_object=aedt_app.desktop_class, name="test_toolkit")
    assert customize_automation_tab.add_script_to_menu(
        name="test_toolkit",
        script_file=str(file),
        personal_lib=aedt_app.desktop_class.personallib,
    )
    assert customize_automation_tab.remove_script_from_menu(desktop_object=aedt_app.desktop_class, name="test_toolkit")


def test_load_project(add_app, desktop, test_tmp_dir) -> None:
    _ = add_app(application=Icepak, close_projects=False)
    cir = add_app(application=MaxwellCircuit, close_projects=False)

    project_name = cir.project_name
    project_file = cir.project_file
    cir.save_project()
    cir.close_project(name=project_name)

    aedt_app = desktop.load_project(project_file)
    apps = []
    for design in aedt_app.desktop_class.design_list():
        apps.append(get_pyaedt_app(design_name=design, project_name=project_name))

    assert len(apps) == 2
    aedt_app.close_project(name=aedt_app.project_name)


def test_get_design_settings(add_app) -> None:
    ipk = add_app(application=Icepak)
    design_settings_dict = ipk.design_settings

    assert isinstance(design_settings_dict, DesignSettings)
    assert "AmbTemp" in design_settings_dict
    assert "AmbRadTemp" in design_settings_dict
    assert "GravityVec" in design_settings_dict
    if DESKTOP_VERSION < "2027.1":
        assert "GravityDir" in design_settings_dict
    else:
        assert "GravityVectorX" in design_settings_dict
        assert "GravityVectorY" in design_settings_dict
        assert "GravityVectorZ" in design_settings_dict
    ipk.close_project()


def test_desktop_reference_counting(desktop) -> None:
    num_references = desktop._connected_app_instances
    with Hfss() as hfss:
        assert hfss
        assert desktop._connected_app_instances == num_references + 1
        hfss.set_active_design(hfss.design_name)
        assert desktop._connected_app_instances == num_references + 1
        hfss.close_project()
    assert desktop._connected_app_instances == num_references


def test_save_project_with_file_name(add_app, test_tmp_dir) -> None:
    # Save into path with existing parent dir
    app = add_app(application=Hfss)
    new_project = test_tmp_dir / "new.aedt"
    assert Path(test_tmp_dir).exists()
    app.save_project(file_name=str(new_project))
    assert Path(new_project).is_file()

    # Save into path with non-existing parent dir
    new_parent_dir = test_tmp_dir / "new_dir"
    new_project = new_parent_dir / "new_2.aedt"
    assert not Path(new_parent_dir).exists()
    app.save_project(file_name=str(new_project))
    assert Path(new_project).is_file()

    app.close_project(app.project_name, save=False)


def test_desktop_save_as(add_app, test_tmp_dir) -> None:
    # Save as passing a string
    app = add_app(application=Hfss)
    new_project = test_tmp_dir / "new.aedt"
    assert test_tmp_dir.exists()
    assert app.desktop_class.save_project(project_path=str(new_project))
    assert Path(new_project).is_file()
    assert app.project_name == "new"

    # Test using Path instead of string
    new_project_path = test_tmp_dir / "new_2.aedt"
    assert app.desktop_class.save_project(project_path=new_project_path)
    assert new_project_path.exists()
    assert app.project_name == "new_2"
    # Test using Path with only dir
    only_project_path = test_tmp_dir
    assert app.desktop_class.save_project(project_path=only_project_path)
    assert new_project_path.exists()

    # Test using Path and providing a project name
    new_project_path = test_tmp_dir / "new_3.aedt"
    project_name = app.project_name
    assert app.desktop_class.save_project(project_name=project_name, project_path=new_project_path)
    assert new_project_path.exists()
    assert app.project_name == "new_3"
    app.close_project(app.project_name, save=False)


def test_edit_notes(add_app) -> None:
    app = add_app(application=Hfss)
    assert app.edit_notes("this a test")
    assert not app.edit_notes(1)
    app.close_project(app.project_name, save=False)


def test_value_with_units(aedt_app) -> None:
    aedt_app.modeler.model_units = "mm"
    assert aedt_app.value_with_units("10mm") == "10mm"
    assert aedt_app.value_with_units("10") == "10mm"
    assert aedt_app.value_with_units("10", units_system="Angle") == "10deg"
    assert aedt_app.value_with_units("10", units_system="invalid") == "10"
    assert aedt_app.value_with_units("A + Bmm") == "A + Bmm"


def test_close_desktop(desktop, aedt_app, monkeypatch) -> None:
    called = {}

    # Use monkeypatch to replace desktop.close_desktop with a fake tracker
    def fake_close_desktop() -> bool:
        called["was_called"] = True
        return True

    monkeypatch.setattr(desktop, "close_desktop", fake_close_desktop)

    # Call the method
    result = aedt_app.close_desktop()

    # Verify
    assert called.get("was_called", False)
    assert result
