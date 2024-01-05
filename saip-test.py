#!/usr/bin/env python3

from pySim.esim.saip import *
from pprint import pprint as pp

with open('esim/upp/TS48 V2 eSIM_GTP_SAIP2.3_NoBERTLV.rename2der', 'rb') as f:
    pes = ProfileElementSequence.from_der(f.read())

pp(pes)

if False:
    for pe in pes.pe_list:
        print("="*70 + " " + pe.type)
        pp(pe.decoded)

if True:
    for pe in pes:
        print("="*70 + " " + pe.type)
        pp(pe.decoded)

if False:
    for pe_type in pes.pe_by_type.keys():
        print("="*70 + " " + pe_type)
        for pe in pes.pe_by_type[pe_type]:
            pp(pe)
            pp(pe.decoded)

