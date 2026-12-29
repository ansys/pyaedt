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

"""The module contains the ``Desktop`` class.

The module is used to initialize AEDT and the message manager for managing AEDT.
You can initialize The module before launching an app or
have the app automatically initialize it to the latest installed AEDT version.

Examples
--------
>>> from ansys.aedt.core import Desktop
>>> desktop = Desktop(version="2026.1", non_graphical=True)

"""

from __future__ import annotations

import atexit
import datetime
from difflib import get_close_matches
from enum import StrEnum
import gc
from logging import Logger
import os
from pathlib import Path
import pkgutil
import re
import shlex
import socket
import subprocess  # nosec
import sys
import tempfile
import time
import traceback
from types import TracebackType
from typing import TYPE_CHECKING
from typing import cast
import warnings

from ansys.aedt.core import __version__
from ansys.aedt.core.aedt_logger import pyaedt_logger
from ansys.aedt.core.base import PyAedtBase
from ansys.aedt.core.generic.file_utils import available_license_feature
from ansys.aedt.core.generic.file_utils import open_file
from ansys.aedt.core.generic.general_methods import _get_target_processes
from ansys.aedt.core.generic.general_methods import _is_port_occupied
from ansys.aedt.core.generic.general_methods import _is_version_format_valid
from ansys.aedt.core.generic.general_methods import _normalize_version_to_string
from ansys.aedt.core.generic.general_methods import active_sessions
from ansys.aedt.core.generic.general_methods import all_active_sessions
from ansys.aedt.core.generic.general_methods import com_active_sessions
from ansys.aedt.core.generic.general_methods import grpc_active_sessions
from ansys.aedt.core.generic.general_methods import inside_desktop_ironpython_console
from ansys.aedt.core.generic.general_methods import is_grpc_session_active
from ansys.aedt.core.generic.general_methods import is_linux
from ansys.aedt.core.generic.general_methods import is_windows
from ansys.aedt.core.generic.general_methods import pyaedt_function_handler
from ansys.aedt.core.generic.numbers_utils import is_number
from ansys.aedt.core.generic.settings import Settings
from ansys.aedt.core.generic.settings import settings
from ansys.aedt.core.internal.aedt_versions import aedt_versions
from ansys.aedt.core.internal.checks import min_aedt_version
from ansys.aedt.core.internal.desktop_sessions import _desktop_sessions
from ansys.aedt.core.internal.desktop_sessions import _edb_sessions
from ansys.aedt.core.internal.errors import AEDTRuntimeError
from ansys.aedt.core.internal.errors import GrpcApiError

if TYPE_CHECKING:
    from ansys.aedt.core.generic.protocols import _OAnsoftApp
    from ansys.aedt.core.generic.protocols import _ODesktop

ON_CI = os.getenv("ON_CI", "false").lower() == "true"
"""Flag indicating whether execution is running on CI."""
LOOPBACK_HOSTS = ("localhost", "127.0.0.1")
"""Tuple of loopback host names.

Examples
--------
>>> from ansys.aedt.core.desktop import LOOPBACK_HOSTS
>>> "localhost" in LOOPBACK_HOSTS
True
"""

pathname = Path(__file__)
"""Value for pathname."""
pyaedtversion = __version__
"""Value for pyaedtversion."""
modules = [tup[1] for tup in pkgutil.iter_modules()]
"""Value for modules."""


class TransportMode(StrEnum):
    """Enum containing the different modes of connection.

    Examples
    --------
    >>> from ansys.aedt.core.desktop import TransportMode
    >>> TransportMode.INSECURE.value
    "insecure"

    """

    (INSECURE, UDS, MTLS, WNUA) = ("insecure", "uds", "mtls", "wnua")


def get_local_ip(host):
    """Retrieve local ip."""
    try:
        host = host if host else socket.gethostname()
        return socket.gethostbyname(host)
    except Exception:
        return "127.0.0.1"


def _get_design_display_name(design: object | None) -> str | None:
    """Return the display name for an AEDT design object."""
    if not design:
        return None

    try:
        design_type = design.GetDesignType()
    except Exception:
        design_type = None

    try:
        if design_type == "HFSS 3D Layout Design":
            return design.GetDesignName()

        design_name = design.GetName()
    except Exception:
        return None

    if design_type in {"Circuit Design", "Twin Builder"}:
        parts = design_name.split(";", 1)
        return parts[1] if len(parts) > 1 else design_name

    return design_name


class _ServerArgs:
    """Class handling gRPC server arguments (server command line).

    This class should not be instantiated directly. Use the
    :func:`_get_grpcsrv_args<ansys.aedt.core.desktop._get_grpcsrv_args>` function instead.
    """

    def __init__(self, mode: "TransportMode", host: str | None = None, port: int | None = None) -> None:
        """Initialize server arguments.

        Parameters
        ----------
        mode : TransportMode
            The transport mode to use.
        host : str, optional
            Host address.
        port : int, optional
            Port number.
        """
        self.__mode = mode
        self.__host = host
        self.__port = port

    @property
    def mode(self) -> "TransportMode":
        """Get transport mode.

        Examples
        --------
        >>> from ansys.aedt.core.desktop import _get_grpcsrv_args
        >>> _get_grpcsrv_args("localhost", 50051).mode

        """
        return self.__mode

    @property
    def host(self) -> str:
        """Get host.

        Examples
        --------
        >>> from ansys.aedt.core.desktop import _get_grpcsrv_args
        >>> _get_grpcsrv_args("localhost", 50051).host

        """
        return self.__host

    @property
    def port(self) -> int:
        """Get port.

        Examples
        --------
        >>> from ansys.aedt.core.desktop import _get_grpcsrv_args
        >>> _get_grpcsrv_args("localhost", 50051).port

        """
        return self.__port

    @property
    def host_ip(self) -> str:
        """Get host ip.

        Examples
        --------
        >>> from ansys.aedt.core.desktop import _get_grpcsrv_args
        >>> _get_grpcsrv_args("localhost", 50051).host_ip

        """
        return get_local_ip(self.host)

    @property
    def client_machine(self) -> str:
        """Get client machine.

        Examples
        --------
        >>> from ansys.aedt.core.desktop import _get_grpcsrv_args
        >>> _get_grpcsrv_args("localhost", 50051).client_machine

        """
        machine = self.host
        if str(self).endswith((":SecureMode", ":InsecureMode")):
            host_ip = self.host
            machine = host_ip + ":" + str(self).split(":")[-1]

        # NOTE: When working locally, machine is updated to an empty string to work with UDS.
        # This is necessary when working with UDS and also works for WNUA.
        elif settings.grpc_local and settings.grpc_secure_mode and "ANSYS_GRPC_CERTIFICATES" not in os.environ:
            pyaedt_logger.debug("Setting machine to '' to work with UDS/WNUA connection mechanism.")
            machine = ""

        # NOTE: Update command if PYAEDT_USE_PRE_GRPC_ARGS is set to allow working
        # with previous SP where grpc transport mode were not available
        # This environment variable is not necessary for UDS and WNUA modes.
        if os.environ.get("PYAEDT_USE_PRE_GRPC_ARGS", "False") == "True":
            machine = self.host_ip
        return machine

    @staticmethod
    def __check_settings():
        """Validate settings to ensure they are compatible with the transport mode."""
        if settings.grpc_local and settings.grpc_listen_all:
            raise AEDTRuntimeError(
                "Invalid gRPC configuration: grpc_local and settings.grpc_listen_all cannot be both True."
            )

    def __repr__(self) -> str:
        self.__check_settings()

        if self.mode in (TransportMode.UDS, TransportMode.WNUA):
            return f"{self.port}" if self.port is not None else ""
        if self.mode not in (TransportMode.MTLS, TransportMode.INSECURE):
            raise ValueError(f"Invalid transport mode {self.mode}.")

        host = self.host if not settings.grpc_listen_all and not settings.use_lsf_scheduler else "0.0.0.0"  # nosec

        mode = (
            "SecureMode"
            if self.mode == TransportMode.MTLS and os.environ.get("ANSYS_GRPC_CERTIFICATES", None)
            else "InsecureMode"
        )
        return f"{host}:{self.port}:{mode}" if self.port is not None else f"{host}:{mode}"


def _get_grpcsrv_args(host: str | None, port: int) -> _ServerArgs:
    def check_mtls():
        """Perform checks for remote mTLS connections."""
        certs_folder = os.environ.get("ANSYS_GRPC_CERTIFICATES")
        if not certs_folder:
            raise RuntimeError(
                "Secure mode requires certificates, please set the ANSYS_GRPC_CERTIFICATES "
                "environment variable to the folder containing the certificates."
            )

        for file in ("ca.crt", "client.crt", "client.key"):
            if not (Path(certs_folder) / file).is_file():
                raise FileNotFoundError(f"Certificate file '{file}' not found in folder '{certs_folder}'.")

    if settings.grpc_secure_mode:
        if settings.grpc_local and not os.environ.get("ANSYS_GRPC_CERTIFICATES", None):
            mode = TransportMode.WNUA if os.name == "nt" else TransportMode.UDS
        else:
            mode = TransportMode.MTLS
            check_mtls()
    else:
        mode = TransportMode.INSECURE

    server_args = _ServerArgs(mode=mode, host=host, port=port)
    return server_args


@pyaedt_function_handler()
def launch_aedt(
    full_path: str | Path,
    non_graphical: bool,
    port: int,
    student_version: bool,
    host: str | None = None,
):  # pragma: no cover
    """Launch AEDT in gRPC mode.

    This function starts an AEDT session with gRPC communication enabled. It supports
    multiple transport modes (INSECURE, UDS, MTLS, WNUA) based on the current settings
    and environment configuration.

    .. warning::

        Do not execute this function with untrusted function argument, environment
        variables or pyaedt global settings.
        See the :ref:`security guide<security_launch_aedt>` for details.

    Parameters
    ----------
    full_path : str or Path
        Full path to the AEDT executable file.
        The path must point to a valid AEDT executable.
    non_graphical : bool
        Whether to launch AEDT in non-graphical mode (``True``) or graphical mode (``False``).
        Non-graphical mode is useful for batch processing and automation.
    port : int
        The port number on which the gRPC server will listen.
    student_version : bool
        Whether to launch the student version of AEDT (``True``) or the commercial version (``False``).
    host : str, optional
        The host address for the gRPC server. The default is ``None``, which uses ``"127.0.0.1"``.
        For remote connections, specify the appropriate host address.

    Returns
    -------
    tuple[bool, int]
        A tuple containing:
        - ``bool``: ``True`` if AEDT launched successfully, ``False`` otherwise.
        - ``int``: The port number on which AEDT is listening, or ``0`` if launch failed.

    Raises
    ------
    ValueError
        If the provided ``full_path`` does not exist or is not a valid AEDT executable.
    AEDTRuntimeError
        If both ``settings.grpc_local`` and ``settings.grpc_listen_all`` are set to ``True``.

    Notes
    -----
    - The function waits up to ``settings.desktop_launch_timeout`` seconds for AEDT to start.
    - It checks for available licenses unless ``settings.skip_license_check`` is ``True``.
    - Environment variables from ``settings.aedt_environment_variables`` are applied before launch.
    - The gRPC transport mode is determined by ``settings.grpc_secure_mode`` and ``settings.grpc_local``.
    - Extra flags from ``settings.custom_desktop_launch_args`` are appended to the launch command, for example
      to control variation distribution (``-distributed``, ``-machinelist``) under an interactive scheduler job.
      See ``settings.custom_desktop_launch_args`` for which suboptions actually take effect interactively.

    Examples
    --------
    Launch AEDT 2026 R1 in non-graphical mode on port 50051:

    >>> from ansys.aedt.core import desktop
    >>> from pathlib import Path
    >>> aedt_path = Path("C:/Program Files/AnsysEM/v261/Win64/ansysedt.exe")
    >>> success, port = launch_aedt(full_path=aedt_path, non_graphical=True, port=50051, student_version=False)
    >>> print(f"AEDT started: {success}, Port: {port}")
    AEDT started: True, Port: 50051

    Launch AEDT student version in graphical mode:

    >>> success, port = launch_aedt(
    ...     full_path="C:/Program Files/AnsysEM/v261/Win64/ansysedtsv.exe",
    ...     non_graphical=False,
    ...     port=50052,
    ...     student_version=True,
    ... )

    """
    if settings.grpc_local and settings.grpc_listen_all:
        raise AEDTRuntimeError(
            "Invalid gRPC configuration: settings.grpc_local and settings.grpc_listen_all cannot be both True."
        )

    for k, v in settings.aedt_environment_variables.items():
        os.environ[k] = v

    full_path = Path(full_path)
    if not full_path.exists() or full_path.name.lower() not in {
        "ansysedt",
        "ansysedtsv",
        "ansysedtsv.exe",
        "ansysedt.exe",
    }:
        raise ValueError(f"The path {full_path} is not a valid executable.")

    _check_port(port)

    server_args: _ServerArgs = _get_grpcsrv_args(host, port)
    command = [str(full_path), "-grpcsrv", str(server_args)]
    # NOTE: Update command if PYAEDT_USE_PRE_GRPC_ARGS is set to allow working
    # with previous SP where grpc transport mode were not available
    # This environment variable is not necessary for UDS and WNUA modes.
    if os.environ.get("PYAEDT_USE_PRE_GRPC_ARGS", "False") == "True":
        command[-1] = str(port)
    if non_graphical:
        command.append("-ng")
    if settings.enable_monitor_in_aedt:
        command.append("-monitor")
    if settings.wait_for_license:
        command.append("-waitforlicense")
    if settings.aedt_log_file:
        command.extend(["-Logfile", settings.aedt_log_file])
    if settings.custom_desktop_launch_args:
        command.extend(shlex.split(settings.custom_desktop_launch_args))

    kwargs = {
        "stdin": subprocess.DEVNULL,
        "stdout": subprocess.DEVNULL,
        "stderr": subprocess.DEVNULL,
    }
    if is_windows:
        kwargs["creationflags"] = subprocess.DETACHED_PROCESS

    pyaedt_logger.info(f"Launching AEDT server with gRPC transport mode: {server_args.mode}")
    pyaedt_logger.debug(f"Launching AEDT server with command: {' '.join(command)}")
    subprocess.Popen(command, **kwargs)  # nosec

    if not student_version and "PYTEST_CURRENT_TEST" not in os.environ and not settings.skip_license_check:
        available_licenses = available_license_feature()
        if available_licenses > 0:
            pyaedt_logger.info("Electronics Desktop license available.")
        elif available_licenses == 0:  # pragma: no cover
            pyaedt_logger.warning("Electronics Desktop license not found on the default license server.")

    timeout = settings.desktop_launch_timeout
    start = time.time()
    while timeout > 0:
        if is_grpc_session_active(port, host, student_version):
            break
        timeout -= 1
        time.sleep(1)

    if timeout == 0:
        if student_version:
            target = ["ansysedtsv", "ansysedtsv.exe"] if is_linux else ["ansysedtsv.exe"]
        else:
            target = ["ansysedt", "ansysedt.exe"] if is_linux else ["ansysedt.exe"]
        target_processes = _get_target_processes(target)
        for process in target_processes:
            if "-grpcsrv" in process:
                try:
                    prt_str = process[process.index("-grpcsrv") + 1].split(":")
                    prt = int(prt_str[0]) if len(prt_str) == 1 else int(prt_str[1])
                    if prt == port:
                        pyaedt_logger.warning(f"Failed to retrieve connection but found AEDT executable on {port}")
                        return True, port
                except Exception as e:
                    pyaedt_logger.debug(f"Skipping process entry due to parsing error: {e}")
                    continue
        pyaedt_logger.error(f"Failed to start on gRPC port: {port}.")
        return False, 0

    end = round(time.time() - start, 1)
    pyaedt_logger.info(f"Electronics Desktop started on gRPC port {port} after {end} seconds.")
    return True, port


@pyaedt_function_handler()
def launch_aedt_in_lsf(non_graphical: bool, port: int, host: str | None = None):  # pragma: no cover
    """Launch AEDT in LSF in gRPC mode.

    .. warning::

        Do not execute this function with untrusted input parameters.
        See the :ref:`security guide<security_launch_aedt>` for details.

    Examples
    --------
    >>> from ansys.aedt.core.desktop import launch_aedt_in_lsf
    >>> success, host = launch_aedt_in_lsf(non_graphical=True, port=50051)

    """
    for k, v in settings.aedt_environment_variables.items():
        os.environ[k] = v

    _check_port(port)
    _check_settings(settings)

    server_args: _ServerArgs = _get_grpcsrv_args(host, port)
    if not settings.custom_lsf_command:  # pragma: no cover
        if hasattr(settings, "lsf_osrel") and hasattr(settings, "lsf_ui"):
            select_str = (
                f'"select[(osrel={settings.lsf_osrel}) && ui={settings.lsf_ui}] rusage[mem={str(settings.lsf_ram)}]"'
            )
        elif hasattr(settings, "lsf_ui"):
            select_str = f'"select[(ui={settings.lsf_ui}) rusage[mem={settings.lsf_ram}]]"'
        else:
            select_str = f'"-R rusage[mem={settings.lsf_ram}"'
        command = [
            "bsub",
            "-n",
            str(settings.num_cores),
            "-R",
            select_str,
            "-Is",
            settings.lsf_aedt_command,
            "-grpcsrv",
            str(server_args),
        ]
        # NOTE: Update command if PYAEDT_USE_PRE_GRPC_ARGS is set to allow working
        # with previous SP where grpc transport mode were not available
        # This environment variable is not necessary for UDS and WNUA modes.
        if os.environ.get("PYAEDT_USE_PRE_GRPC_ARGS", "False") == "True":
            command[-1] = str(port)
        if settings.lsf_queue:
            command.append(f"-q {settings.lsf_queue}")
        if non_graphical:
            command.append("-ng")
        if settings.enable_monitor_in_aedt:
            command.append("-monitor")
        if settings.wait_for_license:
            command.append("-waitforlicense")
        if settings.aedt_log_file:
            command.extend(["-Logfile", settings.aedt_log_file])
    else:  # pragma: no cover
        command = shlex.split(settings.custom_lsf_command)
        command.append("-grpcsrv")
        command.append(str(server_args))
        # NOTE: Update command if PYAEDT_USE_PRE_GRPC_ARGS is set to allow working
        # with previous SP where grpc transport mode were not available
        # This environment variable is not necessary for UDS and WNUA modes.
        if os.environ.get("PYAEDT_USE_PRE_GRPC_ARGS", "False") == "True":
            command[-1] = str(port)
    command_str = " ".join(str(x) for x in command)
    pyaedt_logger.info("LSF Command: '" + command_str + "'")

    def lsf_message(x):
        return x.stderr.readline().strip().decode("utf-8", "replace")

    try:
        p = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE)  # nosec
    except FileNotFoundError as e:
        raise AEDTRuntimeError("Failed to start AEDT in LSF. Check the LSF configuration settings.") from e

    timeout = settings.lsf_timeout
    i = 0
    while i < timeout:
        err = lsf_message(p)  # noqa
        pyaedt_logger.info("[LSF]:" + err)
        m = re.search(r"<<Starting on (.+?)>>", err)
        if m:
            aedt_startup_timeout = settings.desktop_launch_timeout
            k = 0
            # LSF resources are assigned. Make sure AEDT starts
            while not _is_port_occupied(port, host=m.group(1)):
                if k > aedt_startup_timeout:
                    pyaedt_logger.error("LSF allocated resources, but AEDT was unable to start due to a timeout.")
                    return False, err
                time.sleep(1)
                k += 1
            return True, m.group(1)
        i += 1
        time.sleep(1)
    return False, err


def _check_port(port):
    """Check port."""
    try:
        port = int(port)
    except ValueError:
        raise ValueError(f"The port {port} is not a valid integer.")


def _check_settings(settings: Settings):
    """Check settings."""
    if not isinstance(settings.num_cores, int) or settings.num_cores <= 0:
        raise ValueError("Invalid number of cores.")
    if not isinstance(settings.lsf_ram, int) or settings.lsf_ram <= 0:
        raise ValueError("Invalid memory value.")
    if not settings.lsf_aedt_command:
        raise ValueError("Invalid LSF AEDT command.")


def _find_free_port():
    from contextlib import closing

    host = "127.0.0.1"
    pyaedt_logger.debug(f"Looking for free port on {host}.")

    def _find(host):
        with closing(socket.socket(socket.AF_INET, socket.SOCK_STREAM)) as s:
            s.bind((host, 0))
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            return s.getsockname()[1]

    while True:
        new_port = _find(host)
        if not is_grpc_session_active(new_port):
            pyaedt_logger.debug(f"Port selected: {new_port}")
            return new_port
        time.sleep(0.1)


def exception_to_desktop(ex_value: str, tb_data: str) -> None:  # pragma: no cover
    """Write the trace stack to AEDT when a Python error occurs.

    The message is added to the AEDT global logger and to the log file (if present).

    Parameters
    ----------
    ex_value : str
        Type of the exception.
    tb_data : str
        Traceback data.

    Examples
    --------
    >>> from ansys.aedt.core.desktop import exception_to_desktop
    >>> try:
    ...     raise RuntimeError("Example failure")
    ... except RuntimeError as exc:
    ...     exception_to_desktop(str(exc), exc.__traceback__)

    """
    tb_trace = traceback.format_tb(tb_data)
    tblist = tb_trace[0].split("\n")
    pyaedt_logger.error(str(ex_value))
    for el in tblist:
        pyaedt_logger.error(el)


def is_student_version(oDesktop: object) -> bool:
    """Check whether student version."""
    edt_root = Path(oDesktop.GetExeDir())
    if is_windows and Path(edt_root).is_dir():
        if any("ansysedtsv" in fn.lower() for fn in os.listdir(edt_root)):  # pragma no cover
            return True
    return False


class Desktop(PyAedtBase):
    """Provides the Ansys Electronics Desktop (AEDT) interface.

    Parameters
    ----------
    version : str, int, float, optional
        Version of AEDT to use. The default is ``None``, in which case the
        active setup or latest installed version is used.
        Examples of input values are ``261``, ``26.1``, ``2026.1``, ``"2026.1"``.
    non_graphical : bool, optional
        Whether to launch AEDT in non-graphical mode. The default
        is ``False``, in which case AEDT is launched in graphical mode.
        This parameter is ignored when a script is launched within AEDT.
    new_desktop : bool, optional
        Whether to launch an instance of AEDT in a new thread, even if
        another instance of the ``version`` is active on the machine.
        The default is ``True``.
    close_on_exit : bool, optional
        Whether to close AEDT on exit. The default is ``None``, which means the behavior is chosen automatically:

        - If ``Desktop`` is used in a context manager (``with`` statement), the context manager take
          precedence and AEDT will be closed on exit (equivalent to ``close_on_exit=True``).
        - If PyAEDT actually starts a new AEDT session, the session will be closed on exit (``close_on_exit=True``).
        - If PyAEDT connects to an existing AEDT session, the session will not be closed
          on exit (``close_on_exit=False``).

        A user-specified boolean (``True`` or ``False``) always overrides the automatic behavior.
    When ``Desktop`` is used outside a context manager, the ``release_desktop`` method arguments offer
        finer control over releasing and closing behavior.
    student_version : bool, optional
        Whether to open the AEDT student version. The default is
        ``False``.
    machine : str, optional
        Machine name to connect the oDesktop session to. This parameter works only in 2022 R2
        and later. The remote server must be up and running with the command
        ``"ansysedt.exe -grpcsrv portnum"``. If the machine is ``"localhost"``, the server also
        starts if not present.
    port : int, optional
        Port number on which to start the oDesktop communication on the already existing server.
        This parameter is ignored when creating a new server. It works only in 2022 R2 and
        later. The remote server must be up and running with the command ``"ansysedt.exe -grpcsrv portnum"``.
    aedt_process_id : int, optional
        Process ID for the instance of AEDT to point PyAEDT at. The default is
        ``None``. This parameter is only used when ``new_desktop = False``.

    Examples
    --------
    Launch AEDT 2026 R1 in non-graphical mode and initialize HFSS.

    >>> import ansys.aedt.core
    >>> desktop = ansys.aedt.core.Desktop(version="2026.1", non_graphical=False)
    PyAEDT INFO: pyaedt v...
    PyAEDT INFO: Python version ...
    >>> hfss = ansys.aedt.core.Hfss(design="HFSSDesign1")
    PyAEDT INFO: Project...
    PyAEDT INFO: Added design 'HFSSDesign1' of type HFSS.

    Launch AEDT 2025 R1 in graphical mode and initialize HFSS.

    >>> desktop = Desktop(261)
    PyAEDT INFO: pyaedt v...
    PyAEDT INFO: Python version ...
    >>> hfss = ansys.aedt.core.Hfss(design="HFSSDesign1")
    PyAEDT INFO: No project is defined. Project...

    """

    # _sessions = {}
    _invoked_from_design = False

    def __new__(cls, *args, **kwargs):
        # The following commented lines will be useful when we will need to search among multiple saved desktop.
        specified_version = (
            kwargs.get("specified_version")
            or kwargs.get("version")
            or settings.aedt_version
            or (None if (not args or args[0] is None) else args[0])
        )
        if "new_desktop_session" in kwargs or "new_desktop" in kwargs:
            new_desktop = kwargs.get("new_desktop_session") or kwargs.get("new_desktop")
        else:
            new_desktop = True if (not args or len(args) < 3) else args[2]

        # student_version = kwargs.get("student_version") or False if (not args or len(args)<5) else args[4]
        # machine = kwargs.get("machine") or "" if (not args or len(args)<6) else args[5]
        specified_version = _normalize_version_to_string(specified_version)
        settings.aedt_version = specified_version
        port = kwargs.get("port") or 0 if (not args or len(args) < 7) else args[6]
        aedt_process_id = kwargs.get("aedt_process_id") or None if (not args or len(args) < 8) else args[7]
        if not settings.remote_api:
            pyaedt_logger.info(f"Python version {sys.version}.")
        pyaedt_logger.info(f"PyAEDT version {__version__}.")
        if settings.use_multi_desktop and not inside_desktop_ironpython_console and new_desktop:
            pyaedt_logger.info("Initializing new Desktop session.")
            return object.__new__(cls)
        elif len(_desktop_sessions.keys()) > 0:
            if settings.use_multi_desktop and (port or aedt_process_id or specified_version):
                for el in list(_desktop_sessions.values()):
                    if (
                        (port != 0 and el.port == port)
                        or (aedt_process_id and el.aedt_process_id == aedt_process_id)
                        or (not port and not aedt_process_id and el.aedt_version_id == specified_version)
                    ):
                        return el
                return object.__new__(cls)
            sessions = list(_desktop_sessions.keys())
            try:
                process_id = _desktop_sessions[sessions[0]].odesktop.GetProcessID()
                pyaedt_logger.info(f"Returning found Desktop session with PID {process_id}!")
                cls._invoked_from_design = False
                return _desktop_sessions[sessions[0]]
            except Exception:
                del _desktop_sessions[sessions[0]]
                pyaedt_logger.info("Initializing new Desktop session.")
                return object.__new__(cls)
        else:
            message = "Initializing new Desktop session." if new_desktop else "Initializing Desktop session."
            pyaedt_logger.info(message)
            return object.__new__(cls)

    def __init__(
        self,
        version: str | None = None,
        non_graphical: bool | None = False,
        new_desktop: bool | None = True,
        close_on_exit: bool | None = None,
        student_version: bool | None = False,
        machine: str | None = None,
        port: int | None = 0,
        aedt_process_id: int | None = None,
    ) -> None:
        """Initialize desktop."""
        # Check if already initialized and returning object if so.
        result = self._check_if_initialized()
        if result:
            return
        # Initialize Desktop variables.

        if aedt_versions.is_pyaedt_in_edt():
            pyaedt_logger.info(f"PyAEDT is installed in Electronics Desktop {aedt_versions.pyaedt_edt_version}.")
            pyaedt_logger.info(f"Overriding requested version: {version}")
            version = aedt_versions.pyaedt_edt_version

        self.__closed = False
        self.__aedt_version_id = version
        self.__aedt_install_dir = None
        self.__aedt_process_id = (
            int(os.getenv("PYAEDT_PROCESS_ID")) if os.getenv("PYAEDT_PROCESS_ID", None) else aedt_process_id
        )
        self.__launched_by_pyaedt = False
        self.__non_graphical = (
            True if os.getenv("PYAEDT_NON_GRAPHICAL", "false").lower() in ("true", "1", "t") else non_graphical
        )
        self.__close_on_exit_arg = close_on_exit
        self.__machine = machine if machine else None
        self.__port = port if port is not None else 0
        self.__is_grpc_api = True
        self.__student_version = False
        self.__aedt_version_string = ""
        self.__starting_mode = "grpc"
        self.__new_desktop = (
            True if os.getenv("PYAEDT_DOC_GENERATION", "False").lower() in ("true", "1", "t") else new_desktop
        )

        env_port = os.getenv("PYAEDT_DESKTOP_PORT")
        if env_port and is_number(env_port) and int(env_port) != 0:
            self.__new_desktop = False
            self.__port = int(env_port)
            settings.logger.info(f"Desktop set to work on port {self.__port}")

        self.aedt_version_id = (
            str(os.getenv("PYAEDT_DESKTOP_VERSION"))
            if os.getenv("PYAEDT_DESKTOP_VERSION", None)
            else version
            if version
            else list(_desktop_sessions.values())[-1].aedt_version_id
            if _desktop_sessions
            else None
        )
        self.__desktop = None
        self._connected_app_instances = 0
        self.__logger = None
        self.__logfile = None

        # Check version arguments and installed AEDT versions.
        self.__check_version(version, student_version)

        self.logger.info(f"AEDT version {self.aedt_version_id}{' Student' if student_version else ''}.")

        # Determine the starting mode (grpc, com, or console) based on environment,
        # user preferences, and whether we are connecting to an existing session.
        self.check_starting_mode()

        if aedt_versions.is_pyaedt_in_edt():
            self.logger.info("PyAEDT launched from AEDT installation folder. Forcing grpc mode.")
            self.__starting_mode = "grpc"

        # Starting AEDT
        if "console" in self.__starting_mode:  # pragma no cover
            # technically not a startup mode, we have just to load oDesktop
            self.odesktop = sys.modules["__main__"].oDesktop
            try:
                self.non_graphical = self.odesktop.GetIsNonGraphical()
            except Exception:  # pragma: no cover
                self.non_graphical = non_graphical
            self.is_grpc_api = False
        else:
            settings.aedt_version = self.aedt_version_id
            if self.__starting_mode == "com":  # pragma no cover
                self.logger.info("Launching PyAEDT with CPython and PythonNET.")
                self.is_grpc_api = False
                self.new_desktop = new_desktop
                self.__init_dotnet()
            elif self.__starting_mode == "grpc":
                result = self.__init_grpc()
                if not result:
                    raise Exception("Failed to connect to AEDT via gRPC.")

        # Setting close_on_exit based on the logic above.
        # If PyAEDT attaches to a session close_on_exits defaults to False.
        if "console" in self.__starting_mode:
            self.__close_on_exit = False
        elif close_on_exit is None:
            self.__close_on_exit = self.new_desktop
        else:
            self.__close_on_exit = close_on_exit

        # Setup logging.
        self.__set_logger_file()

        if self.non_graphical:
            # If non-graphical, Desktop logging is not needed and can cause issues.
            self.logger.info("Non-graphical mode detected. Disabling Desktop logs.")
            settings.enable_desktop_logs = False

        self.__init_desktop()

        self._check_new_desktop(aedt_process_id, student_version)

        # Fix the self.aedt_version_string using the updated self.aedt_version_id
        self.aedt_version_string = self.aedt_version_string[:-6] + str(self.aedt_version_id)

        # save the current desktop session in the database
        _desktop_sessions[self.aedt_process_id] = self
        # Register the desktop closure to be called at exit unless asked not to.
        atexit.register(
            lambda: self.__release_and_close_desktop(
                close_projects=self.__close_on_exit, close_aedt_app=self.__close_on_exit
            )
        )

    @property
    def aedt_version_id(self) -> str | None:
        """Retrieve AEDT version from AEDT.

        Returns the AEDT major version as a string (``"2026.1"``). This value
        is cached during initialization and does not query AEDT. It does not include
        the service pack number.

        .. note::
            - ``aedt_version_id``: Returns the cached major version string set during
              initialization (e.g., ``"2026.1"``). Does not include service pack.
              Does not require a call to AEDT.
            - ``aedt_version``: Queries AEDT directly via ``oDesktop.GetVersion()``.
              Returns the full version including service pack (e.g., ``"2026.1.0"``).
              Requires an active AEDT connection.

        .. note::
            When working with application objects (``Hfss``, ``Maxwell3d``, etc.),
            use ``app.desktop_class.aedt_version_id`` to get the version string.
            The ``app.aedt_version_id`` property on application objects returns
            an environment variable name instead.

        Returns
        -------
        str
            AEDT major version string, without service pack.

        See Also
        --------
        aedt_version : Queries AEDT directly via ``oDesktop.GetVersion()``,
            returns full version with service pack.

        Examples
        --------
        >>> from ansys.aedt.core import Desktop
        >>> desktop = Desktop(version="2026.1")
        >>> desktop.aedt_version_id  # Major version only (cached)
        '2026.1'
        >>> desktop.aedt_version  # Full version with service pack
        '2026.1.4'

        """
        return self.__aedt_version_id

    @aedt_version_id.setter
    def aedt_version_id(self, value: str) -> None:
        if isinstance(value, int):
            value = f"20{str(value)[:2]}.{str(value)[2:3]}"
        elif isinstance(value, float):
            value = f"{value}"
        self.__aedt_version_id = value
        settings.aedt_version = value

    @property
    def aedt_version(self) -> str:
        """AEDT version queried directly from the running AEDT instance.

        This property calls ``GetVersion()`` to retrieve the full version
        string directly from the AEDT interface, including the service
        pack number.

        .. note::

            - ``aedt_version``: Queries AEDT directly via ``oDesktop.GetVersion()``.
              Returns the full version including service pack (``"2026.1.0"``).
              Requires an active AEDT connection.
            - ``aedt_version_id``: Returns the cached major version string set during
              initialization (``"2025.2"``). Does not include service pack.
              Does not require a call to AEDT.

        Returns
        -------
        str
            Full AEDT version string including service pack.

        References
        ----------
        >>> oDesktop.GetVersion

        Examples
        --------
        >>> from ansys.aedt.core import Desktop
        >>> desktop = Desktop(version="2025.2")
        >>> desktop.aedt_version  # Full version with service pack
        '2025.2.4'
        >>> desktop.aedt_version_id  # Major version only (cached)
        '2025.2'

        """
        return self.odesktop.GetVersion()

    @property
    def aedt_process_id(self) -> int:
        """Retrieve AEDT process id."""
        return self.__aedt_process_id

    @aedt_process_id.setter
    def aedt_process_id(self, value: int) -> None:
        self.__aedt_process_id = value

    @pyaedt_function_handler()
    def _check_if_initialized(self) -> bool:
        if getattr(self, "_initialized", None) is not None and self._initialized and self.odesktop:
            return True
        else:
            self._initialized = True
        self._initialized_from_design = True if Desktop._invoked_from_design else False
        Desktop._invoked_from_design = False
        return False

    @property
    def launched_by_pyaedt(self) -> bool:
        """Flag to check if AEDT was launched by PyAEDT.

        Examples
        --------
        >>> from ansys.aedt.core import Desktop
        >>> d = Desktop(non_graphical=True)
        >>> d.launched_by_pyaedt

        """
        return self.__launched_by_pyaedt

    @launched_by_pyaedt.setter
    def launched_by_pyaedt(self, value: bool) -> None:
        self.__launched_by_pyaedt = value

    @property
    def non_graphical(self) -> bool:
        """Whether AEDT is running in non-graphical mode.

        Examples
        --------
        >>> from ansys.aedt.core import Desktop
        >>> d = Desktop(non_graphical=True)
        >>> d.non_graphical

        """
        return self.__non_graphical

    @non_graphical.setter
    def non_graphical(self, value: bool) -> None:
        self.__non_graphical = value

    @property
    def close_on_exit(self) -> bool:
        """Whether AEDT will close on exit.

        Examples
        --------
        >>> from ansys.aedt.core import Desktop
        >>> d = Desktop(non_graphical=True, close_on_exit=False)
        >>> d.close_on_exit

        """
        return self.__close_on_exit

    @close_on_exit.setter
    def close_on_exit(self, value: bool) -> None:
        self.__close_on_exit = value

    @property
    def machine(self) -> str:
        """Machine name.

        Examples
        --------
        >>> from ansys.aedt.core import Desktop
        >>> d = Desktop(non_graphical=True)
        >>> d.machine

        """
        if self.__machine is None:
            self._check_machine()
        return self.__machine

    @machine.setter
    def machine(self, value: str) -> None:
        self.__machine = value

    @property
    def port(self) -> int:
        """Port number.

        Examples
        --------
        >>> from ansys.aedt.core import Desktop
        >>> d = Desktop(non_graphical=True)
        >>> d.port

        """
        return self.__port

    @port.setter
    def port(self, value: int) -> None:
        self.__port = value

    @property
    def is_grpc_api(self) -> bool:
        """Whether the connection is through gRPC API.

        Examples
        --------
        >>> from ansys.aedt.core import Desktop
        >>> d = Desktop(non_graphical=True)
        >>> d.is_grpc_api

        """
        return self.__is_grpc_api

    @is_grpc_api.setter
    def is_grpc_api(self, value: bool) -> None:
        self.__is_grpc_api = value

    @property
    def student_version(self) -> bool:
        """Whether AEDT is the student version.

        Examples
        --------
        >>> from ansys.aedt.core import Desktop
        >>> d = Desktop(non_graphical=True)
        >>> d.student_version

        """
        return self.__student_version

    @student_version.setter
    def student_version(self, value: bool) -> None:
        self.__student_version = value

    @property
    def new_desktop(self) -> bool:
        """Whether a new session will be started or not.

        Examples
        --------
        >>> from ansys.aedt.core import Desktop
        >>> d = Desktop(non_graphical=True, new_desktop=True)
        >>> d.new_desktop

        """
        return self.__new_desktop

    @new_desktop.setter
    def new_desktop(self, value: bool) -> None:
        self.__new_desktop = value

    @property
    def aedt_version_string(self) -> str:
        """AEDT version string.

        Examples
        --------
        >>> from ansys.aedt.core import Desktop
        >>> d = Desktop(non_graphical=True)
        >>> d.aedt_version_string

        """
        return self.__aedt_version_string

    @aedt_version_string.setter
    def aedt_version_string(self, value: str) -> None:
        self.__aedt_version_string = value

    @pyaedt_function_handler()
    def check_starting_mode(self) -> None:
        """Check the starting mode.

        Examples
        --------
        >>> from ansys.aedt.core import Desktop
        >>> d = Desktop(non_graphical=True)
        >>> d.check_starting_mode()

        """
        # start the AEDT opening decision tree
        # starting_mode can be one of these: "grpc", "com", "console_in", "console_out"

        # Delete SV for student version
        aedt_version_id = (
            self.aedt_version_id.replace("SV", "") if "SV" in (self.aedt_version_id or "") else self.aedt_version_id
        )

        if settings.remote_rpc_session:
            self.__starting_mode = "grpc"
        elif self.aedt_process_id and not self.new_desktop:  # pragma: no cover
            # connecting to an existing session has the precedence over use_grpc_api user preference
            sessions = active_sessions(
                version=self.aedt_version_id,
                student_version=self.student_version,
                non_graphical=self.non_graphical,
            )
            self.logger.debug(f"Available sessions: {sessions}")
            if self.aedt_process_id in sessions:
                if sessions[self.aedt_process_id] != -1:
                    self.__port = sessions[self.aedt_process_id]
                    self.__starting_mode = "grpc"
                else:
                    self.__starting_mode = "com"
                    self.logger.warning("DotNet COM mode is deprecated and will be soon removed. Use grpc instead.")
            else:
                raise ValueError(
                    f"The version specified ({self.aedt_version_id}) doesn't correspond "
                    "to the pid specified ({self.aedt_process_id})"
                )
        elif is_windows and "pythonnet" not in modules:
            self.__starting_mode = "grpc"
        elif is_linux:
            self.__starting_mode = "grpc"
        elif float(aedt_version_id) < 2022.2:  # pragma no cover
            raise Exception("Unsupported AEDT version")
        elif float(aedt_version_id) == 2022.2:  # pragma no cover
            if self.non_graphical:
                self.logger.disable_desktop_log()
            if self.machine and self.port:
                self.__starting_mode = "grpc"  # if the machine and port is specified, user wants to use gRPC
            elif settings.use_grpc_api is None:
                self.__starting_mode = "com"  # default if user doesn't specify use_grpc_api
            else:
                self.__starting_mode = "grpc" if settings.use_grpc_api else "com"
        elif float(aedt_version_id) > 2022.2:
            if settings.use_grpc_api is None:  # pragma no cover
                self.__starting_mode = "grpc"  # default if user doesn't specify use_grpc_api
            else:
                self.__starting_mode = "grpc" if settings.use_grpc_api else "com"
        else:  # pragma: no cover
            # it should not arrive here, it means that there is a starting case not covered by the decision tree
            raise Exception("Unsupported AEDT starting mode")

    @property
    def aedt_install_dir(self):
        """AEDT installation path.

        Examples
        --------
        >>> from ansys.aedt.core import Desktop
        >>> d = Desktop(non_graphical=True)
        >>> d.aedt_install_dir

        """
        return self.__aedt_install_dir

    @aedt_install_dir.setter
    def aedt_install_dir(self, value) -> None:
        self.__aedt_install_dir = value

    @pyaedt_function_handler()
    def _check_new_desktop(self, aedt_process_id, student_version):
        if aedt_process_id and self.aedt_process_id != aedt_process_id:  # pragma no cover
            raise Exception(
                f"AEDT started a new session instead of connecting to the session with pid: {aedt_process_id}"
            )

        current_is_student = is_student_version(self.odesktop)
        if student_version ^ current_is_student:
            self.__logger.warning(
                f"AEDT started as {'Student' if current_is_student else 'Regular'} version, "
                f"but requested as {'Student' if student_version else 'Regular'} version."
            )
        self.student_version = current_is_student

    def __enter__(self):
        return self

    def __exit__(
        self,
        ex_type: type[BaseException] | None,
        ex_value: BaseException | None,
        ex_traceback: TracebackType | None,
    ) -> None:  # pragma no cover
        # Write the trace stack to the log file if an exception occurred in the main script.
        if ex_type:
            self.__exception(ex_value, ex_traceback)
        if self.__close_on_exit_arg is None:
            should_close = True  # context manager default
        else:
            should_close = self.__close_on_exit_arg  # user choice
        if should_close:
            self.close_desktop()
            self.__closed = True
        else:
            self.release_desktop(False, False)
            self.__closed = True

    @pyaedt_function_handler()
    def __getitem__(self, project_design_name):
        """Get the application interface object (Hfss, Icepak, Maxwell3D...) for a given project name and design name.

        Parameters
        ----------
        project_design_name : List
            Project and design name.

        Returns
        -------
        :class:Application interface
            Returns None if project and design name are not found.

        """
        from ansys.aedt.core import get_pyaedt_app

        if len(project_design_name) != 2:
            return None
        if isinstance(project_design_name[0], int) and project_design_name[0] < len(self.project_list):
            projectname = self.project_list[project_design_name[0]]
        elif isinstance(project_design_name[0], str) and project_design_name[0] in self.project_list:
            projectname = project_design_name[0]
        else:
            return None

        initial_oproject = self.active_project()
        if initial_oproject.GetName() != projectname:  # pragma no cover
            self.active_project(projectname)

        if isinstance(project_design_name[1], int) and project_design_name[1] < len(self.design_list()):
            designname = self.design_list()[project_design_name[1]]
        elif isinstance(project_design_name[1], str) and project_design_name[1] in self.design_list():
            designname = project_design_name[1]
        else:
            return None

        return get_pyaedt_app(projectname, designname, self)

    # ################################## #
    #             Properties             #
    # ################################## #

    @property
    @min_aedt_version("2023.2")
    def are_there_simulations_running(self) -> float:
        """Check if there are simulation running.

        Returns
        -------
        float

        Examples
        --------
        >>> from ansys.aedt.core import Desktop
        >>> d = Desktop(non_graphical=True)
        >>> d.are_there_simulations_running

        """
        return self.odesktop.AreThereSimulationsRunning()

    @property
    def current_version(self) -> str:
        """Current AEDT version.

        Examples
        --------
        >>> from ansys.aedt.core import Desktop
        >>> d = Desktop(non_graphical=True)
        >>> d.current_version

        """
        return aedt_versions.current_version

    @property
    def current_student_version(self) -> str:
        """Current AEDT student  version.

        Examples
        --------
        >>> from ansys.aedt.core import Desktop
        >>> desktop = Desktop(version="2026.1")
        >>> desktop.current_student_version

        """
        return aedt_versions.current_student_version

    @property
    def installed_versions(self) -> dict:
        """Dictionary of AEDT versions installed on the system and their installation paths.

        Examples
        --------
        >>> from ansys.aedt.core import Desktop
        >>> desktop = Desktop(version="2026.1")
        >>> desktop.installed_versions

        """
        return aedt_versions.installed_versions

    @property
    def install_path(self) -> str:
        """Installation path for AEDT.

        Examples
        --------
        >>> from ansys.aedt.core import Desktop
        >>> desktop = Desktop(version="2026.1")
        >>> desktop.install_path

        """
        version_key = settings.aedt_version
        try:
            return self.installed_versions[version_key]
        except Exception:  # pragma: no cover
            return self.installed_versions[version_key + "CL"]

    @pyaedt_function_handler()
    def get_example(self, example_name: str, folder_name: str | None = ".") -> Path:
        """Retrieve the path to a built-in example project.

        Parameters
        ----------
        example_name : str
            Name of the example for which the full path is desired.
        folder_name : str, optional
            Name of the subfolder in the ``"Examples"`` folder where the example having
            ``example_name`` can be found. The default is ``"."`` which points to
            ``self.install_path / "Examples"``

        Returns
        -------
        pathlib.Path
            Return the path to the example file if found, otherwise ``None``.

        Examples
        --------
        Create a copy of a built-in example.

        >>> import shutil
        >>> from ansys.aedt.core import Desktop
        >>> from pathlib import Path
        >>> working_folder = Path("C:/") / "path" / "to" / "target_folder"  # Windows
        >>> d = Desktop(version=261)
        >>> example_path = d.get_example("5G_SIW_Aperture_Antenna")
        >>> new_project = working_folder / example_path.name
        >>> working_folder.mkdir(parents=True, exist_ok=True)
        >>> shutil.copytree(example_path, new_project)  # Copy example to new working folder.

        """
        root = Path(self.install_path) / "Examples" / folder_name

        # Gather all files
        all_files = [f for f in root.rglob("*") if f.is_file() and not f.suffix.lower() == ".pdf"]

        # Normalize names for fuzzy matching
        filenames = [f.name.lower() for f in all_files]
        name_lower = example_name.lower()

        # Get close matches
        close = get_close_matches(name_lower, filenames, n=1, cutoff=0.6)

        if close:
            match_name = close[0]
            # Find the original Path object that matches the filename (case-insensitive)
            for file in all_files:
                if file.name.lower() == match_name:
                    return file.resolve()

    @property
    def logger(self) -> Logger:
        """AEDT logger.

        Examples
        --------
        >>> from ansys.aedt.core import Desktop
        >>> desktop = Desktop(version="2026.1")
        >>> desktop.logger.info("PyAEDT desktop ready")

        """
        if self.__logger is None:
            self.__logger = pyaedt_logger
            if settings.enable_screen_logs:
                self.__logger.enable_stdout_log()
            else:
                self.__logger.disable_stdout_log()
            if settings.enable_file_logs:
                self.__logger.enable_log_on_file()
            else:
                self.__logger.disable_log_on_file()
            if settings.enable_desktop_logs:
                self.__logger.enable_desktop_log()
            else:
                self.__logger.disable_desktop_log()
        return self.__logger

    @property
    def odesktop(self) -> "_ODesktop" | None:
        """AEDT instance containing all projects and designs.

        Returns
        -------
        _ODesktop or None
            The connected AEDT desktop object, or ``None`` when no desktop is
            currently available.

        Examples
        --------
        Get the COM object representing the desktop.

        >>> from ansys.aedt.core import Desktop
        >>> d = Desktop()
        >>> d.odesktop

        """
        if settings.use_grpc_api:
            tries = 0
            while tries < 5:
                try:
                    self.__desktop = self.grpc_plugin.odesktop
                    if self.__desktop is None:
                        raise Exception("No Desktop")
                    return self.__desktop
                except Exception:
                    self.grpc_plugin.recreate_application(True)
                    tries += 1
                    time.sleep(1)
        return self.__desktop

    @odesktop.setter
    def odesktop(self, val: "_ODesktop" | None) -> None:
        self.__desktop = val

    @property
    def messenger(self) -> Logger:
        """Messenger manager for the AEDT logger.

        Examples
        --------
        >>> from ansys.aedt.core import Desktop
        >>> desktop = Desktop(version="2026.1")
        >>> desktop.messenger.info("Desktop connected")

        """
        return pyaedt_logger

    @property
    def personallib(self) -> str:
        """PersonalLib directory.

        Returns
        -------
        str
            Full absolute path for the ``PersonalLib`` directory.

        Examples
        --------
        >>> from ansys.aedt.core import Desktop
        >>> desktop = Desktop(version="2026.1")
        >>> desktop.personallib

        """
        return self.odesktop.GetPersonalLibDirectory()

    @property
    def global_project_directory(self) -> str:
        """AEDT project directory.

        Returns
        -------
        str
            Full absolute path for the ``ProjectDirectory`` directory.

        Examples
        --------
        >>> from ansys.aedt.core import Desktop
        >>> desktop = Desktop(version="2026.1")
        >>> desktop.global_project_directory

        """
        return self.odesktop.GetProjectDirectory()

    @global_project_directory.setter
    def global_project_directory(self, value: str | Path) -> None:
        self.odesktop.SetProjectDirectory(str(value))

    @property
    def temp_directory(self) -> str:
        """AEDT temp directory.

        Returns
        -------
        str
            Full absolute path for the ``TempDirectory`` directory.

        Examples
        --------
        >>> from ansys.aedt.core import Desktop
        >>> desktop = Desktop(version="2026.1")
        >>> desktop.temp_directory

        """
        return self.odesktop.GetTempDirectory()

    @temp_directory.setter
    def temp_directory(self, value: str | Path) -> None:
        self.odesktop.SetTempDirectory(str(value))

    @property
    def src_dir(self) -> str:
        """Python source directory.

        Returns
        -------
        str
            Full absolute path for the ``python`` directory.

        Examples
        --------
        >>> from ansys.aedt.core import Desktop
        >>> desktop = Desktop(version="2026.1")
        >>> desktop.src_dir

        """
        return Path(__file__)

    @property
    def syslib(self) -> str:
        """SysLib directory.

        Returns
        -------
        str
            Full absolute path for the ``SysLib`` directory.

        Examples
        --------
        >>> from ansys.aedt.core import Desktop
        >>> desktop = Desktop(version="2026.1")
        >>> desktop.syslib

        """
        return self.odesktop.GetLibraryDirectory()

    @property
    def pyaedt_dir(self) -> str:
        """PyAEDT directory.

        Returns
        -------
        str
           Full absolute path for the ``pyaedt`` directory.

        Examples
        --------
        >>> from ansys.aedt.core import Desktop
        >>> desktop = Desktop(version="2026.1")
        >>> desktop.pyaedt_dir

        """
        return Path(__file__).parent

    @property
    def userlib(self) -> str:
        """UserLib directory.

        Returns
        -------
        str
            Full absolute path for the ``UserLib`` directory.

        Examples
        --------
        >>> from ansys.aedt.core import Desktop
        >>> desktop = Desktop(version="2026.1")
        >>> desktop.userlib

        """
        return self.odesktop.GetUserLibDirectory()

    @property
    def grpc_mode(self) -> str:
        """Retrieve gRPC mode."""
        server_args: _ServerArgs = _get_grpcsrv_args(self.machine, self.port)
        return server_args.mode

    # ############################################ #
    #                Public methods                #
    # ############################################ #

    @pyaedt_function_handler()
    def active_design(
        self, project_object: object | None = None, name: str | None = None, design_type: str | None = None
    ) -> object | None:
        """Get the active design.

        Parameters
        ----------
        project_object : optional
            AEDT project object. The default is ``None``, in which case the active project is used.

        name : str, optional
            Name of the design to make active.
            The default is ``None``, in which case the active design is returned.

        design_type : str, optional
            Name of the active design to make active.
            The default is ``None``, in which case the active design is returned.

        References
        ----------
        >>> oProject.GetActiveDesign
        >>> oProject.SetActiveDesign

        Examples
        --------
        >>> from ansys.aedt.core import Desktop
        >>> desktop = Desktop(version="2026.1")
        >>> project = desktop.active_project()
        >>> desktop.active_design(project)

        """
        if not project_object:
            project_object = self.active_project()
        if not project_object:
            return None
        if not name:
            active_design = None
            try:
                active_design = project_object.GetActiveDesign()
            except Exception:
                active_design = project_object.SetActiveDesign(self.design_list(project_object.GetName())[0])
            finally:
                if not active_design and self.design_list(project_object.GetName()):
                    active_design = project_object.SetActiveDesign(self.design_list(project_object.GetName())[0])
        else:
            try:
                active_design = project_object.SetActiveDesign(name)
            except Exception:
                return None
        if is_linux and settings.aedt_version == "2024.1" and design_type == "Circuit Design":  # pragma: no cover
            time.sleep(1)
            self.close_windows()
        warning_msg = f"Active Design set to {active_design.GetName()}"
        pyaedt_logger.info(warning_msg)
        return active_design

    @pyaedt_function_handler()
    def active_project(self, name: str | None = None) -> object | None:
        """Get the active project.

        Parameters
        ----------
        name : str, optional
            Name of the active project to make active.
            The default is ``None``, in which case the active project is returned.

        References
        ----------
        >>> oDesktop.GetActiveProject
        >>> oDesktop.SetActiveProject

        Examples
        --------
        >>> from ansys.aedt.core import Desktop
        >>> desktop = Desktop(version="2026.1")
        >>> desktop.active_project()

        """
        if not name:
            active_project = self.odesktop.GetActiveProject()
            if not active_project and self.project_list:
                active_project = self.odesktop.SetActiveProject(self.project_list[0])
        else:
            try:
                active_project = self.odesktop.SetActiveProject(name)
            except Exception:
                self.logger.error(f"Failed to set active project to {name}")
                self.logger.error(f"Current available projects: {self.project_list}")
                return None
        if is_linux and settings.aedt_version == "2024.1":  # pragma: no cover
            time.sleep(1)
            self.close_windows()
        return active_project

    @property
    def active_project_name(self) -> str | None:
        """Get the name of the active project.

        Examples
        --------
        >>> from ansys.aedt.core import Desktop
        >>> desktop = Desktop(version="2026.1")
        >>> desktop.active_project_name

        """
        active_project = self.active_project()
        if not active_project:
            return None

        try:
            return active_project.GetName()
        except Exception:
            return None

    @property
    def active_design_name(self) -> str | None:
        """Get the display name of the active design.

        Examples
        --------
        >>> from ansys.aedt.core import Desktop
        >>> desktop = Desktop(version="2026.1")
        >>> desktop.active_design_name

        """
        project_name = self.active_project_name
        if not project_name:
            return None
        if not self.design_list(project_name):
            return None

        active_project = self.active_project(project_name)
        active_design = self.active_design(active_project)
        return _get_design_display_name(active_design)

    @pyaedt_function_handler()
    def close_windows(self) -> bool:
        """Close all windows.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oDesktop.CloseAllWindows

        Examples
        --------
        >>> from ansys.aedt.core import Desktop
        >>> desktop = Desktop(version="2026.1")
        >>> desktop.close_windows()

        """
        self.odesktop.CloseAllWindows()
        return True

    @property
    def project_list(self):
        """Get a list of projects.

        Returns
        -------
        List
            List of projects.

        Examples
        --------
        >>> from ansys.aedt.core import Desktop
        >>> desktop = Desktop(version="2026.1")
        >>> desktop.project_list

        """
        return list(self.odesktop.GetProjectList())

    @pyaedt_function_handler()
    def analyze_all(self, project: str | None = None, design: str | None = None) -> bool:  # pragma: no cover
        """Analyze all setups in a project.

        Parameters
        ----------
        project : str, optional
            Project name. The default is ``None``, in which case the active project
            is used.
        design : str, optional
            Design name. The default is ``None``, in which case all designs in
            the project are analyzed.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        Examples
        --------
        >>> from ansys.aedt.core import Desktop
        >>> desktop = Desktop(version="2026.1")
        >>> desktop.analyze_all()

        """
        if not project:
            oproject = self.active_project()
        else:
            oproject = self.active_project(project)
        if oproject:
            if not design:
                oproject.AnalyzeAll()
            else:
                odesign = self.active_design(oproject, design)
                if odesign:
                    odesign.AnalyzeAll()
        return True

    @pyaedt_function_handler()
    def clear_messages(self) -> bool:
        """Clear all AEDT messages.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        Examples
        --------
        >>> from ansys.aedt.core import Desktop
        >>> desktop = Desktop(version="2026.1")
        >>> desktop.clear_messages()

        """
        self.odesktop.ClearMessages("", "", 3)
        return True

    @pyaedt_function_handler()
    def save_project(self, project_name: str | None = None, project_path: str | Path | None = None) -> bool:
        """Save the project.

        Parameters
        ----------
        project_name : str, optional
            Project name. The default is ``None``, in which case the active project
            is used.
        project_path : str, Path, optional
            Full path to the project. The default is ``None``, in which case the current project is saved.
            If a path is provided, "save as" is used.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        Examples
        --------
        >>> from ansys.aedt.core import Desktop
        >>> desktop = Desktop(version="2026.1")
        >>> desktop.save_project(project_path=r"C:\\Projects\\MyProject.aedt")

        """
        if not project_name:
            oproject = self.odesktop.GetActiveProject()
            project_name = oproject.GetName()
        else:
            oproject = self.odesktop.SetActiveProject(project_name)
        if project_path:
            project_path = Path(project_path)
            # check if the path ends with a file (by verifying if it has an extension)
            if project_path.suffix:
                final_path = project_path
            else:
                final_path = project_path / (project_name + ".aedt")
            oproject.SaveAs(str(final_path), True)
        else:
            oproject.Save()
        return True

    @pyaedt_function_handler()
    def project_path(self, project_name: str | None = None) -> str | None:
        """Get the path to the project.

        Parameters
        ----------
        project_name : str, optional
            Project name. The default is ``None``, in which case the active
            project is used.

        Returns
        -------
        str
            Path to the project.

        Examples
        --------
        >>> from ansys.aedt.core import Desktop
        >>> desktop = Desktop(version="2026.1")
        >>> desktop.project_path()

        """
        if not project_name:
            oproject = self.active_project()
        else:
            oproject = self.active_project(project_name)
        if oproject:
            return oproject.GetPath()
        return None

    @pyaedt_function_handler()
    def design_list(self, project: str | None = None) -> list[str]:
        """Get a list of the designs.

        Parameters
        ----------
        project : str, optional
            Project name. The default is ``None``, in which case the active
            project is used.

        Returns
        -------
        List
            List of the designs.

        Examples
        --------
        >>> from ansys.aedt.core import Desktop
        >>> desktop = Desktop(version="2026.1")
        >>> desktop.design_list()

        """
        updateddeslist = []
        if not project:
            oproject = self.active_project()
        else:
            oproject = self.active_project(project)
        if oproject:
            deslist = list(oproject.GetTopDesignList())
            for el in deslist:
                m = re.search(r"[^;]+$", el)
                updateddeslist.append(m.group(0))
        return updateddeslist

    @pyaedt_function_handler()
    def design_type(self, project_name: str | None = None, design_name: str | None = None) -> str:
        """Get the type of design.

        Parameters
        ----------
        project_name : str, optional
            Project name. The default is ``None``, in which case the active
            project is used.
        design_name : str, optional
            Design name. The default is ``None``, in which case the active
            design is used.

        Returns
        -------
        str
            Design type.

        Examples
        --------
        >>> from ansys.aedt.core import Desktop
        >>> desktop = Desktop(version="2026.1")
        >>> desktop.design_type()

        """
        if not project_name:
            oproject = self.active_project()
        else:
            oproject = self.active_project(project_name)
        if not oproject:  # pragma: no cover
            return ""
        if not design_name:
            odesign = self.active_design(oproject)
        else:
            odesign = self.active_design(oproject, design_name)
        if odesign:
            return odesign.GetDesignType()
        else:  # pragma: no cover
            return ""

    def __exception(self, ex_value, tb_data):  # pragma: no cover
        """Write the trace stack to AEDT when a Python error occurs.

        Parameters
        ----------
        ex_value : str
            Type of the exception.
        tb_data : str
            Traceback data.

        Returns
        -------
        str
            Type of the exception.

        """
        tb_trace = traceback.format_tb(tb_data)
        tblist = tb_trace[0].split("\n")
        self.logger.error(str(ex_value))
        for el in tblist:
            if el:
                self.logger.error(el)

        return str(ex_value)

    @pyaedt_function_handler()
    def load_project(self, project_file: str | Path, design_name: str | None = None) -> bool | object:
        """Open an AEDT project based on a project and optional design.

        Parameters
        ----------
        project_file : str or :class:`pathlib.Path`
            Full path and name for the project.
        design_name : str, optional
            Design name. The default is ``None``.

        Returns
        -------
        :def :`ansys.aedt.core.Hfss`
            Any of the PyAEDT App initialized.

        References
        ----------
        >>> oDesktop.OpenProject

        Examples
        --------
        >>> from ansys.aedt.core import Desktop
        >>> desktop = Desktop(version="2026.1")
        >>> desktop.load_project(project_file=r"C:\\Projects\\MyProject.aedt")

        """
        project_file = Path(project_file)
        project_file_stem = project_file.stem

        if project_file_stem in self.project_list:
            proj = self.active_project(project_file_stem)
        else:
            lock_file = str(project_file) + ".lock"
            if Path(lock_file).exists():
                raise RuntimeError("Project is locked. Close or remove the lock before proceeding.")
            proj = self.odesktop.OpenProject(str(project_file))
        if proj:
            active_design = self.active_design(proj)
            if design_name and design_name in proj.GetChildNames():  # pragma: no cover
                return self[[proj.GetName(), design_name]]
            elif active_design:
                aedt_design_name = active_design.GetName()
                if ";" in aedt_design_name:
                    # This is for circuit and layout designs
                    aedt_design_name = aedt_design_name.split(";")[1]
                return self[[proj.GetName(), aedt_design_name]]
            return True
        else:  # pragma: no cover
            return False

    @pyaedt_function_handler()
    def __release_aedt_application(self, pid, is_grpc_api) -> bool:
        """Release the AEDT API.

        Parameters
        ----------
        desktop_class : :class:ansys.aedt.core.desktop.Desktop
            Desktop class.
        pid : int
            Process ID of the desktop app that is being closed.
        is_grpc_api : bool
            Whether the active AEDT session is gRPC or COM.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        """
        if settings.remote_rpc_session or (settings.aedt_version >= "2022.2" and is_grpc_api):
            for k, d in _desktop_sessions.items():
                if k == pid:
                    if settings.use_multi_desktop:
                        d.grpc_plugin.recreate_application(True)
                    d.grpc_plugin.Release(own_handles_only=settings.release_own_handles_only)
                    return True
        elif not inside_desktop_ironpython_console:  # pragma: no cover
            try:
                scopeID = 0
                while scopeID <= 5:
                    self.COMUtil.ReleaseCOMObjectScope(self.COMUtil.PInvokeProxyAPI, scopeID)
                    scopeID += 1
            except Exception:
                pyaedt_logger.warning(
                    "Something went wrong releasing AEDT. Exception in `_main.COMUtil.ReleaseCOMObjectScope`."
                )
        return True

    @pyaedt_function_handler()
    def __close_aedt_application(self, pid, is_grpc_api) -> bool:
        """Close the AEDT application.

        Parameters
        ----------
        desktop_class : :class:ansys.aedt.core.desktop.Desktop
            Desktop class.
        pid : int
            Process ID of the desktop app that is being closed.
        is_grpc_api : bool
            Whether the active AEDT session is gRPC or COM.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        """
        if settings.remote_rpc_session or (settings.aedt_version >= "2022.2" and is_grpc_api):
            try:
                if settings.use_multi_desktop:  # pragma: no cover
                    os.kill(pid, 9)
                else:
                    self.odesktop.QuitApplication()
                    if self.is_grpc_api:
                        self.grpc_plugin.Release()
                    timeout = 20
                    while pid in active_sessions():
                        time.sleep(1)
                        if timeout == 0:
                            os.kill(pid, 9)
                            break
                        timeout -= 1
                    self.grpc_plugin = None
                    self.odesktop = None
                return True
            except Exception:  # pragma: no cover
                warnings.warn("Something went wrong closing AEDT. Exception in `_main.oDesktop.QuitApplication()`.")
        elif not inside_desktop_ironpython_console:  # pragma: no cover
            try:
                if settings.use_multi_desktop:
                    self.odesktop.QuitApplication()
                else:
                    os.kill(pid, 9)
            except Exception:  # pragma: no cover
                warnings.warn("Something went wrong closing AEDT. Exception in `os.kill(pid, 9)`.")
                return False
        if not settings.remote_rpc_session:  # pragma: no cover
            timeout = 10
            while pid in active_sessions():
                time.sleep(1)
                timeout -= 1
                if timeout == 0:
                    try:
                        os.kill(pid, 9)
                        return True
                    except Exception:  # pragma: no cover
                        warnings.warn(
                            "Something went wrong closing AEDT. Exception in `os.kill(pid, 9)` after timeout."
                        )
                        return False
        return True

    def __del__(self):
        """Release AEDT and delete PyAEDT object.

        Destructors must never raise. Use getattr with defaults and suppress
        all exceptions to avoid unraisable exceptions during interpreter
        shutdown or when objects are only partially initialized.
        """
        try:
            close_val = getattr(self, "close_on_exit", getattr(self, "_Desktop__close_on_exit", True))
            try:
                self.__release_and_close_desktop(close_val, close_val)
            except Exception:  # nosec B110
                # Suppress exceptions raised during cleanup in destructor
                pass
        except Exception:
            # Defensive: ensure destructor never raises
            return

    @pyaedt_function_handler()
    def __release_and_close_desktop(self, close_projects, close_aedt_app):
        """Internal method performing common operations when releasing or closing AEDT.

        Parameters
        ----------
        close_projects : bool, optional
            Whether to close the AEDT projects that are open in the session.
        close_aedt_app : bool, optional
            Whether to close the active AEDT session on exiting AEDT.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        """
        # Handle case were the desktop has been released and properties have already been deleted
        if self.__closed is True:  # pragma no cover
            return True
        if self.is_grpc_api and settings.use_multi_desktop:
            try:
                self.grpc_plugin.recreate_application(True)
            except GrpcApiError:  # pragma no cover
                self.logger.warning("Desktop is already closed.")
                return False

        self.logger._desktop_class = None
        self.logger._oproject = None
        self.logger._odesign = None
        if os.getenv("PYAEDT_DOC_GENERATION", "False").lower() in ("true", "1", "t"):  # pragma: no cover
            close_projects = True
            close_aedt_app = True

        for edb_object in _edb_sessions:
            try:
                edb_object.close()
            except Exception:  # pragma: no cover
                self.logger.warning("Failed to close Edb object.")

        if close_projects and "PYTEST_CURRENT_TEST" not in os.environ:
            projects = self.project_list
            for project in projects:
                try:
                    self.odesktop.CloseProject(project)
                except Exception:  # pragma: no cover
                    self.logger.warning(f"Failed to close Project {project}")

        if close_aedt_app:
            result = self.__close_aedt_application(self.aedt_process_id, self.is_grpc_api)
        else:
            result = self.__release_aedt_application(self.aedt_process_id, self.is_grpc_api)

        if not result:  # pragma: no cover
            self.logger.error("Error releasing desktop.")
            return False

        if close_aedt_app:
            self.logger.info("Desktop has been released and closed.")
        else:
            self.logger.info("Desktop has been released.")
        if self.aedt_process_id in _desktop_sessions:
            del _desktop_sessions[self.aedt_process_id]

        gc.collect()
        self.__closed = True
        return result

    @pyaedt_function_handler()
    def release_desktop(self, close_projects: bool | None = True, close_on_exit: bool | None = True) -> bool:
        """Release AEDT.

        Parameters
        ----------
        close_projects : bool, optional
            Whether to close the AEDT projects that are open in the session.
            The default is ``True``.
        close_on_exit : bool, optional
            Whether to close the active AEDT session on exiting AEDT.
            The default is ``True``.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        Examples
        --------
        >>> import ansys.aedt.core
        >>> desktop = ansys.aedt.core.Desktop("2026.1")
        PyAEDT INFO: pyaedt v...
        PyAEDT INFO: Python version ...
        >>> desktop.release_desktop(close_projects=False)  # doctest: +SKIP

        """
        return self.__release_and_close_desktop(close_projects, close_on_exit)

    def close_desktop(self) -> bool:
        """Close all projects and shut down AEDT.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        Examples
        --------
        >>> import ansys.aedt.core
        >>> desktop = ansys.aedt.core.Desktop("2026.1")
        PyAEDT INFO: pyaedt v...
        PyAEDT INFO: Python version ...
        >>> desktop.close_desktop()  # doctest: +SKIP

        """
        return self.__release_and_close_desktop(close_projects=True, close_aedt_app=True)

    def enable_autosave(self, interval: int | None = None) -> bool:
        """Enable autosave.

        Parameters
        ----------
        interval : int, optional
            Number of edits between autosaves. The default is ``None``, in which case the current interval is unchanged.

        Examples
        --------
        >>> from ansys.aedt.core import Desktop
        >>> desktop = Desktop()
        >>> desktop.enable_autosave(interval=10)

        """
        if interval is not None:
            if interval < 1:
                raise ValueError("Interval must be 1 or more.")
            self.odesktop.SetRegistryInt("Desktop/Settings/ProjectOptions/AutoSaveInterval", interval)
        self.odesktop.EnableAutoSave(True)
        return True

    def disable_autosave(self) -> None:
        """Disable the autosave option.

        Examples
        --------
        >>> from ansys.aedt.core import Desktop
        >>> desktop = Desktop()
        >>> desktop.disable_autosave()

        """
        self.odesktop.EnableAutoSave(False)

    @property
    def autosave_enabled(self) -> bool:
        """Whether autosave is enabled.

        Returns
        -------
        bool
            ``True`` when autosave is enabled, ``False`` otherwise.

        Examples
        --------
        >>> import ansys.aedt.core
        >>> desktop = ansys.aedt.core.Desktop("2026.1")
        PyAEDT INFO: pyaedt v...
        PyAEDT INFO: Python version ...
        >>> desktop.autosave_enabled  # doctest: +SKIP

        """
        return self.odesktop.GetRegistryInt("Desktop/Settings/ProjectOptions/DoAutoSave") == 1

    @property
    def autosave_interval(self) -> int:
        """Number of edits between autosaves.

        Returns
        -------
        int

        Examples
        --------
        >>> import ansys.aedt.core
        >>> desktop = ansys.aedt.core.Desktop("2026.1")
        PyAEDT INFO: pyaedt v...
        PyAEDT INFO: Python version ...
        >>> desktop.autosave_interval  # doctest: +SKIP

        """
        return self.odesktop.GetRegistryInt("Desktop/Settings/ProjectOptions/AutoSaveInterval")

    def change_license_type(self, license_type: str | None = "Pool") -> bool:  # pragma: no cover
        """Change the license type.

        Parameters
        ----------
        license_type : str, optional
            Type of the license. The options are ``"Pack"`` and ``"Pool"``.
            The default is ``"Pool"``.

        Returns
        -------
        bool
           ``True``.

            .. note::
               Because of an API limitation, this method returns ``True`` even when the key is wrong.

        Examples
        --------
        >>> from ansys.aedt.core import Desktop
        >>> desktop = Desktop(version="2026.1")
        >>> desktop.change_license_type("Pool")

        """
        try:
            self.odesktop.SetRegistryString("Desktop/Settings/ProjectOptions/HPCLicenseType", license_type)
            return True
        except Exception:
            return False

    def enable_optimetrics(self) -> bool:  # pragma: no cover
        """Enable optimetrics.

        Returns
        -------
        bool
           ``True`` when successful, ``False`` when failed.

        Examples
        --------
        >>> from ansys.aedt.core import Desktop
        >>> desktop = Desktop(version="2026.1")
        >>> desktop.enable_optimetrics()

        """
        try:
            return self.change_registry_key("Desktop/Settings/ProjectOptions/EnableLegacyOptimetricsTools", 1)
        except Exception:
            self.logger.error("Failed to enable optimetrics.")
            return False

    def disable_optimetrics(self) -> bool:  # pragma: no cover
        """Disable optimetrics.

        Returns
        -------
        bool
           ``True`` when successful, ``False`` when failed.

        Examples
        --------
        >>> from ansys.aedt.core import Desktop
        >>> desktop = Desktop(version="2026.1")
        >>> desktop.disable_optimetrics()

        """
        try:
            return self.change_registry_key("Desktop/Settings/ProjectOptions/EnableLegacyOptimetricsTools", 0)
        except Exception:
            self.logger.error("Failed to disable optimetrics.")
            return False

    def change_registry_key(self, key_full_name: str, key_value: str | int) -> bool:
        """Change an AEDT registry key to a new value.

        Parameters
        ----------
        key_full_name : str
            Full name of the AEDT registry key.
        key_value : str, int
            Value for the AEDT registry key.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        Examples
        --------
        >>> from ansys.aedt.core import Desktop
        >>> desktop = Desktop(version="2026.1")
        >>> desktop.change_registry_key("Desktop/Settings/ProjectOptions/EnableLegacyOptimetricsTools", 1)

        """
        if isinstance(key_value, str):
            try:
                self.odesktop.SetRegistryString(key_full_name, key_value)
                self.logger.info(f"Key {key_full_name} correctly changed.")
                return True
            except Exception:
                self.logger.warning(f"Error setting up Key {key_full_name}.")
                return False
        elif isinstance(key_value, int):
            try:
                self.odesktop.SetRegistryInt(key_full_name, key_value)
                self.logger.info(f"Key {key_full_name} correctly changed.")
                return True
            except Exception:
                self.logger.warning(f"Error setting up Key {key_full_name}.")
                return False
        else:
            self.logger.warning("Key value must be an integer or string.")
            return False

    def change_active_dso_config_name(
        self, product_name: str | None = "HFSS", config_name: str | None = "Local"
    ) -> bool:  # pragma: no cover
        """Change a specific registry key to a new value.

        Parameters
        ----------
        product_name : str, optional
            Name of the tool to apply the active configuration to. The default is
            ``"HFSS"``.
        config_name : str, optional
            Name of the configuration to apply. The default is ``"Local"``.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        Examples
        --------
        >>> from ansys.aedt.core import Desktop
        >>> desktop = Desktop(version="2026.1")
        >>> desktop.change_active_dso_config_name(product_name="HFSS", config_name="Local")

        """
        try:
            self.change_registry_key(f"Desktop/ActiveDSOConfigurations/{product_name}", config_name)
            self.logger.info(f"Configuration Changed correctly to {config_name} for {product_name}.")
            return True
        except Exception:
            self.logger.warning(f"Error Setting Up Configuration {config_name} for {product_name}.")
            return False

    def change_registry_from_file(
        self, registry_file: str, make_active: bool | None = True
    ) -> bool:  # pragma: no cover
        """Apply desktop registry settings from an ACF file.

        One way to get an ACF file is to export a configuration from the AEDT UI and then edit and reuse it.

        Parameters
        ----------
        registry_file : str
            Full path to the ACF file.
        make_active : bool, optional
            Whether to set the imported configuration as active. The default is ``True``.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        Examples
        --------
        >>> from ansys.aedt.core import Desktop
        >>> desktop = Desktop(version="2026.1")
        >>> desktop.change_registry_from_file(registry_file=r"C:\\Configs\\DesktopConfig.acf")

        """
        try:
            self.odesktop.SetRegistryFromFile(registry_file)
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
                        self.change_registry_key(design_type[1], config_name[1])
            return True
        except Exception:
            return False

    @staticmethod
    @pyaedt_function_handler()
    def get_available_toolkits() -> list[str]:
        """Get toolkit ready for installation.

        Returns
        -------
        list
            List of toolkit names.

        Examples
        --------
        >>> from ansys.aedt.core import Desktop
        >>> Desktop.get_available_toolkits()

        """
        from ansys.aedt.core.extensions.customize_automation_tab import available_toolkits

        return list(available_toolkits().keys())

    @pyaedt_function_handler()
    def submit_job(
        self,
        project_file: str | Path,
        cluster_name: str | None = None,
        aedt_full_exe_path: str | None = None,
        nodes: int | None = 1,
        cores: int | None = 32,
        wait_for_license: bool | None = True,
        setting_file: str | None = None,
    ) -> int:  # pragma: no cover
        """Submit a job to be solved on a cluster.

        Parameters
        ----------
        project_file : str or :class:`pathlib.Path`
            Full path to the project.
        cluster_name : str, optional
            Name of the cluster to submit the job to.
        aedt_full_exe_path : str, optional
            Full path to the AEDT executable file on the server. The default is ``None``, in which
            case ``"/clustername/AnsysEM/AnsysEM2x.x/Win64/ansysedt.exe"`` is used. On linux
            this path should point to the Linux executable ``"ansysedt"``.
        nodes : int, optional
            Number of nodes. The default is ``1``.
        cores : int, optional
            Number of cores. The default is ``32``.
        wait_for_license : bool, optional
             Whether to wait for a license to become available. The default is ``True``.
        setting_file : str, optional
            Job settings file. The file has the ``.areg`` format.
            The default value is ``None`` in which case a default template will be used.

        Returns
        -------
        int
            ID of the job.

        References
        ----------
        >>> oDesktop.SubmitJob

        Examples
        --------
        >>> from ansys.aedt.core import Desktop
        >>> desktop = Desktop(version="2024.2")
        Use template
        >>> job_id1 = desktop.submit_job(
        ...     project_file="my_project.aedt",
        ...     cluster_name="my_cluster",
        ...     nodes=2,
        ...     cores=64,
        ... )
        >>> job_id2 = desktop.submit_job(project_file="my_project2.aedt", setting_file="my_settings_file.areg")
        >>> desktop.launch_job_monitor("my_project.aedt")

        """
        # Save and close project if opened before submitting
        project_path = Path(project_file).parent
        project_name = Path(project_file).stem
        if project_name in self.project_list:
            self.save_project(project_name, project_path)
            if project_name in self.project_list:
                self.odesktop.CloseProject(project_name)

        if setting_file:
            job = self.odesktop.SubmitJob(str(setting_file), str(project_file))
        else:
            if not cluster_name:
                cluster_name = "MyCluster"

            if not aedt_full_exe_path:
                # Fallback to find the aedt executable
                version = self.aedt_version[2:6]
                if version >= "22.2":
                    version_name = "v" + version.replace(".", "")
                else:
                    version_name = "AnsysEM" + version
                if Path(r"\\" + cluster_name + r"\AnsysEM\{}\Win64\ansysedt.exe".format(version_name)).exists():
                    aedt_full_exe_path = (
                        r"\\\\\\\\" + cluster_name + r"\\\\AnsysEM\\\\{}\\\\Win64\\\\ansysedt.exe".format(version_name)
                    )
                elif Path(r"\\" + cluster_name + r"\AnsysEM\{}\Linux64\ansysedt".format(version_name)).exists():
                    aedt_full_exe_path = (
                        r"\\\\\\\\" + cluster_name + r"\\\\AnsysEM\\\\{}\\\\Linux64\\\\ansysedt".format(version_name)
                    )
                else:
                    self.logger.error("AEDT shared path does not exist. Provide a full path.")
                    return False
            else:
                if not Path(aedt_full_exe_path).exists():
                    self.logger.warning("The AEDT executable path is not visible from the client.")
                aedt_full_exe_path = aedt_full_exe_path.replace("\\", "\\\\")

            path_file = Path(__file__)
            destination_reg = Path(project_path) / "Job_settings.areg"
            if not setting_file:
                # Template file
                setting_file = path_file.parent / "misc" / "Job_Settings.areg"

            if Path(setting_file).exists():
                f1 = open_file(destination_reg, "w")
                with open_file(setting_file) as f:
                    lines = f.readlines()
                    for line in lines:
                        if "\\	$begin" == line[:8]:
                            lin = f"\\	$begin \\'{cluster_name}\\'\\\n"
                            f1.write(lin)
                        elif "\\	$end" == line[:6]:
                            lin = f"\\	$end \\'{cluster_name}\\'\\\n"
                            f1.write(lin)
                        elif "NumCores=" in line:
                            lin = f"\\	\\	\\	\\	NumCores={cores}\\\n"
                            f1.write(lin)
                        elif "NumNodes=1" in line:
                            lin = f"\\	\\	\\	\\	NumNodes={nodes}\\\n"
                            f1.write(lin)
                        elif "ProductPath" in line:
                            lin = f"\\	\\	ProductPath =\\'{aedt_full_exe_path}\\'\\\n"
                            f1.write(lin)
                        elif "WaitForLicense" in line:
                            lin = f"\\	\\	WaitForLicense={str(wait_for_license).lower()}\\\n"
                            f1.write(lin)
                        else:
                            f1.write(line)
                f1.close()
            job = self.odesktop.SubmitJob(str(destination_reg), str(project_file))
        self.logger.info(f"Job submitted: {str(job)}")
        return job

    @pyaedt_function_handler()
    def launch_job_monitor(
        self,
        input_file: str | Path,
    ) -> bool:  # pragma: no cover
        """Launch job monitor. This method is opening the job monitor tool.

        Parameters
        ----------
        input_file : str or :class:`pathlib.Path`
            Full path to the project.

        Returns
        -------
        bool
            ``True`` when successful, ``False`` when failed.

        References
        ----------
        >>> oDesktop.LaunchJobMonitor

        Examples
        --------
        >>> from ansys.aedt.core import Desktop
        >>> desktop = Desktop(version="2026.1")
        >>> desktop.launch_job_monitor(input_file=r"C:\\Projects\\MyProject.aedt")

        """
        return self.odesktop.LaunchJobMonitor(str(input_file))

    @pyaedt_function_handler()
    def job_status(self) -> str:  # pragma: no cover
        """Get job status from job monitor. Job monitor has to be opened.

        Returns
        -------
        str
            A string specifying the job state.

        References
        ----------
        >>> oDesktop.RefreshJobMonitor

        Examples
        --------
        >>> from ansys.aedt.core import Desktop
        >>> desktop = Desktop(version="2026.1")
        >>> desktop.job_status()

        """
        return self.odesktop.RefreshJobMonitor()

    @pyaedt_function_handler()
    def select_scheduler(
        self,
        scheduler_type: str,
        address: str | None = None,
        username: str | None = None,
        force_password_entry: bool | None = False,
    ) -> str:  # pragma: no cover
        """Select a scheduler to submit the job.

        Parameters
        ----------
        scheduler_type : str
            Name of the scheduler.
            Options are ``"RSM"``, ``"Windows HPC"``, ``"HPC Platform Services"``, ``"Remote RSM"``,
            and ``"Ansys Cloud Burst Compute"``.
        address : str, optional
            String specifying the IP address or hostname of the head node or for the
            remote host running the RSM service.
        username : str, optional
            Username string to use for remote RSM service (or blank to use username
            stored in current submission host user settings). If the (non-blank) username doesn't match the
            username stored in current submission host user
            settings, then the Select Scheduler dialog is displayed to allow for password entry prior to job submission.
        force_password_entry : bool, optional
            Boolean used to force display of the Select Scheduler GUI to allow for
             password entry prior to job submission.

        Returns
        -------
        str
            The selected scheduler (if selection was successful, this string should match the input option string,
            although it could differ in upper/lowercase).

        Examples
        --------
        >>> from ansys.aedt.core import Desktop

        >>> d = Desktop(version="2026.1", new_desktop=False)
        >>> d.select_scheduler("HPC Platform Services", address="https://myserver.com:8443/hps/")
        >>> job_id = d.submit_job("via_gsg.aedt")
        >>> d.release_desktop(False, False)

        """
        if not address:
            return self.odesktop.SelectScheduler(scheduler_type)
        elif not username:
            return self.odesktop.SelectScheduler(scheduler_type, address)
        else:
            return self.odesktop.SelectScheduler(scheduler_type, address, username, str(force_password_entry))

    @pyaedt_function_handler()
    @min_aedt_version("2023.2")
    def get_monitor_data(self) -> dict:  # pragma: no cover
        """Check and get monitor data of an existing analysis.

        Returns
        -------
        dict

        Examples
        --------
        >>> from ansys.aedt.core import Desktop
        >>> desktop = Desktop(version="2026.1")
        >>> desktop.get_monitor_data()

        """
        counts = {"profile": 0, "convergence": 0, "sweptvar": 0, "progress": 0, "variations": 0, "displaytype": 0}
        if self.are_there_simulations_running:
            reqstr = " ".join([f"{t} {counts[t]} 0" for t in counts])
            data = self.odesktop.GetMonitorData(reqstr)
            all_lines = (line.strip() for line in data.split("\n"))
            for line in all_lines:
                if line.startswith("$begin"):
                    btype = line.split()[1].strip("'")
                    if btype == "MonitoringProfileMsg":
                        counts["profile"] += 1
                    elif btype == "MonConvData":
                        counts["convergence"] += 1
                    elif btype == "MonGenericVariations":
                        pass
                    elif btype == "MapMonGraphicalProgMsg":
                        pass
                    elif btype == "MonitoringSweptVariableMsg":
                        counts["sweptvar"] += 1
            return counts
        return counts

    @pyaedt_function_handler()
    @min_aedt_version("2023.2")
    def stop_simulations(self, clean_stop: bool = True) -> str:
        """Check if there are simulation running and stops them.

        Returns
        -------
        str

        Examples
        --------
        >>> from ansys.aedt.core import Desktop
        >>> desktop = Desktop(version="2026.1")
        >>> desktop.stop_simulations()

        """
        return self.odesktop.StopSimulations(clean_stop)

    # ############################################# #
    #                Private methods                #
    # ############################################# #

    def __init_desktop(self) -> None:
        # run it after the settings.non_graphical is set
        self.pyaedt_version = __version__
        self.aedt_version_id = self.odesktop.GetVersion()[0:6]
        if settings.restore_window_on_init:
            self.odesktop.RestoreWindow()
        self.aedt_install_dir = self.odesktop.GetExeDir()

    def __check_version(self, specified_version, student_version):
        if self.current_version == "" and aedt_versions.latest_version == "":
            raise AEDTRuntimeError("AEDT is not installed on your system. Install AEDT version 2022 R2 or higher.")
        specified_version = _normalize_version_to_string(specified_version)
        if not specified_version:
            if self.aedt_process_id is not None:
                specified_version = next(
                    (
                        installed_aedt[0:6]
                        for installed_aedt in aedt_versions.installed_versions.keys()
                        if is_number(installed_aedt[0:6])
                        and self.aedt_process_id
                        in active_sessions(installed_aedt[0:6], self.student_version, self.non_graphical)
                    ),
                    None,
                )
            elif student_version and self.current_student_version:
                specified_version = self.current_student_version
            elif student_version and self.current_version:
                specified_version = self.current_version
                student_version = False
                self.logger.warning("AEDT Student Version not found on the system. Using regular version.")
            else:
                if self.current_version != "":
                    specified_version = self.current_version
                else:
                    specified_version = aedt_versions.latest_version
                if "SV" in specified_version:
                    student_version = True
                    self.logger.warning("Only AEDT Student Version found on the system. Using Student Version.")
        elif student_version:
            specified_version += "SV"

        if not _is_version_format_valid(specified_version):
            raise AEDTRuntimeError(f"Internal version format is not correct: specified_version: {specified_version}")

        if float(specified_version[0:6]) < 2019:
            raise ValueError("PyAEDT supports AEDT version 2021 R1 and later. Recommended version is 2022 R2 or later.")
        elif float(specified_version[0:6]) < 2022.2:
            warnings.warn(
                """PyAEDT has limited capabilities when used with an AEDT version earlier than 2022 R2.
                Update your AEDT installation to 2022 R2 or later."""
            )
        if specified_version not in self.installed_versions and specified_version + "CL" not in self.installed_versions:
            raise ValueError(
                f"Specified version {specified_version[0:6]}{' Student Version' if student_version else ''} is not "
                f"installed on your system"
            )

        version = "Ansoft.ElectronicsDesktop." + specified_version[0:6]
        if self.aedt_install_dir is None:
            if specified_version in self.installed_versions:
                self.aedt_install_dir = self.installed_versions[specified_version]
        if settings.remote_rpc_session:
            try:
                version = "Ansoft.ElectronicsDesktop." + settings.remote_rpc_session.aedt_version[0:6]
                return settings.remote_rpc_session.student_version, settings.remote_rpc_session.aedt_version, version
            except Exception:
                return False, "", ""

        # Student version flag
        self.student_version = student_version

        # Save the version information in the instance and global settings for later use
        self.aedt_version_id = specified_version

        # Save the version string for COM dispatching
        self.aedt_version_string = version

        return student_version, specified_version, version

    def __run_student(self):  # pragma: no cover
        executable = Path(Path(self.aedt_install_dir) / "ansysedtsv.exe").resolve(strict=True)
        if not executable.exists():
            raise FileNotFoundError(f"Student version executable {executable} not found")
        process = subprocess.Popen(
            [executable],
            stdin=subprocess.DEVNULL,
            creationflags=subprocess.DETACHED_PROCESS,
        )  # nosec
        pid = process.pid
        self.logger.debug(f"Running Electronic Desktop Student Version with PID {pid}.")
        time.sleep(5)

    def __dispatch_win32(self, version):  # pragma: no cover
        from ansys.aedt.core.generic.protocols import _OAnsoftApp
        from ansys.aedt.core.internal.clr_module import win32_client

        o_ansoft_app: _OAnsoftApp = cast(_OAnsoftApp, win32_client.Dispatch(version))
        self.odesktop = o_ansoft_app.GetAppDesktop()

    def __init_dotnet(
        self,
    ):  # pragma: no cover
        import pythoncom

        pythoncom.CoInitialize()

        if is_linux:
            raise Exception(
                "PyAEDT supports COM initialization in Windows only. To use in Linux, upgrade to AEDT 2022 R2 or later."
            )
        base_path = self.aedt_install_dir
        sys.path.insert(0, base_path)
        sys.path.insert(0, str(Path(base_path) / "PythonFiles" / "DesktopPlugin"))
        launch_msg = f"AEDT installation Path {base_path}."
        self.logger.debug(launch_msg)
        processID = []
        if is_windows:
            processID = com_active_sessions(self.aedt_version_id, self.student_version, self.non_graphical)
        if self.student_version and not processID:  # Opens an instance if processID is an empty list
            self.__run_student()
        else:
            # Force new object if no non-graphical instance is running or if there is not an already existing process.
            self.__initialize()

        processID2 = []
        if is_windows:
            processID2 = com_active_sessions(self.aedt_version_id, self.student_version, self.non_graphical)
        proc = [i for i in processID2 if i not in processID]  # Looking for the "new" process
        if (
            not proc and (not self.new_desktop) and self.aedt_process_id
        ):  # if it isn't a new aedt session and a process ID is given
            proc = [self.aedt_process_id]
        elif not proc:
            proc = processID2
        if proc == processID2 and len(processID2) > 1:
            self.__dispatch_win32(self.aedt_version_string)
        elif self.aedt_version_id >= "2021.2":
            context = pythoncom.CreateBindCtx(0)
            running_coms = pythoncom.GetRunningObjectTable()
            monikiers = running_coms.EnumRunning()
            for monikier in monikiers:
                m = re.search(
                    self.aedt_version_string[10:] + r"\.\d:" + str(proc[0]), monikier.GetDisplayName(context, monikier)
                )
                if m:
                    obj = running_coms.GetObject(monikier)

                    from ansys.aedt.core.internal.clr_module import win32_client

                    self.odesktop = win32_client.Dispatch(obj.QueryInterface(pythoncom.IID_IDispatch))
                    if self.student_version:
                        self.logger.info(f"New AEDT {self.aedt_version_id} Student version process ID {proc[0]}.")
                    elif self.aedt_process_id:
                        self.logger.info(f"Existing AEDT session process ID {proc[0]}.")
                    else:
                        self.logger.info(f"New AEDT {self.aedt_version_id} Started process ID {proc[0]}.")
                    break
        else:
            self.logger.warning(
                "PyAEDT is not supported in AEDT versions earlier than 2021 R2. Trying to launch PyAEDT with PyWin32."
            )
            self.__dispatch_win32(self.aedt_version_string)
        # we should have a check here to see if AEDT is really started
        self.is_grpc_api = False

    def __initialize(self, new_desktop_required=None):
        """Initialize connection to a new or existing AEDT desktop instance.

        This internal method handles the initialization of AEDT desktop connections,
        supporting both COM (Windows) and gRPC (cross-platform) modes. It manages:
        - Creation of new AEDT instances via COM or gRPC
        - Connection to existing AEDT sessions
        - Process ID tracking and session management
        - Desktop object retrieval and validation

        The method's behavior depends on the connection mode:

        **COM Mode (Windows only):**
        - Uses .NET interop via ``StandalonePyScriptWrapper``
        - Creates new COM instance (graphical or non-graphical)
        - Attaches to existing COM sessions when available

        **gRPC Mode (cross-platform):**
        - Connects to gRPC server already launched by ``launch_aedt()``
        - Retrieves desktop stub from gRPC channel
        - Validates connection to AEDT instance

        Parameters
        ----------
        new_desktop_required : bool, optional
            Whether a new AEDT desktop instance is required.
            If ``None``, the method uses the value of ``self.new_desktop``. In gRPC mode, the desktop is usually already
            launched by ``launch_aedt()``. A new desktop might still be required as a fallback method.

        Returns
        -------
        object
            Desktop object (COM or gRPC stub) representing the AEDT instance.
            Returns ``None`` if initialization fails.

        Notes
        -----
        - Sets ``launched_by_pyaedt`` to ``True`` when creating new instances
        - Process ID tracking enables multi-session management
        - For gRPC mode, the AEDT process must be launched before calling this method
        - COM mode requires Windows and .NET runtime

        Warnings
        --------
        This method should not be called directly. Use the ``Desktop`` constructor
        or ``__init_grpc()`` method instead.

        See Also
        --------
        __init_grpc : gRPC-specific initialization orchestrator
        __init_dotnet : COM initialization for existing instances
        __dispatch_win32 : Fallback COM dispatch method
        launch_aedt : Function that spawns AEDT process with gRPC server
        """
        if new_desktop_required is None:
            new_desktop_required = self.new_desktop

        if not self.is_grpc_api:  # pragma: no cover
            from ansys.aedt.core.internal.clr_module import _clr

            _clr.AddReference("Ansys.Ansoft.CoreCOMScripting")
            AnsoftCOMUtil = __import__("Ansys.Ansoft.CoreCOMScripting")
            self.COMUtil = AnsoftCOMUtil.Ansoft.CoreCOMScripting.Util.COMUtil
            StandalonePyScriptWrapper = AnsoftCOMUtil.Ansoft.CoreCOMScripting.COM.StandalonePyScriptWrapper
            if self.non_graphical or new_desktop_required:
                self.launched_by_pyaedt = True
                return StandalonePyScriptWrapper.CreateObjectNew(self.non_graphical)
            else:
                return StandalonePyScriptWrapper.CreateObject(self.aedt_version_string)
        else:
            settings.use_grpc_api = True
            self.is_grpc_api = True
            base_path = self.aedt_install_dir
            sys.path.insert(0, base_path)
            sys.path.insert(0, str(Path(base_path) / "PythonFiles" / "DesktopPlugin"))
            if is_linux:
                pyaedt_path = Path(__file__).parent
                os.environ["PATH"] = str(pyaedt_path) + os.pathsep + os.environ["PATH"]
            os.environ["DesktopPluginPyAEDT"] = str(Path(self.aedt_install_dir) / "PythonFiles" / "DesktopPlugin")
            launch_msg = f"AEDT installation Path {base_path}"

            self.logger.info(launch_msg)
            from ansys.aedt.core.internal.grpc_plugin_dll_class import AEDT

            if settings.use_multi_desktop:
                os.environ["DesktopPluginPyAEDT"] = str(
                    Path(list(self.installed_versions.values())[0]) / "PythonFiles" / "DesktopPlugin"
                )
            self.grpc_plugin = AEDT(os.environ["DesktopPluginPyAEDT"])
            server_args: _ServerArgs = _get_grpcsrv_args(self.machine, self.port)

            oapp = self.grpc_plugin.CreateAedtApplication(
                server_args.client_machine, self.port, self.non_graphical, new_desktop_required
            )
            self.__port = self.grpc_plugin.port
            self.aedt_process_id = self.odesktop.GetProcessID()

            return oapp

    @pyaedt_function_handler()
    def _check_machine(self) -> None:
        if settings.remote_rpc_session:  # pragma: no cover
            settings.remote_api = True
            self.logger.warning(
                "Remote AEDT connection without specified machine. "
                "Trying to use the machine name from the RPyC connection."
            )
            try:
                self.machine = settings.remote_rpc_session.host
            except Exception:
                self.logger.debug("Failed to retrieve host from RPyC connection")

        self.logger.debug("No machine name provided. Defining self.machine as '127.0.0.1'.")
        self.machine = "127.0.0.1"

    @pyaedt_function_handler()
    def _validate_port(
        self,
    ):
        """Validate the specified gRPC port.

        On top of checking the port, this method also determines if a new AEDT session
        needs to be launched.
        """
        self.logger.debug(f"Validating specified gRPC port: {self.port}")

        if self.port == 0:  # Checking if available session is there or eventually assign new port
            self._assign_port()
            return self.port
        all_sessions = all_active_sessions()
        base = self.aedt_version_id[2:4] + self.aedt_version_id[5]
        student = "_student" if self.student_version else ""
        mode, mode_neg = ("_nongraphical", "_graphical") if self.non_graphical else ("_graphical", "_nongraphical")
        version = f"{base}{mode}{student}"
        version_neg = f"{base}{mode_neg}{student}"

        if self.new_desktop:
            for el in all_sessions.values():
                if self.port in el.values():
                    self.logger.warning(f"Port {self.port} is already in use. Finding a new free port.")
                    self.__port = _find_free_port()
                    break
            return self.port
        elif settings.remote_rpc_session:  # remote session -> no port check
            self.logger.warning("Remote session activated, no port checking.")
            self.new_desktop = False
            return self.port
        elif version in all_sessions and self.port in all_sessions[version].values():
            self.logger.info(f"Port {self.port} session has been found.")
            return self.port
        elif version_neg in all_sessions and self.port in all_sessions[version_neg].values():
            mode = "graphical" if self.non_graphical else "non_graphical"
            self.logger.warning(f"Port {self.port} is already in use in {mode} mode. Using it.")
            self.non_graphical = not self.non_graphical
            return self.port
        else:
            for el in all_sessions.values():
                if self.port in el.values():
                    self.logger.warning(
                        f"Port {self.port} is already in use by another AEDT version. Finding a new free port."
                    )
                    self.new_desktop = True
                    self.__port = _find_free_port()
                    return self.port
            # No active sessions found, open a new AEDT session
            self.new_desktop = True
            return self.port

    @pyaedt_function_handler()
    def _assign_port(self):
        self.__port = 0
        if settings.remote_rpc_session:
            self.logger.warning(
                "Remote AEDT connection without specified port. Trying to use the port from the RPyC connection."
            )
            try:
                self.__port = settings.remote_rpc_session.port
            except Exception:  # pragma: no cover
                self.logger.debug("Failed to retrieve port from RPyC connection")
                raise Exception("Failed to retrieve port from RPyC connection")

        elif settings.use_multi_desktop or self.new_desktop:
            self.__port = _find_free_port()
            self.logger.info(f"New AEDT session is starting on gRPC port {self.port}.")

        else:
            sessions = grpc_active_sessions(
                version=self.aedt_version_id,
                student_version=self.student_version,
                non_graphical=self.non_graphical,
            )
            if sessions:
                self.__port = sessions[0]
                if len(sessions) == 1:
                    self.logger.info(f"Found active AEDT gRPC session on port {self.port}.")
                else:
                    self.logger.warning(
                        f"Multiple AEDT gRPC sessions are found. Setting the active session on port {self.port}."
                    )
            else:
                self.__port = _find_free_port()
                self.logger.info(f"New AEDT session is starting on gRPC port {self.port}.")
                self.new_desktop = True

    def _on_ci_generate_lock_file(self) -> Path:
        """Generate a lock file to prevent concurrent AEDT gRPC launches in CI environment.

        Returns
        -------
        Path
            The lock file path.

        """
        lock_file = Path(tempfile.gettempdir()) / "aedt_grpc.lock"

        # Check if lock file exists and is stale (from a previous crashed session)
        if lock_file.exists():  # pragma: no cover
            try:
                # Get the lock file's modification time
                lock_file_age = time.time() - lock_file.stat().st_mtime
                # If the lock file is older than the launch timeout, it's likely stale
                if lock_file_age > settings.desktop_launch_timeout:
                    self.logger.warning(
                        f"Found stale lock file from {lock_file_age:.1f} seconds ago. "
                        "Removing it as it appears to be from a previous crashed session."
                    )
                    lock_file.unlink()
                else:
                    self.logger.debug(
                        f"Lock file exists and was created {lock_file_age:.1f} seconds ago. "
                        "Waiting for it to be released..."
                    )
            except Exception as e:
                self.logger.warning(f"Could not check lock file age: {e}")

        start_time = time.time()
        while lock_file.exists():  # pragma: no cover
            if time.time() - start_time > settings.desktop_launch_timeout:
                self.logger.warning(
                    f"Lock file still exists after {settings.desktop_launch_timeout} seconds. "
                    "This may indicate a problem with a concurrent AEDT launch. Proceeding anyway."
                )
                break
            if not active_sessions():
                self.logger.debug("No active AEDT sessions detected. Proceeding with launch.")
                break
            time.sleep(1)

        try:
            lock_file.touch(exist_ok=True)
            self.logger.debug(f"Lock file {lock_file}.")
        except Exception:  # pragma: no cover
            self.logger.warning(f"Could not create lock file {lock_file}.")

        return lock_file

    def _on_ci_release_grpc_lock(self, lock_file: Path):
        """Release the gRPC launch lock file in CI environment.

        Parameters
        ----------
        lock_file : Path
            The lock file path to remove.

        Notes
        -----
        This method is only used when running in CI environments (ON_CI=True).
        """
        try:
            lock_file.unlink()
            self.logger.debug(f"Removed lock file {lock_file}.")
        except Exception:  # pragma: no cover
            self.logger.warning(f"Could not remove lock file {lock_file}.")

    def __init_grpc(self):
        """Initialize AEDT connection using gRPC API.

        This internal method manages the gRPC connection process, including:
        - Starting a new AEDT instance with gRPC server (if needed)
        - Connecting to an existing gRPC session (if available)
        - Handling LSF scheduler on Linux systems
        - Port validation and assignment

        The method uses different connection strategies based on:
        - Platform (Linux/Windows)
        - Scheduler type (LSF/local)
        - Desktop mode (new session vs. reuse existing)

        Notes
        -----
        - On Linux with LSF: Launches AEDT via LSF job scheduler
        - On other platforms: Uses direct process launch via ``launch_aedt()``
        - Port selection priority:
          1. User-specified port (validated)
          2. Existing active gRPC session port
          3. Auto-assigned free port

        Raises
        ------
        AEDTRuntimeError
            If gRPC server fails to start or connection cannot be established.

        Warnings
        --------
        This method should not be called directly. It's invoked automatically by
        the ``Desktop`` constructor when ``settings.use_grpc_api == True``.

        See Also
        --------
        launch_aedt : Function that spawns the AEDT process with gRPC arguments
        launch_aedt_in_lsf : LSF-specific AEDT launcher for Linux HPC clusters
        _assign_port : Port selection and validation logic
        """
        self.logger.debug("Initializing gRPC connection to AEDT.")
        result = False

        # Linux LSF cluster: Use job scheduler to launch AEDT
        if self.new_desktop and settings.use_lsf_scheduler and is_linux:  # pragma: no cover
            self.logger.info(f"Starting new AEDT gRPC session on port {self.port}.")

            # Submit LSF job and get remote machine hostname
            is_launched, self.machine = launch_aedt_in_lsf(self.non_graphical, self.port)

            # LSF handles the new instance
            self.new_desktop = False
            if is_launched:
                self.launched_by_pyaedt = True
                result = self.__initialize()
            else:
                self.logger.error(f"Failed to start LSF job on machine: {self.machine}.")
                return result

        # Standard launch path (Windows or Linux without LSF)
        else:
            # Determine AEDT installer path
            installer = Path(self.aedt_install_dir) / "ansysedt"
            if self.student_version:  # pragma: no cover
                installer = Path(self.aedt_install_dir) / "ansysedtsv"
            if not is_linux:
                if self.student_version:  # pragma: no cover
                    installer = Path(self.aedt_install_dir) / "ansysedtsv.exe"
                else:
                    installer = Path(self.aedt_install_dir) / "ansysedt.exe"

            if ON_CI:
                # NOTE: Generate lock file to prevent concurrent AEDT launches in CI environment,
                # which can cause conflicts and timeouts.
                lock_file = self._on_ci_generate_lock_file()

            if settings.grpc_local:
                # Validate port availability/compatibility
                self._validate_port()
            else:
                # In remote mode, PyAEDT can not open a new AEDT instance, so it will always connect to an existing one.
                self.new_desktop = False
                if not self.port:
                    raise ValueError("In remote mode, a port must be specified.")

            is_launched = True
            # Launch new AEDT instance if needed
            if self.new_desktop:
                self.logger.info(f"Starting new AEDT gRPC session on port {self.port}.")
                # Spawn AEDT process with gRPC server arguments
                is_launched, self.__port = launch_aedt(
                    installer, self.non_graphical, self.port, self.student_version, host=self.machine
                )
                if not is_launched:
                    raise Exception(
                        f"Failed to start new AEDT gRPC session on port {self.port} on machine {self.machine}."
                    )
                self.launched_by_pyaedt = True

            # Establish gRPC connection (implementation details)
            # In gRPC mode, the desktop is usually already launched by ``launch_aedt()``.
            # If ``launch_aedt()`` fails to start a new desktop, ``__initialize`` can try to start is through the API
            # as a fallback method, otherwise it just connects.
            result = self.__initialize(new_desktop_required=not is_launched)

            if ON_CI:
                # Release lock file after successful launch
                self._on_ci_release_grpc_lock(lock_file)

        if result:
            if self.new_desktop:
                message = (
                    f"{self.aedt_version_id}{' Student' if self.student_version else ''} version started "
                    f"with process ID {self.aedt_process_id}."
                )
                self.logger.info(message)
            else:
                self.logger.info(f"Connected to AEDT gRPC session on port {self.port}.")

        else:
            self.logger.error("Failed to connect to AEDT using gRPC plugin.")
            self.logger.error("Check installation, license and environment variables.")
        return result

    def __set_logger_file(self) -> bool:
        # Set up the log file in the AEDT project directory
        if settings.logger_file_path:
            self.__logfile = settings.logger_file_path
        else:
            if settings.remote_api or settings.remote_rpc_session:
                project_dir = tempfile.gettempdir()
            elif self.odesktop:
                project_dir = self.odesktop.GetProjectDirectory()
            else:
                project_dir = tempfile.gettempdir()
            self.__logfile = Path(project_dir) / f"pyaedt{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
        self.logger._desktop_class = self
        if self.aedt_version_id >= "2024.2":
            messages = self.odesktop.GetMessages("", "", 0)
            check_message = f" {self.port}."
            for message in messages:
                if check_message in message:
                    mes_split = message.split(".")
                    if len(mes_split) > 1 and len(mes_split[1].strip()) == 0:
                        self.logger.warning(
                            "Service Pack is not detected. PyAEDT is currently connecting in Insecure Mode."
                        )
                        self.logger.warning(
                            "Please download and install latest Service Pack to use connect to AEDT in Secure Mode."
                        )
        if settings.enable_debug_logger:
            self.logger.debug("Debug logger is enabled. PyAEDT methods will be logged.")
        else:
            self.logger.debug("Debug logger is disabled. PyAEDT methods will not be logged.")
        return True
