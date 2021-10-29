# -*- coding: utf-8 -*-

""" pySim: tell old 2G SIMs apart from UICC
"""

#
# (C) 2021 by Sysmocom s.f.m.c. GmbH
# All Rights Reserved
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

from pySim.cards import SimCard

def _test_ts_11_11_apdu(card:SimCard) -> bool:
	""" Try to access MF via 2G APDUs (3GPP TS 11.11) """
	card.set_apdu_parameter(cla="a0", sel_ctrl="0000")
	card.reset()
	try:
		card._scc.select_file('3f00')
	except:
		return False

	return True

def _test_uicc_apdu(card:SimCard) -> bool:
	""" Try to access MF via UICC APDUs """
	card.set_apdu_parameter(cla="00", sel_ctrl="0004")
	card.reset()
	try:
		card._scc.select_file('3f00')
	except:
		return False

	return True

def probe_card(card:SimCard, card_is:list=['SIM','UICC']) -> bool:
	""" Find out whether the card is of type UICC """

	rc = []

	# back up CLA byte and SEL control bytes
	cla_byte_bak, sel_ctrl_bak = card.get_apdu_parameter()

	if 'SIM' in card_is:
		rc.append(_test_ts_11_11_apdu(card))
	if 'UICC' in card_is:
		rc.append(_test_uicc_apdu(card))

	# Leave with a defined state
	card.reset()
	card.set_apdu_parameter(cla=cla_byte_bak, sel_ctrl=sel_ctrl_bak)

	if False in rc:
		return False

	return True
