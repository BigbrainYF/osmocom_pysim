#!/bin/sh

set -e

if [ ! -d "./pysim-testdata/" ] ; then
	echo "###############################################"
	echo "Please call from pySim-prog top directory"
	echo "###############################################"
	exit 1
fi

virtualenv -p python3 venv --system-site-packages
. venv/bin/activate
pip3 install pytlv
pip3 install pyyaml
pip3 install pyscard

cd pysim-testdata
../tests/pysim-test.sh

