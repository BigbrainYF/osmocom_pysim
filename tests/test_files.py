#!/usr/bin/env python3

import unittest
from pySim import utils
from pySim.ts_31_102 import EF_SUCI_Calc_Info

from typing import List

import json
import gc

from pySim.ts_51_011 import EF, DF, EF_SST_map
from pySim.ts_31_102 import EF_UST_map, EF_USIM_ADF_map
from pySim.ts_31_103 import EF_IST_map, EF_ISIM_ADF_map

from pySim.filesystem import CardEF, CardMF, CardDF, CardADF
from pySim.ts_51_011 import CardProfileSIM, DF_TELECOM, DF_GSM
from pySim.ts_102_221 import CardProfileUICC
from pySim.ts_31_102 import CardApplicationUSIM
from pySim.ts_31_103 import CardApplicationISIM

# Check if a file (specified by its name) exists in a given list with files
def file_in_list(file_list, name):
	for f in file_list:
		if f.name == name:
			return True
	return False

class DecTestCase(unittest.TestCase):

	def testFileContentDecoderEncoder(self):
		# Create files in memory
		profile = CardProfileUICC()
		profile.add_application(CardApplicationUSIM)
		profile.add_application(CardApplicationISIM)
		df_telecom = DF_TELECOM()
		df_gsm = DF_GSM()

		# Collect one sample of each EF from memory
		test_candidates = []
		for obj in gc.get_objects():
			if isinstance(obj, CardEF):
				if not file_in_list(test_candidates, obj.name):
					test_candidates.append(obj)

		# Execute integrated encoder/decoder unit tests
		for obj in test_candidates:
			obj.test_encode_decode()

if __name__ == "__main__":
	unittest.main()
