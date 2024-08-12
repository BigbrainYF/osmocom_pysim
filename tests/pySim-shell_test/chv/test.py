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
from utils import *

class test_case(UnittestUtils):
    def test_manage(self):
        self.setup(__file__)

        card = 'sysmoISIM-SJA5'
        reader = self.cards[card]['reader']
        pin1 = self.cards[card]['pin1']
        puk1 = self.cards[card]['puk1']

        # Provide PIN via commandline directly
        self.equipTemplate("test_manage_direct.script", "test_manage_direct.script.template", PIN1=pin1)
        os.system(self.top_dir + "/pySim-shell.py -p " + str(reader) + " --script test_manage_direct.script")
        self.assertEqualFiles("test_manage_direct.tmp", "test_manage_direct.ok")
        os.remove("test_manage_direct.script")
        os.remove("test_manage_direct.tmp")

        # Provide PIN via CSV file (CardKeyProvider)
        self.equipTemplate("test_manage_csv.script", "test_manage_csv.script.template", PIN1=pin1)
        os.system(self.top_dir + "/pySim-shell.py -p " + str(reader) + " --csv ../card_data.csv --script test_manage_csv.script")
        ignore_regex_list = ['\'[A-Fa-f0-9]*\''] # do not compare the actual PIN and ICCID values echoed by the commands
        self.assertEqualFiles("test_manage_csv.tmp", "test_manage_csv.ok",
                              ignore_regex_list=ignore_regex_list,
                              print_compare_contents=False)
        os.remove("test_manage_csv.script")
        os.remove("test_manage_csv.tmp")

    def test_unblock(self):
        self.setup(__file__)

        card = 'sysmoISIM-SJA5'
        reader = self.cards[card]['reader']
        pin1 = self.cards[card]['pin1']
        puk1 = self.cards[card]['puk1']

        # Provide PIN via commandline directly
        self.equipTemplate("test_unblock_direct.script", "test_unblock_direct.script.template", PIN1=pin1, PUK1=puk1)
        os.system(self.top_dir + "/pySim-shell.py -p " + str(reader) + " --script test_unblock_direct.script")
        self.assertEqualFiles("test_unblock_direct.tmp", "test_unblock_direct.ok")
        os.remove("test_unblock_direct.script")
        os.remove("test_unblock_direct.tmp")

        # Provide PIN via CSV file (CardKeyProvider)
        os.system(self.top_dir + "/pySim-shell.py -p " + str(reader) + " --csv ../card_data.csv --script test_unblock_csv.script")
        ignore_regex_list = ['\'[A-Fa-f0-9]*\''] # do not compare the actual PIN and ICCID values echoed by the commands
        self.assertEqualFiles("test_unblock_csv.tmp", "test_unblock_csv.ok",
                              ignore_regex_list=ignore_regex_list,
                              print_compare_contents=False)
        os.remove("test_unblock_csv.tmp")

if __name__ == "__main__":
    unittest.main()
