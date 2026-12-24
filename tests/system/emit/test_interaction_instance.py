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

import pytest

from ansys.aedt.core import Emit
from ansys.aedt.core.emit_core.emit_constants import EmiType
from ansys.aedt.core.emit_core.emit_constants import PowerType
from ansys.aedt.core.emit_core.emit_constants import ResultType
from ansys.aedt.core.emit_core.results.component_connection import ComponentConnection
from ansys.aedt.core.emit_core.results.interaction_domain import InteractionDomain
from ansys.aedt.core.emit_core.results.interaction_instance import InteractionInstance
from tests import TESTS_EMIT_PATH
from tests.conftest import DESKTOP_VERSION

TEST_SUBFOLDER = TESTS_EMIT_PATH / "example_models/TEMIT"


def _resolve_emit_examples_path(desktop) -> Path:
    """Prefer EMIT examples from the running Desktop install, otherwise use local test data."""
    install_dir = getattr(desktop, "aedt_install_dir", None)
    if install_dir:
        candidate = Path(install_dir) / "Examples" / "EMIT"
        if candidate.is_dir():
            return candidate

    return TESTS_EMIT_PATH / "example_models/TEMIT"


@pytest.fixture
def cell_phone(add_app_example, desktop):
    """Fixture that loads the Cell Phone example project."""
    app = add_app_example(
        project="Cell Phone RFI Desense",
        application=Emit,
        subfolder=_resolve_emit_examples_path(desktop),
    )
    yield app
    app.close_project(app.project_name, save=False)


@pytest.fixture
def emit_app(add_app):
    app = add_app(application=Emit)
    yield app
    app.close_project(app.project_name, save=False)


@pytest.mark.skipif(DESKTOP_VERSION < "2027.1", reason="Skipped on versions earlier than 2027.1")
def test_instance_get_value(cell_phone):
    rev = cell_phone.results.analyze()
    sim = rev.get_simulation()

    # Create valid single-instance domain and run
    domain = InteractionDomain(cell_phone)
    interaction = sim.run(domain)
    domain.set_interferer("WiFi - 802.11-2012", "Tx OFDM - 54 Mbps", 2.412, "GHz")
    domain.set_receiver("GPS Receiver", "L2", 1.2276, "GHz")
    instance = interaction.get_instance(domain)
    power_at_rx = instance.get_value(ResultType.POWER_AT_RX)
    sensitivity = instance.get_value(ResultType.SENSITIVITY)
    desense = instance.get_value(ResultType.DESENSE)
    emi = instance.get_value(ResultType.EMI)
    point_emi = instance.get_value(ResultType.EMI, EmiType.POINT)
    noise_emi = instance.get_value(ResultType.EMI, EmiType.NOISE)

    assert round(power_at_rx, 4) == -18.4894
    assert sensitivity == -125
    assert desense == -4.86
    assert emi == -4.86
    assert round(point_emi, 2) == -28.49
    assert round(noise_emi, 2) == -4.86
    # TODO: test peak emi


@pytest.mark.skipif(DESKTOP_VERSION < "2027.1", reason="Skipped on versions earlier than 2027.1")
def test_instance_get_value_with_unavailable_results(cell_phone):
    rev = cell_phone.results.analyze()
    sim = rev.get_simulation()

    domain = InteractionDomain(cell_phone)
    domain.set_receiver(radio="GPS Receiver", band="L2")
    domain.set_interferer(radio="GSM Mobile Station", band="Tx GSM-850")

    interaction = sim.run(domain)
    emi_instance = interaction.get_worst_instance(ResultType.EMI)
    with pytest.raises(ValueError) as e:
        emi_instance.get_value(ResultType.DESENSE)
    assert "Desense and sensitivity values not available" in str(e.value)

    # Get worst instance for DESENSE - EMI should be marked as 30201
    desense_instance = interaction.get_worst_instance(ResultType.DESENSE)
    with pytest.raises(ValueError) as e:
        desense_instance.get_value(ResultType.EMI)
    assert "EMI value not available" in str(e.value)


@pytest.mark.skipif(DESKTOP_VERSION < "2027.1", reason="Skipped on versions earlier than 2027.1")
def test_instance_valid(cell_phone):
    """Test check_validity() succeeds for instance with valid EMI/DESENSE values."""
    rev = cell_phone.results.analyze()
    sim = rev.get_simulation()

    # Create and run a valid simulation to get real EMI/DESENSE values
    domain = InteractionDomain(cell_phone)
    interaction = sim.run(domain)
    domain.set_interferer("WiFi - 802.11-2012", "Tx OFDM - 54 Mbps", 2.412, "GHz")
    domain.set_receiver("GPS Receiver", "L2", 1.2276, "GHz")
    instance = interaction.get_instance(domain)

    assert isinstance(instance, InteractionInstance)
    assert instance.is_valid()
    assert instance.has_valid_values()
    assert instance.get_result_warning() == ""


@pytest.mark.skipif(DESKTOP_VERSION < "2027.1", reason="Skipped on versions earlier than 2027.1")
def test_instance_get_domain(cell_phone):
    """Test get_domain() returns the associated interaction domain."""
    rev = cell_phone.results.analyze()
    sim = rev.get_simulation()

    # Create and run simulation
    domain = InteractionDomain(cell_phone)
    interaction = sim.run(domain)
    domain.set_interferer("WiFi - 802.11-2012", "Tx OFDM - 54 Mbps", 2.412, "GHz")
    domain.set_receiver("GPS Receiver", "L2", 1.2276, "GHz")
    instance = interaction.get_instance(domain)

    # get_domain() should return the same domain
    returned_domain = instance.get_domain()
    assert returned_domain is not None
    assert returned_domain.receiver_name == domain.receiver_name
    assert returned_domain.interferer_names == domain.interferer_names


@pytest.mark.skipif(DESKTOP_VERSION < "2027.1", reason="Skipped on versions earlier than 2027.1")
def test_get_radio_name_domain_filter(cell_phone):
    """Test get_receiver_names() and get_interferer_names() with a domain filter."""
    rev = cell_phone.results.analyze()

    # Create and run simulation with radio filter
    domain = InteractionDomain(cell_phone)
    domain.set_interferer("WiFi - 802.11-2012", "Tx OFDM - 54 Mbps", 2.412, "GHz")
    domain.set_receiver("GPS Receiver", "L2", 1.2276, "GHz")

    rx_no_filter = rev.get_receiver_names()
    rx_with_filter = rev.get_receiver_names(domain_filter=domain)
    assert len(rx_no_filter) == 3
    assert len(rx_with_filter) == 1
    assert rx_with_filter[0] == "GPS Receiver"

    tx_no_filter = rev.get_interferer_names()
    tx_with_filter = rev.get_interferer_names(domain_filter=domain)
    assert len(tx_no_filter) == 3
    assert len(tx_with_filter) == 1
    assert tx_with_filter[0] == "WiFi - 802.11-2012"


@pytest.mark.skipif(DESKTOP_VERSION < "2027.1", reason="Skipped on versions earlier than 2027.1")
def test_instance_get_value_invalid_result_type(cell_phone):
    """Test get_value() raises ValueError for invalid result type."""
    rev = cell_phone.results.analyze()
    sim = rev.get_simulation()

    # Create and run simulation
    domain = InteractionDomain(cell_phone)
    interaction = sim.run(domain)
    domain.set_interferer("WiFi - 802.11-2012", "Tx OFDM - 54 Mbps", 2.412, "GHz")
    domain.set_receiver("GPS Receiver", "L2", 1.2276, "GHz")
    instance = interaction.get_instance(domain)

    with pytest.raises(ValueError) as e:
        instance.get_value("INVALID_RESULT_TYPE")
    assert "Invalid result type" in str(e.value)

    with pytest.raises(ValueError) as e:
        instance.get_value(7)
    assert "Invalid result type" in str(e.value)


@pytest.mark.skipif(DESKTOP_VERSION < "2027.1", reason="Skipped on versions earlier than 2027.1")
def test_instance_get_worst_instance(cell_phone):
    rev = cell_phone.results.analyze()
    sim = rev.get_simulation()
    domain = InteractionDomain(cell_phone)
    domain.set_receiver(radio="GPS Receiver", band="L2")
    domain.set_interferers(radios=["WiFi - 802.11-2012"], bands=["Tx OFDM - 54 Mbps"])

    interaction = sim.run(domain)

    worst_instance = interaction.get_worst_instance(ResultType.DESENSE)
    assert isinstance(worst_instance, InteractionInstance)
    assert worst_instance.is_valid()
    assert worst_instance.get_value(ResultType.DESENSE) == -4.86

    worst_instance = interaction.get_worst_instance(ResultType.SENSITIVITY)
    assert isinstance(worst_instance, InteractionInstance)
    assert worst_instance.is_valid()
    assert worst_instance.get_value(ResultType.SENSITIVITY) == -125

    worst_instance = interaction.get_worst_instance(ResultType.EMI)
    assert isinstance(worst_instance, InteractionInstance)
    assert worst_instance.is_valid()
    assert worst_instance.get_value(ResultType.EMI) == -4.86

    with pytest.raises(ValueError) as e:
        interaction.get_worst_instance(ResultType.POWER_AT_RX)
    assert "Worst case instances are not available for Power At Rx." in str(e.value)


@pytest.mark.skipif(DESKTOP_VERSION < "2027.2", reason="Skipped on versions earlier than 2027.2")
def test_get_point_emi_max_list(cell_phone):
    rev = cell_phone.results.analyze()
    sim = rev.get_simulation()
    domain = InteractionDomain(cell_phone)
    domain.set_receiver(radio="GPS Receiver", band="L2")
    domain.set_interferers(radios=["WiFi - 802.11-2012"], bands=["Tx OFDM - 54 Mbps"])

    interaction = sim.run(domain)

    worst_instance = interaction.get_worst_instance(ResultType.EMI)
    sim.purge(domain)  # should no longer need
    list = worst_instance.get_point_emi_max_list()

    assert len(list) == 86
    assert list[0] == (2421000000, pytest.approx(-28.489357587546912))


@pytest.mark.skipif(DESKTOP_VERSION < "2027.2", reason="Skipped on versions earlier than 2027.2")
def test_get_contributor_labels(cell_phone):
    rev = cell_phone.results.analyze()
    sim = rev.get_simulation()
    domain = InteractionDomain(cell_phone)
    domain.set_receiver(radio="GPS Receiver", band="L2")
    domain.set_interferers(radios=["WiFi - 802.11-2012"], bands=["Tx OFDM - 54 Mbps"])

    interaction = sim.run(domain)

    worst_instance = interaction.get_worst_instance(EmiType.POINT)
    sim.purge(domain)  # should no longer need

    # default EMI
    contributor_list = worst_instance.get_contributor_labels(EmiType.POINT)
    assert len(contributor_list) == 1
    assert contributor_list[0] == "WiFi - 802.11-2012 [2.412 GHz] Fundamental<br>NB Power = -18.489358 dBm"

    # specific frequency EMI
    point_list = worst_instance.get_point_emi_max_list()
    assert point_list[0][0] == 2421000000
    assert point_list[0][1] == -28.489357587546912
    assert point_list[1][0] == 2420000000
    assert point_list[1][1] == -28.566075581764693
    contributor_list = worst_instance.get_contributor_labels(EmiType.POINT, point_list[1][0])
    assert len(contributor_list) == 1
    assert contributor_list[0] == "WiFi - 802.11-2012 [2.412 GHz] Fundamental<br>NB Power = -18.566076 dBm"

    # noise
    contributor_list = worst_instance.get_contributor_labels(EmiType.NOISE)
    assert len(contributor_list) == 2
    assert contributor_list[0] == "Antenna (GPS) Noise<br>In-Channel Noise = -97.855832 dBm"
    assert contributor_list[1] == "WiFi - 802.11-2012 [2.412 GHz] Noise<br>In-Channel Noise = -160.208882 dBm"


@pytest.mark.skipif(DESKTOP_VERSION < "2027.2", reason="Skipped on versions earlier than 2027.2")
def test_get_traceback(cell_phone):
    rev = cell_phone.results.analyze()
    sim = rev.get_simulation()
    domain = InteractionDomain(cell_phone)
    domain.set_receiver(radio="GPS Receiver", band="L2")
    domain.set_interferers(radios=["WiFi - 802.11-2012"], bands=["Tx OFDM - 54 Mbps"])

    interaction = sim.run(domain)

    worst_instance = interaction.get_worst_instance(ResultType.EMI)
    sim.purge(domain)  # should no longer need

    # default EMI
    traceback = worst_instance.get_traceback(EmiType.POINT)
    assert len(traceback) == 2
    assert not traceback.is_multipath()
    assert traceback[0].from_component == "WiFi - 802.11-2012"
    assert traceback[0].from_port == "Port 1"
    assert traceback[0].to_component == "WiFi"
    assert traceback[0].to_port == "in"
    assert traceback[1].from_component == "GPS"
    assert traceback[1].from_port == "in"
    assert traceback[1].to_component == "GPS Receiver"
    assert traceback[1].to_port == "Port 1"

    # specific frequency EMI
    point_list = worst_instance.get_point_emi_max_list()
    traceback = worst_instance.get_traceback(EmiType.POINT, point_list[0][0])
    assert len(traceback) == 2
    assert traceback[0].from_component == "WiFi - 802.11-2012"
    assert traceback[0].from_port == "Port 1"
    assert traceback[0].to_component == "WiFi"
    assert traceback[0].to_port == "in"
    assert traceback[1].from_component == "GPS"
    assert traceback[1].from_port == "in"
    assert traceback[1].to_component == "GPS Receiver"
    assert traceback[1].to_port == "Port 1"

    # noise
    traceback = worst_instance.get_traceback(EmiType.NOISE, contributor_index=0)
    assert len(traceback) == 1
    assert traceback[0].from_component == "GPS"
    assert traceback[0].from_port == "in"
    assert traceback[0].to_component == "GPS Receiver"
    assert traceback[0].to_port == "Port 1"

    # noise, second contributor
    traceback = worst_instance.get_traceback(EmiType.NOISE, contributor_index=1)
    assert len(traceback) == 2
    assert traceback[0].from_component == "WiFi - 802.11-2012"
    assert traceback[0].from_port == "Port 1"
    assert traceback[0].to_component == "WiFi"
    assert traceback[0].to_port == "in"
    assert traceback[1].from_component == "GPS"
    assert traceback[1].from_port == "in"
    assert traceback[1].to_component == "GPS Receiver"
    assert traceback[1].to_port == "Port 1"


# N to 1 case with intermod and multiple paths
@pytest.mark.skipif(DESKTOP_VERSION < "2027.2", reason="Skipped on versions earlier than 2027.2")
def test_get_n_to_1_and_multipath_details(cell_phone):
    domain = InteractionDomain(cell_phone)
    domain.set_receiver(radio="GPS Receiver")
    rev = cell_phone.results.analyze()
    sim = rev.get_simulation()
    sim.n_to_1_limit = -1
    interaction = sim.run(domain)
    worst_instance = interaction.get_worst_instance(ResultType.EMI)
    assert worst_instance.get_value(ResultType.EMI) == 19.24
    sim.purge(domain)  # should no longer need results

    # N to 1 emi point list
    point_list = worst_instance.get_point_emi_max_list()
    assert point_list[0][0] == 1570000000
    assert round(point_list[0][1], 2) == 19.15

    # N to 1 contributor list
    contributor_list = worst_instance.get_contributor_labels(EmiType.POINT)
    assert len(contributor_list) == 4
    assert (
        contributor_list[1]
        == """3f<sub>1</sub>-7f<sub>2</sub><br>f<sub>1</sub>: WiFi - 802.11-2012"""
         """ [2.427 GHz] Fundamental<br>f<sub>2</sub>: GSM Mobile Station [0.8294 GHz] Fundamental"""
         """<br>NB Power = -109.037883 dBm"""
    )

    # N to 1 traceback with intermod and power flowing back to the tx
    traceback = worst_instance.get_traceback(EmiType.POINT)
    assert len(traceback) == 8
    assert traceback[1].to_component == "Amplifier"
    assert traceback[1].to_port == "1"
    assert traceback[4].to_component == "Amplifier"
    assert traceback[4].to_port == "2"
    assert traceback[5].from_component == "Amplifier"
    assert traceback[5].from_port == "2"

    # power at port (compare all connection formats)
    connection = ComponentConnection(cell_phone, 0)
    connection.set_from_component("Amplifier", "2")
    data = worst_instance.export_power_at_port_to_csv(PowerType.NARROWBAND, connection, "")
    assert data is not None
    assert len(data) > 0, "Narrowband power CSV export should return non-empty data."
    connection = ComponentConnection(cell_phone, 0)
    connection.set_to_component("TR Switch", "2")
    data2 = worst_instance.export_power_at_port_to_csv(PowerType.NARROWBAND, connection, "")
    assert len(data) == len(data2), "Power plot for forward connection should be the same regardless of reference port"
    connection = ComponentConnection(cell_phone, 0)
    connection.set_components("Amplifier", "TR Switch")
    data3 = worst_instance.export_power_at_port_to_csv(PowerType.NARROWBAND, connection, "")
    assert len(data) == len(data3), "Power plot for forward connection should be the same when ports are skipped"

    # power at port for backward flowing power (compare all connection formats)
    connection = ComponentConnection(cell_phone, 0)
    connection.set_from_component("TR Switch", "2")
    data = worst_instance.export_power_at_port_to_csv(PowerType.NARROWBAND, connection, "")
    assert data is not None
    assert len(data) > 0, "Narrowband power CSV export should return non-empty data."
    assert data != data2, "Power plot should be different for forward vs backward flow"
    connection = ComponentConnection(cell_phone, 0)
    connection.set_to_component("Amplifier", "2")
    data2 = worst_instance.export_power_at_port_to_csv(PowerType.NARROWBAND, connection, "")
    assert data == data2, "Power plot for backward connection should be the same regardless of reference port"
    connection = ComponentConnection(cell_phone, 0)
    connection.set_components("TR Switch", "Amplifier")
    data3 = worst_instance.export_power_at_port_to_csv(PowerType.NARROWBAND, connection, "")
    assert len(data) == len(data3), "Power plot for backward connection should be the same when ports are skipped"
