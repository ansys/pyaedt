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

"""Tests for the Bit/Symbol Error Rate selection of AMI contour eye reports."""

from unittest.mock import MagicMock

import pytest

from ansys.aedt.core.visualization.report.eye import AMIConturEyeDiagram


def _contour(expression, error_rate=None, quantity_type=3, jitter=False):
    report = AMIConturEyeDiagram.__new__(AMIConturEyeDiagram)
    report._is_created = False
    report._legacy_props = {
        "report_category": "Standard",
        "report_type": "Rectangular Contour Plot",
        "context": {"primary_sweep": "__UnitInterval"},
        "expressions": [{"name": expression}],
        "quantity_type": quantity_type,
    }
    if error_rate:
        report.error_rate = error_rate
    report.setup = "AMIAnalysis"
    report.min_latch_overlay = "0"
    report.noise_floor = "1e-16"
    report.enable_jitter_distribution = jitter
    for name in ("rx_rj", "rx_dj", "rx_sj", "rx_dcd", "rx_uniform_noise"):
        setattr(report, name, "0")
    report._post = MagicMock()
    report._post.available_report_quantities.side_effect = lambda *_args: list(report.expressions)
    return report


def _numlevels(report):
    sim_context = report._context[2]
    return sim_context[sim_context.index("NUMLEVELS") + 2]


def test_error_rate_defaults_to_bit():
    report = _contour("b_input_8")

    assert report.error_rate == "bit"
    assert report.expressions == ["EyeAfterProbe(b_input_8.int_ami_rx)<Bit Error Rate>"]
    assert _numlevels(report) == "1"


@pytest.mark.parametrize(
    "quantity_type, expected",
    [
        (0, "InitialEye(b_output4_5.int_ami_tx)<Symbol Error Rate>"),
        (1, "EyeAfterSource(b_output4_5.int_ami_tx)<Symbol Error Rate>"),
        (2, "EyeAfterChannel(b_output4_5.int_ami_rx)<Symbol Error Rate>"),
        (3, "EyeAfterProbe(b_output4_5.int_ami_rx)<Symbol Error Rate>"),
    ],
)
def test_symbol_error_rate_expressions(quantity_type, expected):
    report = _contour("b_output4_5", error_rate="symbol", quantity_type=quantity_type)

    assert report.expressions == [expected]


@pytest.mark.parametrize("probe", ["AMIProbe1", "AMISource1"])
def test_symbol_error_rate_for_ami_probes_and_sources(probe):
    report = _contour(probe, error_rate="symbol")

    assert report.expressions == [f"EyeAfterProbe({probe.lower()})<Symbol Error Rate>"]


def test_symbol_error_rate_for_quick_eye_probe():
    report = _contour("b_input_15.aeyeprobe", error_rate="symbol")

    assert report.expressions == ["b_input_15.aeyeprobe<Symbol Error Rate>"]


@pytest.mark.parametrize("jitter", [False, True])
def test_symbol_error_rate_sets_numlevels_2(jitter):
    report = _contour("b_input_8", error_rate="symbol", jitter=jitter)

    assert _numlevels(report) == "2"


@pytest.mark.parametrize(
    "expression, expected",
    [
        ("EyeAfterProbe(b_input_8.int_ami_rx)<Symbol Error Rate>", "2"),
        ("EyeAfterProbe(b_input_8.int_ami_rx)<Bit Error Rate>", "1"),
    ],
)
def test_numlevels_follows_an_explicit_expression(expression, expected):
    report = _contour(expression, error_rate="bit" if expected == "2" else "symbol")

    assert report.expressions == [expression]
    assert _numlevels(report) == expected


@pytest.mark.parametrize(
    "expression", ["EyeAfterProbe(amiprobe1)<Symbol Error Rate>", "EyeAfterProbe(amiprobe1)<Bit Error Rate>"]
)
def test_formatted_probe_expression_is_kept(expression):
    report = _contour(expression, error_rate="symbol")

    assert report.expressions == [expression]


def test_created_report_infers_error_rate_from_its_trace(monkeypatch):
    report = _contour("b_input_8")
    report._is_created = True
    monkeypatch.setattr(
        AMIConturEyeDiagram,
        "expressions",
        property(lambda _self: ["EyeAfterProbe(b_input_8.int_ami_rx)<Symbol Error Rate>"]),
    )

    assert report.error_rate == "symbol"


def test_error_rate_accepts_any_case_and_rejects_unknown_values():
    report = _contour("b_input_8")

    report.error_rate = "Symbol"
    assert report.error_rate == "symbol"
    with pytest.raises(ValueError):
        report.error_rate = "frame"
