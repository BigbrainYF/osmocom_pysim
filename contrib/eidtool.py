#!/usr/bin/env python3

import sys
import argparse

from pySim.euicc import compute_eid_checksum, verify_eid_checksum


option_parser = argparse.ArgumentParser(description='EID tool')
group = option_parser.add_mutually_exclusive_group(required=True)
group.add_argument('--verify', help='Verify given EID csum')
group.add_argument('--compute', help='Generate EID csum')
option_parser.add_argument('--add', type=int, help='Add value to EID base before computing')


if __name__ == '__main__':
    opts = option_parser.parse_args()

    if opts.verify:
        res = verify_eid_checksum(opts.verify)
        if res:
            print("EID checksum verified successfully")
            sys.exit(0)
        else:
            print("EID checksum invalid")
            sys.exit(1)
    elif opts.compute:
        eid = opts.compute
        if opts.add:
            if len(eid) != 30:
                print("EID base must be 30 digits when using --add")
                sys.exit(2)
            eid = str(int(eid) + int(opts.add))
        res = compute_eid_checksum(eid)
        print(res)

