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
    def test_get_eid(self):
        self.setup(__file__)
        cardname = 'sysmoEUICC1-C2T'

        self.runPySimShell(cardname, "test_get_eid.script")
        self.assertEqualFiles("get_eid.tmp", "get_eid.ok",
                              ignore_regex_list=['\"[A-Fa-f0-9]*\"'], print_compare_contents=False)

        self.cleanup()

    def test_get_euicc_info(self):
        self.setup(__file__)
        cardname = 'sysmoEUICC1-C2T'

        self.runPySimShell(cardname, "test_get_euicc_info.script")
        self.assertEqualFiles("euicc_info1.tmp", "euicc_info1.ok",
                              ignore_regex_list=[': \".*"'], print_compare_contents=False)
        self.assertEqualFiles("euicc_info2.tmp", "euicc_info2.ok",
                              ignore_regex_list=[': \".*"'], print_compare_contents=False)

        self.cleanup()

    def test_get_profiles_info(self):
        self.setup(__file__)
        cardname = 'sysmoEUICC1-C2T'

        self.runPySimShell(cardname, "test_get_profiles_info.script")
        self.assertEqualFiles("get_profiles_info.tmp", "get_profiles_info.ok")

        self.cleanup()

    def test_enable_disable_profile(self):
        self.setup(__file__)
        cardname = 'sysmoEUICC1-C2T'

        self.runPySimShell(cardname, "test_enable_disable_profile.script")
        self.assertEqualFiles("enable_disable_profile.tmp", "enable_disable_profile.ok")

        self.cleanup()

    def test_enable_disable_profile(self):
        self.setup(__file__)
        cardname = 'sysmoEUICC1-C2T'

        self.runPySimShell(cardname, "test_set_nickname.script")
        self.assertEqualFiles("set_nickname.tmp", "set_nickname.ok")

        self.cleanup()

    def test_list_and_rm_notif(self):
        self.setup(__file__)
        cardname = 'sysmoEUICC1-C2T'

        #TODO: Install a profile on the test card that generates notifications on
        #profile enable/disable for a more test coverage
        self.runPySimShell(cardname, "test_list_and_rm_notif.script")
        self.assertEqualFiles("list_and_rm_notif.tmp", "list_and_rm_notif.ok")

        self.cleanup()


if __name__ == "__main__":
    unittest.main()
