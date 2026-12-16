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

from collections import UserList

from ansys.aedt.core.emit_core.results.component_connection import ComponentConnection


class Traceback(UserList):
    """Managed list of links between components representing a path of power."""

    def __init__(self, iterable=()):
        for item in iterable:
            if not isinstance(item, ComponentConnection):
                raise ValueError("All items must be ComponentConnection")
        super().__init__(iterable)

    def __setitem__(self, index, item):
        if isinstance(index, slice):
            if not all(isinstance(x, ComponentConnection) for x in item):
                raise ValueError("All items must be ComponentConnection")
            self.data[index] = [x for x in item]
        else:
            if not isinstance(item, ComponentConnection):
                raise ValueError("All items must be ComponentConnection")
            self.data[index] = item

    def append(self, item):
        if not isinstance(item, ComponentConnection):
            raise ValueError("All items must be ComponentConnection")
        self.data.append(item)

    def insert(self, i, item):
        if not isinstance(item, ComponentConnection):
            raise ValueError("All items must be ComponentConnection")
        self.data.insert(i, item)

    def is_multipath(self) -> bool:
        for i in range(len(self.data)):
            for j in range(i + 1, len(self.data)):
                if self.data[i].from_component == self.data[j].from_component:
                    return True
                if self.data[i].to_component == self.data[j].to_component:
                    return True
        return False
