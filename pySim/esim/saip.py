
import asn1tools

from typing import Tuple, List

from pySim.utils import bertlv_parse_tag, bertlv_parse_len
from pySim.esim import compile_asn1_subdir

asn1 = compile_asn1_subdir('saip')

class oid:
    class OID:
        @staticmethod
        def intlist_from_str(instr: str) -> List[int]:
            return [int(x) for x in instr.split('.')]

        def __init__(self, initializer):
            if type(initializer) == str:
                self.intlist = self.intlist_from_str(initializer)
            else:
                self.intlist = initializer

        def __str__(self):
            return '.'.join([str(x) for x in self.intlist])

        def __repr__(self):
            return 'OID(%s)' % (str(self))


    class eOID(OID):
        """OID helper for TCA eUICC prefix"""
        __prefix = [2,23,143,1]
        def __init__(self, initializer):
            if type(initializer) == str:
                initializer = self.intlist_from_str(initializer)
            super().__init__(self.__prefix + initializer)

    MF = eOID("2.1")
    DF_CD = eOID("2.2")
    DF_TELECOM = eOID("2.3")
    DF_TELECOM_v2 = eOID("2.3.2")
    ADF_USIM_by_default = eOID("2.4")
    ADF_USIM_by_default_v2 = eOID("2.4.2")
    ADF_USIM_not_by_default = eOID("2.5")
    ADF_USIM_not_by_default_v2 = eOID("2.5.2")
    ADF_USIM_not_by_default_v3 = eOID("2.5.3")
    DF_PHONEBOOK_ADF_USIM = eOID("2.6")
    DF_GSM_ACCESS_ADF_USIM = eOID("2.7")
    ADF_ISIM_by_default = eOID("2.8")
    ADF_ISIM_not_by_default = eOID("2.9")
    ADF_ISIM_not_by_default_v2 = eOID("2.9.2")
    ADF_CSIM_by_default = eOID("2.10")
    ADF_CSIM_by_default_v2 = eOID("2.10.2")
    ADF_CSIM_not_by_default = eOID("2.11")
    ADF_CSIM_not_by_default_v2 = eOID("2.11.2")
    DF_EAP = eOID("2.12")
    DF_5GS = eOID("2.13")
    DF_5GS_v2 = eOID("2.13.2")
    DF_5GS_v3 = eOID("2.13.3")
    DF_5GS_v4 = eOID("2.13.4")
    DF_SAIP = eOID("2.14")
    DF_SNPN = eOID("2.15")
    DF_5GProSe = eOID("2.16")
    IoT_default = eOID("2.17")
    IoT_default = eOID("2.18")

class ProfileElement:
    def parse_der(self, der: bytes):
        """Parse a sequence of PE and store the result in instance attributes."""
        self.type, self.decoded = asn1.decode('ProfileElement', der)

    @classmethod
    def from_der(cls, der: bytes) -> 'ProfileElement':
        """Construct an instance from given raw, DER encoded bytes."""
        inst = cls()
        inst.parse_der(der)
        return inst

    def to_der(self) -> bytes:
        """Build an encoded DER representation of the instance."""
        return asn1.encode('ProfileElement', (self.type, self.decoded))

    def __str__(self):
        return self.type


def bertlv_first_segment(binary: bytes) -> Tuple[bytes, bytes]:
    """obtain the first segment of a binary concatenation of BER-TLV objects.
        Returns: tuple of first TLV and remainder."""
    tagdict, remainder = bertlv_parse_tag(binary)
    length, remainder = bertlv_parse_len(remainder)
    tl_length = len(binary) - len(remainder)
    tlv_length = tl_length + length
    return binary[:tlv_length], binary[tlv_length:]

class ProfileElementSequence:
    """A sequence of ProfileElement objects, which is the overall representation of an eSIM profile."""
    def parse_der(self, der: bytes):
        """Parse a sequence of PE and store the result in self.pe_list."""
        self.pe_list = []
        remainder = der
        while len(remainder):
            first_tlv, remainder = bertlv_first_segment(remainder)
            self.pe_list.append(ProfileElement.from_der(first_tlv))
        self._process_pelist()

    def _process_pelist(self):
        self.pe_by_type = {}
        # build a dict {pe_type: [pe, pe, pe]}
        for pe in self.pe_list:
            if pe.type in self.pe_by_type:
                self.pe_by_type[pe.type].append(pe)
            else:
                self.pe_by_type[pe.type] = [pe]

    @classmethod
    def from_der(cls, der: bytes) -> 'ProfileElementSequence':
        """Construct an instance from given raw, DER encoded bytes."""
        inst = cls()
        inst.parse_der(der)
        return inst

    def to_der(self) -> bytes:
        """Build an encoded DER representation of the instance."""
        out = b''
        for pe in self.pe_list:
            out += pe.to_der()
        return out

    def __repr__(self):
        return "PESequence(%s)" % ', '.join([str(x) for x in self.pe_list])

    def __iter__(self):
        yield from self.pe_list

