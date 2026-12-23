.. _ref_release_notes:

Release notes
#############

This document contains the release notes for the project.

.. vale off

.. towncrier release notes start

`1.12.0 <https://github.com/ansys/pyaedt/releases/tag/v1.12.0>`_ - December 17, 2026
====================================================================================

.. tab-set::


  .. tab-item:: Added

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Stackup merger extension
          - `#8315 <https://github.com/ansys/pyaedt/pull/8315>`_

        * - Add symbol error rate option to AMI contour eye reports
          - `#8331 <https://github.com/ansys/pyaedt/pull/8331>`_

        * - Add settings to control project and design activation during init
          - `#8342 <https://github.com/ansys/pyaedt/pull/8342>`_


  .. tab-item:: Fixed

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Validate port requirements for remote gRPC connections
          - `#8301 <https://github.com/ansys/pyaedt/pull/8301>`_

        * - Explicit MCAD sub-components take precedence over library entries
          - `#8311 <https://github.com/ansys/pyaedt/pull/8311>`_

        * - Allow zero values in report axis scaling
          - `#8313 <https://github.com/ansys/pyaedt/pull/8313>`_

        * - Emit tests
          - `#8335 <https://github.com/ansys/pyaedt/pull/8335>`_

        * - Update some features for 2027 R1 tests
          - `#8340 <https://github.com/ansys/pyaedt/pull/8340>`_


  .. tab-item:: Documentation

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Update create probe port docstring
          - `#8329 <https://github.com/ansys/pyaedt/pull/8329>`_


  .. tab-item:: Dependencies

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Bump https://github.com/astral-sh/ruff-pre-commit from v0.17.5 to 0.17.6
          - `#8302 <https://github.com/ansys/pyaedt/pull/8302>`_

        * - Bump https://github.com/astral-sh/ty-pre-commit from v0.0.104 to 0.0.107
          - `#8303 <https://github.com/ansys/pyaedt/pull/8303>`_

        * - Bump https://github.com/ansys/pre-commit-hooks from v0.8.1 to 0.8.4
          - `#8304 <https://github.com/ansys/pyaedt/pull/8304>`_

        * - Bump pyedb from 0.87.0 to 0.88.0
          - `#8305 <https://github.com/ansys/pyaedt/pull/8305>`_

        * - Bump osmnx from 2.1.1 to 2.2.0
          - `#8306 <https://github.com/ansys/pyaedt/pull/8306>`_

        * - Bump https://github.com/woodruffw/zizmor-pre-commit from v1.32.0 to 1.33.1
          - `#8318 <https://github.com/ansys/pyaedt/pull/8318>`_

        * - Bump https://github.com/astral-sh/ty-pre-commit from v0.0.107 to 1.0.0
          - `#8319 <https://github.com/ansys/pyaedt/pull/8319>`_

        * - Bump pytest-testmon from 2.3.0 to 2.4.1
          - `#8320 <https://github.com/ansys/pyaedt/pull/8320>`_

        * - Bump plotly from 7.1.0 to 7.2.0
          - `#8321 <https://github.com/ansys/pyaedt/pull/8321>`_

        * - Bump ipython from 9.18.1 to 9.19.1
          - `#8322 <https://github.com/ansys/pyaedt/pull/8322>`_

        * - Bump the ansys-actions group across 1 directory with 13 updates
          - `#8323 <https://github.com/ansys/pyaedt/pull/8323>`_

        * - Bump astral-sh/setup-uv from 10.3.0 to 10.4.0
          - `#8324 <https://github.com/ansys/pyaedt/pull/8324>`_

        * - Bump pyedb from 0.88.0 to 0.89.0
          - `#8325 <https://github.com/ansys/pyaedt/pull/8325>`_

        * - Bump https://github.com/adamchainz/blacken-docs from 1.20.0 to 1.21.0
          - `#8336 <https://github.com/ansys/pyaedt/pull/8336>`_

        * - Bump https://github.com/astral-sh/ty-pre-commit from v1.1.0 to 1.2.0
          - `#8337 <https://github.com/ansys/pyaedt/pull/8337>`_

        * - Bump https://github.com/python-jsonschema/check-jsonschema from 0.39.0 to 0.40.0
          - `#8338 <https://github.com/ansys/pyaedt/pull/8338>`_


  .. tab-item:: Maintenance

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Update CHANGELOG for v1.11.0
          - `#8299 <https://github.com/ansys/pyaedt/pull/8299>`_

        * - Bump dev version
          - `#8300 <https://github.com/ansys/pyaedt/pull/8300>`_

        * - Bump tonardo and platformdirs versions
          - `#8307 <https://github.com/ansys/pyaedt/pull/8307>`_

        * - Bump ansys-tools-visualization-interface and websockets
          - `#8312 <https://github.com/ansys/pyaedt/pull/8312>`_

        * - Pin tests Python patch version and wait for testmon cache on GitHub-hosted runner
          - `#8314 <https://github.com/ansys/pyaedt/pull/8314>`_

        * - Update dependencies
          - `#8326 <https://github.com/ansys/pyaedt/pull/8326>`_

        * - Bump ansys precommit hooks
          - `#8333 <https://github.com/ansys/pyaedt/pull/8333>`_

        * - Move to AEDT 2027R1
          - `#8334 <https://github.com/ansys/pyaedt/pull/8334>`_


  .. tab-item:: Miscellaneous

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Handle pandas inplace to align with PDEP-8
          - `#8298 <https://github.com/ansys/pyaedt/pull/8298>`_


  .. tab-item:: Test

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Add marker for download httperror on example data
          - `#8308 <https://github.com/ansys/pyaedt/pull/8308>`_

        * - Refactor testing to align with scope
          - `#8316 <https://github.com/ansys/pyaedt/pull/8316>`_


`1.11.0 <https://github.com/ansys/pyaedt/releases/tag/v1.11.0>`_ - November 27, 2026
====================================================================================

.. tab-set::


  .. tab-item:: Added

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - S1471987 script plot traces
          - `#8257 <https://github.com/ansys/pyaedt/pull/8257>`_

        * - Add setup_pwm_excitation method for SVPWM voltage excitation in Maxwell
          - `#8264 <https://github.com/ansys/pyaedt/pull/8264>`_

        * - Add AC Magnetic with dc fields entry points in Winding and Set Permeability Computation
          - `#8280 <https://github.com/ansys/pyaedt/pull/8280>`_


  .. tab-item:: Fixed

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Linux native library import order
          - `#8274 <https://github.com/ansys/pyaedt/pull/8274>`_

        * - Skip logger for non existing project
          - `#8279 <https://github.com/ansys/pyaedt/pull/8279>`_

        * - Speed up AEDT session discovery on Windows using psutil
          - `#8296 <https://github.com/ansys/pyaedt/pull/8296>`_


  .. tab-item:: Dependencies

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Bump https://github.com/python-jsonschema/check-jsonschema from 0.38.2 to 0.39.0
          - `#8255 <https://github.com/ansys/pyaedt/pull/8255>`_

        * - Bump https://github.com/ansys/pre-commit-hooks from v0.8.0 to 0.8.1
          - `#8265 <https://github.com/ansys/pyaedt/pull/8265>`_

        * - Bump https://github.com/astral-sh/ty-pre-commit from v0.0.92 to 0.0.101
          - `#8266 <https://github.com/ansys/pyaedt/pull/8266>`_

        * - Bump https://github.com/astral-sh/ruff-pre-commit from v0.17.3 to 0.17.4
          - `#8267 <https://github.com/ansys/pyaedt/pull/8267>`_

        * - Bump https://github.com/woodruffw/zizmor-pre-commit from v1.31.1 to 1.32.0
          - `#8268 <https://github.com/ansys/pyaedt/pull/8268>`_

        * - Bump typer from 0.27.3 to 0.29.0
          - `#8269 <https://github.com/ansys/pyaedt/pull/8269>`_

        * - Bump the ansys-actions group with 13 updates
          - `#8270 <https://github.com/ansys/pyaedt/pull/8270>`_

        * - Bump https://github.com/astral-sh/ruff-pre-commit from v0.17.4 to 0.17.5
          - `#8284 <https://github.com/ansys/pyaedt/pull/8284>`_

        * - Bump https://github.com/astral-sh/ty-pre-commit from v0.0.101 to 0.0.104
          - `#8285 <https://github.com/ansys/pyaedt/pull/8285>`_

        * - Bump pytest-testmon from 2.2.0 to 2.3.0
          - `#8286 <https://github.com/ansys/pyaedt/pull/8286>`_

        * - Bump sphinx-design from 0.7.0 to 0.8.0
          - `#8287 <https://github.com/ansys/pyaedt/pull/8287>`_

        * - Bump ipython from 9.17.1 to 9.18.1
          - `#8288 <https://github.com/ansys/pyaedt/pull/8288>`_

        * - Bump pandas from 3.0.6 to 3.1.1
          - `#8289 <https://github.com/ansys/pyaedt/pull/8289>`_


  .. tab-item:: Maintenance

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Remove python version support
          - `#8261 <https://github.com/ansys/pyaedt/pull/8261>`_

        * - Update CHANGELOG for v1.10.0
          - `#8271 <https://github.com/ansys/pyaedt/pull/8271>`_

        * - Bump dev version
          - `#8272 <https://github.com/ansys/pyaedt/pull/8272>`_

        * - Ignore specific logger.warn deprecation warning on extensions tests using edb_xfail
          - `#8276 <https://github.com/ansys/pyaedt/pull/8276>`_

        * - Ignore specific logger.warn deprecation warning on more test modules
          - `#8277 <https://github.com/ansys/pyaedt/pull/8277>`_

        * - Ignore specific logger.warn deprecation warning on system tests for mcad assembly
          - `#8281 <https://github.com/ansys/pyaedt/pull/8281>`_

        * - Ignore specific uds_fullpath deprecation warning in system tests of mcad assembly
          - `#8291 <https://github.com/ansys/pyaedt/pull/8291>`_

        * - Extend python support updates
          - `#8293 <https://github.com/ansys/pyaedt/pull/8293>`_

        * - Add python 3.15 support
          - `#8295 <https://github.com/ansys/pyaedt/pull/8295>`_

        * - Deprecate python 3.12 following Spec0000
          - `#8297 <https://github.com/ansys/pyaedt/pull/8297>`_


`1.10.0 <https://github.com/ansys/pyaedt/releases/tag/v1.10.0>`_ - November 14, 2026
====================================================================================

.. tab-set::


  .. tab-item:: Added

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Fiber weave generation
          - `#8152 <https://github.com/ansys/pyaedt/pull/8152>`_

        * - Export time avg fields
          - `#8241 <https://github.com/ansys/pyaedt/pull/8241>`_

        * - Improve modeler efficiency
          - `#8243 <https://github.com/ansys/pyaedt/pull/8243>`_

        * - Add get_named_selections method to retrieve named selections
          - `#8245 <https://github.com/ansys/pyaedt/pull/8245>`_

        * - Images in custom extensions when added from extension manager
          - `#8251 <https://github.com/ansys/pyaedt/pull/8251>`_


  .. tab-item:: Fixed

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Update test_emit.py
          - `#8185 <https://github.com/ansys/pyaedt/pull/8185>`_, `#8222 <https://github.com/ansys/pyaedt/pull/8222>`_

        * - Update touchstone_coupling_node.py
          - `#8189 <https://github.com/ansys/pyaedt/pull/8189>`_

        * - Set solution context field plot Maxwell Transient
          - `#8216 <https://github.com/ansys/pyaedt/pull/8216>`_

        * - Apply IBIS buffer_mode in Circuit import_config
          - `#8228 <https://github.com/ansys/pyaedt/pull/8228>`_

        * - Remove use of deprecated module imp
          - `#8229 <https://github.com/ansys/pyaedt/pull/8229>`_

        * - Remove 2 deprecation warnings in extension tests
          - `#8246 <https://github.com/ansys/pyaedt/pull/8246>`_

        * - Far field report variations and phase units in get_expression_data
          - `#8248 <https://github.com/ansys/pyaedt/pull/8248>`_

        * - Clean deprecations
          - `#8259 <https://github.com/ansys/pyaedt/pull/8259>`_


  .. tab-item:: Dependencies

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Bump multidict from 6.7.1 to 6.9.1
          - `#8177 <https://github.com/ansys/pyaedt/pull/8177>`_

        * - Bump https://github.com/astral-sh/ruff-pre-commit from v0.16.9 to 0.16.10
          - `#8180 <https://github.com/ansys/pyaedt/pull/8180>`_

        * - Bump vtk from 9.6.2 to 9.7.1
          - `#8181 <https://github.com/ansys/pyaedt/pull/8181>`_

        * - Bump imageio from 2.37.3 to 2.38.0
          - `#8182 <https://github.com/ansys/pyaedt/pull/8182>`_

        * - Bump pyedb from 0.84.3 to 0.85.0
          - `#8202 <https://github.com/ansys/pyaedt/pull/8202>`_

        * - Bump aiohttp from 3.14.3 to 3.14.4
          - `#8204 <https://github.com/ansys/pyaedt/pull/8204>`_

        * - Bump astral-sh/setup-uv from 10.2.0 to 10.3.0
          - `#8214 <https://github.com/ansys/pyaedt/pull/8214>`_

        * - Bump https://github.com/woodruffw/zizmor-pre-commit from v1.30.1 to 1.31.1
          - `#8215 <https://github.com/ansys/pyaedt/pull/8215>`_

        * - Bump pillow version for python above 3.10
          - `#8220 <https://github.com/ansys/pyaedt/pull/8220>`_

        * - Bump https://github.com/astral-sh/ruff-pre-commit from v0.17.1 to 0.17.3
          - `#8231 <https://github.com/ansys/pyaedt/pull/8231>`_

        * - Bump https://github.com/astral-sh/ty-pre-commit from v0.0.89 to 0.0.92
          - `#8232 <https://github.com/ansys/pyaedt/pull/8232>`_

        * - Bump pydantic from 2.13.5 to 2.14.1
          - `#8233 <https://github.com/ansys/pyaedt/pull/8233>`_

        * - Bump actions/setup-python from 7.0.0 to 7.1.0
          - `#8234 <https://github.com/ansys/pyaedt/pull/8234>`_

        * - Bump pyedb from 0.85.0 to 0.86.0
          - `#8235 <https://github.com/ansys/pyaedt/pull/8235>`_

        * - Bump scikit-rf from 2.1.0 to 2.2.0
          - `#8236 <https://github.com/ansys/pyaedt/pull/8236>`_

        * - Bump pytest from 9.1.1 to 9.2.0
          - `#8252 <https://github.com/ansys/pyaedt/pull/8252>`_

        * - Bump pyedb from 0.86.0 to 0.87.0
          - `#8253 <https://github.com/ansys/pyaedt/pull/8253>`_

        * - Bump grpcio from 1.84.1 to 1.85.1
          - `#8254 <https://github.com/ansys/pyaedt/pull/8254>`_

        * - Bump the ansys-actions group with 13 updates
          - `#8256 <https://github.com/ansys/pyaedt/pull/8256>`_


  .. tab-item:: Maintenance

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Update CHANGELOG for v1.9.0
          - `#8179 <https://github.com/ansys/pyaedt/pull/8179>`_

        * - Bump dev version into v1.10.dev0
          - `#8183 <https://github.com/ansys/pyaedt/pull/8183>`_

        * - Align ruff with prek hooks and ensure alignment
          - `#8184 <https://github.com/ansys/pyaedt/pull/8184>`_

        * - Ignore Synopsys Autopilot/Copilot local files
          - `#8193 <https://github.com/ansys/pyaedt/pull/8193>`_

        * - Bump jupyter-server version in lockfile
          - `#8203 <https://github.com/ansys/pyaedt/pull/8203>`_

        * - Fix automatic labeling for AEDT version
          - `#8206 <https://github.com/ansys/pyaedt/pull/8206>`_

        * - Bump certifi version
          - `#8208 <https://github.com/ansys/pyaedt/pull/8208>`_

        * - Bump prek version
          - `#8211 <https://github.com/ansys/pyaedt/pull/8211>`_

        * - Update ansys/actions to v11.1.3 and upgrade uv.lock file
          - `#8213 <https://github.com/ansys/pyaedt/pull/8213>`_

        * - Bump gh-action-pypi-publisher
          - `#8237 <https://github.com/ansys/pyaedt/pull/8237>`_

        * - Remove PR migrator temporarily
          - `#8239 <https://github.com/ansys/pyaedt/pull/8239>`_


  .. tab-item:: Miscellaneous

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Move mcad assembly
          - `#8169 <https://github.com/ansys/pyaedt/pull/8169>`_

        * - Improve type hint in generic modules
          - `#8186 <https://github.com/ansys/pyaedt/pull/8186>`_

        * - Follow PEP 702
          - `#8190 <https://github.com/ansys/pyaedt/pull/8190>`_

        * - Improve deprecated_doc decorator
          - `#8196 <https://github.com/ansys/pyaedt/pull/8196>`_

        * - Extend dependency decorator logic to all target
          - `#8207 <https://github.com/ansys/pyaedt/pull/8207>`_

        * - Update installer implementation
          - `#8221 <https://github.com/ansys/pyaedt/pull/8221>`_

        * - Update python version related warning
          - `#8224 <https://github.com/ansys/pyaedt/pull/8224>`_

        * - Improve type hints for internal modules
          - `#8226 <https://github.com/ansys/pyaedt/pull/8226>`_

        * - Improve type hints in modeler
          - `#8240 <https://github.com/ansys/pyaedt/pull/8240>`_


  .. tab-item:: Test

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Extend TK/TCL xfail to system tests
          - `#8188 <https://github.com/ansys/pyaedt/pull/8188>`_

        * - Rework xfail strategy for osmnx intermittent issues
          - `#8205 <https://github.com/ansys/pyaedt/pull/8205>`_


`1.9.0 <https://github.com/ansys/pyaedt/releases/tag/v1.9.0>`_ - October 09, 2026
=================================================================================

.. tab-set::


  .. tab-item:: Added

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Pdf_oxide report generation
          - `#7934 <https://github.com/ansys/pyaedt/pull/7934>`_

        * - Add Fresnel assignment functionality with RTTBL file support
          - `#8172 <https://github.com/ansys/pyaedt/pull/8172>`_


  .. tab-item:: Fixed

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Update filter.py to use aedt_env_variable
          - `#8171 <https://github.com/ansys/pyaedt/pull/8171>`_

        * - Avoid WinError 6 when launching AEDT from a GUI host without a console
          - `#8174 <https://github.com/ansys/pyaedt/pull/8174>`_

        * - Update some Emit tests
          - `#8178 <https://github.com/ansys/pyaedt/pull/8178>`_


  .. tab-item:: Documentation

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Enhance AEDT version property documentation for clarity
          - `#8159 <https://github.com/ansys/pyaedt/pull/8159>`_


  .. tab-item:: Dependencies

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Bump https://github.com/python-jsonschema/check-jsonschema from 0.38.0 to 0.38.2
          - `#8161 <https://github.com/ansys/pyaedt/pull/8161>`_

        * - Bump https://github.com/astral-sh/ty-pre-commit from v0.0.82 to 0.0.84
          - `#8162 <https://github.com/ansys/pyaedt/pull/8162>`_

        * - Bump https://github.com/astral-sh/ruff-pre-commit from v0.16.8 to 0.16.9
          - `#8163 <https://github.com/ansys/pyaedt/pull/8163>`_

        * - Bump astral-sh/setup-uv from 10.1.0 to 10.2.0
          - `#8164 <https://github.com/ansys/pyaedt/pull/8164>`_


  .. tab-item:: Maintenance

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Update CHANGELOG for v1.8.0
          - `#8158 <https://github.com/ansys/pyaedt/pull/8158>`_

        * - Bump version from 1.8.dev0 to 1.9.dev0
          - `#8165 <https://github.com/ansys/pyaedt/pull/8165>`_


  .. tab-item:: Miscellaneous

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Update downloads to align with ansys common tools
          - `#8166 <https://github.com/ansys/pyaedt/pull/8166>`_


`1.8.0 <https://github.com/ansys/pyaedt/releases/tag/v1.8.0>`_ - October 02, 2026
=================================================================================

.. tab-set::


  .. tab-item:: Added

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Sss reader support
          - `#8138 <https://github.com/ansys/pyaedt/pull/8138>`_


  .. tab-item:: Fixed

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Add features to Tb setup and optimetrics
          - `#8117 <https://github.com/ansys/pyaedt/pull/8117>`_

        * - Mcad assembly minor fix
          - `#8142 <https://github.com/ansys/pyaedt/pull/8142>`_

        * - Fix generate mesh issue
          - `#8148 <https://github.com/ansys/pyaedt/pull/8148>`_


  .. tab-item:: Dependencies

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Bump https://github.com/astral-sh/ty-pre-commit from v0.0.79 to 0.0.82
          - `#8130 <https://github.com/ansys/pyaedt/pull/8130>`_

        * - Bump https://github.com/astral-sh/ruff-pre-commit from v0.16.7 to 0.16.8
          - `#8131 <https://github.com/ansys/pyaedt/pull/8131>`_

        * - Bump plotly from 7.0.0 to 7.1.0
          - `#8132 <https://github.com/ansys/pyaedt/pull/8132>`_

        * - Bump codecov/codecov-action from 7.0.0 to 7.1.1
          - `#8133 <https://github.com/ansys/pyaedt/pull/8133>`_

        * - Bump grpcio from 1.83.0 to 1.84.0
          - `#8134 <https://github.com/ansys/pyaedt/pull/8134>`_

        * - Bump astral-sh/setup-uv from 10.0.0 to 10.1.0
          - `#8135 <https://github.com/ansys/pyaedt/pull/8135>`_

        * - Bump sphinx-gallery from 0.21.0 to 0.22.1
          - `#8136 <https://github.com/ansys/pyaedt/pull/8136>`_

        * - Bump numpydoc from 1.10.0 to 1.11.0
          - `#8137 <https://github.com/ansys/pyaedt/pull/8137>`_

        * - Bump urllib3 from 2.7.0 to 2.8.0
          - `#8145 <https://github.com/ansys/pyaedt/pull/8145>`_

        * - Bump tornado from 6.5.8 to 6.5.9
          - `#8146 <https://github.com/ansys/pyaedt/pull/8146>`_

        * - Bump jupyterlab from 4.6.2 to 4.6.4
          - `#8155 <https://github.com/ansys/pyaedt/pull/8155>`_


  .. tab-item:: Maintenance

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Update CHANGELOG for v1.7.0
          - `#8127 <https://github.com/ansys/pyaedt/pull/8127>`_

        * - Bump v1.8.dev0
          - `#8129 <https://github.com/ansys/pyaedt/pull/8129>`_

        * - Add PR migrator workflow
          - `#8141 <https://github.com/ansys/pyaedt/pull/8141>`_

        * - Fix weekly tests missing permission
          - `#8149 <https://github.com/ansys/pyaedt/pull/8149>`_

        * - Bump pyedb 0.84.3
          - `#8153 <https://github.com/ansys/pyaedt/pull/8153>`_


  .. tab-item:: Miscellaneous

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - IBIS reader and fix some code issue
          - `#8139 <https://github.com/ansys/pyaedt/pull/8139>`_

        * - Module general_methods.py and add fixes
          - `#8147 <https://github.com/ansys/pyaedt/pull/8147>`_


  .. tab-item:: Test

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Add EMIT level 1 tests
          - `#8151 <https://github.com/ansys/pyaedt/pull/8151>`_

        * - Skip test_import_tuned_variables
          - `#8156 <https://github.com/ansys/pyaedt/pull/8156>`_


`1.7.0 <https://github.com/ansys/pyaedt/releases/tag/v1.7.0>`_ - September 25, 2026
===================================================================================

.. tab-set::


  .. tab-item:: Added

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Mcad assembly enhancement
          - `#8102 <https://github.com/ansys/pyaedt/pull/8102>`_

        * - Added new way to manage parameters in CircuitComponent using GetDataM…
          - `#8119 <https://github.com/ansys/pyaedt/pull/8119>`_


  .. tab-item:: Fixed

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Add xfail to open street map test
          - `#8109 <https://github.com/ansys/pyaedt/pull/8109>`_

        * - Fixed grpc_plugin_dll_class.py to support 27R1 properties in ChildObject
          - `#8116 <https://github.com/ansys/pyaedt/pull/8116>`_

        * - Circuit parameters property
          - `#8123 <https://github.com/ansys/pyaedt/pull/8123>`_

        * - Emit tests
          - `#8124 <https://github.com/ansys/pyaedt/pull/8124>`_

        * - Fix API change in 27R1 (boundary node cannot be anymore connected to a face node)
          - `#8125 <https://github.com/ansys/pyaedt/pull/8125>`_


  .. tab-item:: Dependencies

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Update pyvista[io] requirement from <0.49,>=0.38.0 to >=0.38.0,<0.50
          - `#8104 <https://github.com/ansys/pyaedt/pull/8104>`_

        * - Bump soupsieve from 2.8.4 to 2.9
          - `#8108 <https://github.com/ansys/pyaedt/pull/8108>`_

        * - Bump anyio from 4.12.1 to 4.14.2
          - `#8111 <https://github.com/ansys/pyaedt/pull/8111>`_

        * - Bump https://github.com/astral-sh/ruff-pre-commit from v0.16.6 to 0.16.7
          - `#8112 <https://github.com/ansys/pyaedt/pull/8112>`_

        * - Bump pyedb from 0.83.0 to 0.84.0
          - `#8113 <https://github.com/ansys/pyaedt/pull/8113>`_

        * - Bump pyvista/setup-headless-display-action from 5.0.0 to 5.1.0
          - `#8114 <https://github.com/ansys/pyaedt/pull/8114>`_


  .. tab-item:: Maintenance

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Bump dev version into v1.7.dev0
          - `#8097 <https://github.com/ansys/pyaedt/pull/8097>`_

        * - Update CHANGELOG for v1.6.0
          - `#8098 <https://github.com/ansys/pyaedt/pull/8098>`_

        * - Update dependabot and ansys/action
          - `#8100 <https://github.com/ansys/pyaedt/pull/8100>`_

        * - Use dedicated action to setup test env
          - `#8106 <https://github.com/ansys/pyaedt/pull/8106>`_

        * - Add prek hooks and update ty
          - `#8107 <https://github.com/ansys/pyaedt/pull/8107>`_

        * - Bump v0.84.1
          - `#8120 <https://github.com/ansys/pyaedt/pull/8120>`_


  .. tab-item:: Miscellaneous

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Improve type hint and add fixes
          - `#8095 <https://github.com/ansys/pyaedt/pull/8095>`_


  .. tab-item:: Test

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Refactor xfail approach and fix toml duplicates
          - `#8110 <https://github.com/ansys/pyaedt/pull/8110>`_


`1.6.0 <https://github.com/ansys/pyaedt/releases/tag/v1.6.0>`_ - September 15, 2026
===================================================================================

.. tab-set::


  .. tab-item:: Added

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Fiber weave generation
          - `#7983 <https://github.com/ansys/pyaedt/pull/7983>`_

        * - Updated EMIT 2027.1 features
          - `#7997 <https://github.com/ansys/pyaedt/pull/7997>`_

        * - Cutout extension enhancement
          - `#8075 <https://github.com/ansys/pyaedt/pull/8075>`_


  .. tab-item:: Fixed

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Connect to existing student version
          - `#7918 <https://github.com/ansys/pyaedt/pull/7918>`_

        * - Apply ty to modeler.py
          - `#7988 <https://github.com/ansys/pyaedt/pull/7988>`_

        * - Update load_project method to support circuit design names with \";\"
          - `#7991 <https://github.com/ansys/pyaedt/pull/7991>`_

        * - Icepak design settings 2027.1
          - `#7994 <https://github.com/ansys/pyaedt/pull/7994>`_

        * - Fresnel extension documentation issues
          - `#7996 <https://github.com/ansys/pyaedt/pull/7996>`_

        * - Double click lockfile
          - `#8006 <https://github.com/ansys/pyaedt/pull/8006>`_

        * - Centralize open project
          - `#8027 <https://github.com/ansys/pyaedt/pull/8027>`_

        * - Improved compute_icn method to support 2027.1 new settings
          - `#8028 <https://github.com/ansys/pyaedt/pull/8028>`_

        * - Emit threading issues
          - `#8033 <https://github.com/ansys/pyaedt/pull/8033>`_

        * - Compute_icn method to be compatible with 2027.1
          - `#8041 <https://github.com/ansys/pyaedt/pull/8041>`_

        * - Issues 2027r1
          - `#8042 <https://github.com/ansys/pyaedt/pull/8042>`_

        * - Add some export tests for all 1-1 and all N-1
          - `#8054 <https://github.com/ansys/pyaedt/pull/8054>`_

        * - Python 3.13 compatibility issues
          - `#8087 <https://github.com/ansys/pyaedt/pull/8087>`_


  .. tab-item:: Documentation

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Use \`force-orphan: false\` in ansys/actions/doc-deploy-dev and stable actions
          - `#8003 <https://github.com/ansys/pyaedt/pull/8003>`_

        * - Fixed links and created missing docs
          - `#8008 <https://github.com/ansys/pyaedt/pull/8008>`_

        * - Update \`\`CONTRIBUTORS.md\`\` with the latest contributors
          - `#8018 <https://github.com/ansys/pyaedt/pull/8018>`_

        * - Update typo and ascii compatibility
          - `#8019 <https://github.com/ansys/pyaedt/pull/8019>`_


  .. tab-item:: Dependencies

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Bump https://github.com/astral-sh/ty-pre-commit from v0.0.65 to 0.0.69
          - `#7992 <https://github.com/ansys/pyaedt/pull/7992>`_

        * - Bump https://github.com/astral-sh/ruff-pre-commit from v0.16.1 to 0.16.2
          - `#7993 <https://github.com/ansys/pyaedt/pull/7993>`_

        * - Bump pyedb from 0.81.0 to 0.83.0
          - `#8010 <https://github.com/ansys/pyaedt/pull/8010>`_

        * - Bump fast-simplification from 0.1.13 to 0.2.0
          - `#8011 <https://github.com/ansys/pyaedt/pull/8011>`_

        * - Bump check-jsonschema from 0.37.4 to 0.38.0
          - `#8012 <https://github.com/ansys/pyaedt/pull/8012>`_

        * - Bump ty-pre-commit from v0.0.69 to 0.0.73 and bump ansys actions
          - `#8013 <https://github.com/ansys/pyaedt/pull/8013>`_

        * - Bump astral-sh/setup-uv from 9.0.0 to 10.0.0
          - `#8017 <https://github.com/ansys/pyaedt/pull/8017>`_

        * - Bump ruff-pre-commit from v0.16.3 to 0.16.4
          - `#8044 <https://github.com/ansys/pyaedt/pull/8044>`_

        * - Bump https://github.com/astral-sh/ty-pre-commit from v0.0.75 to 0.0.78
          - `#8091 <https://github.com/ansys/pyaedt/pull/8091>`_

        * - Bump https://github.com/astral-sh/ruff-pre-commit from v0.16.5 to 0.16.6
          - `#8092 <https://github.com/ansys/pyaedt/pull/8092>`_

        * - Bump joblib from 1.5.3 to 1.6.0
          - `#8093 <https://github.com/ansys/pyaedt/pull/8093>`_


  .. tab-item:: Maintenance

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Update CHANGELOG for v1.4.0
          - `#7987 <https://github.com/ansys/pyaedt/pull/7987>`_

        * - Bump v1.5.dev0
          - `#7989 <https://github.com/ansys/pyaedt/pull/7989>`_

        * - Deprecate export_w_elements and list_of_variations + remove unused files
          - `#8023 <https://github.com/ansys/pyaedt/pull/8023>`_

        * - Skip EMIT tests
          - `#8032 <https://github.com/ansys/pyaedt/pull/8032>`_

        * - Add single job as gate keeper
          - `#8046 <https://github.com/ansys/pyaedt/pull/8046>`_

        * - Fix installer 2027 R1 issues
          - `#8047 <https://github.com/ansys/pyaedt/pull/8047>`_

        * - Update test and uv conf, CI too
          - `#8081 <https://github.com/ansys/pyaedt/pull/8081>`_

        * - Update CHANGELOG for v1.5.1
          - `#8086 <https://github.com/ansys/pyaedt/pull/8086>`_


  .. tab-item:: Miscellaneous

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Extend ty check and fix type hint issues
          - `#8043 <https://github.com/ansys/pyaedt/pull/8043>`_


`1.5.1 <https://github.com/ansys/pyaedt/releases/tag/v1.5.1>`_ - September 10, 2026
===================================================================================

.. tab-set::


  .. tab-item:: Added

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Set variables in one call
          - `#8070 <https://github.com/ansys/pyaedt/pull/8070>`_

        * - Add polygon to HFSS extents
          - `#8073 <https://github.com/ansys/pyaedt/pull/8073>`_

        * - Open .cir netlist with PyAEDT
          - `#8078 <https://github.com/ansys/pyaedt/pull/8078>`_


  .. tab-item:: Fixed

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Test path in pytest fixture
          - `#8058 <https://github.com/ansys/pyaedt/pull/8058>`_

        * - AttributeError masking dropped AEDT connection in solution_type
          - `#8072 <https://github.com/ansys/pyaedt/pull/8072>`_

        * - Improve error message in extension error handler and add unit test for stderr handling
          - `#8074 <https://github.com/ansys/pyaedt/pull/8074>`_

        * - Add missing IBIS keyword [C Comp Model] to ibis_v7 template
          - `#8083 <https://github.com/ansys/pyaedt/pull/8083>`_


  .. tab-item:: Documentation

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Improve research and update doc dependency
          - `#8060 <https://github.com/ansys/pyaedt/pull/8060>`_

        * - Add MCP server banner to the documentation to promote PyAEDT MCP
          - `#8061 <https://github.com/ansys/pyaedt/pull/8061>`_

        * - Fix filters showing in search page
          - `#8062 <https://github.com/ansys/pyaedt/pull/8062>`_


  .. tab-item:: Dependencies

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Bump vtk from 9.6.2 to 9.7.0
          - `#8045 <https://github.com/ansys/pyaedt/pull/8045>`_

        * - Bump tornado from 6.5.7 to 6.5.8
          - `#8055 <https://github.com/ansys/pyaedt/pull/8055>`_

        * - Bump mistune from 3.3.0 to 3.3.3
          - `#8059 <https://github.com/ansys/pyaedt/pull/8059>`_

        * - Bump https://github.com/astral-sh/ty-pre-commit from v0.0.73 to 0.0.75
          - `#8064 <https://github.com/ansys/pyaedt/pull/8064>`_

        * - Bump https://github.com/astral-sh/ruff-pre-commit from v0.16.4 to 0.16.5
          - `#8065 <https://github.com/ansys/pyaedt/pull/8065>`_

        * - Bump prek from 0.4.5 to 0.5.0
          - `#8067 <https://github.com/ansys/pyaedt/pull/8067>`_

        * - Bump pyvista/setup-headless-display-action from 4.3 to 5.0
          - `#8068 <https://github.com/ansys/pyaedt/pull/8068>`_

        * - Bump plotly from 6.9.0 to 7.0.0
          - `#8069 <https://github.com/ansys/pyaedt/pull/8069>`_


  .. tab-item:: Maintenance

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Limit attestations upload to releases only
          - `#8048 <https://github.com/ansys/pyaedt/pull/8048>`_

        * - Bump v1.6.dev0
          - `#8050 <https://github.com/ansys/pyaedt/pull/8050>`_

        * - Prepare 27R1 by extending labels management
          - `#8051 <https://github.com/ansys/pyaedt/pull/8051>`_

        * - Update CHANGELOG for v1.5.0
          - `#8056 <https://github.com/ansys/pyaedt/pull/8056>`_

        * - Bump ansys actions into v11.0.5
          - `#8057 <https://github.com/ansys/pyaedt/pull/8057>`_

        * - Revert changes from 8003
          - `#8063 <https://github.com/ansys/pyaedt/pull/8063>`_


`1.5.0 <https://github.com/ansys/pyaedt/releases/tag/v1.5.0>`_ - September 02, 2026
===================================================================================

.. tab-set::


  .. tab-item:: Maintenance

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Fix release workflow and update PR one
          - `#8053 <https://github.com/ansys/pyaedt/pull/8053>`_


`1.5.0 <https://github.com/ansys/pyaedt/releases/tag/v1.5.0>`_ - September 01, 2026
===================================================================================

.. tab-set::


  .. tab-item:: Added

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Fiber weave generation
          - `#7983 <https://github.com/ansys/pyaedt/pull/7983>`_

        * - Updated EMIT 2027.1 features
          - `#7997 <https://github.com/ansys/pyaedt/pull/7997>`_


  .. tab-item:: Fixed

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Connect to existing student version
          - `#7918 <https://github.com/ansys/pyaedt/pull/7918>`_

        * - Apply ty to modeler.py
          - `#7988 <https://github.com/ansys/pyaedt/pull/7988>`_

        * - Update load_project method to support circuit design names with \";\"
          - `#7991 <https://github.com/ansys/pyaedt/pull/7991>`_

        * - Icepak design settings 2027.1
          - `#7994 <https://github.com/ansys/pyaedt/pull/7994>`_

        * - Fresnel extension documentation issues
          - `#7996 <https://github.com/ansys/pyaedt/pull/7996>`_

        * - Double click lockfile
          - `#8006 <https://github.com/ansys/pyaedt/pull/8006>`_

        * - Centralize open project
          - `#8027 <https://github.com/ansys/pyaedt/pull/8027>`_

        * - Improved compute_icn method to support 2027.1 new settings
          - `#8028 <https://github.com/ansys/pyaedt/pull/8028>`_

        * - Emit threading issues
          - `#8033 <https://github.com/ansys/pyaedt/pull/8033>`_

        * - Compute_icn method to be compatible with 2027.1
          - `#8041 <https://github.com/ansys/pyaedt/pull/8041>`_

        * - Issues 2027r1
          - `#8042 <https://github.com/ansys/pyaedt/pull/8042>`_


  .. tab-item:: Documentation

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Use \`force-orphan: false\` in ansys/actions/doc-deploy-dev and stable actions
          - `#8003 <https://github.com/ansys/pyaedt/pull/8003>`_

        * - Fixed links and created missing docs
          - `#8008 <https://github.com/ansys/pyaedt/pull/8008>`_

        * - Update \`\`CONTRIBUTORS.md\`\` with the latest contributors
          - `#8018 <https://github.com/ansys/pyaedt/pull/8018>`_

        * - Update typo and ascii compatibility
          - `#8019 <https://github.com/ansys/pyaedt/pull/8019>`_


  .. tab-item:: Dependencies

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Bump https://github.com/astral-sh/ty-pre-commit from v0.0.65 to 0.0.69
          - `#7992 <https://github.com/ansys/pyaedt/pull/7992>`_

        * - Bump https://github.com/astral-sh/ruff-pre-commit from v0.16.1 to 0.16.2
          - `#7993 <https://github.com/ansys/pyaedt/pull/7993>`_

        * - Bump pyedb from 0.81.0 to 0.83.0
          - `#8010 <https://github.com/ansys/pyaedt/pull/8010>`_

        * - Bump fast-simplification from 0.1.13 to 0.2.0
          - `#8011 <https://github.com/ansys/pyaedt/pull/8011>`_

        * - Bump check-jsonschema from 0.37.4 to 0.38.0
          - `#8012 <https://github.com/ansys/pyaedt/pull/8012>`_

        * - Bump ty-pre-commit from v0.0.69 to 0.0.73 and bump ansys actions
          - `#8013 <https://github.com/ansys/pyaedt/pull/8013>`_

        * - Bump astral-sh/setup-uv from 9.0.0 to 10.0.0
          - `#8017 <https://github.com/ansys/pyaedt/pull/8017>`_

        * - Bump ruff-pre-commit from v0.16.3 to 0.16.4
          - `#8044 <https://github.com/ansys/pyaedt/pull/8044>`_


  .. tab-item:: Maintenance

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Update CHANGELOG for v1.4.0
          - `#7987 <https://github.com/ansys/pyaedt/pull/7987>`_

        * - Bump v1.5.dev0
          - `#7989 <https://github.com/ansys/pyaedt/pull/7989>`_

        * - Deprecate export_w_elements and list_of_variations + remove unused files
          - `#8023 <https://github.com/ansys/pyaedt/pull/8023>`_

        * - Skip EMIT tests
          - `#8032 <https://github.com/ansys/pyaedt/pull/8032>`_

        * - Add single job as gate keeper
          - `#8046 <https://github.com/ansys/pyaedt/pull/8046>`_

        * - Fix installer 2027 R1 issues
          - `#8047 <https://github.com/ansys/pyaedt/pull/8047>`_


  .. tab-item:: Miscellaneous

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Extend ty check and fix type hint issues
          - `#8043 <https://github.com/ansys/pyaedt/pull/8043>`_


`1.4.0 <https://github.com/ansys/pyaedt/releases/tag/v1.4.0>`_ - August 13, 2026
================================================================================

.. tab-set::


  .. tab-item:: Added

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Add Q3D extension to edit sources
          - `#7770 <https://github.com/ansys/pyaedt/pull/7770>`_

        * - Add new class for named selections
          - `#7832 <https://github.com/ansys/pyaedt/pull/7832>`_

        * - Result Calculator extension
          - `#7948 <https://github.com/ansys/pyaedt/pull/7948>`_

        * - Fresnel UI adjustment
          - `#7982 <https://github.com/ansys/pyaedt/pull/7982>`_


  .. tab-item:: Fixed

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Empty ami trace name when it is properly formatted
          - `#7922 <https://github.com/ansys/pyaedt/pull/7922>`_

        * - Fixed bug in import_circuit
          - `#7941 <https://github.com/ansys/pyaedt/pull/7941>`_

        * - Improve the method change_stackup_type
          - `#7944 <https://github.com/ansys/pyaedt/pull/7944>`_

        * - Fix a bug in IbisReader
          - `#7945 <https://github.com/ansys/pyaedt/pull/7945>`_

        * - Spisim ICN calculation
          - `#7946 <https://github.com/ansys/pyaedt/pull/7946>`_

        * - Code review
          - `#7949 <https://github.com/ansys/pyaedt/pull/7949>`_

        * - Icons in common extensions for Linux
          - `#7974 <https://github.com/ansys/pyaedt/pull/7974>`_


  .. tab-item:: Documentation

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Fix doc-style issue
          - `#7954 <https://github.com/ansys/pyaedt/pull/7954>`_


  .. tab-item:: Dependencies

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Bump ruff-pre-commit from v0.15.20 to 0.15.21
          - `#7923 <https://github.com/ansys/pyaedt/pull/7923>`_

        * - Bump cffi from 2.0.0 to 2.1.0
          - `#7924 <https://github.com/ansys/pyaedt/pull/7924>`_

        * - Bump actions/labeler from 6.1.0 to 6.2.0
          - `#7925 <https://github.com/ansys/pyaedt/pull/7925>`_

        * - Bump pillow from 12.2.0 to 12.3.0
          - `#7926 <https://github.com/ansys/pyaedt/pull/7926>`_

        * - Bump grpcio from 1.81.1 to 1.82.1
          - `#7927 <https://github.com/ansys/pyaedt/pull/7927>`_

        * - Bump astral-sh/setup-uv from 8.2.0 to 8.3.2
          - `#7928 <https://github.com/ansys/pyaedt/pull/7928>`_

        * - Bump plotly from 6.8.0 to 6.9.0
          - `#7929 <https://github.com/ansys/pyaedt/pull/7929>`_

        * - Bump ruff-pre-commit from v0.15.21 to 0.15.22
          - `#7935 <https://github.com/ansys/pyaedt/pull/7935>`_

        * - Bump codespell from v2.4.2 to 2.4.3
          - `#7936 <https://github.com/ansys/pyaedt/pull/7936>`_

        * - Bump typer from 0.26.8 to 0.27.0
          - `#7937 <https://github.com/ansys/pyaedt/pull/7937>`_

        * - Bump ansys-tools-visualization-interface from 0.13.3 to 0.14.0
          - `#7938 <https://github.com/ansys/pyaedt/pull/7938>`_

        * - Bump jupyterlab from 4.6.0 to 4.6.2
          - `#7939 <https://github.com/ansys/pyaedt/pull/7939>`_

        * - Bump astral-sh/setup-uv from 8.3.2 to 9.0.0
          - `#7957 <https://github.com/ansys/pyaedt/pull/7957>`_

        * - Bump actions/setup-python from 6.3.0 to 7.0.0
          - `#7958 <https://github.com/ansys/pyaedt/pull/7958>`_

        * - Bump actions/labeler from 6.2.0 to 7.0.0
          - `#7959 <https://github.com/ansys/pyaedt/pull/7959>`_

        * - Bump pyedb from 0.80.0 to 0.81.0
          - `#7960 <https://github.com/ansys/pyaedt/pull/7960>`_

        * - Bump ruff from 0.15.18 to 0.16.0
          - `#7962 <https://github.com/ansys/pyaedt/pull/7962>`_

        * - Bump grpcio from 1.82.1 to 1.83.0
          - `#7963 <https://github.com/ansys/pyaedt/pull/7963>`_

        * - Bump cryptography from 49.0.0 to 50.0.0
          - `#7968 <https://github.com/ansys/pyaedt/pull/7968>`_

        * - Bump aiohttp from 3.14.1 to 3.14.3
          - `#7969 <https://github.com/ansys/pyaedt/pull/7969>`_

        * - Bump https://github.com/astral-sh/ty-pre-commit from v0.0.49 to 0.0.65
          - `#7980 <https://github.com/ansys/pyaedt/pull/7980>`_

        * - Bump ruff-pre-commit from v0.15.22 to 0.16.1
          - `#7981 <https://github.com/ansys/pyaedt/pull/7981>`_


  .. tab-item:: Maintenance

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Testing setting tk env var
          - `#7912 <https://github.com/ansys/pyaedt/pull/7912>`_

        * - Update CHANGELOG for v1.3.0
          - `#7920 <https://github.com/ansys/pyaedt/pull/7920>`_

        * - Bump dev version into v1.4.dev0
          - `#7930 <https://github.com/ansys/pyaedt/pull/7930>`_

        * - Fix job needs to avoid running without approval
          - `#7964 <https://github.com/ansys/pyaedt/pull/7964>`_

        * - Bump ansys/actions to fix vulnerability failure
          - `#7965 <https://github.com/ansys/pyaedt/pull/7965>`_

        * - Add ty check as precommit
          - `#7977 <https://github.com/ansys/pyaedt/pull/7977>`_


  .. tab-item:: Miscellaneous

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Improve type hints in generic modules
          - `#7888 <https://github.com/ansys/pyaedt/pull/7888>`_

        * - Improve type hint in generics
          - `#7931 <https://github.com/ansys/pyaedt/pull/7931>`_


  .. tab-item:: Test

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Update test.conf to handle random tkinter failure in windows
          - `#7966 <https://github.com/ansys/pyaedt/pull/7966>`_


`1.3.0 <https://github.com/ansys/pyaedt/releases/tag/v1.3.0>`_ - July 17, 2026
==============================================================================

.. tab-set::


  .. tab-item:: Added

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - N port component multi
          - `#7029 <https://github.com/ansys/pyaedt/pull/7029>`_

        * - Add a strongly-typed, fluent builder for Fields Calculator expressions (``post.fields_calculator.expressions``) covering quantities, constants, algebra, complex/scalar/vector and trigonometric operations, derivatives, and geometry reductions, with AEDT-verified operation tokens
          - `#7841 <https://github.com/ansys/pyaedt/pull/7841>`_

        * - Fields calculator expressions
          - `#7845 <https://github.com/ansys/pyaedt/pull/7845>`_

        * - Compute_icn method in Spisim class
          - `#7865 <https://github.com/ansys/pyaedt/pull/7865>`_

        * - Ty typing extensions
          - `#7882 <https://github.com/ansys/pyaedt/pull/7882>`_

        * - Add adjust Run Script window for high DPI Screen
          - `#7916 <https://github.com/ansys/pyaedt/pull/7916>`_


  .. tab-item:: Fixed

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Add q23d dynamic link
          - `#7879 <https://github.com/ansys/pyaedt/pull/7879>`_

        * - Correct management of control points for Spline segments inside compound polylines
          - `#7881 <https://github.com/ansys/pyaedt/pull/7881>`_

        * - Fix issue with python testing
          - `#7892 <https://github.com/ansys/pyaedt/pull/7892>`_

        * - Bug in create single point in frequency sweep
          - `#7914 <https://github.com/ansys/pyaedt/pull/7914>`_

        * - Rttbl version control
          - `#7917 <https://github.com/ansys/pyaedt/pull/7917>`_


  .. tab-item:: Dependencies

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Bump ruff-pre-commit from v0.15.18 to 0.15.20
          - `#7872 <https://github.com/ansys/pyaedt/pull/7872>`_

        * - Bump pyedb from 0.79.1 to 0.80.0
          - `#7873 <https://github.com/ansys/pyaedt/pull/7873>`_

        * - Bump actions/setup-python from 6.2.0 to 6.3.0
          - `#7874 <https://github.com/ansys/pyaedt/pull/7874>`_, `#7911 <https://github.com/ansys/pyaedt/pull/7911>`_

        * - Bump actions/cache/save from 5.0.5 to 6.1.0
          - `#7875 <https://github.com/ansys/pyaedt/pull/7875>`_

        * - Bump typer from 0.26.7 to 0.26.8
          - `#7876 <https://github.com/ansys/pyaedt/pull/7876>`_

        * - Bump soupsieve from 2.8.3 to 2.8.4
          - `#7893 <https://github.com/ansys/pyaedt/pull/7893>`_

        * - Bump mistune from 3.2.1 to 3.3.0
          - `#7894 <https://github.com/ansys/pyaedt/pull/7894>`_

        * - Bump ansys/actions/doc-style from 10.3.2 to 10.3.3
          - `#7897 <https://github.com/ansys/pyaedt/pull/7897>`_

        * - Bump check-jsonschema from 0.37.3 to 0.37.4
          - `#7899 <https://github.com/ansys/pyaedt/pull/7899>`_

        * - Bump scikit-rf from 1.12.0 to 2.0.1
          - `#7907 <https://github.com/ansys/pyaedt/pull/7907>`_

        * - Bump the ansys-actions group with 11 updates
          - `#7910 <https://github.com/ansys/pyaedt/pull/7910>`_


  .. tab-item:: Maintenance

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Update CHANGELOG for v1.2.0
          - `#7866 <https://github.com/ansys/pyaedt/pull/7866>`_

        * - Bump dev version
          - `#7867 <https://github.com/ansys/pyaedt/pull/7867>`_

        * - Start leveraging ty for type checking
          - `#7870 <https://github.com/ansys/pyaedt/pull/7870>`_

        * - Use activate-environment input in setup-uv
          - `#7878 <https://github.com/ansys/pyaedt/pull/7878>`_

        * - Update dependabot to skip patch bumps
          - `#7883 <https://github.com/ansys/pyaedt/pull/7883>`_

        * - Update dependabot config and ty needs
          - `#7906 <https://github.com/ansys/pyaedt/pull/7906>`_


  .. tab-item:: Miscellaneous

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Update typehint in examples module
          - `#7886 <https://github.com/ansys/pyaedt/pull/7886>`_


  .. tab-item:: Test

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Add fixture to fix _tkinter.TclError
          - `#7868 <https://github.com/ansys/pyaedt/pull/7868>`_

        * - Add xfail marker on pyedb related extensions
          - `#7913 <https://github.com/ansys/pyaedt/pull/7913>`_

        * - Rework xfail logic to avoid skips in pyedb
          - `#7915 <https://github.com/ansys/pyaedt/pull/7915>`_


`1.2.0 <https://github.com/ansys/pyaedt/releases/tag/v1.2.0>`_ - July 02, 2026
==============================================================================

.. tab-set::


  .. tab-item:: Added

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Add new material property for litz wire
          - `#7793 <https://github.com/ansys/pyaedt/pull/7793>`_

        * - Add IncidentWaveType enum and integrate into HFSS postprocessing
          - `#7795 <https://github.com/ansys/pyaedt/pull/7795>`_

        * - Add option to plot in volume - cloud generator
          - `#7828 <https://github.com/ansys/pyaedt/pull/7828>`_

        * - Automatic personallib discovery
          - `#7857 <https://github.com/ansys/pyaedt/pull/7857>`_

        * - Added method for AEDT Mechanical structural excitation \"Assign Thermal Condition -Uniform\"
          - `#7859 <https://github.com/ansys/pyaedt/pull/7859>`_


  .. tab-item:: Fixed

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Improved documentation on close_on_exit desktop argument and enhanced the behavior.
          - `#7797 <https://github.com/ansys/pyaedt/pull/7797>`_

        * - Fix aedt_version_id and aedt_version_string
          - `#7801 <https://github.com/ansys/pyaedt/pull/7801>`_

        * - Correct substrate order in SubstrateType enum
          - `#7815 <https://github.com/ansys/pyaedt/pull/7815>`_

        * - Add litz wire props
          - `#7819 <https://github.com/ansys/pyaedt/pull/7819>`_

        * - Added the eye expression correction for probes in case of non-AMI ibis' models.
          - `#7825 <https://github.com/ansys/pyaedt/pull/7825>`_

        * - Remove unused CLI setup script
          - `#7836 <https://github.com/ansys/pyaedt/pull/7836>`_

        * - Bug in quick_eye which prevented to create report for Statistical Eye and Contour Eye
          - `#7841 <https://github.com/ansys/pyaedt/pull/7841>`_

        * - Aedt_process_id connecting to correct session
          - `#7847 <https://github.com/ansys/pyaedt/pull/7847>`_


  .. tab-item:: Documentation

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Getting Started & Dev ecosystem links
          - `#7768 <https://github.com/ansys/pyaedt/pull/7768>`_

        * - Update \`\`CONTRIBUTORS.md\`\` with the latest contributors
          - `#7782 <https://github.com/ansys/pyaedt/pull/7782>`_

        * - Add user guide page for Desktop session behavior
          - `#7800 <https://github.com/ansys/pyaedt/pull/7800>`_

        * - Update changelog entry
          - `#7803 <https://github.com/ansys/pyaedt/pull/7803>`_

        * - Add missed examples
          - `#7816 <https://github.com/ansys/pyaedt/pull/7816>`_

        * - Fix typo and fragment file
          - `#7833 <https://github.com/ansys/pyaedt/pull/7833>`_

        * - Update links to examples and pyansys core team contact email
          - `#7834 <https://github.com/ansys/pyaedt/pull/7834>`_

        * - Student version gRPC
          - `#7844 <https://github.com/ansys/pyaedt/pull/7844>`_


  .. tab-item:: Dependencies

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Bump tornado from 6.5.5 to 6.5.6
          - `#7772 <https://github.com/ansys/pyaedt/pull/7772>`_

        * - Bump actions/checkout from 6.0.2 to 6.0.3
          - `#7773 <https://github.com/ansys/pyaedt/pull/7773>`_

        * - Bump ruff-pre-commit from v0.15.15 to 0.15.16
          - `#7774 <https://github.com/ansys/pyaedt/pull/7774>`_

        * - Bump check-jsonschema from 0.37.2 to 0.37.3
          - `#7775 <https://github.com/ansys/pyaedt/pull/7775>`_

        * - Bump astral-sh/setup-uv from 8.1.0 to 8.2.0
          - `#7776 <https://github.com/ansys/pyaedt/pull/7776>`_

        * - Bump jupyterlab from 4.5.7 to 4.5.8
          - `#7777 <https://github.com/ansys/pyaedt/pull/7777>`_

        * - Bump plotly from 6.7.0 to 6.8.0
          - `#7778 <https://github.com/ansys/pyaedt/pull/7778>`_

        * - Bump typer from 0.26.3 to 0.26.7
          - `#7779 <https://github.com/ansys/pyaedt/pull/7779>`_

        * - Bump pywin32 from 311 to 312
          - `#7780 <https://github.com/ansys/pyaedt/pull/7780>`_

        * - Bump starlette from 1.2.1 to 1.3.1
          - `#7785 <https://github.com/ansys/pyaedt/pull/7785>`_

        * - Bump tornado from 6.5.6 to 6.5.7
          - `#7786 <https://github.com/ansys/pyaedt/pull/7786>`_

        * - Bump cryptography from 48.0.0 to 48.0.1
          - `#7787 <https://github.com/ansys/pyaedt/pull/7787>`_

        * - Bump aiohttp from 3.14.0 to 3.14.1
          - `#7788 <https://github.com/ansys/pyaedt/pull/7788>`_

        * - Bump bleach from 6.3.0 to 6.4.0
          - `#7789 <https://github.com/ansys/pyaedt/pull/7789>`_

        * - Bump codecov/codecov-action from 6.0.1 to 7.0.0
          - `#7804 <https://github.com/ansys/pyaedt/pull/7804>`_

        * - Bump ruff-pre-commit from v0.15.16 to 0.15.17
          - `#7805 <https://github.com/ansys/pyaedt/pull/7805>`_

        * - Bump grpcio from 1.81.0 to 1.81.1
          - `#7806 <https://github.com/ansys/pyaedt/pull/7806>`_

        * - Bump cryptography from 48.0.1 to 49.0.0
          - `#7807 <https://github.com/ansys/pyaedt/pull/7807>`_

        * - Bump ansys-sphinx-theme from 1.8.2 to 1.9.0
          - `#7808 <https://github.com/ansys/pyaedt/pull/7808>`_

        * - Bump prek from 0.4.3 to 0.4.4
          - `#7809 <https://github.com/ansys/pyaedt/pull/7809>`_

        * - Bump ansys-tools-common from 0.5.0 to 0.5.1
          - `#7810 <https://github.com/ansys/pyaedt/pull/7810>`_

        * - Bump jupyter-server from 2.18.0 to 2.20.0
          - `#7811 <https://github.com/ansys/pyaedt/pull/7811>`_

        * - Bump msgpack from 1.1.2 to 1.2.1
          - `#7812 <https://github.com/ansys/pyaedt/pull/7812>`_

        * - Bump jupyterlab from 4.5.8 to 4.5.9
          - `#7813 <https://github.com/ansys/pyaedt/pull/7813>`_

        * - Bump actions/checkout from 6.0.3 to 7.0.0
          - `#7848 <https://github.com/ansys/pyaedt/pull/7848>`_

        * - Bump https://github.com/astral-sh/ruff-pre-commit from v0.15.17 to 0.15.18
          - `#7849 <https://github.com/ansys/pyaedt/pull/7849>`_

        * - Bump pytest from 9.0.3 to 9.1.1
          - `#7851 <https://github.com/ansys/pyaedt/pull/7851>`_

        * - Bump pyedb from 0.77.0 to 0.79.1
          - `#7852 <https://github.com/ansys/pyaedt/pull/7852>`_

        * - Bump jupyterlab from 4.5.9 to 4.6.0
          - `#7853 <https://github.com/ansys/pyaedt/pull/7853>`_

        * - Bump prek from 0.4.4 to 0.4.5
          - `#7854 <https://github.com/ansys/pyaedt/pull/7854>`_


  .. tab-item:: Maintenance

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Update CHANGELOG for v1.1.0
          - `#7767 <https://github.com/ansys/pyaedt/pull/7767>`_

        * - Bump v1.2.dev0
          - `#7771 <https://github.com/ansys/pyaedt/pull/7771>`_

        * - Avoid PR template check for pyansys-automation
          - `#7784 <https://github.com/ansys/pyaedt/pull/7784>`_

        * - Update copyright
          - `#7794 <https://github.com/ansys/pyaedt/pull/7794>`_

        * - Cleanup analyze changes logic
          - `#7814 <https://github.com/ansys/pyaedt/pull/7814>`_

        * - Update missing or outdated files
          - `#7817 <https://github.com/ansys/pyaedt/pull/7817>`_

        * - Compatibility 2027 R1
          - `#7826 <https://github.com/ansys/pyaedt/pull/7826>`_

        * - Fix upload issue and remove warning
          - `#7827 <https://github.com/ansys/pyaedt/pull/7827>`_

        * - Add uv clean on nightly tests
          - `#7858 <https://github.com/ansys/pyaedt/pull/7858>`_


  .. tab-item:: Miscellaneous

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Handle ruff PTH 102,116
          - `#7783 <https://github.com/ansys/pyaedt/pull/7783>`_

        * - Update CLI plugin handling
          - `#7846 <https://github.com/ansys/pyaedt/pull/7846>`_


`1.1.0 <https://github.com/ansys/pyaedt/releases/tag/v1.1.0>`_ - June 12, 2026
==============================================================================

.. tab-set::


  .. tab-item:: Added

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Add Family type to create report
          - `#7734 <https://github.com/ansys/pyaedt/pull/7734>`_

        * - Added monitor flag in launch_aedt and launch_aedt_in_lsf
          - `#7741 <https://github.com/ansys/pyaedt/pull/7741>`_

        * - Support for loading cli plugins
          - `#7757 <https://github.com/ansys/pyaedt/pull/7757>`_


  .. tab-item:: Fixed

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Max freq value in RTTBL
          - `#7758 <https://github.com/ansys/pyaedt/pull/7758>`_


  .. tab-item:: Documentation

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Fix changelog breaking changes
          - `#7737 <https://github.com/ansys/pyaedt/pull/7737>`_

        * - Add doc new branching system
          - `#7764 <https://github.com/ansys/pyaedt/pull/7764>`_


  .. tab-item:: Dependencies

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Bump prek from 0.4.1 to 0.4.3
          - `#7742 <https://github.com/ansys/pyaedt/pull/7742>`_

        * - Bump typer from 0.25.1 to 0.26.3
          - `#7743 <https://github.com/ansys/pyaedt/pull/7743>`_

        * - Bump ruff-pre-commit from v0.15.14 to 0.15.15
          - `#7745 <https://github.com/ansys/pyaedt/pull/7745>`_

        * - Bump grpcio from 1.80.0 to 1.81.0
          - `#7746 <https://github.com/ansys/pyaedt/pull/7746>`_

        * - Bump pyedb from 0.76.0 to 0.77.0
          - `#7747 <https://github.com/ansys/pyaedt/pull/7747>`_


  .. tab-item:: Maintenance

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Add workflow for syncing main branch to release/2.0
          - `#7711 <https://github.com/ansys/pyaedt/pull/7711>`_

        * - Update CHANGELOG for v1.0.1
          - `#7732 <https://github.com/ansys/pyaedt/pull/7732>`_

        * - Add missing codecov upload in release/2.0 sync
          - `#7739 <https://github.com/ansys/pyaedt/pull/7739>`_

        * - Fix sync release breaking changes check
          - `#7744 <https://github.com/ansys/pyaedt/pull/7744>`_

        * - Add deploy PR documentation
          - `#7748 <https://github.com/ansys/pyaedt/pull/7748>`_

        * - Update numpy in uv lockfile
          - `#7755 <https://github.com/ansys/pyaedt/pull/7755>`_

        * - Rerun sync-release on labeled/unlabeled events
          - `#7756 <https://github.com/ansys/pyaedt/pull/7756>`_

        * - Update ruff rules and unignore some rules
          - `#7762 <https://github.com/ansys/pyaedt/pull/7762>`_

        * - Dotnet wheelhouse
          - `#7763 <https://github.com/ansys/pyaedt/pull/7763>`_


`1.0.1 <https://github.com/ansys/pyaedt/releases/tag/v1.0.1>`_ - June 04, 2026
==============================================================================

.. tab-set::


  .. tab-item:: Fixed

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Wrong Line setter in HFSS 3D Layout
          - `#7724 <https://github.com/ansys/pyaedt/pull/7724>`_

        * - Export touchstone on completion bug
          - `#7726 <https://github.com/ansys/pyaedt/pull/7726>`_


  .. tab-item:: Documentation

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Update \`\`CONTRIBUTORS.md\`\` with the latest contributors
          - `#6848 <https://github.com/ansys/pyaedt/pull/6848>`_

        * - Update README badges
          - `#7710 <https://github.com/ansys/pyaedt/pull/7710>`_


  .. tab-item:: Dependencies

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Bump codecov/codecov-action from 6.0.0 to 6.0.1
          - `#7704 <https://github.com/ansys/pyaedt/pull/7704>`_

        * - Bump prek from 0.4.0 to 0.4.1
          - `#7705 <https://github.com/ansys/pyaedt/pull/7705>`_

        * - Bump ansys-sphinx-theme from 1.8.1 to 1.8.2
          - `#7706 <https://github.com/ansys/pyaedt/pull/7706>`_

        * - Bump pyedb from 0.75.0 to 0.76.0
          - `#7707 <https://github.com/ansys/pyaedt/pull/7707>`_

        * - Bump vtk from 9.6.1 to 9.6.2
          - `#7708 <https://github.com/ansys/pyaedt/pull/7708>`_

        * - Bump aiohttp from 3.13.4 to 3.14.0
          - `#7731 <https://github.com/ansys/pyaedt/pull/7731>`_

        * - Update doc dependencies
          - `#7727 <https://github.com/ansys/pyaedt/pull/7727>`_


  .. tab-item:: Maintenance

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Refactor label logic to use inner logic
          - `#7666 <https://github.com/ansys/pyaedt/pull/7666>`_

        * - Update CHANGELOG for v1.0.0
          - `#7701 <https://github.com/ansys/pyaedt/pull/7701>`_

        * - Bump version into 1.1.dev0
          - `#7709 <https://github.com/ansys/pyaedt/pull/7709>`_

        * - Fix linux rocky grpc issue
          - `#7728 <https://github.com/ansys/pyaedt/pull/7728>`_

        * - Update pre-commit ci config and ruff hook
          - `#7723 <https://github.com/ansys/pyaedt/pull/7723>`_

        * - Update most CI jobs to use python 3.14
          - `#7729 <https://github.com/ansys/pyaedt/pull/7729>`_

`1.0.0 <https://github.com/ansys/pyaedt/releases/tag/v1.0.0>`_ - May 26, 2026
=============================================================================

.. tab-set::


  .. tab-item:: Added

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Improve auto complete experience with type hint
          - `#7700 <https://github.com/ansys/pyaedt/pull/7700>`_


  .. tab-item:: Fixed

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - 3d representation for arrays
          - `#7686 <https://github.com/ansys/pyaedt/pull/7686>`_

        * - Remove deprecated functions/args
          - `#7691 <https://github.com/ansys/pyaedt/pull/7691>`_


  .. tab-item:: Documentation

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Add Substrate documentation
          - `#7698 <https://github.com/ansys/pyaedt/pull/7698>`_


  .. tab-item:: Dependencies

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Bump ansys/actions from 10.2.12 to 10.3.2
          - `#7692 <https://github.com/ansys/pyaedt/pull/7692>`_

        * - Bump prek from 0.3.13 to 0.4.0
          - `#7693 <https://github.com/ansys/pyaedt/pull/7693>`_

        * - Bump black from 26.3.1 to 26.5.1
          - `#7694 <https://github.com/ansys/pyaedt/pull/7694>`_

        * - Bump requests from 2.34.1 to 2.34.2
          - `#7695 <https://github.com/ansys/pyaedt/pull/7695>`_

        * - Bump ansys-tools-visualization-interface from 0.13.1 to 0.13.3
          - `#7696 <https://github.com/ansys/pyaedt/pull/7696>`_


  .. tab-item:: Maintenance

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Update CHANGELOG for v0.28.0
          - `#7688 <https://github.com/ansys/pyaedt/pull/7688>`_

        * - Cleanup CI, cfg file and doc strings
          - `#7689 <https://github.com/ansys/pyaedt/pull/7689>`_

        * - Delete deprecations
          - `#7690 <https://github.com/ansys/pyaedt/pull/7690>`_


`0.28.0 <https://github.com/ansys/pyaedt/releases/tag/v0.28.0>`_ - May 22, 2026
===============================================================================

.. tab-set::


  .. tab-item:: Added

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Add substrate datablock for microstrip
          - `#7606 <https://github.com/ansys/pyaedt/pull/7606>`_

        * - Expose transient step and stop in create_tdr_schematic_from_snp
          - `#7665 <https://github.com/ansys/pyaedt/pull/7665>`_


  .. tab-item:: Fixed

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Compute_power_by_layer
          - `#7604 <https://github.com/ansys/pyaedt/pull/7604>`_

        * - Precommit after changes in hffs.py
          - `#7644 <https://github.com/ansys/pyaedt/pull/7644>`_

        * - Enhance Unix socket port discovery for AEDT processes
          - `#7645 <https://github.com/ansys/pyaedt/pull/7645>`_

        * - Improve change_properties method to support automatic hide of parameters.
          - `#7646 <https://github.com/ansys/pyaedt/pull/7646>`_

        * - Add xfce4-terminal for xfce desktops
          - `#7647 <https://github.com/ansys/pyaedt/pull/7647>`_

        * - Improved method create_touchstone_component to reuse model if exits
          - `#7650 <https://github.com/ansys/pyaedt/pull/7650>`_

        * - Fixed the nonetype error in eye points when pass fail was given false for statistical contour eye
          - `#7652 <https://github.com/ansys/pyaedt/pull/7652>`_

        * - Installation version warning
          - `#7661 <https://github.com/ansys/pyaedt/pull/7661>`_

        * - Correct order of azimuth and elevation properties in hfss.py and update related tests
          - `#7662 <https://github.com/ansys/pyaedt/pull/7662>`_

        * - Remove redundant RangeCount assignment and add LogScale subrange
          - `#7664 <https://github.com/ansys/pyaedt/pull/7664>`_

        * - Specify layernames in import_gds_3d
          - `#7671 <https://github.com/ansys/pyaedt/pull/7671>`_

        * - Use desktop launch timeout setting for AEDT startup
          - `#7687 <https://github.com/ansys/pyaedt/pull/7687>`_


  .. tab-item:: Dependencies

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Bump actions/labeler from 6.0.1 to 6.1.0
          - `#7653 <https://github.com/ansys/pyaedt/pull/7653>`_

        * - Update pyvista[io] requirement from <0.48,>=0.38.0 to >=0.38.0,<0.49
          - `#7654 <https://github.com/ansys/pyaedt/pull/7654>`_

        * - Bump ansys/actions from 10.2.12 to 10.3.1
          - `#7655 <https://github.com/ansys/pyaedt/pull/7655>`_

        * - Bump prek from 0.3.11 to 0.3.13
          - `#7656 <https://github.com/ansys/pyaedt/pull/7656>`_

        * - Bump ansys-pythonnet from 3.1.0rc6 to 3.1.0rc8
          - `#7657 <https://github.com/ansys/pyaedt/pull/7657>`_

        * - Bump pydantic from 2.13.3 to 2.13.4
          - `#7658 <https://github.com/ansys/pyaedt/pull/7658>`_

        * - Bump scikit-rf from 1.11.0 to 1.12.0
          - `#7659 <https://github.com/ansys/pyaedt/pull/7659>`_

        * - Bump idna from 3.11 to 3.15
          - `#7670 <https://github.com/ansys/pyaedt/pull/7670>`_

        * - Bump blacken-docs from 1.20.0 to 1.20.0
          - `#7675 <https://github.com/ansys/pyaedt/pull/7675>`_

        * - Bump black from 25.1.0 to 26.3.1
          - `#7676 <https://github.com/ansys/pyaedt/pull/7676>`_

        * - Bump check-jsonschema from 0.37.2 to 0.37.2
          - `#7677 <https://github.com/ansys/pyaedt/pull/7677>`_

        * - Bump cryptography from 47.0.0 to 48.0.0
          - `#7678 <https://github.com/ansys/pyaedt/pull/7678>`_

        * - Bump ansys-sphinx-theme from 1.7.2 to 1.8.0
          - `#7680 <https://github.com/ansys/pyaedt/pull/7680>`_

        * - Bump requests from 2.33.1 to 2.34.1
          - `#7681 <https://github.com/ansys/pyaedt/pull/7681>`_

        * - Bump ansys-sphinx-theme to fix cheatsheet
          - `#7684 <https://github.com/ansys/pyaedt/pull/7684>`_


  .. tab-item:: Maintenance

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Pre-commit automatic update
          - `#7611 <https://github.com/ansys/pyaedt/pull/7611>`_, `#7663 <https://github.com/ansys/pyaedt/pull/7663>`_

        * - Update CHANGELOG for v0.27.1
          - `#7643 <https://github.com/ansys/pyaedt/pull/7643>`_

        * - Extend labels with trailers related ones
          - `#7667 <https://github.com/ansys/pyaedt/pull/7667>`_

        * - Enable dependabot updates on pre-commit
          - `#7673 <https://github.com/ansys/pyaedt/pull/7673>`_

        * - Extend check PR job with precommit updates
          - `#7683 <https://github.com/ansys/pyaedt/pull/7683>`_


`0.27.1 <https://github.com/ansys/pyaedt/releases/tag/v0.27.1>`_ - May 12, 2026
===============================================================================

.. tab-set::


  .. tab-item:: Fixed

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Fresnel output clean
          - `#7641 <https://github.com/ansys/pyaedt/pull/7641>`_


  .. tab-item:: Dependencies

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Bump urllib3 from 2.6.3 to 2.7.0
          - `#7642 <https://github.com/ansys/pyaedt/pull/7642>`_


  .. tab-item:: Maintenance

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Update CHANGELOG for v0.27.0
          - `#7639 <https://github.com/ansys/pyaedt/pull/7639>`_

        * - Skip \`\`check-pr-template\`\` on automated changelog update PRs for release
          - `#7640 <https://github.com/ansys/pyaedt/pull/7640>`_


`0.27.0 <https://github.com/ansys/pyaedt/releases/tag/v0.27.0>`_ - May 11, 2026
===============================================================================

.. tab-set::


  .. tab-item:: Added

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Implement Skills marketplace for PyAEDT
          - `#7586 <https://github.com/ansys/pyaedt/pull/7586>`_

        * - Added Touschstone 2.0 support to create_touchstone_component method
          - `#7627 <https://github.com/ansys/pyaedt/pull/7627>`_


  .. tab-item:: Fixed

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Escape \"//\" in Object Oriented Scripting in AEDT and use PyAEDT methods
          - `#7609 <https://github.com/ansys/pyaedt/pull/7609>`_

        * - Fixed method export_full_wave_spice
          - `#7613 <https://github.com/ansys/pyaedt/pull/7613>`_

        * - Optimize theta_max calculation and ensure unique sorted angles in hfss.py
          - `#7621 <https://github.com/ansys/pyaedt/pull/7621>`_

        * - Disable ADPE option in settings and configuration files
          - `#7625 <https://github.com/ansys/pyaedt/pull/7625>`_

        * - Remove 'SV' from student version ID in version check
          - `#7628 <https://github.com/ansys/pyaedt/pull/7628>`_

        * - Extension manager launch pyaedt in aedt
          - `#7630 <https://github.com/ansys/pyaedt/pull/7630>`_

        * - Speedup import config
          - `#7631 <https://github.com/ansys/pyaedt/pull/7631>`_

        * - Added possibility to change_properties to pass the list of types.
          - `#7632 <https://github.com/ansys/pyaedt/pull/7632>`_

        * - Added model argument for SPICE in configuration
          - `#7633 <https://github.com/ansys/pyaedt/pull/7633>`_

        * - Rocky build
          - `#7637 <https://github.com/ansys/pyaedt/pull/7637>`_


  .. tab-item:: Dependencies

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Bump jupyterlab from 4.5.6 to 4.5.7
          - `#7595 <https://github.com/ansys/pyaedt/pull/7595>`_

        * - Bump astral-sh/setup-uv from 8.0.0 to 8.1.0
          - `#7596 <https://github.com/ansys/pyaedt/pull/7596>`_

        * - Bump cryptography from 46.0.7 to 47.0.0
          - `#7597 <https://github.com/ansys/pyaedt/pull/7597>`_

        * - Bump ansys/actions from 10.2.12 to 10.3.0
          - `#7598 <https://github.com/ansys/pyaedt/pull/7598>`_

        * - Bump matplotlib from 3.10.8 to 3.10.9
          - `#7599 <https://github.com/ansys/pyaedt/pull/7599>`_

        * - Bump prek from 0.3.9 to 0.3.10
          - `#7600 <https://github.com/ansys/pyaedt/pull/7600>`_

        * - Bump typer from 0.24.1 to 0.25.0
          - `#7601 <https://github.com/ansys/pyaedt/pull/7601>`_

        * - Bump sphinx-gallery from 0.20.0 to 0.21.0
          - `#7602 <https://github.com/ansys/pyaedt/pull/7602>`_

        * - Bump pyedb from 0.74.0 to 0.75.0
          - `#7617 <https://github.com/ansys/pyaedt/pull/7617>`_

        * - Bump ansys-tools-visualization-interface from 0.12.1 to 0.13.1
          - `#7618 <https://github.com/ansys/pyaedt/pull/7618>`_

        * - Bump prek from 0.3.10 to 0.3.11
          - `#7619 <https://github.com/ansys/pyaedt/pull/7619>`_

        * - Bump jupyter-server from 2.17.0 to 2.18.0
          - `#7620 <https://github.com/ansys/pyaedt/pull/7620>`_

        * - Bump mistune from 3.2.0 to 3.2.1
          - `#7626 <https://github.com/ansys/pyaedt/pull/7626>`_

        * - Bump typer from 0.25.0 to 0.25.1
          - `#7634 <https://github.com/ansys/pyaedt/pull/7634>`_


  .. tab-item:: Maintenance

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Update CHANGELOG for v0.26.1
          - `#7539 <https://github.com/ansys/pyaedt/pull/7539>`_

        * - Bump dev version into v1.0.dev0
          - `#7540 <https://github.com/ansys/pyaedt/pull/7540>`_

        * - Pre-commit automatic update
          - `#7544 <https://github.com/ansys/pyaedt/pull/7544>`_

        * - Update CHANGELOG for v0.26.3
          - `#7593 <https://github.com/ansys/pyaedt/pull/7593>`_

        * - Add PR content checking
          - `#7612 <https://github.com/ansys/pyaedt/pull/7612>`_

        * - Remove dependencies up boundaries and add Python 3.14
          - `#7616 <https://github.com/ansys/pyaedt/pull/7616>`_


`0.26.3 <https://github.com/ansys/pyaedt/releases/tag/v0.26.3>`_ - April 29, 2026
=================================================================================

.. tab-set::


  .. tab-item:: Added

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Scheduler pyaedt
          - `#7541 <https://github.com/ansys/pyaedt/pull/7541>`_

        * - New cli commands
          - `#7549 <https://github.com/ansys/pyaedt/pull/7549>`_

        * - Enable gRPC usage and update import paths in EDB module
          - `#7567 <https://github.com/ansys/pyaedt/pull/7567>`_

        * - RaptorX setup
          - `#7572 <https://github.com/ansys/pyaedt/pull/7572>`_

        * - Allow Primary/Secondary in Fresnel extension
          - `#7584 <https://github.com/ansys/pyaedt/pull/7584>`_


  .. tab-item:: Dependencies

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Bump pypa/gh-action-pypi-publish from 1.13.0 to 1.14.0
          - `#7563 <https://github.com/ansys/pyaedt/pull/7563>`_

        * - Bump plotly from 6.6.0 to 6.7.0
          - `#7564 <https://github.com/ansys/pyaedt/pull/7564>`_

        * - Bump pyedb from 0.71.0 to 0.72.0
          - `#7565 <https://github.com/ansys/pyaedt/pull/7565>`_

        * - Bump nbconvert from 7.17.0 to 7.17.1
          - `#7570 <https://github.com/ansys/pyaedt/pull/7570>`_

        * - Bump actions/cache from 5.0.4 to 5.0.5
          - `#7577 <https://github.com/ansys/pyaedt/pull/7577>`_

        * - Bump actions/upload-artifact from 7.0.0 to 7.0.1
          - `#7578 <https://github.com/ansys/pyaedt/pull/7578>`_

        * - Bump prek from 0.3.8 to 0.3.9
          - `#7579 <https://github.com/ansys/pyaedt/pull/7579>`_

        * - Bump pydantic from 2.12.5 to 2.13.3
          - `#7581 <https://github.com/ansys/pyaedt/pull/7581>`_

        * - Bump pyedb from 0.73.0 to 0.74.0
          - `#7587 <https://github.com/ansys/pyaedt/pull/7587>`_


  .. tab-item:: Documentation

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Update kernel conversion documentation and enforce AEDT version requirement
          - `#7557 <https://github.com/ansys/pyaedt/pull/7557>`_


  .. tab-item:: Fixed

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Create Maxwell project datasets with import_dataset3d
          - `#7538 <https://github.com/ansys/pyaedt/pull/7538>`_

        * - Added PYAEDT_DESKTOP_VERSION env check to override the default port and new_desktop values.
          - `#7571 <https://github.com/ansys/pyaedt/pull/7571>`_

        * - Duplicated sweep object
          - `#7582 <https://github.com/ansys/pyaedt/pull/7582>`_

        * - Issue 7588 fix export 3d grpc
          - `#7589 <https://github.com/ansys/pyaedt/pull/7589>`_

        * - Anisotropic rttbl export
          - `#7590 <https://github.com/ansys/pyaedt/pull/7590>`_


  .. tab-item:: Maintenance

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Update CHANGELOG for v0.26.2
          - `#7562 <https://github.com/ansys/pyaedt/pull/7562>`_

        * - Pre-commit automatic update
          - `#7566 <https://github.com/ansys/pyaedt/pull/7566>`_, `#7585 <https://github.com/ansys/pyaedt/pull/7585>`_

        * - Remove Quarto installation from CI workflows and enable cheatsheet option in documentation build
          - `#7575 <https://github.com/ansys/pyaedt/pull/7575>`_


  .. tab-item:: Test

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Update component number for Modelithics v26
          - `#7569 <https://github.com/ansys/pyaedt/pull/7569>`_


`0.26.2 <https://github.com/ansys/pyaedt/releases/tag/v0.26.2>`_ - April 17, 2026
=================================================================================

.. tab-set::


  .. tab-item:: Added

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Improve desktop initialize
          - `#7555 <https://github.com/ansys/pyaedt/pull/7555>`_


  .. tab-item:: Dependencies

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Bump pytest from 9.0.2 to 9.0.3
          - `#7545 <https://github.com/ansys/pyaedt/pull/7545>`_


  .. tab-item:: Fixed

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Export .tab format in Field Distribution Extension
          - `#7536 <https://github.com/ansys/pyaedt/pull/7536>`_

        * - Fix variable_manager for circuit class when project variables where setup
          - `#7543 <https://github.com/ansys/pyaedt/pull/7543>`_

        * - Remove an unguarded import of matplotlib
          - `#7548 <https://github.com/ansys/pyaedt/pull/7548>`_

        * - Handle exceptions when reading process command line arguments
          - `#7550 <https://github.com/ansys/pyaedt/pull/7550>`_

        * - Fix LSF issues
          - `#7552 <https://github.com/ansys/pyaedt/pull/7552>`_

        * - Resolve script execution issue
          - `#7559 <https://github.com/ansys/pyaedt/pull/7559>`_


  .. tab-item:: Miscellaneous

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Improve coverage
          - `#7542 <https://github.com/ansys/pyaedt/pull/7542>`_


`0.26.1 <https://github.com/ansys/pyaedt/releases/tag/v0.26.1>`_ - April 13, 2026
=================================================================================

.. tab-set::


  .. tab-item:: Added

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Enhance extension manager with optional extensions support
          - `#7479 <https://github.com/ansys/pyaedt/pull/7479>`_

        * - Implemented light panels and multiple improvements
          - `#7487 <https://github.com/ansys/pyaedt/pull/7487>`_

        * - Pass resistance and reactance in Edit Sources
          - `#7502 <https://github.com/ansys/pyaedt/pull/7502>`_


  .. tab-item:: Dependencies

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Bump aiohttp from 3.13.3 to 3.13.4
          - `#7482 <https://github.com/ansys/pyaedt/pull/7482>`_

        * - Bump nick-fields/retry from 3.0.2 to 4.0.0
          - `#7488 <https://github.com/ansys/pyaedt/pull/7488>`_

        * - Bump ansys/actions from 10.2.11 to 10.2.12
          - `#7491 <https://github.com/ansys/pyaedt/pull/7491>`_

        * - Bump ipython from 8.38.0 to 8.39.0
          - `#7492 <https://github.com/ansys/pyaedt/pull/7492>`_

        * - Bump actions/cache from 5.0.1 to 5.0.4
          - `#7493 <https://github.com/ansys/pyaedt/pull/7493>`_

        * - Bump prek from 0.3.6 to 0.3.8
          - `#7494 <https://github.com/ansys/pyaedt/pull/7494>`_

        * - Bump django from 5.2.12 to 5.2.13
          - `#7518 <https://github.com/ansys/pyaedt/pull/7518>`_

        * - Bump cryptography from 46.0.6 to 46.0.7
          - `#7520 <https://github.com/ansys/pyaedt/pull/7520>`_

        * - Bump astral-sh/setup-uv from 7.3.0 to 8.0.0
          - `#7530 <https://github.com/ansys/pyaedt/pull/7530>`_

        * - Bump codecov/codecov-action from 5.5.2 to 6.0.0
          - `#7531 <https://github.com/ansys/pyaedt/pull/7531>`_

        * - Bump requests from 2.33.0 to 2.33.1
          - `#7532 <https://github.com/ansys/pyaedt/pull/7532>`_

        * - Bump grpcio from 1.78.1 to 1.80.0
          - `#7533 <https://github.com/ansys/pyaedt/pull/7533>`_

        * - Bump pillow from 12.1.1 to 12.2.0
          - `#7534 <https://github.com/ansys/pyaedt/pull/7534>`_


  .. tab-item:: Documentation

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Add note on testmon + skipped test transition
          - `#7525 <https://github.com/ansys/pyaedt/pull/7525>`_


  .. tab-item:: Fixed

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - COM connection
          - `#7465 <https://github.com/ansys/pyaedt/pull/7465>`_

        * - Implemented modification for 26R1 SP
          - `#7475 <https://github.com/ansys/pyaedt/pull/7475>`_

        * - Fixed requirements from japanese language
          - `#7500 <https://github.com/ansys/pyaedt/pull/7500>`_

        * - Improved touchstone_parser.py using regex to identify port names
          - `#7503 <https://github.com/ansys/pyaedt/pull/7503>`_

        * - Bugfix/eyeplot without limitlines
          - `#7505 <https://github.com/ansys/pyaedt/pull/7505>`_

        * - Add machine parameter to grpc_active_sessions for specific IP address filtering
          - `#7509 <https://github.com/ansys/pyaedt/pull/7509>`_

        * - Message missing in case of errors raised and debug mode disabled.
          - `#7512 <https://github.com/ansys/pyaedt/pull/7512>`_

        * - Fixed check on machine port availability for remote connection
          - `#7513 <https://github.com/ansys/pyaedt/pull/7513>`_

        * - Enhance capacitor creation with name parameter and refresh IDs
          - `#7516 <https://github.com/ansys/pyaedt/pull/7516>`_

        * - Skip tests on CI runners to prevent access violation issues
          - `#7524 <https://github.com/ansys/pyaedt/pull/7524>`_

        * - Move test_osm.py and add import_from_open_street_map to sequential tests
          - `#7528 <https://github.com/ansys/pyaedt/pull/7528>`_

        * - Fix Contour settings
          - `#7529 <https://github.com/ansys/pyaedt/pull/7529>`_

        * - Maintain ServiceManager connection
          - `#7535 <https://github.com/ansys/pyaedt/pull/7535>`_


  .. tab-item:: Maintenance

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Update CHANGELOG for v0.26.0
          - `#7476 <https://github.com/ansys/pyaedt/pull/7476>`_

        * - Update CHANGELOG for v1.0.0rc2
          - `#7478 <https://github.com/ansys/pyaedt/pull/7478>`_

        * - Update import logic to fix conda
          - `#7485 <https://github.com/ansys/pyaedt/pull/7485>`_

        * - Add criptography
          - `#7495 <https://github.com/ansys/pyaedt/pull/7495>`_

        * - Pre-commit automatic update
          - `#7499 <https://github.com/ansys/pyaedt/pull/7499>`_

        * - Fix python input
          - `#7501 <https://github.com/ansys/pyaedt/pull/7501>`_

        * - Bump vtk version into v9.6.1
          - `#7514 <https://github.com/ansys/pyaedt/pull/7514>`_

        * - Bump pytest-cov version into v7.1.0
          - `#7515 <https://github.com/ansys/pyaedt/pull/7515>`_


  .. tab-item:: Miscellaneous

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Rpyc service logic and clean up
          - `#7402 <https://github.com/ansys/pyaedt/pull/7402>`_

        * - Graphic related imports and exception handling
          - `#7486 <https://github.com/ansys/pyaedt/pull/7486>`_


  .. tab-item:: Test

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Clean up some tests implementation
          - `#7431 <https://github.com/ansys/pyaedt/pull/7431>`_


`1.0.0rc2 <https://github.com/ansys/pyaedt/releases/tag/v1.0.0rc2>`_ - April 01, 2026

.. tab-set::


  .. tab-item:: Added

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Fresnel extension
          - `#6480 <https://github.com/ansys/pyaedt/pull/6480>`_

        * - Enable AnsysSendMsg environment to allow interactive script with AEDT
          - `#7070 <https://github.com/ansys/pyaedt/pull/7070>`_

        * - Improve consistency
          - `#7264 <https://github.com/ansys/pyaedt/pull/7264>`_

        * - Apply solved variations - change properties
          - `#7361 <https://github.com/ansys/pyaedt/pull/7361>`_

        * - Add terminal auto-identification flag for lumped ports
          - `#7363 <https://github.com/ansys/pyaedt/pull/7363>`_

        * - Add new feature to coil extension
          - `#7366 <https://github.com/ansys/pyaedt/pull/7366>`_

        * - Implement position/orientation return as float
          - `#7369 <https://github.com/ansys/pyaedt/pull/7369>`_

        * - Added eye diagram support to ReportPlotter
          - `#7420 <https://github.com/ansys/pyaedt/pull/7420>`_

        * - Added new method in Hfss 3D Layout to find objects by polygon
          - `#7459 <https://github.com/ansys/pyaedt/pull/7459>`_

        * - Implement automatic theme detection
          - `#7471 <https://github.com/ansys/pyaedt/pull/7471>`_


  .. tab-item:: Dependencies

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Bump ansys/actions from 10.2.5 to 10.2.7
          - `#7327 <https://github.com/ansys/pyaedt/pull/7327>`_

        * - Bump ansys-sphinx-theme from 1.7.0 to 1.7.1
          - `#7328 <https://github.com/ansys/pyaedt/pull/7328>`_

        * - Bump prek from 0.3.2 to 0.3.3
          - `#7329 <https://github.com/ansys/pyaedt/pull/7329>`_

        * - Bump django from 5.2.11 to 5.2.12
          - `#7339 <https://github.com/ansys/pyaedt/pull/7339>`_

        * - Make ansys-tools-common a direct dependency
          - `#7344 <https://github.com/ansys/pyaedt/pull/7344>`_

        * - Bump actions/download-artifact from 7.0.0 to 8.0.0
          - `#7352 <https://github.com/ansys/pyaedt/pull/7352>`_

        * - Bump prek from 0.3.3 to 0.3.4
          - `#7353 <https://github.com/ansys/pyaedt/pull/7353>`_

        * - Bump uv from 0.10.6 to 0.10.7
          - `#7354 <https://github.com/ansys/pyaedt/pull/7354>`_

        * - Bump ansys-sphinx-theme from 1.7.1 to 1.7.2
          - `#7355 <https://github.com/ansys/pyaedt/pull/7355>`_

        * - Bump tornado from 6.5.4 to 6.5.5
          - `#7376 <https://github.com/ansys/pyaedt/pull/7376>`_

        * - Bump fpdf2 from 2.8.6 to 2.8.7
          - `#7386 <https://github.com/ansys/pyaedt/pull/7386>`_

        * - Bump ansys/actions from 10.2.7 to 10.2.8
          - `#7387 <https://github.com/ansys/pyaedt/pull/7387>`_

        * - Bump scikit-rf from 1.10.0 to 1.11.0
          - `#7388 <https://github.com/ansys/pyaedt/pull/7388>`_

        * - Bump actions/upload-artifact from 6.0.0 to 7.0.0
          - `#7389 <https://github.com/ansys/pyaedt/pull/7389>`_

        * - Bump pyedb from 0.69.0 to 0.70.0
          - `#7390 <https://github.com/ansys/pyaedt/pull/7390>`_

        * - Bump plotly from 6.5.2 to 6.6.0
          - `#7392 <https://github.com/ansys/pyaedt/pull/7392>`_

        * - Bump ansys/actions from 10.2.7 to 10.2.9
          - `#7424 <https://github.com/ansys/pyaedt/pull/7424>`_

        * - Bump ansys-tools-common from 0.4.4 to 0.4.5
          - `#7425 <https://github.com/ansys/pyaedt/pull/7425>`_

        * - Bump pyedb from 0.70.0 to 0.71.0
          - `#7426 <https://github.com/ansys/pyaedt/pull/7426>`_

        * - Bump pyvista/setup-headless-display-action from 4.2 to 4.3
          - `#7427 <https://github.com/ansys/pyaedt/pull/7427>`_

        * - Bump prek from 0.3.4 to 0.3.5
          - `#7428 <https://github.com/ansys/pyaedt/pull/7428>`_

        * - Bump jupyterlab from 4.5.5 to 4.5.6
          - `#7429 <https://github.com/ansys/pyaedt/pull/7429>`_

        * - Bump imageio from 2.37.2 to 2.37.3
          - `#7430 <https://github.com/ansys/pyaedt/pull/7430>`_

        * - Update requests dependency
          - `#7452 <https://github.com/ansys/pyaedt/pull/7452>`_

        * - Bump actions/download-artifact from 8.0.0 to 8.0.1
          - `#7461 <https://github.com/ansys/pyaedt/pull/7461>`_

        * - Bump ansys-tools-common from 0.4.5 to 0.5.0
          - `#7462 <https://github.com/ansys/pyaedt/pull/7462>`_

        * - Bump prek from 0.3.5 to 0.3.6
          - `#7463 <https://github.com/ansys/pyaedt/pull/7463>`_

        * - Bump ansys/actions from 10.2.9 to 10.2.11
          - `#7464 <https://github.com/ansys/pyaedt/pull/7464>`_

        * - Bump cryptography from 46.0.5 to 46.0.6
          - `#7466 <https://github.com/ansys/pyaedt/pull/7466>`_

        * - Bump pygments from 2.19.2 to 2.20.0
          - `#7472 <https://github.com/ansys/pyaedt/pull/7472>`_


  .. tab-item:: Documentation

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Added typing to modeler_circuit
          - `#7336 <https://github.com/ansys/pyaedt/pull/7336>`_

        * - Update README badges for CI workflows
          - `#7377 <https://github.com/ansys/pyaedt/pull/7377>`_

        * - Add maxwell matrix info in doc .rst
          - `#7382 <https://github.com/ansys/pyaedt/pull/7382>`_


  .. tab-item:: Fixed

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Fixed excitations to support the A-Phi solvers
          - `#7248 <https://github.com/ansys/pyaedt/pull/7248>`_

        * - Add EmitNode parent
          - `#7303 <https://github.com/ansys/pyaedt/pull/7303>`_

        * - Via design extension issue
          - `#7306 <https://github.com/ansys/pyaedt/pull/7306>`_

        * - OSM issues in city example
          - `#7315 <https://github.com/ansys/pyaedt/pull/7315>`_

        * - Create_em_target_design
          - `#7317 <https://github.com/ansys/pyaedt/pull/7317>`_

        * - Create near field box
          - `#7334 <https://github.com/ansys/pyaedt/pull/7334>`_

        * - Improve evaluate expression method
          - `#7335 <https://github.com/ansys/pyaedt/pull/7335>`_

        * - Add CREATE_NEW_METHOD constant to subprocess
          - `#7343 <https://github.com/ansys/pyaedt/pull/7343>`_

        * - Improve get_all_insertion_loss_list
          - `#7345 <https://github.com/ansys/pyaedt/pull/7345>`_

        * - Linux for extension pinning
          - `#7346 <https://github.com/ansys/pyaedt/pull/7346>`_

        * - Clear global state for aedt_version before initialization in multiple modules
          - `#7357 <https://github.com/ansys/pyaedt/pull/7357>`_

        * - Enable postponed evaluation of type annotations
          - `#7358 <https://github.com/ansys/pyaedt/pull/7358>`_

        * - Object list with encrypted components
          - `#7359 <https://github.com/ansys/pyaedt/pull/7359>`_

        * - Added a way in get_plot_inputs to determine statistical AMI contour plots and get the correct template.
          - `#7368 <https://github.com/ansys/pyaedt/pull/7368>`_

        * - Typing improvements
          - `#7373 <https://github.com/ansys/pyaedt/pull/7373>`_

        * - Incorrect field summary behavior with dependent variables
          - `#7378 <https://github.com/ansys/pyaedt/pull/7378>`_

        * - Add trace to report
          - `#7396 <https://github.com/ansys/pyaedt/pull/7396>`_

        * - Update import statement for nastran_to_stl to improve module loading
          - `#7397 <https://github.com/ansys/pyaedt/pull/7397>`_

        * - Some Ports props
          - `#7409 <https://github.com/ansys/pyaedt/pull/7409>`_

        * - Remove uv from wheelhouse install
          - `#7414 <https://github.com/ansys/pyaedt/pull/7414>`_

        * - Update timeout default value and add debug logging for version checks
          - `#7417 <https://github.com/ansys/pyaedt/pull/7417>`_

        * - Update object naming and net assignment in 3D export tests
          - `#7432 <https://github.com/ansys/pyaedt/pull/7432>`_

        * - Fixed expressions setter for eye diagram.
          - `#7441 <https://github.com/ansys/pyaedt/pull/7441>`_

        * - Pyedb library loading for tests
          - `#7443 <https://github.com/ansys/pyaedt/pull/7443>`_

        * - Import downloads module
          - `#7444 <https://github.com/ansys/pyaedt/pull/7444>`_

        * - Improved legend and axis grid for ReportPlotter
          - `#7447 <https://github.com/ansys/pyaedt/pull/7447>`_

        * - Minor updates to comply with latest \`\`pyvista\`\` versions
          - `#7453 <https://github.com/ansys/pyaedt/pull/7453>`_

        * - Update environment variable instructions for AnsysEM v261
          - `#7456 <https://github.com/ansys/pyaedt/pull/7456>`_

        * - Minor improvements to eye diagram
          - `#7457 <https://github.com/ansys/pyaedt/pull/7457>`_

        * - Expressions setter for AMIEyeDiagram class
          - `#7470 <https://github.com/ansys/pyaedt/pull/7470>`_


  .. tab-item:: Maintenance

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Update CHANGELOG for v1.0.0rc1
          - `#7319 <https://github.com/ansys/pyaedt/pull/7319>`_

        * - Remove conditional check for document-only changes in smoke tests
          - `#7320 <https://github.com/ansys/pyaedt/pull/7320>`_

        * - Disable cache usage to avoid cache trashing
          - `#7325 <https://github.com/ansys/pyaedt/pull/7325>`_

        * - Install \`\`quarto\`\` outside of \`\`ansys/actions/doc-build\`\` to request a recent version
          - `#7331 <https://github.com/ansys/pyaedt/pull/7331>`_

        * - Pre-commit automatic update
          - `#7332 <https://github.com/ansys/pyaedt/pull/7332>`_, `#7364 <https://github.com/ansys/pyaedt/pull/7364>`_, `#7398 <https://github.com/ansys/pyaedt/pull/7398>`_, `#7433 <https://github.com/ansys/pyaedt/pull/7433>`_, `#7473 <https://github.com/ansys/pyaedt/pull/7473>`_

        * - Pin precommit revision with SHA
          - `#7356 <https://github.com/ansys/pyaedt/pull/7356>`_

        * - Use hash for precommit rev and add frozen msg
          - `#7370 <https://github.com/ansys/pyaedt/pull/7370>`_

        * - Update AEDT version references from 2025.2 to 2026.1
          - `#7374 <https://github.com/ansys/pyaedt/pull/7374>`_

        * - Remove unused imports and improve type hinting for boundary creation
          - `#7379 <https://github.com/ansys/pyaedt/pull/7379>`_

        * - Rocky wheelhouse
          - `#7380 <https://github.com/ansys/pyaedt/pull/7380>`_

        * - Include tables dependency for examples dependencies
          - `#7416 <https://github.com/ansys/pyaedt/pull/7416>`_

        * - Add workflow to build wheelhouse
          - `#7421 <https://github.com/ansys/pyaedt/pull/7421>`_

        * - Migrate to AEDT 2026R1
          - `#7422 <https://github.com/ansys/pyaedt/pull/7422>`_

        * - Test updating changelog token value
          - `#7467 <https://github.com/ansys/pyaedt/pull/7467>`_

        * - Update nosec comments to avoid bandit noise
          - `#7468 <https://github.com/ansys/pyaedt/pull/7468>`_


  .. tab-item:: Miscellaneous

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Continue adding typing
          - `#7292 <https://github.com/ansys/pyaedt/pull/7292>`_

        * - Continue PyAEDT Typing
          - `#7326 <https://github.com/ansys/pyaedt/pull/7326>`_

        * - Start using ansys tools common
          - `#7337 <https://github.com/ansys/pyaedt/pull/7337>`_

        * - Finish typing
          - `#7340 <https://github.com/ansys/pyaedt/pull/7340>`_

        * - Refactored Desktop to avoid usage of powershell.
          - `#7399 <https://github.com/ansys/pyaedt/pull/7399>`_

        * - Lock file only in CI
          - `#7400 <https://github.com/ansys/pyaedt/pull/7400>`_

        * - Remove uv dependency from project files
          - `#7401 <https://github.com/ansys/pyaedt/pull/7401>`_

        * - Lazy load libraries
          - `#7411 <https://github.com/ansys/pyaedt/pull/7411>`_


  .. tab-item:: Test

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - A-Phi tests
          - `#7405 <https://github.com/ansys/pyaedt/pull/7405>`_

        * - Test setups aphi
          - `#7446 <https://github.com/ansys/pyaedt/pull/7446>`_

        * - Test A-Phi matrix exporting
          - `#7450 <https://github.com/ansys/pyaedt/pull/7450>`_


`1.0.0rc1 <https://github.com/ansys/pyaedt/releases/tag/v1.0.0rc1>`_ - February 25, 2026
========================================================================================

.. tab-set::


  .. tab-item:: Added

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Add radar explorer to catalog
          - `#7286 <https://github.com/ansys/pyaedt/pull/7286>`_

        * - Add Q3D RLGC
          - `#7287 <https://github.com/ansys/pyaedt/pull/7287>`_

        * - Add delete all points
          - `#7291 <https://github.com/ansys/pyaedt/pull/7291>`_


  .. tab-item:: Dependencies

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Bump astral-sh/setup-uv from 7.2.0 to 7.3.0
          - `#7293 <https://github.com/ansys/pyaedt/pull/7293>`_

        * - Bump uv from 0.10.0 to 0.10.2
          - `#7294 <https://github.com/ansys/pyaedt/pull/7294>`_

        * - Bump vtk from 9.5.2 to 9.6.0, pyvista from 0.46.5 to 0.47.0
          - `#7295 <https://github.com/ansys/pyaedt/pull/7295>`_

        * - Bump jupyterlab from 4.5.3 to 4.5.4
          - `#7296 <https://github.com/ansys/pyaedt/pull/7296>`_

        * - Bump typer from 0.21.1 to 0.23.1
          - `#7297 <https://github.com/ansys/pyaedt/pull/7297>`_

        * - Update cache actions to v5.0.1 and enable cross-OS archive support
          - `#7304 <https://github.com/ansys/pyaedt/pull/7304>`_


  .. tab-item:: Fixed

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Added property file unit to import_3d model
          - `#6678 <https://github.com/ansys/pyaedt/pull/6678>`_

        * - Fix model type in AMIReader to support mixed ibis files
          - `#7285 <https://github.com/ansys/pyaedt/pull/7285>`_

        * - PyAEDT Examples issues
          - `#7299 <https://github.com/ansys/pyaedt/pull/7299>`_

        * - Added an encoding while reading json
          - `#7300 <https://github.com/ansys/pyaedt/pull/7300>`_

        * - Open street map issues
          - `#7310 <https://github.com/ansys/pyaedt/pull/7310>`_


  .. tab-item:: Maintenance

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - 2026 R1 compatibility fixes #6874
          - `#7066 <https://github.com/ansys/pyaedt/pull/7066>`_

        * - Update caches if tests dependencies change
          - `#7277 <https://github.com/ansys/pyaedt/pull/7277>`_

        * - Update CHANGELOG for v0.25.1
          - `#7283 <https://github.com/ansys/pyaedt/pull/7283>`_

        * - New testmon CI approach
          - `#7301 <https://github.com/ansys/pyaedt/pull/7301>`_

        * - Test only working with main as key
          - `#7305 <https://github.com/ansys/pyaedt/pull/7305>`_

        * - Testmon fix
          - `#7307 <https://github.com/ansys/pyaedt/pull/7307>`_

        * - Pre-commit automatic update
          - `#7308 <https://github.com/ansys/pyaedt/pull/7308>`_

        * - Separate windows and linux
          - `#7309 <https://github.com/ansys/pyaedt/pull/7309>`_

        * - Rollback to previous testmon implementation
          - `#7311 <https://github.com/ansys/pyaedt/pull/7311>`_

        * - Fixed analyze changes
          - `#7316 <https://github.com/ansys/pyaedt/pull/7316>`_


  .. tab-item:: Miscellaneous

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Compatibility 261
          - `#7114 <https://github.com/ansys/pyaedt/pull/7114>`_

        * - Fixed hfss typings
          - `#7284 <https://github.com/ansys/pyaedt/pull/7284>`_


`0.25.1 <https://github.com/ansys/pyaedt/releases/tag/v0.25.1>`_ - February 19, 2026
====================================================================================

.. tab-set::


  .. tab-item:: Added

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Added method for adding sweep in q2d for Closed solution type
          - `#7201 <https://github.com/ansys/pyaedt/pull/7201>`_

        * - Panel button groups
          - `#7272 <https://github.com/ansys/pyaedt/pull/7272>`_


  .. tab-item:: Dependencies

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Bump uv from 0.9.26 to 0.10.0
          - `#7259 <https://github.com/ansys/pyaedt/pull/7259>`_

        * - Bump grpcio from 1.76.0 to 1.78.0
          - `#7260 <https://github.com/ansys/pyaedt/pull/7260>`_

        * - Bump jupyterlab from 4.5.2 to 4.5.3
          - `#7261 <https://github.com/ansys/pyaedt/pull/7261>`_


  .. tab-item:: Documentation

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Update parameter names from 'specified_version' to 'version' in multiple files
          - `#7279 <https://github.com/ansys/pyaedt/pull/7279>`_


  .. tab-item:: Fixed

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Handle files in local example-data repo
          - `#7263 <https://github.com/ansys/pyaedt/pull/7263>`_

        * - Constructor parameters order
          - `#7266 <https://github.com/ansys/pyaedt/pull/7266>`_

        * - Aedt_grpc always failing
          - `#7276 <https://github.com/ansys/pyaedt/pull/7276>`_

        * - Update gRPC API version check and improve exception handling
          - `#7278 <https://github.com/ansys/pyaedt/pull/7278>`_


  .. tab-item:: Maintenance

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Update CHANGELOG for v0.25.0
          - `#7247 <https://github.com/ansys/pyaedt/pull/7247>`_

        * - Bump dev version into v0.26.dev0
          - `#7250 <https://github.com/ansys/pyaedt/pull/7250>`_

        * - Leverage dependency groups (PEP 735) to avoid including dev dependencies in package distributions
          - `#7256 <https://github.com/ansys/pyaedt/pull/7256>`_

        * - Add missing doc-build conf in worklflows
          - `#7267 <https://github.com/ansys/pyaedt/pull/7267>`_

        * - Pre-commit automatic update
          - `#7273 <https://github.com/ansys/pyaedt/pull/7273>`_

        * - Clean unnecessary added folder
          - `#7282 <https://github.com/ansys/pyaedt/pull/7282>`_


  .. tab-item:: Miscellaneous

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Application and cli typing
          - `#7243 <https://github.com/ansys/pyaedt/pull/7243>`_

        * - Fix dependency issue (transitive/optional)
          - `#7255 <https://github.com/ansys/pyaedt/pull/7255>`_

        * - Maxwell boundary definitions and usage
          - `#7269 <https://github.com/ansys/pyaedt/pull/7269>`_


`0.25.0 <https://github.com/ansys/pyaedt/releases/tag/v0.25.0>`_ - February 12, 2026
====================================================================================

.. tab-set::


  .. tab-item:: Added

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Add EMIT extension
          - `#7083 <https://github.com/ansys/pyaedt/pull/7083>`_

        * - New method to export matrix and add new AC Magnetic APhi solver
          - `#7090 <https://github.com/ansys/pyaedt/pull/7090>`_

        * - AEDT startup issue and add \`pyaedt attach\` command
          - `#7093 <https://github.com/ansys/pyaedt/pull/7093>`_

        * - Add circuit netlist report functionalities
          - `#7159 <https://github.com/ansys/pyaedt/pull/7159>`_

        * - Add EMIT EMI Heatmap extension
          - `#7160 <https://github.com/ansys/pyaedt/pull/7160>`_

        * - Added the possibility to customize image in touchstones in circuit
          - `#7166 <https://github.com/ansys/pyaedt/pull/7166>`_

        * - Add emit node duplicate
          - `#7183 <https://github.com/ansys/pyaedt/pull/7183>`_

        * - Add pyedb grpc support to pyaedt
          - `#7195 <https://github.com/ansys/pyaedt/pull/7195>`_

        * - Add classes for force and torque assignments
          - `#7203 <https://github.com/ansys/pyaedt/pull/7203>`_


  .. tab-item:: Dependencies

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Bump astral-sh/setup-uv from 7.1.5 to 7.2.0
          - `#7109 <https://github.com/ansys/pyaedt/pull/7109>`_

        * - Bump actions/setup-python from 6.1.0 to 6.2.0
          - `#7139 <https://github.com/ansys/pyaedt/pull/7139>`_, `#7208 <https://github.com/ansys/pyaedt/pull/7208>`_

        * - Bump actions/checkout from 6.0.1 to 6.0.2
          - `#7140 <https://github.com/ansys/pyaedt/pull/7140>`_, `#7205 <https://github.com/ansys/pyaedt/pull/7205>`_

        * - Update ansys-sphinx-theme requirement from <1.7,>=1.0.0 to >=1.0.0,<1.8
          - `#7163 <https://github.com/ansys/pyaedt/pull/7163>`_

        * - Bump ansys/actions from 10.2.3 to 10.2.4
          - `#7179 <https://github.com/ansys/pyaedt/pull/7179>`_, `#7213 <https://github.com/ansys/pyaedt/pull/7213>`_

        * - Bump django from 5.2.10 to 5.2.11 in /.ci
          - `#7188 <https://github.com/ansys/pyaedt/pull/7188>`_

        * - Bump ansys-sphinx-theme from 1.6.4 to 1.7.0 in /.ci
          - `#7204 <https://github.com/ansys/pyaedt/pull/7204>`_

        * - Bump pyedb from 0.67.3 to 0.68.0 in /.ci
          - `#7206 <https://github.com/ansys/pyaedt/pull/7206>`_

        * - Bump psutil from 7.2.1 to 7.2.2 in /.ci
          - `#7207 <https://github.com/ansys/pyaedt/pull/7207>`_

        * - Bump cryptography from 46.0.3 to 46.0.5
          - `#7235 <https://github.com/ansys/pyaedt/pull/7235>`_

        * - Bump protobuf from 4.25.8 to 5.29.6
          - `#7236 <https://github.com/ansys/pyaedt/pull/7236>`_

        * - Bump nbconvert from 7.16.6 to 7.17.0
          - `#7237 <https://github.com/ansys/pyaedt/pull/7237>`_

        * - Bump pyedb from 0.68.0 to 0.68.3
          - `#7238 <https://github.com/ansys/pyaedt/pull/7238>`_

        * - Bump ansys/actions from 10.2.4 to 10.2.5
          - `#7239 <https://github.com/ansys/pyaedt/pull/7239>`_

        * - Bump scikit-rf from 1.9.0 to 1.10.0
          - `#7240 <https://github.com/ansys/pyaedt/pull/7240>`_

        * - Bump pillow from 12.1.0 to 12.1.1
          - `#7245 <https://github.com/ansys/pyaedt/pull/7245>`_


  .. tab-item:: Documentation

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Extend troubleshooting with uv venv issue
          - `#7085 <https://github.com/ansys/pyaedt/pull/7085>`_

        * - Add modifications in docstrings
          - `#7117 <https://github.com/ansys/pyaedt/pull/7117>`_

        * - Refactor README.md for improved structure and readability
          - `#7127 <https://github.com/ansys/pyaedt/pull/7127>`_

        * - Add testmon documentation
          - `#7191 <https://github.com/ansys/pyaedt/pull/7191>`_

        * - Encourage the use of prek instead of pre-commit
          - `#7229 <https://github.com/ansys/pyaedt/pull/7229>`_


  .. tab-item:: Fixed

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Move native API Points definition to data_handlers.py
          - `#6851 <https://github.com/ansys/pyaedt/pull/6851>`_

        * - Remove un-needed warning message when modifying mesh regions
          - `#7033 <https://github.com/ansys/pyaedt/pull/7033>`_

        * - B1378361
          - `#7077 <https://github.com/ansys/pyaedt/pull/7077>`_

        * - Make sure rename fcn is in pyaedt
          - `#7079 <https://github.com/ansys/pyaedt/pull/7079>`_

        * - Fixed touchstone naming convention
          - `#7092 <https://github.com/ansys/pyaedt/pull/7092>`_

        * - Rpyc secure grpc
          - `#7096 <https://github.com/ansys/pyaedt/pull/7096>`_

        * - Pin orientation which due to tolerance could be connected with page ports in wrong direction
          - `#7107 <https://github.com/ansys/pyaedt/pull/7107>`_

        * - Issue when closing PRs manually
          - `#7115 <https://github.com/ansys/pyaedt/pull/7115>`_

        * - Wrong Edit sources performance in Terminal solution type
          - `#7118 <https://github.com/ansys/pyaedt/pull/7118>`_

        * - Condition update to skip desktop tests
          - `#7122 <https://github.com/ansys/pyaedt/pull/7122>`_

        * - Add suspend_logging feature to the AedtLogger
          - `#7123 <https://github.com/ansys/pyaedt/pull/7123>`_

        * - Fix a regression on _validate_port
          - `#7132 <https://github.com/ansys/pyaedt/pull/7132>`_

        * - SurfaceGround assignment bug in Q2D boundary module
          - `#7134 <https://github.com/ansys/pyaedt/pull/7134>`_

        * - 7142 - error in polar plotting.
          - `#7143 <https://github.com/ansys/pyaedt/pull/7143>`_

        * - Handling of duplicate infinite sphere
          - `#7149 <https://github.com/ansys/pyaedt/pull/7149>`_

        * - Improve desktop init robustness in linux
          - `#7156 <https://github.com/ansys/pyaedt/pull/7156>`_

        * - Fixed EditExternalCircuit with parameters
          - `#7165 <https://github.com/ansys/pyaedt/pull/7165>`_

        * - Changed the position of the image_path for touchstone from component to model
          - `#7171 <https://github.com/ansys/pyaedt/pull/7171>`_

        * - Improved the way the symbol is edited in case an image is added to it.
          - `#7174 <https://github.com/ansys/pyaedt/pull/7174>`_

        * - Linux extensions issues
          - `#7176 <https://github.com/ansys/pyaedt/pull/7176>`_

        * - Units create linear count sweep
          - `#7217 <https://github.com/ansys/pyaedt/pull/7217>`_

        * - Allow non-unique Sweep values in SolutionData
          - `#7227 <https://github.com/ansys/pyaedt/pull/7227>`_

        * - Normalize student version format by removing 'SV' suffix
          - `#7232 <https://github.com/ansys/pyaedt/pull/7232>`_

        * - Regression in function definitions
          - `#7244 <https://github.com/ansys/pyaedt/pull/7244>`_


  .. tab-item:: Maintenance

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Revert temporary doc build fix
          - `#6673 <https://github.com/ansys/pyaedt/pull/6673>`_

        * - Add Testmon cache restoration for test selective run
          - `#7035 <https://github.com/ansys/pyaedt/pull/7035>`_

        * - Pre-commit automatic update
          - `#7081 <https://github.com/ansys/pyaedt/pull/7081>`_, `#7155 <https://github.com/ansys/pyaedt/pull/7155>`_, `#7223 <https://github.com/ansys/pyaedt/pull/7223>`_

        * - Update CHANGELOG for v0.24.1
          - `#7084 <https://github.com/ansys/pyaedt/pull/7084>`_

        * - Remove methods and tests
          - `#7101 <https://github.com/ansys/pyaedt/pull/7101>`_

        * - Skip tests docstrings
          - `#7106 <https://github.com/ansys/pyaedt/pull/7106>`_

        * - Delete PyAEDT alias
          - `#7113 <https://github.com/ansys/pyaedt/pull/7113>`_

        * - Assign matrix refactoring
          - `#7116 <https://github.com/ansys/pyaedt/pull/7116>`_

        * - Update following bandit report
          - `#7120 <https://github.com/ansys/pyaedt/pull/7120>`_

        * - Add uv lock file for testmon and reproducibility
          - `#7131 <https://github.com/ansys/pyaedt/pull/7131>`_

        * - Temporary remove jupyter target from all
          - `#7138 <https://github.com/ansys/pyaedt/pull/7138>`_

        * - Update permission to delete cache
          - `#7157 <https://github.com/ansys/pyaedt/pull/7157>`_

        * - Fix block cache update
          - `#7162 <https://github.com/ansys/pyaedt/pull/7162>`_

        * - Skip tests in update-testmon-cache action
          - `#7164 <https://github.com/ansys/pyaedt/pull/7164>`_

        * - Check extension changes
          - `#7167 <https://github.com/ansys/pyaedt/pull/7167>`_

        * - Fix dependabot update of uv.lock file
          - `#7170 <https://github.com/ansys/pyaedt/pull/7170>`_

        * - Re add jupyter
          - `#7172 <https://github.com/ansys/pyaedt/pull/7172>`_

        * - Add workflow dedicated to release
          - `#7177 <https://github.com/ansys/pyaedt/pull/7177>`_

        * - Add dependabot cooldown settings
          - `#7197 <https://github.com/ansys/pyaedt/pull/7197>`_

        * - Remove codecov logic for unwanted workflows
          - `#7209 <https://github.com/ansys/pyaedt/pull/7209>`_

        * - Use uv lock for CI and development
          - `#7210 <https://github.com/ansys/pyaedt/pull/7210>`_

        * - Add job to interrupt PR workflows when merge on main
          - `#7211 <https://github.com/ansys/pyaedt/pull/7211>`_

        * - Not use testmon extensions
          - `#7220 <https://github.com/ansys/pyaedt/pull/7220>`_

        * - Remove cancel PR workflows from update-testmondata-cache.yml
          - `#7221 <https://github.com/ansys/pyaedt/pull/7221>`_

        * - Uncomment wait for master cache update step in ci_cd.yml
          - `#7222 <https://github.com/ansys/pyaedt/pull/7222>`_, `#7226 <https://github.com/ansys/pyaedt/pull/7226>`_

        * - Comment out wait for master cache update step in workflow files
          - `#7225 <https://github.com/ansys/pyaedt/pull/7225>`_

        * - Add cancel PR workflows
          - `#7228 <https://github.com/ansys/pyaedt/pull/7228>`_

        * - Temporary revert of PR stop until fixed
          - `#7233 <https://github.com/ansys/pyaedt/pull/7233>`_


  .. tab-item:: Miscellaneous

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Desktop initialization with launch AEDT
          - `#7124 <https://github.com/ansys/pyaedt/pull/7124>`_

        * - Remove unused aedt_version parameter
          - `#7129 <https://github.com/ansys/pyaedt/pull/7129>`_

        * - Use radar explorer for radar visualization
          - `#7130 <https://github.com/ansys/pyaedt/pull/7130>`_

        * - Remove automatic Emit warning unless required
          - `#7135 <https://github.com/ansys/pyaedt/pull/7135>`_

        * - Improve usability of near and far-field setup.
          - `#7147 <https://github.com/ansys/pyaedt/pull/7147>`_

        * - Improve typing and add return types
          - `#7182 <https://github.com/ansys/pyaedt/pull/7182>`_

        * - Use pathlib in configurations
          - `#7194 <https://github.com/ansys/pyaedt/pull/7194>`_

        * - Leverage powershell over WMIC to avoid messages
          - `#7218 <https://github.com/ansys/pyaedt/pull/7218>`_


`0.24.1 <https://github.com/ansys/pyaedt/releases/tag/v0.24.1>`_ - January 13, 2026
===================================================================================

.. tab-set::


  .. tab-item:: Added

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Refactored environment variables for panel scripts
          - `#6981 <https://github.com/ansys/pyaedt/pull/6981>`_

        * - Add fields calc expressions and update fields distribution extension
          - `#6996 <https://github.com/ansys/pyaedt/pull/6996>`_

        * - Update_get_coupling_in_range
          - `#7061 <https://github.com/ansys/pyaedt/pull/7061>`_


  .. tab-item:: Dependencies

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Bump astral-sh/setup-uv from 7.1.6 to 7.2.0
          - `#7074 <https://github.com/ansys/pyaedt/pull/7074>`_


  .. tab-item:: Documentation

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Fix version in cheatsheet
          - `#7078 <https://github.com/ansys/pyaedt/pull/7078>`_


  .. tab-item:: Fixed

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - 6744-Update analysis.py
          - `#6770 <https://github.com/ansys/pyaedt/pull/6770>`_

        * - Update a couple emit tests
          - `#7073 <https://github.com/ansys/pyaedt/pull/7073>`_


  .. tab-item:: Maintenance

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Update CHANGELOG for v0.24.0
          - `#7072 <https://github.com/ansys/pyaedt/pull/7072>`_

        * - Bump 0.25.dev0
          - `#7076 <https://github.com/ansys/pyaedt/pull/7076>`_


`0.24.0 <https://github.com/ansys/pyaedt/releases/tag/v0.24.0>`_ - January 09, 2026
===================================================================================

.. tab-set::


  .. tab-item:: Added

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Add documentation commands
          - `#6948 <https://github.com/ansys/pyaedt/pull/6948>`_

        * - Add method export_inception_voltage
          - `#6950 <https://github.com/ansys/pyaedt/pull/6950>`_

        * - Update coil extension
          - `#6982 <https://github.com/ansys/pyaedt/pull/6982>`_

        * - Modify_inception_parameters along with tests
          - `#6997 <https://github.com/ansys/pyaedt/pull/6997>`_

        * - Maxwell electric solvers: assign_sink and tests
          - `#7013 <https://github.com/ansys/pyaedt/pull/7013>`_

        * - Update Icepak mesh settings for 25R2 and mesh fusion support
          - `#7016 <https://github.com/ansys/pyaedt/pull/7016>`_

        * - Improve assign_em_loss method
          - `#7041 <https://github.com/ansys/pyaedt/pull/7041>`_

        * - Wrap AssignFarFieldWave
          - `#7053 <https://github.com/ansys/pyaedt/pull/7053>`_


  .. tab-item:: Dependencies

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Bump actions/checkout from 5.0.0 to 6.0.0
          - `#6963 <https://github.com/ansys/pyaedt/pull/6963>`_

        * - Update plotly requirement from <6.5,>=6.0 to >=6.0,<6.6
          - `#6964 <https://github.com/ansys/pyaedt/pull/6964>`_

        * - Bump astral-sh/setup-uv from 6.8.0 to 7.1.4
          - `#6965 <https://github.com/ansys/pyaedt/pull/6965>`_, `#6989 <https://github.com/ansys/pyaedt/pull/6989>`_

        * - Update jupyterlab requirement from <4.5,>=3.6.0 to >=3.6.0,<4.6
          - `#6966 <https://github.com/ansys/pyaedt/pull/6966>`_

        * - Bump actions/setup-python from 6.0.0 to 6.1.0
          - `#6987 <https://github.com/ansys/pyaedt/pull/6987>`_

        * - Bump ansys/actions from 10.1.5 to 10.2.2
          - `#6988 <https://github.com/ansys/pyaedt/pull/6988>`_

        * - Bump astral-sh/setup-uv from 7.1.4 to 7.1.5
          - `#6992 <https://github.com/ansys/pyaedt/pull/6992>`_

        * - Bump actions/checkout from 6.0.0 to 6.0.1
          - `#6993 <https://github.com/ansys/pyaedt/pull/6993>`_

        * - Update scikit-rf requirement from <1.9,>=0.30.0 to >=0.30.0,<1.10
          - `#6994 <https://github.com/ansys/pyaedt/pull/6994>`_

        * - Bump codecov/codecov-action from 5.5.1 to 5.5.2
          - `#7004 <https://github.com/ansys/pyaedt/pull/7004>`_

        * - Bump actions/download-artifact from 6.0.0 to 7.0.0
          - `#7005 <https://github.com/ansys/pyaedt/pull/7005>`_

        * - Bump actions/upload-artifact from 5.0.0 to 6.0.0
          - `#7006 <https://github.com/ansys/pyaedt/pull/7006>`_

        * - Bump ansys/actions from 10.2.2 to 10.2.3
          - `#7007 <https://github.com/ansys/pyaedt/pull/7007>`_

        * - Update numpydoc requirement from <1.9,>=1.5.0 to >=1.5.0,<1.11
          - `#7008 <https://github.com/ansys/pyaedt/pull/7008>`_

        * - Update sphinx-gallery requirement from <0.20,>=0.14.0 to >=0.14.0,<0.21
          - `#7009 <https://github.com/ansys/pyaedt/pull/7009>`_

        * - Bump astral-sh/setup-uv from 7.1.5 to 7.1.6
          - `#7044 <https://github.com/ansys/pyaedt/pull/7044>`_


  .. tab-item:: Documentation

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Add panels docs
          - `#7032 <https://github.com/ansys/pyaedt/pull/7032>`_

        * - Use generate-release-notes input in the release-github action.
          - `#7047 <https://github.com/ansys/pyaedt/pull/7047>`_


  .. tab-item:: Fixed

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Emit properties cleanup
          - `#6835 <https://github.com/ansys/pyaedt/pull/6835>`_

        * - Removed LD_LIBRARY_PATH from cicd.yml
          - `#6958 <https://github.com/ansys/pyaedt/pull/6958>`_

        * - Found a workaround when trace has variable set as array which was preventing to retrieve aedt name
          - `#6969 <https://github.com/ansys/pyaedt/pull/6969>`_

        * - Icepak generate fluent mesh
          - `#6972 <https://github.com/ansys/pyaedt/pull/6972>`_

        * - Update pip install command to use eager upgrade strategy for pyaedt and pyedb
          - `#6979 <https://github.com/ansys/pyaedt/pull/6979>`_

        * - Nastran import fix to correctly support quad and ports
          - `#6983 <https://github.com/ansys/pyaedt/pull/6983>`_

        * - Allow EMIT table string inputs
          - `#6999 <https://github.com/ansys/pyaedt/pull/6999>`_

        * - Fix a bug in plots where properties were not retrieved in case of plot information parsed from AEDT project
          - `#7000 <https://github.com/ansys/pyaedt/pull/7000>`_

        * - A small bug on method to insert a layout component when coordinate systems are inserted into the layout component
          - `#7003 <https://github.com/ansys/pyaedt/pull/7003>`_

        * - Pin project extensions
          - `#7014 <https://github.com/ansys/pyaedt/pull/7014>`_

        * - Create variable array
          - `#7020 <https://github.com/ansys/pyaedt/pull/7020>`_

        * - Update FilterSolutions export to desktop test
          - `#7022 <https://github.com/ansys/pyaedt/pull/7022>`_

        * - Edge_by_point when point is on edge
          - `#7025 <https://github.com/ansys/pyaedt/pull/7025>`_

        * - Fix a bug in port assignment when the names of the pin where similar
          - `#7028 <https://github.com/ansys/pyaedt/pull/7028>`_

        * - Issue in layout edb test in Linux
          - `#7037 <https://github.com/ansys/pyaedt/pull/7037>`_

        * - Filtersolutions export to desktop
          - `#7046 <https://github.com/ansys/pyaedt/pull/7046>`_

        * - RMxprt constant fix
          - `#7060 <https://github.com/ansys/pyaedt/pull/7060>`_

        * - Failure in filter solutions tests
          - `#7062 <https://github.com/ansys/pyaedt/pull/7062>`_

        * - Desktop new session issues in Linux
          - `#7067 <https://github.com/ansys/pyaedt/pull/7067>`_


  .. tab-item:: Maintenance

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Update missing or outdated files
          - `#6842 <https://github.com/ansys/pyaedt/pull/6842>`_

        * - Add missing env variables in nightly tests
          - `#6952 <https://github.com/ansys/pyaedt/pull/6952>`_

        * - Update CHANGELOG for v0.23.0
          - `#6957 <https://github.com/ansys/pyaedt/pull/6957>`_

        * - Update version to 0.24.dev0
          - `#6959 <https://github.com/ansys/pyaedt/pull/6959>`_

        * - Use python 3.13 in ci
          - `#6978 <https://github.com/ansys/pyaedt/pull/6978>`_

        * - Fix typo in labeler
          - `#6984 <https://github.com/ansys/pyaedt/pull/6984>`_

        * - Add explanatory comment on job permission changes
          - `#6990 <https://github.com/ansys/pyaedt/pull/6990>`_

        * - Perform minor improvements related to \`\`ansys/actions/check-actions-security\`\`
          - `#6991 <https://github.com/ansys/pyaedt/pull/6991>`_

        * - Make \`\`ansys/actions/check-vulnerabilities\`\` and \`\`ansys/actions/check-actions-security\`\` dependent on dependabot checks
          - `#7012 <https://github.com/ansys/pyaedt/pull/7012>`_

        * - Bump year in headers
          - `#7054 <https://github.com/ansys/pyaedt/pull/7054>`_

        * - Update pre-commit configuration
          - `#7056 <https://github.com/ansys/pyaedt/pull/7056>`_

        * - Delete flaky tests
          - `#7068 <https://github.com/ansys/pyaedt/pull/7068>`_


  .. tab-item:: Miscellaneous

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - MCAD Assembly
          - `#6910 <https://github.com/ansys/pyaedt/pull/6910>`_

        * - Cli split into files
          - `#6949 <https://github.com/ansys/pyaedt/pull/6949>`_

        * - Remove print when loading pyaedt settings
          - `#6986 <https://github.com/ansys/pyaedt/pull/6986>`_

        * - Removed all deprecation for 1.0 releases
          - `#7001 <https://github.com/ansys/pyaedt/pull/7001>`_

        * - Fix constants to be compatible with multiple versions
          - `#7026 <https://github.com/ansys/pyaedt/pull/7026>`_


  .. tab-item:: Test

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Make AedtLogger and DynamicCircuit independent
          - `#6932 <https://github.com/ansys/pyaedt/pull/6932>`_

        * - Independent 3dlayout modeler tests
          - `#6947 <https://github.com/ansys/pyaedt/pull/6947>`_

        * - Refactor tests in \`\`test_07_Object3D.py\`\` to make them independent
          - `#6956 <https://github.com/ansys/pyaedt/pull/6956>`_


`0.23.0 <https://github.com/ansys/pyaedt/releases/tag/v0.23.0>`_ - November 27, 2025
====================================================================================

.. tab-set::


  .. tab-item:: Added

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Added method for Inception Voltage Evaluation for electrostatic Maxwell analyses. Issue #5310
          - `#6869 <https://github.com/ansys/pyaedt/pull/6869>`_

        * - Local test configuration cli
          - `#6880 <https://github.com/ansys/pyaedt/pull/6880>`_

        * - Enhance CLI output with colored messages for better visibility
          - `#6884 <https://github.com/ansys/pyaedt/pull/6884>`_

        * - Add panels command to manage PyAEDT panels in AEDT + tests
          - `#6886 <https://github.com/ansys/pyaedt/pull/6886>`_

        * - Make q23d tests independent
          - `#6894 <https://github.com/ansys/pyaedt/pull/6894>`_

        * - Show/hide traceback on extension raised exception
          - `#6909 <https://github.com/ansys/pyaedt/pull/6909>`_

        * - Record console setups into a python file
          - `#6914 <https://github.com/ansys/pyaedt/pull/6914>`_

        * - Allow hide plot with matplotlib
          - `#6918 <https://github.com/ansys/pyaedt/pull/6918>`_

        * - Allow FacePrimitive in assign_mass_flow_free_opening
          - `#6928 <https://github.com/ansys/pyaedt/pull/6928>`_

        * - Add compatibility with new grpc transport mechanism
          - `#6939 <https://github.com/ansys/pyaedt/pull/6939>`_


  .. tab-item:: Dependencies

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Update pytest requirement from <8.5,>=7.4.0 to >=7.4.0,<9.1
          - `#6925 <https://github.com/ansys/pyaedt/pull/6925>`_


  .. tab-item:: Fixed

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Improve Variable management in Circuit
          - `#6742 <https://github.com/ansys/pyaedt/pull/6742>`_

        * - #6920 handling port names with extra spaces at the end of the port names
          - `#6921 <https://github.com/ansys/pyaedt/pull/6921>`_

        * - Ibis buffer placement
          - `#6924 <https://github.com/ansys/pyaedt/pull/6924>`_

        * - IbisReader cache of models
          - `#6936 <https://github.com/ansys/pyaedt/pull/6936>`_

        * - Fix a bug in import_config from Circuit
          - `#6941 <https://github.com/ansys/pyaedt/pull/6941>`_

        * - Docstring improvement
          - `#6942 <https://github.com/ansys/pyaedt/pull/6942>`_

        * - Infinite loop when logging
          - `#6945 <https://github.com/ansys/pyaedt/pull/6945>`_

        * - Fixed version manager update
          - `#6946 <https://github.com/ansys/pyaedt/pull/6946>`_

        * - Added support to pages to gnd in import_config
          - `#6954 <https://github.com/ansys/pyaedt/pull/6954>`_


  .. tab-item:: Maintenance

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Make Independent 01 general tests
          - `#6891 <https://github.com/ansys/pyaedt/pull/6891>`_

        * - Update CHANGELOG for v0.22.2
          - `#6892 <https://github.com/ansys/pyaedt/pull/6892>`_

        * - Rework workflow to avoid testing
          - `#6897 <https://github.com/ansys/pyaedt/pull/6897>`_

        * - Make modeler tests independent
          - `#6902 <https://github.com/ansys/pyaedt/pull/6902>`_

        * - Fix uv setup in nightly tests
          - `#6926 <https://github.com/ansys/pyaedt/pull/6926>`_

        * - Extend manual workflow with EMIT and FS tests
          - `#6930 <https://github.com/ansys/pyaedt/pull/6930>`_


  .. tab-item:: Test

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Avoid skipping and disable plot
          - `#6889 <https://github.com/ansys/pyaedt/pull/6889>`_

        * - SBR+ tests independent
          - `#6903 <https://github.com/ansys/pyaedt/pull/6903>`_

        * - Independent mesh tests
          - `#6905 <https://github.com/ansys/pyaedt/pull/6905>`_

        * - Message manager tests independent
          - `#6911 <https://github.com/ansys/pyaedt/pull/6911>`_

        * - Independent Setup tests
          - `#6916 <https://github.com/ansys/pyaedt/pull/6916>`_

        * - Refactor test_15_ibis_reader to follow test guidelines
          - `#6917 <https://github.com/ansys/pyaedt/pull/6917>`_

        * - Independent circuit tests
          - `#6923 <https://github.com/ansys/pyaedt/pull/6923>`_

        * - Refactor already independent tests removing testclass
          - `#6933 <https://github.com/ansys/pyaedt/pull/6933>`_

        * - Refactor tests in \`\`test_13_LoadAEDTFile.py\`\` to make them independent
          - `#6935 <https://github.com/ansys/pyaedt/pull/6935>`_


`0.22.2 <https://github.com/ansys/pyaedt/releases/tag/v0.22.2>`_ - November 18, 2025
====================================================================================

.. tab-set::


  .. tab-item:: Dependencies

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Update plotly requirement from <6.4,>=6.0 to >=6.0,<6.5
          - `#6881 <https://github.com/ansys/pyaedt/pull/6881>`_


  .. tab-item:: Fixed

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Test_configure_layout.py
          - `#6809 <https://github.com/ansys/pyaedt/pull/6809>`_

        * - Fixed blue checkboxes issue
          - `#6836 <https://github.com/ansys/pyaedt/pull/6836>`_

        * - ServiceManager.start_service ignores configured AEDT path in PYAEDT_SERVER_AEDT_PATH env var
          - `#6867 <https://github.com/ansys/pyaedt/pull/6867>`_


  .. tab-item:: Maintenance

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Update CHANGELOG for v0.22.1
          - `#6876 <https://github.com/ansys/pyaedt/pull/6876>`_


  .. tab-item:: Test

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Refactor HFSS tests to be independent from each other
          - `#6873 <https://github.com/ansys/pyaedt/pull/6873>`_


`0.22.1 <https://github.com/ansys/pyaedt/releases/tag/v0.22.1>`_ - November 13, 2025
====================================================================================

.. tab-set::


  .. tab-item:: Added

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Add CLI using typer
          - `#6857 <https://github.com/ansys/pyaedt/pull/6857>`_

        * - Added multi-page support to Nexxim Circuit components
          - `#6863 <https://github.com/ansys/pyaedt/pull/6863>`_


  .. tab-item:: Dependencies

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Bump actions/download-artifact from 5.0.0 to 6.0.0
          - `#6843 <https://github.com/ansys/pyaedt/pull/6843>`_

        * - Bump actions/upload-artifact from 4.6.2 to 5.0.0
          - `#6845 <https://github.com/ansys/pyaedt/pull/6845>`_

        * - Update grpcio requirement from <1.76,>=1.50.0 to >=1.50.0,<1.77
          - `#6846 <https://github.com/ansys/pyaedt/pull/6846>`_


  .. tab-item:: Documentation

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Kernel converter import fix
          - `#6871 <https://github.com/ansys/pyaedt/pull/6871>`_


  .. tab-item:: Fixed

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Downgrade log message when error occurs in ansysedt session search loop
          - `#6853 <https://github.com/ansys/pyaedt/pull/6853>`_

        * - Remove static oDesktop string from add_pyaedt_to_aedt calls in installer script
          - `#6864 <https://github.com/ansys/pyaedt/pull/6864>`_

        * - Removed deprecation for design.close_desktop() method
          - `#6865 <https://github.com/ansys/pyaedt/pull/6865>`_


  .. tab-item:: Maintenance

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Update CHANGELOG for v0.22.0
          - `#6859 <https://github.com/ansys/pyaedt/pull/6859>`_

        * - Bump version 0.23.dev0
          - `#6860 <https://github.com/ansys/pyaedt/pull/6860>`_

        * - Leverage new vtk osmesa logic
          - `#6868 <https://github.com/ansys/pyaedt/pull/6868>`_


`0.22.0 <https://github.com/ansys/pyaedt/releases/tag/v0.22.0>`_ - November 05, 2025
====================================================================================

.. tab-set::


  .. tab-item:: Added

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Flux lines plot
          - `#6575 <https://github.com/ansys/pyaedt/pull/6575>`_

        * - Filter deprecated methods from public_dir
          - `#6791 <https://github.com/ansys/pyaedt/pull/6791>`_

        * - Add TB spectral report context
          - `#6808 <https://github.com/ansys/pyaedt/pull/6808>`_

        * - Add magick method to EdgePrimitive
          - `#6819 <https://github.com/ansys/pyaedt/pull/6819>`_

        * - Add oDesktop logging to installer and automation tab functions
          - `#6821 <https://github.com/ansys/pyaedt/pull/6821>`_

        * - Edit sources harmonic loss q3d
          - `#6826 <https://github.com/ansys/pyaedt/pull/6826>`_

        * - Add create EM target design + add tests
          - `#6838 <https://github.com/ansys/pyaedt/pull/6838>`_


  .. tab-item:: Dependencies

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Update pydantic requirement from <2.12,>=2.6.4 to >=2.6.4,<2.13
          - `#6783 <https://github.com/ansys/pyaedt/pull/6783>`_

        * - Bump ansys/actions from 10.1.4 to 10.1.5
          - `#6844 <https://github.com/ansys/pyaedt/pull/6844>`_


  .. tab-item:: Documentation

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Add information about coverage and local_config
          - `#6681 <https://github.com/ansys/pyaedt/pull/6681>`_

        * - Update \`\`CONTRIBUTORS.md\`\` with the latest contributors
          - `#6786 <https://github.com/ansys/pyaedt/pull/6786>`_, `#6820 <https://github.com/ansys/pyaedt/pull/6820>`_

        * - Fix typos in modeler user guide
          - `#6798 <https://github.com/ansys/pyaedt/pull/6798>`_


  .. tab-item:: Fixed

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Analyze_from_zero
          - `#6425 <https://github.com/ansys/pyaedt/pull/6425>`_

        * - EMIT Pyaedt fixes
          - `#6768 <https://github.com/ansys/pyaedt/pull/6768>`_

        * - Fixed panels in linux
          - `#6799 <https://github.com/ansys/pyaedt/pull/6799>`_

        * - Settings.aedt_version in desktop and design class fix
          - `#6802 <https://github.com/ansys/pyaedt/pull/6802>`_

        * - PyAEDT installer from AEDT
          - `#6803 <https://github.com/ansys/pyaedt/pull/6803>`_

        * - Allow Object3d to be used in create_current_source_from_objects
          - `#6804 <https://github.com/ansys/pyaedt/pull/6804>`_

        * - Small change to port naming when no names are provided to align with Circuit behaviour
          - `#6816 <https://github.com/ansys/pyaedt/pull/6816>`_

        * - Add error message if extension is started with an empty HFSS 3D Layout design
          - `#6822 <https://github.com/ansys/pyaedt/pull/6822>`_

        * - Bug in Transient Analysis which prevented to add Sweep Definition
          - `#6831 <https://github.com/ansys/pyaedt/pull/6831>`_

        * - Args native API create EM target design
          - `#6840 <https://github.com/ansys/pyaedt/pull/6840>`_

        * - Solved issue #6801, improved desktop.save_project()
          - `#6847 <https://github.com/ansys/pyaedt/pull/6847>`_

        * - Bug in Transient design which was creating a Freq Sweep in every transient analysis
          - `#6849 <https://github.com/ansys/pyaedt/pull/6849>`_

        * - Fix exception messaging
          - `#6850 <https://github.com/ansys/pyaedt/pull/6850>`_

        * - Export layout extension
          - `#6856 <https://github.com/ansys/pyaedt/pull/6856>`_


  .. tab-item:: Maintenance

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Update CHANGELOG for v0.21.2
          - `#6782 <https://github.com/ansys/pyaedt/pull/6782>`_

        * - Fix dependabot PR blocking job
          - `#6787 <https://github.com/ansys/pyaedt/pull/6787>`_

        * - Use flaky marker to avoid rerunning all tests
          - `#6789 <https://github.com/ansys/pyaedt/pull/6789>`_

        * - Add GitHub label for extension related changes
          - `#6814 <https://github.com/ansys/pyaedt/pull/6814>`_

        * - Disable flaky testing due to CI issues
          - `#6839 <https://github.com/ansys/pyaedt/pull/6839>`_

        * - Handle fpdf2 in CI and extend README
          - `#6841 <https://github.com/ansys/pyaedt/pull/6841>`_


  .. tab-item:: Miscellaneous

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Conftest refactoring and local_config cleaning
          - `#6727 <https://github.com/ansys/pyaedt/pull/6727>`_


  .. tab-item:: Test

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Extend flaky_linux test set
          - `#6793 <https://github.com/ansys/pyaedt/pull/6793>`_

        * - System tests for extension and version managers
          - `#6833 <https://github.com/ansys/pyaedt/pull/6833>`_

        * - Add settings for local testing
          - `#6834 <https://github.com/ansys/pyaedt/pull/6834>`_


`0.21.2 <https://github.com/ansys/pyaedt/releases/tag/v0.21.2>`_ - October 17, 2025
===================================================================================

.. tab-set::


  .. tab-item:: Fixed

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Update Report type according to Solution Type in CreateOutputVariable
          - `#6726 <https://github.com/ansys/pyaedt/pull/6726>`_

        * - Update extension directory path handling in add_script_to_menu function
          - `#6779 <https://github.com/ansys/pyaedt/pull/6779>`_


  .. tab-item:: Maintenance

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Update CHANGELOG for v0.21.1
          - `#6777 <https://github.com/ansys/pyaedt/pull/6777>`_


`0.21.1 <https://github.com/ansys/pyaedt/releases/tag/v0.21.1>`_ - October 16, 2025
===================================================================================

.. tab-set::


  .. tab-item:: Added

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Add dir as property
          - `#6716 <https://github.com/ansys/pyaedt/pull/6716>`_

        * - Project sheet
          - `#6757 <https://github.com/ansys/pyaedt/pull/6757>`_

        * - Update extension handling
          - `#6758 <https://github.com/ansys/pyaedt/pull/6758>`_

        * - Enhance custom extension dialog with display name and validation checks
          - `#6760 <https://github.com/ansys/pyaedt/pull/6760>`_


  .. tab-item:: Dependencies

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Bump peter-evans/create-or-update-comment from 4.0.0 to 5.0.0
          - `#6753 <https://github.com/ansys/pyaedt/pull/6753>`_


  .. tab-item:: Documentation

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Update \`\`CONTRIBUTORS.md\`\` with the latest contributors
          - `#6755 <https://github.com/ansys/pyaedt/pull/6755>`_

        * - Fix doc wheelhouse Installation.rst
          - `#6765 <https://github.com/ansys/pyaedt/pull/6765>`_

        * - Update troubleshooting guide with extension troubleshooting
          - `#6771 <https://github.com/ansys/pyaedt/pull/6771>`_


  .. tab-item:: Fixed

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - F-string usage for IronPython compatibility
          - `#6748 <https://github.com/ansys/pyaedt/pull/6748>`_

        * - Design type check and update points cloud extension call
          - `#6750 <https://github.com/ansys/pyaedt/pull/6750>`_

        * - Added additional check to is_solved for circuit analysis
          - `#6759 <https://github.com/ansys/pyaedt/pull/6759>`_

        * - Fixed the issue of comp name same as model name in ibis file which caused issue in mapping
          - `#6761 <https://github.com/ansys/pyaedt/pull/6761>`_

        * - GeometryModeler __getitem__ for AEDT 24R2
          - `#6762 <https://github.com/ansys/pyaedt/pull/6762>`_

        * - _import_cad
          - `#6764 <https://github.com/ansys/pyaedt/pull/6764>`_

        * - Add platform-specific console termination handling in console_setup.py
          - `#6766 <https://github.com/ansys/pyaedt/pull/6766>`_


  .. tab-item:: Maintenance

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Add \`\`ansys/actions/check-actions-security\`\` action and related fixes
          - `#6743 <https://github.com/ansys/pyaedt/pull/6743>`_

        * - Update CHANGELOG for v0.21.0
          - `#6746 <https://github.com/ansys/pyaedt/pull/6746>`_

        * - Bump 0.22.dev0
          - `#6747 <https://github.com/ansys/pyaedt/pull/6747>`_


`0.21.0 <https://github.com/ansys/pyaedt/releases/tag/v0.21.0>`_ - October 09, 2025
===================================================================================

.. tab-set::


  .. tab-item:: Added

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Add background update check for PyAEDT with user notification
          - `#6739 <https://github.com/ansys/pyaedt/pull/6739>`_


  .. tab-item:: Dependencies

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Bump ansys/actions from 10.1.2 to 10.1.4
          - `#6735 <https://github.com/ansys/pyaedt/pull/6735>`_


  .. tab-item:: Fixed

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Fix a bug in TouchstoneData class that occurs when the port names are not correctly parsed.
          - `#6715 <https://github.com/ansys/pyaedt/pull/6715>`_

        * - Removed duplicated numbers.py
          - `#6721 <https://github.com/ansys/pyaedt/pull/6721>`_

        * - Fix issue 6719 get_string_version
          - `#6722 <https://github.com/ansys/pyaedt/pull/6722>`_

        * - Update some emit params
          - `#6728 <https://github.com/ansys/pyaedt/pull/6728>`_

        * - Fixed generated jsons test issue
          - `#6729 <https://github.com/ansys/pyaedt/pull/6729>`_

        * - Enhance package installation process with fallback to pip if uv fails
          - `#6730 <https://github.com/ansys/pyaedt/pull/6730>`_

        * - Version manager pip fallback
          - `#6732 <https://github.com/ansys/pyaedt/pull/6732>`_

        * - Enable to import the lib again from MacOS
          - `#6738 <https://github.com/ansys/pyaedt/pull/6738>`_

        * - Fixed pedb bug
          - `#6741 <https://github.com/ansys/pyaedt/pull/6741>`_


  .. tab-item:: Maintenance

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Update CHANGELOG for v0.20.1
          - `#6714 <https://github.com/ansys/pyaedt/pull/6714>`_


  .. tab-item:: Miscellaneous

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Solution Data
          - `#6706 <https://github.com/ansys/pyaedt/pull/6706>`_


`0.20.1 <https://github.com/ansys/pyaedt/releases/tag/v0.20.1>`_ - October 01, 2025
===================================================================================

.. tab-set::


  .. tab-item:: Added

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Panels update automatically after update
          - `#6690 <https://github.com/ansys/pyaedt/pull/6690>`_


  .. tab-item:: Dependencies

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Bump ansys/actions from 10.1.1 to 10.1.2
          - `#6693 <https://github.com/ansys/pyaedt/pull/6693>`_

        * - Update grpcio requirement from <1.75,>=1.50.0 to >=1.50.0,<1.76
          - `#6694 <https://github.com/ansys/pyaedt/pull/6694>`_


  .. tab-item:: Documentation

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Add documentation for the pyd folder settings
          - `#6689 <https://github.com/ansys/pyaedt/pull/6689>`_

        * - Update \`\`CONTRIBUTORS.md\`\` with the latest contributors
          - `#6697 <https://github.com/ansys/pyaedt/pull/6697>`_


  .. tab-item:: Fixed

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Increased width to fit elements
          - `#6691 <https://github.com/ansys/pyaedt/pull/6691>`_

        * - Add -- to uv to pass options to pip
          - `#6696 <https://github.com/ansys/pyaedt/pull/6696>`_

        * - Added point cloud generator extension to Maxwell 2D
          - `#6699 <https://github.com/ansys/pyaedt/pull/6699>`_

        * - Ibis import of models when multiple component have same name
          - `#6705 <https://github.com/ansys/pyaedt/pull/6705>`_


  .. tab-item:: Maintenance

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Update CHANGELOG for v0.20.0
          - `#6683 <https://github.com/ansys/pyaedt/pull/6683>`_

        * - Fix nightly doc build (temporary)
          - `#6684 <https://github.com/ansys/pyaedt/pull/6684>`_

        * - Remove caching from wheelhouse
          - `#6685 <https://github.com/ansys/pyaedt/pull/6685>`_

        * - Bump v0.21.dev0
          - `#6686 <https://github.com/ansys/pyaedt/pull/6686>`_

        * - Remove ansys processes on self-hosted
          - `#6687 <https://github.com/ansys/pyaedt/pull/6687>`_

        * - Improve pyaedt installer script
          - `#6702 <https://github.com/ansys/pyaedt/pull/6702>`_


  .. tab-item:: Miscellaneous

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Nastran import refactoring
          - `#6236 <https://github.com/ansys/pyaedt/pull/6236>`_


`0.20.0 <https://github.com/ansys/pyaedt/releases/tag/v0.20.0>`_ - September 26, 2025
=====================================================================================

.. tab-set::


  .. tab-item:: Added

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Update create_setup method
          - `#6279 <https://github.com/ansys/pyaedt/pull/6279>`_

        * - Install pyaedt via uv
          - `#6338 <https://github.com/ansys/pyaedt/pull/6338>`_

        * - 6290 add profile class
          - `#6478 <https://github.com/ansys/pyaedt/pull/6478>`_

        * - Allow pass AEDT installation directory
          - `#6494 <https://github.com/ansys/pyaedt/pull/6494>`_

        * - Add Profile class
          - `#6593 <https://github.com/ansys/pyaedt/pull/6593>`_

        * - Added test iframe to the docs
          - `#6618 <https://github.com/ansys/pyaedt/pull/6618>`_

        * - Add emit_schematic and emitter_node classes
          - `#6639 <https://github.com/ansys/pyaedt/pull/6639>`_

        * - 6620 bug located in export image
          - `#6641 <https://github.com/ansys/pyaedt/pull/6641>`_

        * - Delete motion setup
          - `#6652 <https://github.com/ansys/pyaedt/pull/6652>`_

        * - Version-manager-uv-support
          - `#6655 <https://github.com/ansys/pyaedt/pull/6655>`_

        * - Display-all-logs-extension-manager
          - `#6661 <https://github.com/ansys/pyaedt/pull/6661>`_


  .. tab-item:: Dependencies

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Bump pyvista from <0.46 to <0.47
          - `#6602 <https://github.com/ansys/pyaedt/pull/6602>`_

        * - Bump actions/checkout from 4.2.2 to 5.0.0
          - `#6613 <https://github.com/ansys/pyaedt/pull/6613>`_

        * - Bump ansys/actions from 10.0.15 to 10.0.20
          - `#6614 <https://github.com/ansys/pyaedt/pull/6614>`_

        * - Bump actions/setup-python from 5.6.0 to 6.0.0
          - `#6642 <https://github.com/ansys/pyaedt/pull/6642>`_

        * - Bump actions/labeler from 5.0.0 to 6.0.1
          - `#6643 <https://github.com/ansys/pyaedt/pull/6643>`_

        * - Bump codecov/codecov-action from 5.4.3 to 5.5.1
          - `#6644 <https://github.com/ansys/pyaedt/pull/6644>`_

        * - Bump pypa/gh-action-pypi-publish from 1.12.4 to 1.13.0
          - `#6645 <https://github.com/ansys/pyaedt/pull/6645>`_

        * - Bump ansys/actions from 10.0.20 to 10.1.1
          - `#6668 <https://github.com/ansys/pyaedt/pull/6668>`_

        * - Update pytest-cov requirement from <6.3,>=4.0.0 to >=4.0.0,<7.1
          - `#6669 <https://github.com/ansys/pyaedt/pull/6669>`_

        * - Update cffi requirement from <1.18,>=1.16.0 to >=1.16.0,<2.1
          - `#6670 <https://github.com/ansys/pyaedt/pull/6670>`_


  .. tab-item:: Documentation

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Fix typo in env variable
          - `#6626 <https://github.com/ansys/pyaedt/pull/6626>`_

        * - Added via design video iframe
          - `#6634 <https://github.com/ansys/pyaedt/pull/6634>`_

        * - Fix doc link
          - `#6640 <https://github.com/ansys/pyaedt/pull/6640>`_

        * - Fix is_dielectric docstring
          - `#6677 <https://github.com/ansys/pyaedt/pull/6677>`_


  .. tab-item:: Fixed

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - MATLAB script amp2db.m
          - `#6559 <https://github.com/ansys/pyaedt/pull/6559>`_

        * - Aligned ports to the same plane
          - `#6605 <https://github.com/ansys/pyaedt/pull/6605>`_

        * - Fixed configurations.py for circuit import when no port_names is passed
          - `#6610 <https://github.com/ansys/pyaedt/pull/6610>`_

        * - Some minor updates to PyAedt
          - `#6621 <https://github.com/ansys/pyaedt/pull/6621>`_

        * - Improve analyze method
          - `#6624 <https://github.com/ansys/pyaedt/pull/6624>`_

        * - Page connector
          - `#6636 <https://github.com/ansys/pyaedt/pull/6636>`_

        * - Moved fpdf2 and rpyc in optional dependencies
          - `#6647 <https://github.com/ansys/pyaedt/pull/6647>`_

        * - Fixed bug in variations which prevented eye diagram plot
          - `#6653 <https://github.com/ansys/pyaedt/pull/6653>`_

        * - Fixes and improvements in edit_sources() for q3d
          - `#6660 <https://github.com/ansys/pyaedt/pull/6660>`_

        * - Fix an issue with psutil on machine with multiple users running aedt
          - `#6665 <https://github.com/ansys/pyaedt/pull/6665>`_

        * - Fixed theme switching bug
          - `#6674 <https://github.com/ansys/pyaedt/pull/6674>`_


  .. tab-item:: Maintenance

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Make EMIT tests independent
          - `#6546 <https://github.com/ansys/pyaedt/pull/6546>`_

        * - Update CHANGELOG for v0.19.0
          - `#6607 <https://github.com/ansys/pyaedt/pull/6607>`_

        * - Update v0.20.dev0
          - `#6608 <https://github.com/ansys/pyaedt/pull/6608>`_

        * - Improve visualization failure handling
          - `#6617 <https://github.com/ansys/pyaedt/pull/6617>`_

        * - Improve Touchstone parser test
          - `#6629 <https://github.com/ansys/pyaedt/pull/6629>`_

        * - Temporary fix doc-build
          - `#6672 <https://github.com/ansys/pyaedt/pull/6672>`_


  .. tab-item:: Miscellaneous

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Migrate kernel converter extension
          - `#6536 <https://github.com/ansys/pyaedt/pull/6536>`_

        * - Optimize field plot test
          - `#6597 <https://github.com/ansys/pyaedt/pull/6597>`_

        * - Migrate convert to circuit extension
          - `#6619 <https://github.com/ansys/pyaedt/pull/6619>`_

        * - Add terminal support
          - `#6622 <https://github.com/ansys/pyaedt/pull/6622>`_

        * - Migrate maxwell extension fields distribution
          - `#6625 <https://github.com/ansys/pyaedt/pull/6625>`_

        * - Migrate via clustering extension
          - `#6627 <https://github.com/ansys/pyaedt/pull/6627>`_

        * - Migrate post layout design toolkit
          - `#6638 <https://github.com/ansys/pyaedt/pull/6638>`_

        * - Move project section applications
          - `#6666 <https://github.com/ansys/pyaedt/pull/6666>`_

        * - Separate methods for releasing the desktop and closing the AEDT application
          - `#6667 <https://github.com/ansys/pyaedt/pull/6667>`_


  .. tab-item:: Test

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Added missing microvia test
          - `#6649 <https://github.com/ansys/pyaedt/pull/6649>`_


`0.19.0 <https://github.com/ansys/pyaedt/releases/tag/v0.19.0>`_ - September 04, 2025
=====================================================================================

.. tab-set::


  .. tab-item:: Added

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - New extension manager
          - `#6406 <https://github.com/ansys/pyaedt/pull/6406>`_

        * - Automatic release desktop
          - `#6557 <https://github.com/ansys/pyaedt/pull/6557>`_

        * - Support pin reordering in config files
          - `#6561 <https://github.com/ansys/pyaedt/pull/6561>`_

        * - Extension MCAD assembly
          - `#6581 <https://github.com/ansys/pyaedt/pull/6581>`_

        * - Added offset to page port creation during connect_to_component.
          - `#6599 <https://github.com/ansys/pyaedt/pull/6599>`_


  .. tab-item:: Dependencies

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Bump ansys/actions from 10.0.13 to 10.0.14
          - `#6504 <https://github.com/ansys/pyaedt/pull/6504>`_

        * - Bump actions/download-artifact from 4.3.0 to 5.0.0
          - `#6542 <https://github.com/ansys/pyaedt/pull/6542>`_

        * - Bump actions/checkout from 4.2.2 to 5.0.0
          - `#6565 <https://github.com/ansys/pyaedt/pull/6565>`_

        * - Update ansys-sphinx-theme range from <1.6 to <1.7
          - `#6583 <https://github.com/ansys/pyaedt/pull/6583>`_

        * - Bump codecov/codecov-action from 5.4.3 to 5.5.0
          - `#6588 <https://github.com/ansys/pyaedt/pull/6588>`_

        * - Update plotly requirement from <6.3,>=6.0 to >=6.0,<6.4
          - `#6590 <https://github.com/ansys/pyaedt/pull/6590>`_

        * - Bump ansys/actions into v10.0.15
          - `#6592 <https://github.com/ansys/pyaedt/pull/6592>`_


  .. tab-item:: Documentation

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Improving Maxwell circuit documentation
          - `#6521 <https://github.com/ansys/pyaedt/pull/6521>`_

        * - Update ``html_context`` with PyAnsys tags
          - `#6579 <https://github.com/ansys/pyaedt/pull/6579>`_


  .. tab-item:: Fixed

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Observe specified output path for saving extension results (and minor improvements)
          - `#6459 <https://github.com/ansys/pyaedt/pull/6459>`_

        * - Fixed issue in schematic components dictionary.
          - `#6473 <https://github.com/ansys/pyaedt/pull/6473>`_

        * - Join load thread before opening project
          - `#6513 <https://github.com/ansys/pyaedt/pull/6513>`_

        * - Maxwell solution type name compatibility
          - `#6514 <https://github.com/ansys/pyaedt/pull/6514>`_

        * - Save project after recovering archive
          - `#6553 <https://github.com/ansys/pyaedt/pull/6553>`_

        * - Configure layout
          - `#6560 <https://github.com/ansys/pyaedt/pull/6560>`_

        * - Issue with circuit extensions
          - `#6563 <https://github.com/ansys/pyaedt/pull/6563>`_

        * - Move test_via_design_examples_success to unit tests
          - `#6571 <https://github.com/ansys/pyaedt/pull/6571>`_

        * - 3dlayout component coordinate
          - `#6574 <https://github.com/ansys/pyaedt/pull/6574>`_

        * - Configure layout test
          - `#6577 <https://github.com/ansys/pyaedt/pull/6577>`_

        * - Setting right default TDR options
          - `#6578 <https://github.com/ansys/pyaedt/pull/6578>`_

        * - Fix problem with extension manager hanging on some extensions
          - `#6585 <https://github.com/ansys/pyaedt/pull/6585>`_

        * - Add context em fields q3d/q2d
          - `#6586 <https://github.com/ansys/pyaedt/pull/6586>`_

        * - Via design extension
          - `#6598 <https://github.com/ansys/pyaedt/pull/6598>`_

        * - Circuit config fixes
          - `#6600 <https://github.com/ansys/pyaedt/pull/6600>`_


  .. tab-item:: Maintenance

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Update CHANGELOG for v0.18.1
          - `#6503 <https://github.com/ansys/pyaedt/pull/6503>`_

        * - Enforce ``ruff`` pydocstyle D rules with available autofixes
          - `#6520 <https://github.com/ansys/pyaedt/pull/6520>`_

        * - Add jupyter backend for pyvista plot
          - `#6564 <https://github.com/ansys/pyaedt/pull/6564>`_

        * - Enforce simple ``ruff`` "flake8-todos" TD rules
          - `#6570 <https://github.com/ansys/pyaedt/pull/6570>`_


  .. tab-item:: Miscellaneous

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Migrate choke designer extension
          - `#6364 <https://github.com/ansys/pyaedt/pull/6364>`_

        * - 6451 migrate export layout extension
          - `#6455 <https://github.com/ansys/pyaedt/pull/6455>`_

        * - 6507 migrate parametrize edb extension
          - `#6510 <https://github.com/ansys/pyaedt/pull/6510>`_

        * - 6511 migrate push excitation from file
          - `#6515 <https://github.com/ansys/pyaedt/pull/6515>`_

        * - 6516 migrate push excitation from file hfss3d
          - `#6518 <https://github.com/ansys/pyaedt/pull/6518>`_

        * - 6530 migrate import nastran extension
          - `#6537 <https://github.com/ansys/pyaedt/pull/6537>`_

        * - 6529 migrate create report extension
          - `#6545 <https://github.com/ansys/pyaedt/pull/6545>`_

        * - Extension Configure Layout
          - `#6552 <https://github.com/ansys/pyaedt/pull/6552>`_

        * - Configure layout
          - `#6567 <https://github.com/ansys/pyaedt/pull/6567>`_

        * - Insert layout component
          - `#6580 <https://github.com/ansys/pyaedt/pull/6580>`_

        * - Enhancement mcad assembly
          - `#6591 <https://github.com/ansys/pyaedt/pull/6591>`_

        * - Use use small snp for test
          - `#6596 <https://github.com/ansys/pyaedt/pull/6596>`_


`0.18.1 <https://github.com/ansys/pyaedt/releases/tag/v0.18.1>`_ - August 08, 2025
==================================================================================

.. tab-set::


  .. tab-item:: Added

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Support new emitcom api for 25r2, add node classes for all emit node types
          - `#6068 <https://github.com/ansys/pyaedt/pull/6068>`_

        * - Add submit job class
          - `#6331 <https://github.com/ansys/pyaedt/pull/6331>`_

        * - Circuit configuration extension refactoring
          - `#6417 <https://github.com/ansys/pyaedt/pull/6417>`_

        * - Em fields in q3d
          - `#6421 <https://github.com/ansys/pyaedt/pull/6421>`_

        * - Add vector fields names in extension
          - `#6423 <https://github.com/ansys/pyaedt/pull/6423>`_

        * - Add  create ports by nets function
          - `#6428 <https://github.com/ansys/pyaedt/pull/6428>`_

        * - Add options to debug unit tests
          - `#6479 <https://github.com/ansys/pyaedt/pull/6479>`_


  .. tab-item:: Dependencies

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Update scikit-rf requirement from <1.8,>=0.30.0 to >=0.30.0,<1.9
          - `#6437 <https://github.com/ansys/pyaedt/pull/6437>`_

        * - Update ansys-sphinx-theme requirement from <1.5,>=1.0.0 to >=1.0.0,<1.6
          - `#6438 <https://github.com/ansys/pyaedt/pull/6438>`_

        * - Update vtk requirement from <9.4,>=9.0 to >=9.0,<9.6
          - `#6439 <https://github.com/ansys/pyaedt/pull/6439>`_

        * - Bump ansys/actions from 10.0.12 to 10.0.13
          - `#6469 <https://github.com/ansys/pyaedt/pull/6469>`_

        * - Update grpcio requirement from <1.74,>=1.50.0 to >=1.50.0,<1.75
          - `#6487 <https://github.com/ansys/pyaedt/pull/6487>`_


  .. tab-item:: Documentation

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Fix monitor documentation
          - `#6457 <https://github.com/ansys/pyaedt/pull/6457>`_

        * - Documentation improvement of create_report method
          - `#6468 <https://github.com/ansys/pyaedt/pull/6468>`_

        * - Improving primitives maxwell circuit documentation
          - `#6489 <https://github.com/ansys/pyaedt/pull/6489>`_


  .. tab-item:: Fixed

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Save project before analyze
          - `#6432 <https://github.com/ansys/pyaedt/pull/6432>`_

        * - Import cad with none value in control file
          - `#6436 <https://github.com/ansys/pyaedt/pull/6436>`_

        * - Fix a typo error which was preventing optislang setup to be populated.
          - `#6448 <https://github.com/ansys/pyaedt/pull/6448>`_

        * - Use regex to check installed ansysem versions
          - `#6453 <https://github.com/ansys/pyaedt/pull/6453>`_

        * - Fix indentation when loading emit revision
          - `#6454 <https://github.com/ansys/pyaedt/pull/6454>`_

        * - Edb import
          - `#6458 <https://github.com/ansys/pyaedt/pull/6458>`_

        * - Fix issue in method to create tdr analysis which caused failure when more than 1 input is present
          - `#6460 <https://github.com/ansys/pyaedt/pull/6460>`_

        * - Fixed issue in export_results for q3d
          - `#6467 <https://github.com/ansys/pyaedt/pull/6467>`_

        * - Icepak boundary update is missing
          - `#6483 <https://github.com/ansys/pyaedt/pull/6483>`_

        * - Export model obj usage of relative path
          - `#6486 <https://github.com/ansys/pyaedt/pull/6486>`_

        * - Get evalauted value with correct unit scale
          - `#6492 <https://github.com/ansys/pyaedt/pull/6492>`_


  .. tab-item:: Maintenance

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Update changelog for v0.18.0
          - `#6429 <https://github.com/ansys/pyaedt/pull/6429>`_

        * - Update 0.19.0dev0
          - `#6431 <https://github.com/ansys/pyaedt/pull/6431>`_

        * - Bump aedt version into 2025.2
          - `#6477 <https://github.com/ansys/pyaedt/pull/6477>`_


  .. tab-item:: Miscellaneous

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Submit job class
          - `#6349 <https://github.com/ansys/pyaedt/pull/6349>`_

        * - Pathlib in multiple files
          - `#6367 <https://github.com/ansys/pyaedt/pull/6367>`_

        * - 6375 migrate shielding effectiveness extension
          - `#6379 <https://github.com/ansys/pyaedt/pull/6379>`_

        * - 6380 migrate import schematic extension
          - `#6389 <https://github.com/ansys/pyaedt/pull/6389>`_

        * - 6390 migrate export to 3d extension
          - `#6391 <https://github.com/ansys/pyaedt/pull/6391>`_

        * - Scheduler logic
          - `#6398 <https://github.com/ansys/pyaedt/pull/6398>`_, `#6399 <https://github.com/ansys/pyaedt/pull/6399>`_

        * - Enforce design check in extensions
          - `#6433 <https://github.com/ansys/pyaedt/pull/6433>`_

        * - Implement Arbitrary Wave Port extension with new format and tests
          - `#6498 <https://github.com/ansys/pyaedt/pull/6498>`_


  .. tab-item:: Test

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Temporary skip test in linux 2025r2
          - `#6456 <https://github.com/ansys/pyaedt/pull/6456>`_


`0.18.0 <https://github.com/ansys/pyaedt/releases/tag/v0.18.0>`_ - July 17, 2025
================================================================================

.. tab-set::


  .. tab-item:: Added

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Added method reduce to the TouchstoneData class
          - `#6191 <https://github.com/ansys/pyaedt/pull/6191>`_

        * - Add function to emit to list all component types
          - `#6210 <https://github.com/ansys/pyaedt/pull/6210>`_

        * - Toggle net type in q3d
          - `#6237 <https://github.com/ansys/pyaedt/pull/6237>`_

        * - Assign wave port in driven terminal
          - `#6358 <https://github.com/ansys/pyaedt/pull/6358>`_

        * - Control order connection between coil terminals in maxwell3d transientaphiformulation
          - `#6360 <https://github.com/ansys/pyaedt/pull/6360>`_

        * - Spisim ucie
          - `#6373 <https://github.com/ansys/pyaedt/pull/6373>`_

        * - Added a new class to customize page ports and added 2 new properties
          - `#6374 <https://github.com/ansys/pyaedt/pull/6374>`_

        * - Add new method to convert far field data to ffd
          - `#6392 <https://github.com/ansys/pyaedt/pull/6392>`_


  .. tab-item:: Dependencies

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - bump codecov/codecov-action from 5.4.2 to 5.4.3
          - `#6166 <https://github.com/ansys/pyaedt/pull/6166>`_

        * - bump ansys/actions from 9.0.12 to 9.0.13
          - `#6217 <https://github.com/ansys/pyaedt/pull/6217>`_

        * - Update pytest-cov requirement from <6.2,>=4.0.0 to >=4.0.0,<6.3
          - `#6292 <https://github.com/ansys/pyaedt/pull/6292>`_

        * - Update plotly requirement from <6.2,>=6.0 to >=6.0,<6.3
          - `#6356 <https://github.com/ansys/pyaedt/pull/6356>`_

        * - Update pytest-xdist requirement from <3.8,>=3.5.0 to >=3.5.0,<3.9
          - `#6393 <https://github.com/ansys/pyaedt/pull/6393>`_


  .. tab-item:: Documentation

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Improving documentation of maxwell class
          - `#6150 <https://github.com/ansys/pyaedt/pull/6150>`_

        * - Update ``CONTRIBUTORS.md`` with the latest contributors
          - `#6218 <https://github.com/ansys/pyaedt/pull/6218>`_

        * - Fix docstrings to comply with numpydoc style.
          - `#6231 <https://github.com/ansys/pyaedt/pull/6231>`_

        * - Update ``contributors.md`` with the latest contributors
          - `#6330 <https://github.com/ansys/pyaedt/pull/6330>`_, `#6394 <https://github.com/ansys/pyaedt/pull/6394>`_

        * - Fix extension contribution code snippets
          - `#6384 <https://github.com/ansys/pyaedt/pull/6384>`_


  .. tab-item:: Fixed

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - fix a bug in the reduce method
          - `#6204 <https://github.com/ansys/pyaedt/pull/6204>`_

        * - Improve circuit speed
          - `#6206 <https://github.com/ansys/pyaedt/pull/6206>`_

        * - LSF submission string error 6182
          - `#6208 <https://github.com/ansys/pyaedt/pull/6208>`_

        * - RefDes is a property not present in all components.
          - `#6209 <https://github.com/ansys/pyaedt/pull/6209>`_

        * - Version manager install from wheelhouse
          - `#6216 <https://github.com/ansys/pyaedt/pull/6216>`_

        * - edit_external_circuit move lists
          - `#6223 <https://github.com/ansys/pyaedt/pull/6223>`_

        * - Fixed the way to retrieve non_graphical variable
          - `#6351 <https://github.com/ansys/pyaedt/pull/6351>`_

        * - Exposed file format in plot_animated_field function
          - `#6353 <https://github.com/ansys/pyaedt/pull/6353>`_

        * - Handle zero-valued expression variables properly.
          - `#6376 <https://github.com/ansys/pyaedt/pull/6376>`_

        * - Symbolstyle return value
          - `#6378 <https://github.com/ansys/pyaedt/pull/6378>`_

        * - The method export_model_obj when a full path to an obj is passed.
          - `#6382 <https://github.com/ansys/pyaedt/pull/6382>`_

        * - Refactoring of component_array creation
          - `#6383 <https://github.com/ansys/pyaedt/pull/6383>`_

        * - Support for maxwell transient aphi solver renaming in 2025r2
          - `#6414 <https://github.com/ansys/pyaedt/pull/6414>`_

        * - Subprocess call doesn't accept check
          - `#6418 <https://github.com/ansys/pyaedt/pull/6418>`_


  .. tab-item:: Maintenance

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - 2025.2 compatibility
          - `#6152 <https://github.com/ansys/pyaedt/pull/6152>`_

        * - update CHANGELOG for v0.17.0
          - `#6192 <https://github.com/ansys/pyaedt/pull/6192>`_

        * - Update 0.18.dev0
          - `#6195 <https://github.com/ansys/pyaedt/pull/6195>`_

        * - Improve test efficiency
          - `#6196 <https://github.com/ansys/pyaedt/pull/6196>`_

        * - Do not check AEDT/EDB binary files with Ruff
          - `#6198 <https://github.com/ansys/pyaedt/pull/6198>`_

        * - Bump ansys actions to v9.0.12
          - `#6201 <https://github.com/ansys/pyaedt/pull/6201>`_

        * - Enforce ``ruff`` pycodestyle e rules
          - `#6203 <https://github.com/ansys/pyaedt/pull/6203>`_

        * - Update labeler permissions
          - `#6232 <https://github.com/ansys/pyaedt/pull/6232>`_

        * - Bump ansys/actions into v10.0.4
          - `#6233 <https://github.com/ansys/pyaedt/pull/6233>`_

        * - Update changelog for v0.17.5
          - `#6341 <https://github.com/ansys/pyaedt/pull/6341>`_

        * - Add deepwiki badge in readme.md
          - `#6345 <https://github.com/ansys/pyaedt/pull/6345>`_

        * - Fix visualization random failure
          - `#6346 <https://github.com/ansys/pyaedt/pull/6346>`_

        * - Update minimum python version
          - `#6352 <https://github.com/ansys/pyaedt/pull/6352>`_

        * - Add dependency check on all target
          - `#6363 <https://github.com/ansys/pyaedt/pull/6363>`_

        * - Temporary fix for vtk-osmesa
          - `#6407 <https://github.com/ansys/pyaedt/pull/6407>`_

        * - Rename numbers.py into numbers_utils.py
          - `#6412 <https://github.com/ansys/pyaedt/pull/6412>`_


  .. tab-item:: Miscellaneous

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - test_12_1_post processing
          - `#6200 <https://github.com/ansys/pyaedt/pull/6200>`_

        * - Improve primitives connect
          - `#6220 <https://github.com/ansys/pyaedt/pull/6220>`_

        * - Import nastran extension and tests
          - `#6227 <https://github.com/ansys/pyaedt/pull/6227>`_

        * - Cutout extension
          - `#6321 <https://github.com/ansys/pyaedt/pull/6321>`_

        * - Configure layout rlc on cap
          - `#6342 <https://github.com/ansys/pyaedt/pull/6342>`_

        * - Use enum instead of custom class
          - `#6354 <https://github.com/ansys/pyaedt/pull/6354>`_

        * - Point cloud extension and tests
          - `#6372 <https://github.com/ansys/pyaedt/pull/6372>`_

        * - Power map from csv extension
          - `#6388 <https://github.com/ansys/pyaedt/pull/6388>`_


`0.17.5 <https://github.com/ansys/pyaedt/releases/tag/v0.17.5>`_ - June 30, 2025
================================================================================

.. tab-set::


  .. tab-item:: Added

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Create coil extension
          - `#6276 <https://github.com/ansys/pyaedt/pull/6276>`_

        * - Update create_setup method
          - `#6279 <https://github.com/ansys/pyaedt/pull/6279>`_


  .. tab-item:: Dependencies

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Bump ansys/actions from 10.0.11 to 10.0.12
          - `#6325 <https://github.com/ansys/pyaedt/pull/6325>`_

        * - Update pandas requirement from <2.3,>=1.1.0 to >=1.1.0,<2.4
          - `#6326 <https://github.com/ansys/pyaedt/pull/6326>`_


  .. tab-item:: Documentation

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Add guide line on how to develop an extension
          - `#6303 <https://github.com/ansys/pyaedt/pull/6303>`_

        * - Add space between badges.
          - `#6305 <https://github.com/ansys/pyaedt/pull/6305>`_

        * - Add direct link to troubleshooting in the aedt panel installation
          - `#6320 <https://github.com/ansys/pyaedt/pull/6320>`_

        * - Fix ci cd badge in readme
          - `#6334 <https://github.com/ansys/pyaedt/pull/6334>`_


  .. tab-item:: Fixed

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - The new_session was not properly populated into desktop __new__ class
          - `#6298 <https://github.com/ansys/pyaedt/pull/6298>`_

        * - Extension's unwanted desktop opening
          - `#6304 <https://github.com/ansys/pyaedt/pull/6304>`_

        * - Notify vtk for changes in the animation loop
          - `#6310 <https://github.com/ansys/pyaedt/pull/6310>`_

        * - Lsf-job-submission-failure
          - `#6318 <https://github.com/ansys/pyaedt/pull/6318>`_

        * - Dotnet use runtime spec
          - `#6324 <https://github.com/ansys/pyaedt/pull/6324>`_

        * - Skip move on circuit if it is running on linux in non-graphical mode
          - `#6332 <https://github.com/ansys/pyaedt/pull/6332>`_


  .. tab-item:: Maintenance

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Enforce ``ruff`` pyflakes f rules
          - `#6239 <https://github.com/ansys/pyaedt/pull/6239>`_

        * - Update changelog for v0.17.4
          - `#6306 <https://github.com/ansys/pyaedt/pull/6306>`_

        * - Skip not stable emit tests
          - `#6312 <https://github.com/ansys/pyaedt/pull/6312>`_

        * - Add cooldown for github actions
          - `#6327 <https://github.com/ansys/pyaedt/pull/6327>`_


  .. tab-item:: Miscellaneous

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Refactored settings.py to use pathlib
          - `#6291 <https://github.com/ansys/pyaedt/pull/6291>`_

        * - Configure layout
          - `#6328 <https://github.com/ansys/pyaedt/pull/6328>`_


`0.17.4 <https://github.com/ansys/pyaedt/releases/tag/v0.17.4>`_ - June 24, 2025
================================================================================

.. tab-set::


  .. tab-item:: Dependencies

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Update grpcio requirement from <1.73,>=1.50.0 to >=1.50.0,<1.74
          - `#6293 <https://github.com/ansys/pyaedt/pull/6293>`_


  .. tab-item:: Documentation

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Update ``contributors.md`` with the latest contributors
          - `#6295 <https://github.com/ansys/pyaedt/pull/6295>`_

        * - Fix url link after changes
          - `#6302 <https://github.com/ansys/pyaedt/pull/6302>`_


  .. tab-item:: Fixed

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Parametrics fix in add_from_file for maxwell
          - `#6299 <https://github.com/ansys/pyaedt/pull/6299>`_


  .. tab-item:: Maintenance

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Update changelog for v0.17.3
          - `#6297 <https://github.com/ansys/pyaedt/pull/6297>`_


`0.17.3 <https://github.com/ansys/pyaedt/releases/tag/v0.17.3>`_ - June 23, 2025
================================================================================

.. tab-set::


  .. tab-item:: Added

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Via design extension
          - `#6222 <https://github.com/ansys/pyaedt/pull/6222>`_

        * - Configure layout
          - `#6235 <https://github.com/ansys/pyaedt/pull/6235>`_

        * - New version of point_in_polygon for higher performances
          - `#6283 <https://github.com/ansys/pyaedt/pull/6283>`_


  .. tab-item:: Dependencies

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Update grpcio requirement from <1.71,>=1.50.0 to >=1.50.0,<1.73
          - `#6263 <https://github.com/ansys/pyaedt/pull/6263>`_

        * - Update pytest requirement from <8.4,>=7.4.0 to >=7.4.0,<8.5
          - `#6265 <https://github.com/ansys/pyaedt/pull/6265>`_

        * - Update plotly requirement from <6.1,>=6.0 to >=6.0,<6.2
          - `#6266 <https://github.com/ansys/pyaedt/pull/6266>`_

        * - Bump ansys/actions from 10.0.10 to 10.0.11
          - `#6267 <https://github.com/ansys/pyaedt/pull/6267>`_


  .. tab-item:: Fixed

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Refactor move it extension with extensioncommon
          - `#6280 <https://github.com/ansys/pyaedt/pull/6280>`_

        * - Remove_galileo_reference
          - `#6281 <https://github.com/ansys/pyaedt/pull/6281>`_


  .. tab-item:: Maintenance

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Update changelog for v0.17.2
          - `#6262 <https://github.com/ansys/pyaedt/pull/6262>`_

        * - Add numpy as default requirement
          - `#6289 <https://github.com/ansys/pyaedt/pull/6289>`_


  .. tab-item:: Miscellaneous

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Advanced field calculator extension
          - `#6261 <https://github.com/ansys/pyaedt/pull/6261>`_

        * - Configure layout
          - `#6287 <https://github.com/ansys/pyaedt/pull/6287>`_


`0.17.2 <https://github.com/ansys/pyaedt/releases/tag/v0.17.2>`_ - June 13, 2025
================================================================================

.. tab-set::


  .. tab-item:: Added

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Frtm new methods and doa new features
          - `#6221 <https://github.com/ansys/pyaedt/pull/6221>`_

        * - Coordinate system in hfss 3d layout
          - `#6255 <https://github.com/ansys/pyaedt/pull/6255>`_


  .. tab-item:: Dependencies

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Update pyvista[io] requirement from <0.45,>=0.38.0 to >=0.38.0,<0.46
          - `#6061 <https://github.com/ansys/pyaedt/pull/6061>`_

        * - Bump ansys/actions from 10.0.8 to 10.0.10
          - `#6256 <https://github.com/ansys/pyaedt/pull/6256>`_


  .. tab-item:: Fixed

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Import graphic dependencies if needed
          - `#6246 <https://github.com/ansys/pyaedt/pull/6246>`_

        * - Emi receiver report
          - `#6250 <https://github.com/ansys/pyaedt/pull/6250>`_

        * - Add extension logo image anchor
          - `#6251 <https://github.com/ansys/pyaedt/pull/6251>`_


  .. tab-item:: Maintenance

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Update changelog for v0.17.1
          - `#6245 <https://github.com/ansys/pyaedt/pull/6245>`_


  .. tab-item:: Miscellaneous

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Extension architecture using common class
          - `#6238 <https://github.com/ansys/pyaedt/pull/6238>`_


`0.17.1 <https://github.com/ansys/pyaedt/releases/tag/v0.17.1>`_ - June 09, 2025
================================================================================

.. tab-set::


  .. tab-item:: Dependencies

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Update pytest-xdist requirement from <3.7,>=3.5.0 to >=3.5.0,<3.8
          - `#6242 <https://github.com/ansys/pyaedt/pull/6242>`_

        * - Bump ansys/actions from 10.0.4 to 10.0.8
          - `#6243 <https://github.com/ansys/pyaedt/pull/6243>`_


`0.17.0 <https://github.com/ansys/pyaedt/releases/tag/v0.17.0>`_ - May 23, 2025
===============================================================================

.. tab-set::


  .. tab-item:: Added

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Added document revision to Virtual Compliance
          - `#6131 <https://github.com/ansys/pyaedt/pull/6131>`_

        * - Add circuit extension
          - `#6143 <https://github.com/ansys/pyaedt/pull/6143>`_


  .. tab-item:: Dependencies

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - update pytest-timeout requirement from <2.4,>=2.3.0 to >=2.3.0,<2.5
          - `#6167 <https://github.com/ansys/pyaedt/pull/6167>`_

        * - update scikit-rf requirement from <1.7,>=0.30.0 to >=0.30.0,<1.8
          - `#6172 <https://github.com/ansys/pyaedt/pull/6172>`_


  .. tab-item:: Documentation

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Update ``CONTRIBUTORS.md`` with the latest contributors
          - `#6168 <https://github.com/ansys/pyaedt/pull/6168>`_


  .. tab-item:: Fixed

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Return None in compute power loss if no solution available
          - `#6106 <https://github.com/ansys/pyaedt/pull/6106>`_

        * - Fix small bug in VirtualCompliance which prevented the save of the reports
          - `#6165 <https://github.com/ansys/pyaedt/pull/6165>`_

        * - Improve the speed up of the cleanup of objects and delete of objects in modeler.
          - `#6170 <https://github.com/ansys/pyaedt/pull/6170>`_

        * - Image aspect ratio in VirtualCompliance
          - `#6173 <https://github.com/ansys/pyaedt/pull/6173>`_

        * - Change default report resolution on VirtualCompliance
          - `#6177 <https://github.com/ansys/pyaedt/pull/6177>`_

        * - Check if property key exist in boundary for configuration file
          - `#6180 <https://github.com/ansys/pyaedt/pull/6180>`_

        * - improved ibis pin load time
          - `#6181 <https://github.com/ansys/pyaedt/pull/6181>`_

        * - fixed the issue where the freq/time column got interchanged with y axis value for lna analysis and tdr
          - `#6185 <https://github.com/ansys/pyaedt/pull/6185>`_

        * - fixed add_pyaedt_to_aedt
          - `#6189 <https://github.com/ansys/pyaedt/pull/6189>`_


  .. tab-item:: Maintenance

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Setting up ruff
          - `#6157 <https://github.com/ansys/pyaedt/pull/6157>`_

        * - update CHANGELOG for v0.16.2
          - `#6164 <https://github.com/ansys/pyaedt/pull/6164>`_

        * - Update dependabot cfg and codeowners
          - `#6169 <https://github.com/ansys/pyaedt/pull/6169>`_

        * - Minor changes to update jobs name
          - `#6190 <https://github.com/ansys/pyaedt/pull/6190>`_


  .. tab-item:: Miscellaneous

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Separate extension tests
          - `#6186 <https://github.com/ansys/pyaedt/pull/6186>`_


`0.16.2 <https://github.com/ansys/pyaedt/releases/tag/v0.16.2>`_ - May 16, 2025
===============================================================================

.. tab-set::


  .. tab-item:: Added

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - FRTM class
          - `#6018 <https://github.com/ansys/pyaedt/pull/6018>`_

        * - Added automatic search in modeler getitem of FaceID and Edge Ids.
          - `#6109 <https://github.com/ansys/pyaedt/pull/6109>`_

        * - Added new section in VirtualCompliance to compute skew parameters from Report.
          - `#6114 <https://github.com/ansys/pyaedt/pull/6114>`_

        * - Uncover face
          - `#6122 <https://github.com/ansys/pyaedt/pull/6122>`_

        * - Added support for pass_fail criteria into the main.json
          - `#6124 <https://github.com/ansys/pyaedt/pull/6124>`_


  .. tab-item:: Dependencies

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - update jupyterlab requirement from <4.4,>=3.6.0 to >=3.6.0,<4.5
          - `#6104 <https://github.com/ansys/pyaedt/pull/6104>`_

        * - update joblib requirement from <1.5,>=1.4.0 to >=1.4.0,<1.6
          - `#6140 <https://github.com/ansys/pyaedt/pull/6140>`_


  .. tab-item:: Documentation

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Add docstring to some classes in constants.py
          - `#6099 <https://github.com/ansys/pyaedt/pull/6099>`_

        * - Update ``CONTRIBUTORS.md`` with the latest contributors
          - `#6105 <https://github.com/ansys/pyaedt/pull/6105>`_, `#6144 <https://github.com/ansys/pyaedt/pull/6144>`_

        * - Add hint for toolkit icon visibility
          - `#6123 <https://github.com/ansys/pyaedt/pull/6123>`_


  .. tab-item:: Fixed

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - improvements in circuit config
          - `#6012 <https://github.com/ansys/pyaedt/pull/6012>`_

        * - Adding close desktop function
          - `#6052 <https://github.com/ansys/pyaedt/pull/6052>`_

        * - Fix name of setup to match setup type
          - `#6125 <https://github.com/ansys/pyaedt/pull/6125>`_

        * - fix small bug in time domain report
          - `#6126 <https://github.com/ansys/pyaedt/pull/6126>`_

        * - External circuit import of renamed sources
          - `#6128 <https://github.com/ansys/pyaedt/pull/6128>`_

        * - Change units in non linear properties
          - `#6130 <https://github.com/ansys/pyaedt/pull/6130>`_

        * - Output variable with differential pairs
          - `#6132 <https://github.com/ansys/pyaedt/pull/6132>`_

        * - Add mesh link wrong source design solution selection
          - `#6133 <https://github.com/ansys/pyaedt/pull/6133>`_

        * - Add blocking to optimetrics analyze method
          - `#6135 <https://github.com/ansys/pyaedt/pull/6135>`_

        * - Fix equivalent circuit export
          - `#6139 <https://github.com/ansys/pyaedt/pull/6139>`_

        * - fields documentation extension
          - `#6147 <https://github.com/ansys/pyaedt/pull/6147>`_

        * - Correct unit for h-field in set_non_linear() for bh curve definition
          - `#6156 <https://github.com/ansys/pyaedt/pull/6156>`_

        * - ISAR 2D range extents
          - `#6162 <https://github.com/ansys/pyaedt/pull/6162>`_


  .. tab-item:: Maintenance

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - update CHANGELOG for v0.16.1
          - `#6098 <https://github.com/ansys/pyaedt/pull/6098>`_

        * - Bump dev version into v0.17.dev0
          - `#6102 <https://github.com/ansys/pyaedt/pull/6102>`_

        * - Add vulnerability checking
          - `#6112 <https://github.com/ansys/pyaedt/pull/6112>`_

        * - Extend smoke tests with py313
          - `#6116 <https://github.com/ansys/pyaedt/pull/6116>`_

        * - Add nosec B110 to random AEDT failure
          - `#6137 <https://github.com/ansys/pyaedt/pull/6137>`_

        * - Pin ansys/actions to the latest stable release
          - `#6148 <https://github.com/ansys/pyaedt/pull/6148>`_

        * - Fix missing call to actions/doc-build
          - `#6155 <https://github.com/ansys/pyaedt/pull/6155>`_


  .. tab-item:: Miscellaneous

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - 12_post_processing refactoring
          - `#6051 <https://github.com/ansys/pyaedt/pull/6051>`_

        * - Add required graphics decorator
          - `#6087 <https://github.com/ansys/pyaedt/pull/6087>`_

        * - Refactor/12 post processing test
          - `#6095 <https://github.com/ansys/pyaedt/pull/6095>`_

        * - Updates related to vulnerabilities and documentation
          - `#6110 <https://github.com/ansys/pyaedt/pull/6110>`_

        * - Extension manager compatible with toolkits
          - `#6115 <https://github.com/ansys/pyaedt/pull/6115>`_

        * - Refactored quaternion implementation
          - `#6151 <https://github.com/ansys/pyaedt/pull/6151>`_


`0.16.1 <https://github.com/ansys/pyaedt/releases/tag/v0.16.1>`_ - May 01, 2025
===============================================================================

.. tab-set::


  .. tab-item:: Added

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Added DUT Image to the Compliance report
          - `#5985 <https://github.com/ansys/pyaedt/pull/5985>`_

        * - improved pdf  image management
          - `#6076 <https://github.com/ansys/pyaedt/pull/6076>`_

        * - Add assignment argument to plane wave
          - `#6077 <https://github.com/ansys/pyaedt/pull/6077>`_

        * - args deprecation decorator
          - `#6086 <https://github.com/ansys/pyaedt/pull/6086>`_

        * - Add Version manager to main panels
          - `#6089 <https://github.com/ansys/pyaedt/pull/6089>`_


  .. tab-item:: Dependencies

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Update install targets and dependencies
          - `#5997 <https://github.com/ansys/pyaedt/pull/5997>`_

        * - Temporary add bound to wheel
          - `#6002 <https://github.com/ansys/pyaedt/pull/6002>`_

        * - bump actions/setup-python from 5.5.0 to 5.6.0
          - `#6081 <https://github.com/ansys/pyaedt/pull/6081>`_

        * - bump actions/download-artifact from 4.2.1 to 4.3.0
          - `#6082 <https://github.com/ansys/pyaedt/pull/6082>`_


  .. tab-item:: Documentation

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Update priority level in doctree removal
          - `#6078 <https://github.com/ansys/pyaedt/pull/6078>`_

        * - Update ``CONTRIBUTORS.md`` with the latest contributors
          - `#6084 <https://github.com/ansys/pyaedt/pull/6084>`_


  .. tab-item:: Fixed

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Improve robustness of field summary dictionary to DataFrame conversion
          - `#5986 <https://github.com/ansys/pyaedt/pull/5986>`_

        * - Copy Design #5623
          - `#5993 <https://github.com/ansys/pyaedt/pull/5993>`_

        * - fix extension manager + add missing icon fields distribution
          - `#6066 <https://github.com/ansys/pyaedt/pull/6066>`_

        * - Return value of download_icepak_3d_component
          - `#6071 <https://github.com/ansys/pyaedt/pull/6071>`_

        * - Return value of download_multiparts
          - `#6075 <https://github.com/ansys/pyaedt/pull/6075>`_

        * - Speedup extension cutout
          - `#6079 <https://github.com/ansys/pyaedt/pull/6079>`_

        * - Only force download file if specified
          - `#6083 <https://github.com/ansys/pyaedt/pull/6083>`_

        * - Fix locale error that happens after matplotlib plot is created
          - `#6088 <https://github.com/ansys/pyaedt/pull/6088>`_

        * - Remove dummy project fixture
          - `#6091 <https://github.com/ansys/pyaedt/pull/6091>`_

        * - Schematic name argument optional in edit_external_circuit method
          - `#6092 <https://github.com/ansys/pyaedt/pull/6092>`_

        * - Added some improvement to VirtualCompliance class
          - `#6096 <https://github.com/ansys/pyaedt/pull/6096>`_


  .. tab-item:: Maintenance

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - update CHANGELOG for v0.15.3
          - `#5981 <https://github.com/ansys/pyaedt/pull/5981>`_

        * - update CHANGELOG for v0.15.6
          - `#6065 <https://github.com/ansys/pyaedt/pull/6065>`_

        * - Update package metadata license (PEP 639)
          - `#6094 <https://github.com/ansys/pyaedt/pull/6094>`_


  .. tab-item:: Miscellaneous

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Improve API and security in Desktop
          - `#5892 <https://github.com/ansys/pyaedt/pull/5892>`_

        * - split post_common_3d.py application
          - `#5955 <https://github.com/ansys/pyaedt/pull/5955>`_

        * - Add examples folder and rework download logic
          - `#6055 <https://github.com/ansys/pyaedt/pull/6055>`_

        * - Refactor virtual compliance class
          - `#6073 <https://github.com/ansys/pyaedt/pull/6073>`_


`0.15.6 <https://github.com/ansys/pyaedt/releases/tag/v0.15.6>`_ - April 22, 2025
=================================================================================

.. tab-set::


  .. tab-item:: Added

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - populate named expressions and improve doc
          - `#6027 <https://github.com/ansys/pyaedt/pull/6027>`_


  .. tab-item:: Dependencies

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - bump ansys/actions from 8 to 9
          - `#6039 <https://github.com/ansys/pyaedt/pull/6039>`_

        * - bump actions/setup-python from 5.4.0 to 5.5.0
          - `#6040 <https://github.com/ansys/pyaedt/pull/6040>`_

        * - bump actions/download-artifact from 4.1.9 to 4.2.1
          - `#6041 <https://github.com/ansys/pyaedt/pull/6041>`_

        * - update pytest-cov requirement from <6.1,>=4.0.0 to >=4.0.0,<6.2
          - `#6042 <https://github.com/ansys/pyaedt/pull/6042>`_

        * - bump codecov/codecov-action from 5.4.0 to 5.4.2
          - `#6062 <https://github.com/ansys/pyaedt/pull/6062>`_


  .. tab-item:: Documentation

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Update ``CONTRIBUTORS.md`` with the latest contributors
          - `#6046 <https://github.com/ansys/pyaedt/pull/6046>`_


  .. tab-item:: Fixed

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Exception error for multiple design
          - `#5937 <https://github.com/ansys/pyaedt/pull/5937>`_

        * - Adding missed properties
          - `#6045 <https://github.com/ansys/pyaedt/pull/6045>`_


  .. tab-item:: Maintenance

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - update CHANGELOG for v0.15.5
          - `#6044 <https://github.com/ansys/pyaedt/pull/6044>`_

        * - Update pre-commit hooks and intend to fix auto update
          - `#6058 <https://github.com/ansys/pyaedt/pull/6058>`_


  .. tab-item:: Miscellaneous

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Pathlib hfss.py
          - `#6054 <https://github.com/ansys/pyaedt/pull/6054>`_

        * - Pathlib hfss3dlayout.py
          - `#6057 <https://github.com/ansys/pyaedt/pull/6057>`_


`0.15.5 <https://github.com/ansys/pyaedt/releases/tag/v0.15.5>`_ - April 11, 2025
=================================================================================

.. tab-set::


  .. tab-item:: Added

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Field distribution extension
          - `#5818 <https://github.com/ansys/pyaedt/pull/5818>`_

        * - extensions link
          - `#6021 <https://github.com/ansys/pyaedt/pull/6021>`_

        * - post layout extension
          - `#6034 <https://github.com/ansys/pyaedt/pull/6034>`_


  .. tab-item:: Dependencies

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - bump osmnx from 2.0.1 to 2.0.2
          - `#6009 <https://github.com/ansys/pyaedt/pull/6009>`_

        * - Refactor install targets
          - `#6031 <https://github.com/ansys/pyaedt/pull/6031>`_

        * - Remove patch on build
          - `#6032 <https://github.com/ansys/pyaedt/pull/6032>`_


  .. tab-item:: Documentation

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Add log and nosec in checked subprocess calls
          - `#6001 <https://github.com/ansys/pyaedt/pull/6001>`_

        * - Update ``CONTRIBUTORS.md`` with the latest contributors
          - `#6015 <https://github.com/ansys/pyaedt/pull/6015>`_


  .. tab-item:: Fixed

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Insert row fix for tables
          - `#5931 <https://github.com/ansys/pyaedt/pull/5931>`_

        * - adding missing  argument for 2d electrostatic balloon BC
          - `#6011 <https://github.com/ansys/pyaedt/pull/6011>`_

        * - color not working properly for traces in single plot
          - `#6020 <https://github.com/ansys/pyaedt/pull/6020>`_

        * - Compliance contour BER check
          - `#6023 <https://github.com/ansys/pyaedt/pull/6023>`_

        * - Update Spisim to relative path
          - `#6033 <https://github.com/ansys/pyaedt/pull/6033>`_

        * - Improve extension unit tests using ANSYS-HSD_V1 file
          - `#6043 <https://github.com/ansys/pyaedt/pull/6043>`_


  .. tab-item:: Maintenance

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Add dependabot cooldown for pip
          - `#5999 <https://github.com/ansys/pyaedt/pull/5999>`_

        * - Pin actions version and avoid dependabot autorun
          - `#6000 <https://github.com/ansys/pyaedt/pull/6000>`_


  .. tab-item:: Miscellaneous

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - FilterSolutions unit test improvements
          - `#5987 <https://github.com/ansys/pyaedt/pull/5987>`_

        * - Improve code quality and handling of subprocess calls
          - `#5995 <https://github.com/ansys/pyaedt/pull/5995>`_

        * - move points cloud extension at project level
          - `#6004 <https://github.com/ansys/pyaedt/pull/6004>`_

        * - Improve assign balloon method
          - `#6017 <https://github.com/ansys/pyaedt/pull/6017>`_

        * - pathlib refactor primitives_circuit.py
          - `#6024 <https://github.com/ansys/pyaedt/pull/6024>`_

        * - move add calculation to CommonOptimetrics
          - `#6030 <https://github.com/ansys/pyaedt/pull/6030>`_


`0.15.4 <https://github.com/ansys/pyaedt/releases/tag/v0.15.4>`_ - April 03, 2025
=================================================================================

.. tab-set::


  .. tab-item:: Added

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Added DUT Image to the Compliance report
          - `#5985 <https://github.com/ansys/pyaedt/pull/5985>`_


  .. tab-item:: Dependencies

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Update install targets and dependencies
          - `#5997 <https://github.com/ansys/pyaedt/pull/5997>`_

        * - Temporary add bound to wheel
          - `#6002 <https://github.com/ansys/pyaedt/pull/6002>`_


  .. tab-item:: Fixed

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Improve robustness of field summary dictionary to DataFrame conversion
          - `#5986 <https://github.com/ansys/pyaedt/pull/5986>`_

        * - Copy Design #5623
          - `#5993 <https://github.com/ansys/pyaedt/pull/5993>`_


  .. tab-item:: Maintenance

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - update CHANGELOG for v0.15.3
          - `#5981 <https://github.com/ansys/pyaedt/pull/5981>`_


  .. tab-item:: Miscellaneous

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Improve API and security in Desktop
          - `#5892 <https://github.com/ansys/pyaedt/pull/5892>`_

        * - split post_common_3d.py application
          - `#5955 <https://github.com/ansys/pyaedt/pull/5955>`_


`0.15.3 <https://github.com/ansys/pyaedt/releases/tag/v0.15.3>`_ - March 28, 2025
=================================================================================

.. tab-set::


  .. tab-item:: Added

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Ibis reader
          - `#5954 <https://github.com/ansys/pyaedt/pull/5954>`_

        * - Move It extension
          - `#5966 <https://github.com/ansys/pyaedt/pull/5966>`_

        * - Layered impedance boundary
          - `#5970 <https://github.com/ansys/pyaedt/pull/5970>`_


  .. tab-item:: Documentation

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Fix cloud extension grid
          - `#5960 <https://github.com/ansys/pyaedt/pull/5960>`_

        * - Clean up changelog issues
          - `#5962 <https://github.com/ansys/pyaedt/pull/5962>`_

        * - Documentation updates in FilterSolutions
          - `#5967 <https://github.com/ansys/pyaedt/pull/5967>`_


  .. tab-item:: Fixed

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Fix get insertion loss
          - `#5964 <https://github.com/ansys/pyaedt/pull/5964>`_

        * - Compatibility with Python 3.8
          - `#5972 <https://github.com/ansys/pyaedt/pull/5972>`_

        * - Fix spisim.py in compute_erl
          - `#5976 <https://github.com/ansys/pyaedt/pull/5976>`_

        * - make get_field_extremum more resilient
          - `#5979 <https://github.com/ansys/pyaedt/pull/5979>`_


  .. tab-item:: Maintenance

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - update CHANGELOG for v0.15.2
          - `#5951 <https://github.com/ansys/pyaedt/pull/5951>`_

        * - Update vale logic to leverage reviewdog20
          - `#5974 <https://github.com/ansys/pyaedt/pull/5974>`_


  .. tab-item:: Miscellaneous

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - pathlib refactor multi-files
          - `#5943 <https://github.com/ansys/pyaedt/pull/5943>`_

        * - Remove aedt threading
          - `#5945 <https://github.com/ansys/pyaedt/pull/5945>`_

        * - Pathlib icepack.py
          - `#5973 <https://github.com/ansys/pyaedt/pull/5973>`_


`0.15.2 <https://github.com/ansys/pyaedt/releases/tag/v0.15.2>`_ - March 25, 2025
=================================================================================

.. tab-set::

  .. tab-item:: Added

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Enhance native API coverage common.py
          - `#5757 <https://github.com/ansys/pyaedt/pull/5757>`_

        * - Improve circuit wire methods
          - `#5904 <https://github.com/ansys/pyaedt/pull/5904>`_

        * - Cloud point generator
          - `#5909 <https://github.com/ansys/pyaedt/pull/5909>`_

        * - circuit configuration
          - `#5920 <https://github.com/ansys/pyaedt/pull/5920>`_


  .. tab-item:: Fixed

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Changelog settings
          - `#5908 <https://github.com/ansys/pyaedt/pull/5908>`_

        * - Choke designer issues
          - `#5915 <https://github.com/ansys/pyaedt/pull/5915>`_

        * - Prevent solution invalidation in `create_fieldplot_volume`
          - `#5922 <https://github.com/ansys/pyaedt/pull/5922>`_

        * - issue 5864. Solve inside ON for Network objects
          - `#5923 <https://github.com/ansys/pyaedt/pull/5923>`_

        * - Reduce number of units call from odesktop
          - `#5927 <https://github.com/ansys/pyaedt/pull/5927>`_

        * - "Time" removed from intrinsic keys in Steady State simulations
          - `#5928 <https://github.com/ansys/pyaedt/pull/5928>`_

        * - colormap names in folder settings
          - `#5935 <https://github.com/ansys/pyaedt/pull/5935>`_

        * - RCS postprocessing
          - `#5942 <https://github.com/ansys/pyaedt/pull/5942>`_

        * - Fixed IBIS differential buffer creation
          - `#5947 <https://github.com/ansys/pyaedt/pull/5947>`_

        * - Modify SolveSetup for Parametrics
          - `#5948 <https://github.com/ansys/pyaedt/pull/5948>`_

  .. tab-item:: Miscellaneous

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - populate pyvista object refactoring
          - `#5887 <https://github.com/ansys/pyaedt/pull/5887>`_

        * - Move internal files to a new directory
          - `#5910 <https://github.com/ansys/pyaedt/pull/5910>`_

        * - Delete ML patch class
          - `#5916 <https://github.com/ansys/pyaedt/pull/5916>`_

        * - FilterSolutions_class_refacoring
          - `#5917 <https://github.com/ansys/pyaedt/pull/5917>`_

        * - add arg coefficient in core loss mat
          - `#5939 <https://github.com/ansys/pyaedt/pull/5939>`_

  .. tab-item:: Maintenance

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - update CHANGELOG for v0.15.1
          - `#5903 <https://github.com/ansys/pyaedt/pull/5903>`_

        * - Add attestation to release notes
          - `#5906 <https://github.com/ansys/pyaedt/pull/5906>`_

  .. tab-item:: Dependencies

    .. list-table::
        :header-rows: 0
        :widths: auto

        * - Add setuptools bound to avoid PEP639 issues
          - `#5949 <https://github.com/ansys/pyaedt/pull/5949>`_


.. vale on