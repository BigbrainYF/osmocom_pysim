#!/usr/bin/env python3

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

import os
import sys
import unittest
import tomllib
from smartcard.CardType import ATRCardType
from smartcard.CardRequest import CardRequest
from smartcard.util import toHexString, toBytes
from smartcard.System import readers
from string import Template
import re

class UnittestUtils(unittest.TestCase):

    # Set to true to regenerate .ok files during test-run
    regenerate = False

    # The absolute path to the testcase that we are executing (where we find the .ok and .script files along with the
    # concrete testcase implementation
    test_dir = None

    # The absolute path to the top level directory (where we also find pySim-shell.py)
    top_dir = None

    # Cards installed in this test rig (see config.toml)
    cards = {}

    def __init__(self, *kwargs):
        super().__init__(*kwargs)
        self.maxDiff = None

    def __find_card(self, name:str, atr:str) -> bool:
        try:
            card_type = ATRCardType(toBytes(atr))
            card_request = CardRequest( timeout=2, cardType=card_type )
            card_service = card_request.waitforcard()
            card_service.connection.connect()
        except:
            self.assertTrue(False, "missing card %s:%s, check test setup and configuration" % (name, atr))

        reader_list=readers()
        card_reader=card_service.connection.getReader()
        for i in range(len(reader_list)):
            if str(reader_list[i]) == str(card_reader):
                return i
        raise(error, "cannot find reader %s in reader list %s" % (str(card_reader), str(reader_list)))

    def setup(self, testcasepath:str):
        """ Initialize testsuite. This method reads the test configuration file, finds and sets the working directory of
        the executed testcase and ensures that the requred card are present. The API user should call this method at
        the beginning of each unittest testcase """

        print("")
        print("######################################################################")
        print("#                      pySim-shell test suite                        #")
        print("######################################################################")

        # Find directories
        self.test_dir = os.path.dirname(testcasepath)
        print ("Test directory: " + self.test_dir)
        self.top_dir = os.path.abspath(self.test_dir + "/../../../")
        print ("Top directory: " + self.top_dir)

        # Read test config
        with open(self.top_dir + "/tests/pySim-shell_test/config.toml", "rb") as f:
            config = tomllib.load(f)

        # Discover cards
        print("Cards:")
        cards = config['cards']
        for card in cards:
            atr = card['atr']
            name = card['name']
            reader = self.__find_card(name, atr)
            self.cards[name] = {'reader':reader, 'adm':card['adm']}
            print(" %s in reader Nr. %d" % (name, reader))

        print("initialization done -- continuing with testcase...")
        print("----------------------------------------------------------------------")
        os.chdir(self.test_dir)

    def __rm_lines_from_text(self, text:str, regex_list:str):

        if regex_list is None:
            return text

        text_lines_filtered = []
        text_lines = text.splitlines()

        regex_compiled_list = []
        for regex in regex_list:
            regex_compiled_list.append(re.compile(regex))

        for line in text_lines:
            for regex_compiled in regex_compiled_list:
                line = re.sub(regex_compiled, "", line).strip()
            if line != "":
                text_lines_filtered.append(line)

        return "\n".join(text_lines_filtered)

    def assertEqualFiles(self, out_file_path:str, ok_file_path:str, ignore_regex_list:str = None, print_compare_contents = False):
        """ Compare an out-file against an ok-file. If differences are detected an assertion is thrown and the testcase
        fails. This method can also be used to re-generate the ok-file when self.regenerate is set to True. """

        # Read/regenerate files
        out_file = open(out_file_path)
        out_file_content = out_file.read()
        out_file.close()
        if self.regenerate:
            print("File comparison: regenerating (overwriting) content of %s with content of %s" %
                  (os.path.basename(out_file_path), os.path.basename(ok_file_path)))
            ok_file = open(ok_file_path, "w")
            ok_file.write(out_file_content)
            ok_file.close()
            return
        ok_file = open(ok_file_path)
        ok_file_content = ok_file.read()
        ok_file.close()

        # Apply line based filters
        out_file_content = self.__rm_lines_from_text(out_file_content, ignore_regex_list)
        ok_file_content = self.__rm_lines_from_text(ok_file_content, ignore_regex_list)
        if print_compare_contents:
            print("Comparing")
            print("-----------------------8<-----------------------")
            print(out_file_content)
            print("-----------------------8<-----------------------")
            print("With")
            print("-----------------------8<-----------------------")
            print(ok_file_content)
            print("-----------------------8<-----------------------")

        # Final comparison
        if out_file_content == ok_file_content:
            print("File comparison: content of %s matches content of %s -- ok" %
                  (os.path.basename(out_file_path), os.path.basename(ok_file_path)))
            return
        self.assertEqual(out_file_content, ok_file_content,
                         "File comparison: content %s does not match content of %s -- test failed" %
                         (os.path.basename(out_file_path), os.path.basename(ok_file_path)))


    def equipTemplate(self, output_path:str, template_path:str, **kwargs):
        """ Equip a template file with useful contents. A template may contain placeholders in the form of $MY_VAR (see
        also https://docs.python.org/2/library/string.html#template-strings). """

        template_file = open(template_path)
        template_content = template_file.read()
        template_file.close()

        output_template = Template(template_content)
        output_content = output_template.substitute(**kwargs)

        output_file = open(output_path, "w")
        output_file.write(output_content)
        output_file.close()
