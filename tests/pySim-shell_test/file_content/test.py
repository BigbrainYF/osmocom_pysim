# Testsuite for pySim-shell.py
#
# (C) 2024 by sysmocom - s.f.m.c. GmbH
# All Rights Reserved
#
# Author: Philipp Maier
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

import unittest
import os
import json
from utils import *

class test_case(UnittestUtils):
    def test_binary(self):
        self.setup(__file__)
        cardname = 'sysmoISIM-SJA5-S17'

        self.runPySimShell(cardname, "test_binary.script")
        self.assertEqualFiles("test_binary.tmp", "test_binary.ok")

        self.cleanup()

    def test_record(self):
        self.setup(__file__)
        cardname = 'sysmoISIM-SJA5-S17'

        self.runPySimShell(cardname, "test_record.script")
        self.assertEqualFiles("test_record.tmp", "test_record.ok")

        self.cleanup()

    def test_ber_tlv(self):
        self.setup(__file__)
        cardname = 'sysmoISIM-SJA5-S17'

        self.runPySimShell(cardname, "test_ber_tlv.script", add_adm = True)
        self.assertEqualFiles("test_ber_tlv.tmp", "test_ber_tlv.ok")

        self.cleanup()
        
if __name__ == "__main__":
    unittest.main()
