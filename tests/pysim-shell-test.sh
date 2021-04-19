#!/bin/bash

# Utility to verify the functionality of pysim-prog.py
#
# (C) 2021 by Sysmocom s.f.m.c. GmbH
# All Rights Reserved
#
# Author: Philipp Maier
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

PYSIM_SHELL=../pySim-shell.py
PYSIM_PROG=../pySim-prog.py
TEMPFILE=temp.tmp
MASTERBACKUP=shell_card_master.bak
BACKUP=card.bak
PYTHON=python3
TEST_CARD="sysmoISIM-SJA2"
CARD_DATA="shell_card_data.csv"
PROBE_TIMEOUT=5
SCRIPT_TIMEOUT=300

echo "pysim-shell-test - a test program to test pySim-shell.py"
echo "========================================================"

# Find out the type (card name) of the card that is installed in the specified
# reader
function probe_card {
    TERMINAL_NUMBER=$1
    CARD_NAME=""
    CARD_NAME=$(timeout $PROBE_TIMEOUT $PYSIM_PROG -p $TERMINAL_NUMBER -T | cut -d ":" -f 2 | tail -n 1 | xargs)
    echo $CARD_NAME
}

# Go through all available readers and find the testcard.
function find_card {
    CARD_NAME=$1
    TERMINAL_NUMBER=-1
    MAX_READERS=16

    # Do not accept zero length strings as name
    if [ -z $CARD_NAME ]; then
	echo "-1"
	exit
    fi

    # Check through the card terminals and try to find a card with
    # the specified name
    for I in $(seq 0 $MAX_READERS); do
	RESULT=$(probe_card $I)
	if [ "$RESULT" == "$CARD_NAME" ]; then
	    TERMINAL_NUMBER=$I
	    break
	fi
    done
    echo $TERMINAL_NUMBER
}

# Generate .ok files from the output .script files
function gen_ok_files {
    local TERMINAL_NUMBER=$1
    local FILENAME=""
    local S=""
    local CMDLINE=""
    for S in *.script; do
	FILENAME=$(basename ${S%.*})
	echo "generating $FILENAME.ok file using script $FILENAME.script..."
	CMDLINE="$PYTHON $PYSIM_SHELL -p $TERMINAL_NUMBER --script $FILENAME.script --csv $CARD_DATA"
	timeout --foreground $SCRIPT_TIMEOUT $CMDLINE &> $FILENAME.ok
	if [ $? -ne 0 ]; then
	    echo "Error: detected timeout problem, check $FILENAME.script! -- aborted"
	    exit 1
	fi
    done
}

# Verify .ok files against the output of the .script files
function verify_ok_files {
    local TERMINAL_NUMBER=$1
    local FILENAME=""
    local S=""
    local RESULT_DIFF=""
    local TESTS_TOTAL=0
    local TESTS_FAILED=0
    local CMDLINE=""

    rm -f *.fail

    for S in *.script; do

	if [ $S == "*.script" ]; then
	    echo "no script files found, skipping..."
	    return
	fi

	FILENAME=$(basename ${S%.*})
	echo -n "verfiying $FILENAME.ok file using script $FILENAME.script..."

	if [ ! -f $FILENAME.ok ]; then
	    echo "fail"
	    echo "Error: $FILENAME.ok does not exist, please re-generate .ok files -- test aborted"
	    exit 1
	fi

	CMDLINE="$PYTHON $PYSIM_SHELL -p $TERMINAL_NUMBER --script $FILENAME.script --csv $CARD_DATA"
	timeout --foreground $SCRIPT_TIMEOUT $CMDLINE &> $TEMPFILE
	if [ $? -ne 0 ]; then
	    echo "fail (timeout)"
	    ((TESTS_FAILED++))
	    ((TESTS_TOTAL++))
	    rm -f $TEMPFILE
	    continue
	fi

	RESULT_DIFF=$(diff $TEMPFILE $FILENAME.ok)

	if [ "$RESULT_DIFF" != "" ]; then
	    echo "fail"
	    echo ""
	    echo "Result of $FILENAME.script does not match the test data:"
	    echo "Expected: $FILENAME.ok"
	    echo "------------8<------------"
	    cat "$SCRIPT_NAME.ok"
	    echo "------------8<------------"
	    echo "Got:"
	    echo "------------8<------------"
	    cat $TEMPFILE
	    cp $TEMPFILE $FILENAME.fail
	    echo "------------8<------------"
	    echo ""
	    ((TESTS_FAILED++))
	else
	    echo "ok"
	fi

	((TESTS_TOTAL++))
	rm -f $TEMPFILE
    done

    echo ""
    echo "$TESTS_TOTAL executed, $TESTS_FAILED test(s) failed"
}

# create a backup of all readable files of the card
function make_backup {
    local BACKUPFILE=$1
    echo "verify_adm" > $TEMPFILE
    echo "export > $BACKUPFILE" >> $TEMPFILE
    echo "quit" >> $TEMPFILE
    echo -n "creating card backup ($BACKUPFILE)..."
    local CMDLINE="$PYTHON $PYSIM_SHELL -p $TERMINAL_NUMBER --script $TEMPFILE --csv $CARD_DATA"
    timeout --foreground $SCRIPT_TIMEOUT $CMDLINE &> $BACKUPFILE.log
    echo "done"

    # Make sure we actually generated a backup file
    if ! [ -r $BACKUPFILE ]; then
	echo "error: no card backup file ($BACKUPFILE) generated -- abort"
	echo "$BACKUPFILE.log:"
	echo "------------8<------------"
	cat $BACKUPFILE.log
	echo "------------8<------------"
	exit 1
    fi

    # Make we did a complete run
    if ! grep -q "skipped dedicated files(s)" $BACKUPFILE; then
	echo "error: card backup file ($BACKUPFILE) is incomplete -- abort"
	echo "$BACKUPFILE.log:"
	echo "------------8<------------"
	cat $BACKUPFILE.log
	echo "------------8<------------"
	exit 1
    fi

    rm -f $BACKUPFILE.log
    rm -f $TEMPFILE
}

# restore card backup from file
function restore_backup {
    local BACKUPFILE=$1

    if ! [ -r $BACKUPFILE ]; then
	echo "error: can't read card backup file ($BACKUPFILE) -- abort"
	exit 1
    fi

    echo "verify_adm" > $TEMPFILE
    echo "run_script $BACKUPFILE" >> $TEMPFILE
    echo "select" >> $TEMPFILE
    echo "quit" >> $TEMPFILE
    echo -n "restoring card backup ($BACKUPFILE)..."
    local CMDLINE="$PYTHON $PYSIM_SHELL -p $TERMINAL_NUMBER --script $TEMPFILE --csv $CARD_DATA"
    timeout --foreground $SCRIPT_TIMEOUT $CMDLINE &> $BACKUPFILE.log
    echo "done"

    # Make we did an execption-free run
    if grep -q "EXCEPTION of type" $BACKUPFILE.log; then
	echo "error: card backup file ($BACKUPFILE) restore fails with an execption -- abort"
	echo "$BACKUPFILE.log:"
	echo "------------8<------------"
	cat $BACKUPFILE.log
	echo "------------8<------------"
	exit 1
    fi

    # Make we did a complete run
    if ! grep -q "currently selected file" $BACKUPFILE.log; then
	echo "error: card backup file ($BACKUPFILE) restore incomplete -- abort"
	echo "$BACKUPFILE.log:"
	echo "------------8<------------"
	cat $BACKUPFILE.log
	echo "------------8<------------"
	exit 1
    fi

    rm -f $BACKUPFILE.log
    rm -f $TEMPFILE
}

function usage {
    echo "This script is inteneded to be executed at the same location where"
    echo "the .script files and the generated .ok and .bak files are stored."
    echo ""
    echo "Options:"
    echo "-m: generate card master backup ($MASTERBACKUP) file"
    echo "-o: generate .ok files"
    echo ""
    echo "Note: The card master backup must be created before the .ok files"
    echo "are generated. It is not necessary to re-generate the card master"
    echo "backup each time the set of .ok files is regenerated."
    echo ""
}

# Make sure that the pathes to the python scripts always work, regardless from
# where the script is called.
CURDIR=$PWD
SCRIPTDIR=$(dirname $0)
cd $SCRIPTDIR
PYSIM_SHELL=$(realpath $PYSIM_SHELL)
PYSIM_PROG=$(realpath $PYSIM_PROG)
cd $CURDIR

OPT_GEN_OK_FILES=0
OPT_GEN_MASTER_BACKUP_FILE=0
while getopts "hom" OPT; do
  case $OPT in
      h)
	  usage
	  exit 0
	  ;;
      o)
	  OPT_GEN_OK_FILES=1
	  ;;
      m)
	  OPT_GEN_MASTER_BACKUP_FILE=1
	  ;;
      \?)
	  echo "Invalid option: -$OPTARG" >&2
	  exit 1
      ;;
  esac
done

echo "working directory: $PWD"

TERMINAL_NUMBER=$(find_card $TEST_CARD)
if [ "$TERMINAL_NUMBER" -eq "-1" ]; then
    echo "Error: cannot find testcard \"$TEST_CARD\""
    exit 1
fi
echo "found Testcard \"$TEST_CARD\" in terminal $TERMINAL_NUMBER"

# Create a master backup file, this file is restored each time before the test
# scripts run. This ensures that the card is in a defined state so that the
# test won't fail if the files were altered by a different testsuite.
if [ $OPT_GEN_MASTER_BACKUP_FILE -eq 1 ]; then
    make_backup $MASTERBACKUP
    exit 0
fi

# First we create a backup of the testcard that will be restored after running
# the testscripts. This will make sure that this testsuite does not alter the
# card in a way that makes a different testsuite fail.
make_backup $BACKUP

# Restore the master backup to the card (see also comment above)
restore_backup $MASTERBACKUP

# Generate .ok files or perform a testrun against existing .ok files. Both are
# verify similar and require to be guarded by the backup files.
if [ $OPT_GEN_OK_FILES -eq 1 ]; then
    gen_ok_files $TERMINAL_NUMBER
else
    verify_ok_files $TERMINAL_NUMBER
fi

# Restore the original state of the card (see also comment above)
restore_backup $BACKUP
rm -f $BACKUP

echo ""
