# -*- coding: utf-8 -*-

"""
Support for the PKCS#15 application inside an UICC.
"""

#
# Copyright (C) 2024 Vadim Yanitskiy <fixeria@osmocom.org>
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 2 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <http://www.gnu.org/licenses/>.
#

from pySim.filesystem import *
from pySim.utils import Hexstr


class ADF_ARF(CardADF):
    def __init__(self, aid='a000000063504b43532d3135', name='ADF.PKCS15', fid=None, sfid=None,
                 desc='PKCS15 application'):
        super().__init__(aid=aid, fid=fid, sfid=sfid, name=name, desc=desc)
        files = [
        ]
        self.add_files(files)


class CardApplicationARF(CardApplication):
    def __init__(self):
        super().__init__('PKCS15', adf=ADF_ARF())
