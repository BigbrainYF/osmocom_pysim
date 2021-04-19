#!/usr/bin/env python3

import unittest
import logging
from pySim.utils import JsonEncoder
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

class EncDecTestCase(unittest.TestCase):

	def verify_encode_decode(self, ef):
		"""
		Unit-test helper to verify the encoder and decoder function of a certain
		file. To run this, simply define a _encode_decode_testvector[] testvector
		list inside the specific file implementation. The list shall contain at
		least one dictionary with at least one set of abstract data.
		"""

		# Find out which encoder/decoder functions are present
		has_dec_rec = hasattr(ef.__class__, '_decode_record_hex') and callable(getattr(ef.__class__, '_decode_record_hex'))
		has_enc_rec = hasattr(ef.__class__, '_encode_record_hex') and callable(getattr(ef.__class__, '_encode_record_hex'))
		has_dec = hasattr(ef.__class__, '_decode_hex') and callable(getattr(ef.__class__, '_decode_hex'))
		has_enc = hasattr(ef.__class__, '_encode_hex') and callable(getattr(ef.__class__, '_encode_hex'))
		has_testvec = hasattr(ef.__class__, '_encode_decode_testvector')

		# Check if a decoder, encoder and a testvector is present
		if has_dec_rec and has_enc_rec:
			print("Testing %s (record oriented)" % (ef.name))
			encode = ef._encode_record_hex
			decode = ef._decode_record_hex
		elif has_dec and has_enc:
			print("Testing %s (transparent)" % (ef.name))
			encode = ef._encode_hex
			decode = ef._decode_hex
		else:
			# Only files that use _encode and _decode methods can be tested using this method.
			return

		# Remind if no testvector is available
		if not has_testvec:
			print(" Cannot test: Please define _encode_decode_testvector[] in %s" % (ef.name))
			return

		# Encode+Decode the test data and make sure the end result matches the input
		for testvec_json in ef.__class__._encode_decode_testvector:
			logging.info(" testvec_json: " + str(testvec_json))
			testvec = json.loads(testvec_json)
			logging.debug(" testvec:      " + str(testvec))
			encoded = encode(testvec)
			logging.debug(" encoded:      " + str(encoded))
			decoded = decode(encoded)
			logging.debug(" decoded:      " + str(decoded))
			decoded_json = json.dumps(decoded, cls=JsonEncoder)
			logging.debug(" decoded_json: " + str(decoded_json))
			self.assertEqual(testvec_json, decoded_json)

	def file_in_list(self, file_list, name):
		"""
		Check if a file (specified by its name) exists in a given list with files
		"""
		for f in file_list:
			if f.name == name:
				return True
		return False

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
				if not self.file_in_list(test_candidates, obj.name):
					test_candidates.append(obj)

		# Execute integrated encoder/decoder unit tests
		for obj in test_candidates:
			self.verify_encode_decode(obj)

if __name__ == "__main__":
	logging.basicConfig(level=logging.INFO)
	unittest.main()
