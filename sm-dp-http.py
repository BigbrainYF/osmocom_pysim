#!/usr/bin/env python3

# SM-DP+ HTTP service for GSMA consumer eSIM RSP
#
# (C) 2023 by Harald Welte <laforge@osmocom.org>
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

import json
import sys
import argparse
import uuid
import os
from pprint import pprint as pp

import base64
from base64 import b64decode
from klein import Klein
import asn1tools

from pySim.utils import h2b, b2h

ASN1_DIR="/home/laforge/Downloads/sim_usim_isim/esim/asn1/"
ASN1_FILES=['rsp.asn','PKIX1Implicit88.asn', 'PKIX1Explicit88.asn']

# TODO: evaluate User-Agent + X-Admin-Protocol header
# TODO: reject any non-JSON Content-type

def b64encode2str(req: bytes) -> str:
    return base64.b64encode(req).decode('ascii')

def set_headers(request):
    request.setHeader('Content-Type', 'application/json;charset=UTF-8')
    request.setHeader('X-Admin-Protocol', 'gsma/rsp/v2.1.0')

def build_resp_header(js: dict, status: str = 'Executed-Success', status_code_data = None):
    # SGP.22 v3.0 6.5.1.4
    js['header'] = {
        'functionExecutionStatus': {
            'status': status,
        }
    }
    if status_code_data:
        js['header']['functionExecutionStatus']['statusCodeData'] = status_code_data

from cryptography.hazmat.primitives.asymmetric.utils import decode_dss_signature, encode_dss_signature
from cryptography.hazmat.primitives.serialization import load_pem_private_key, Encoding
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import hashes
from cryptography import x509

def ecdsa_dss_to_tr03111(sig: bytes) -> bytes:
    """convert from DER format to BSI TR-03111; first get long integers; then convert those to bytes."""
    r, s = decode_dss_signature(sig)
    return r.to_bytes(32, 'big') + s.to_bytes(32, 'big')

def ecdsa_tr03111_to_dss(sig: bytes) -> bytes:
    """convert an ECDSA signature from BSI TR-03111 format to DER: first get long integers; then encode those."""
    r = int.from_bytes(sig[0:32], 'big')
    s = int.from_bytes(sig[32:32*2], 'big')
    return encode_dss_signature(r, s)

class ApiError:
    def __init__(self, status:str, ):
        self.status = status

    def __str__(self):
        js = {}
        build_resp_header(js, status, status_code_data)
        return json.dumps(js)

class SmDppHttpServer:
    app = Klein()
    asn1 = asn1tools.compile_files([ASN1_DIR + x for x in ASN1_FILES])
    with open('DPauth/CERT_S_SM_DPauth_ECDSA_BRP.der', 'rb') as f:
        server_cert = x509.load_der_x509_certificate(f.read())
    with open('DPauth/SK_S_SM_DPauth_ECDSA_BRP.pem', 'rb') as f:
        server_private_key = load_pem_private_key(f.read(), None)

    def _ecdsa_sign(self, plaintext: bytes) -> bytes:
        """Sign some input-data using an ECDSA signature compliant with SGP.22,
        which internally refers to Global Platform 2.2 Annex E, which in turn points
        to BSI TS-03111 which states "concatengated raw R + S values". """
        sig = self.server_private_key.sign(plaintext, ec.ECDSA(hashes.SHA256()))
        # convert from DER format to BSI TR-03111; first get long integers; then convert those to bytes
        return ecdsa_dss_to_tr03111(sig)


    @app.route('/gsma/rsp2/es9plus/initiateAuthentication', methods=['POST'])
    def initiateAutentication(self, request):
        output = {}
        set_headers(request)
        content = json.loads(request.content.read())
        print("Rx JSON: %s" % content)
        # TODO: Verify that the received address matches its own SM-DP+ address, where the comparison SHALL be
        # case-insensitive. Otherwise, the SM-DP+ SHALL return a status code "SM-DP+ Address - Refused".
        #if content['smdpAddress'] != FIXME: ...

        euiccChallenge = b64decode(content['euiccChallenge'])
        if len(euiccChallenge) != 16:
            raise ValueError

        euiccInfo1_bin = b64decode(content['euiccInfo1'])
        euiccInfo1 = self.asn1.decode('EUICCInfo1', euiccInfo1_bin)
        print("euiccInfo1: %s" % euiccInfo1)
        #euiccInfo1['svn']

        # TODO: If euiccCiPKIdListForSigningV3 is present ...
        # verify it supports one of the keys indicated by euiccCiPKIdListForSigning
        #euiccInfo1['euiccCiPKIdListForSigning']

        # TODO: Determine the set of CERT.DPauth.SIG that satisfy the following criteria:
        # * Part of a certificate chain ending at one of the eSIM CA RootCA Certificate, whose Public Keys is
        #   supported by the eUICC (indicated by euiccCiPKIdListForVerification).
        # * Using a certificate chain that the eUICC and the LPA both support:
        #euiccInfo1['euiccCiPKIdListForVerification']

        # Generate a TransactionID which is used to identify the ongoing RSP session. The TransactionID
        # SHALL be unique within the scope and lifetime of each SM-DP+.
        transactionId = uuid.uuid4().hex

        # Generate a serverChallenge for eUICC authentication attached to the ongoing RSP session.
        serverChallenge = os.urandom(16)

        # Generate a serverSigned1 data object as expected by the eUICC and described in section 5.7.13 "ES10b.AuthenticateServer". If and only if both eUICC and LPA indicate crlStaplingV3Support, the SM-DP+ SHALL indicate crlStaplingV3Used in sessionContext.
        serverSigned1 = {
            'transactionId': h2b(transactionId),
            'euiccChallenge': euiccChallenge,
            'serverAddress': 'testsmdpplus1.example.com',
            'serverChallenge': serverChallenge,
            }
        print("Tx serverSigned1: %s" % serverSigned1)
        serverSigned1_bin = self.asn1.encode('ServerSigned1', serverSigned1)
        output['serverSigned1'] = b64encode2str(serverSigned1_bin)

        # Generate a signature (serverSignature1) as described in section 5.7.13 "ES10b.AuthenticateServer" using the SK related to the selected CERT.DPauth.SIG.
        # serverSignature1 SHALL be created using the private key associated to the RSP Server Certificate for authentication, and verified by the eUICC using the contained public key as described in section 2.6.9. serverSignature1 SHALL apply on serverSigned1 data object.
        output['serverSignature1'] = b64encode2str(b'\x5f\x37\x40' + self._ecdsa_sign(serverSigned1_bin))

        output['transactionId'] = transactionId
        server_cert_aki = self.server_cert.extensions.get_extension_for_class(x509.AuthorityKeyIdentifier)
        output['euiccCiPKIdToBeUsed'] = b64encode2str(server_cert_aki.value.key_identifier)
        output['serverCertificate'] = b64encode2str(self.server_cert.public_bytes(Encoding.DER))
        #output['otherCertsInChain'] = b64encode2str() 
        build_resp_header(output)
        print("Tx JSON: %s" % output)

        # FIXME: store all that state somewhere

        return json.dumps(output)

    @app.route('/gsma/rsp2/es9plus/authenticateClient', methods=['POST'])
    def authenticateClient(self, request):
        set_headers(request)
        content = json.loads(request.content.read())
        print("Rx JSON: %s" % content)
        transactionId = content['transactionId']
        authenticateServerResp_bin = b64decode(content['authenticateServerResponse'])
        authenticateServerResp = self.asn1.decode('AuthenticateServerResponse', authenticateServerResp_bin)
        #print("Rx authenticateServerResp: %s" % authenticateServerResp)
        print(authenticateServerResp)
        if 'authenticateResponseError' in authenticateServerResp:
            #r_err = authenticateServerResp['authenticateResponseError']
            #r_err['transactionId']
            #r_err['authenticateErrorCode']
            raise ValueError

        r_ok = authenticateServerResp['authenticateResponseOk']
        #r_ok['euiccSigned1']
        #r_ok['euiccSignature1']
        #r_ok['euiccCertificate']
        #r_ok['eumCertificate']

        output = {}
        output['transactionId'] = transactionId
        build_resp_header(output)

        return json.dumps(output)

    @app.route('/gsma/rsp2/es9plus/getBoundProfilePackage', methods=['POST'])
    def getBoundProfilePackage(self, request):
        set_headers(request)
        content = json.loads(request.content.read())
        transactionId = content['transactionId']
        #content['prepareDownloadResponse']

        output = {}
        output['transactionId'] = transactionId
        output['boundProfilePackage'] = bpp
        build_resp_header(output)

        return json.dumps(output)

    #@app.route('/gsma/rsp2/es9plus/handleNotification', methods=['POST'])
    #@app.route('/gsma/rsp3/es9plus/handleDeviceChangeRequest, methods=['POST']')
    #@app.route('/gsma/rsp2/es9plus/cancelSession', methods=['POST'])

def main(argv):
    parser = argparse.ArgumentParser()
    #parser.add_argument("-H", "--host", help="Host/IP to bind HTTP to", default="localhost")
    #parser.add_argument("-p", "--port", help="TCP port to bind HTTP to", default=8000)
    #parser.add_argument("-v", "--verbose", help="increase output verbosity", action='count', default=0)

    args = parser.parse_args()

    hs = SmDppHttpServer()
    #hs.app.run(endpoint_description="ssl:port=8000:dhParameters=dh_param_2048.pem")
    hs.app.run("localhost", 80)

if __name__ == "__main__":
    main(sys.argv)
