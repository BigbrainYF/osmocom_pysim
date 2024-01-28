#!/usr/bin/env python3

from pySim.utils import b2h, h2b
from pySim.esim.saip import *
from pySim.esim.saip.validation import *

from pySim.pprint import HexBytesPrettyPrinter

pp = HexBytesPrettyPrinter(indent=4,width=500)

import abc




with open('smdpp-data/upp/TS48 V2 eSIM_GTP_SAIP2.3_NoBERTLV.rename2der', 'rb') as f:
    pes = ProfileElementSequence.from_der(f.read())

if False:
    for pe in pes.pe_list:
        print("="*70 + " " + pe.type)
        pp.pprint(pe.decoded)

if False:
    for pe in pes:
        print("="*70 + " " + pe.type)
        pp.pprint(pe.decoded)

if False:
    for pe_type in pes.pe_by_type.keys():
        print("="*70 + " " + pe_type)
        for pe in pes.pe_by_type[pe_type]:
            pp.pprint(pe)
            pp.pprint(pe.decoded)

checker = CheckBasicStructure()
checker.check(pes)

if False:
    for naa in pes.pes_by_naa:
        i = 0
        for naa_instance in pes.pes_by_naa[naa]:
            print("="*70 + " " + naa + str(i))
            i += 1
            for pe in naa_instance:
                pp.pprint(pe.type)
                for d in pe.decoded:
                    print("    %s" % d)
                    #pp.pprint(pe.decoded[d])
                #if pe.type in ['akaParameter', 'pinCodes', 'pukCodes']:
                #    pp.pprint(pe.decoded)


from pySim.esim.saip.personalization import *

params = [Iccid(h2b('98494400000000000001')),
          Puk1(value=b'01234567'), Puk2(value=b'98765432'), Pin1(b'1111'), Pin2(b'2222'), Adm1(b'11111111'),
          K(h2b('000102030405060708090a0b0c0d0e0f')), Opc(h2b('101112131415161718191a1b1c1d1e1f'))]

from pySim.esim.saip.templates import *
import pySim.esim.saip.templates.v31

for p in params:
    p.apply(pes)

if False:
    for pe in pes:
        pp.pprint(pe.decoded)
        pass

naas = pes.pes_by_naa.keys()
for naa in naas:
    for pe in pes.pes_by_naa[naa][0]:
        print(pe)
        #pp.pprint(pe.decoded)
        #print(pe.header)
        tpl_id = pe.templateID
        if tpl_id:
            prof = ProfileTemplateRegistry.get_by_oid(tpl_id)
            print(prof)
            #pp.pprint(pe.decoded)
        for fname, fdata in pe.files.items():
            print()
            print("============== %s" % fname)
            ftempl = None
            if prof:
                ftempl = prof.files_by_pename[fname]
            print("Template: %s" % repr(ftempl))
            print("Data: %s" % fdata)
            file = File(fname, fdata, ftempl)
            print(repr(file))
            #pp.pprint(pe.files)



#print(ProfileTemplateRegistry.by_oid)
