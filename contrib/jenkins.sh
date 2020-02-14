#!/bin/sh

set -e

if [ ! -d "./pysim-testdata/" ] ; then
	echo "###############################################"
	echo "Please call from pySim-prog top directory"
	echo "###############################################"
	exit 1
fi

rm -rf venv # Remove the old venv if present
virtualenv -p python3 venv --system-site-packages
. venv/bin/activate
pip3 install pytlv
pip3 install pyyaml

cd pysim-testdata
../tests/pysim-test.sh

