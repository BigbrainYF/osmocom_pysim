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
    def test(self):
        self.setup(__file__)
        reader = self.cards['sysmoISIM-SJA5']['reader']
        adm1 = self.cards['sysmoISIM-SJA5']['adm1']

        # Provide ADM pin via commandline on startup
        os.system(self.top_dir + "/pySim-shell.py -p " + str(reader) + " --pin-adm " + str(adm1) + " --script test_cmdline.script")
        self.assertEqualFiles("ef_sim_auth_key.tmp", "ef_sim_auth_key.ok")
        os.remove("ef_sim_auth_key.tmp")

        # Provide ADM pin via CSV file (CardKeyProvider)
        os.system(self.top_dir + "/pySim-shell.py -p " + str(reader) + " --csv ../card_data.csv --script test_csv.script")
        self.assertEqualFiles("ef_sim_auth_key.tmp", "ef_sim_auth_key.ok")
        os.remove("ef_sim_auth_key.tmp")

        # Privide ADM pin via direct input
        self.equipTemplate("test_direct.script", "test_direct.script.template", ADM=adm1)
        os.system(self.top_dir + "/pySim-shell.py -p " + str(reader) + " --script test_direct.script")
        self.assertEqualFiles("ef_sim_auth_key.tmp", "ef_sim_auth_key.ok")
        os.remove("ef_sim_auth_key.tmp")
        os.remove("test_direct.script")

if __name__ == "__main__":
    unittest.main()
