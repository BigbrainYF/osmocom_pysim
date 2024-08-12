Integration Testsuite for pySim-shell
=====================================

Requirements
------------

The testsuite is executes pySim-shell on physical cards. This means the card
models for which the tests were written must be physially present in PCSC
readers. (see also config.yaml)

Configuration
-------------

The card models, which are present in the testsuite are set up via config.yaml.
All cards must be listed by their model name, atr and iccid (or eid for eUICCs).

Card data, such as ADM, PIN1, PIN2, etc. are configured in card_data.csv. This
file is used with the --csv parameter of pySim-shell. The format is described
in the osmopysim-usermanual. Each card configured in config.yaml must have a
coresponding entry in card_cata.csv.

Data collection
---------------

On startup, the testsuite will check the presence of each card configured in
config.yaml. While doing that, the PCSC reader number is determined. Then it
will use either the iccid or the eid to fetch the card data from card_data.csv.

All information, that is gathered during the startup procedure is collected
in a dict that is reachable to the testcase developer. The testsuite will list
all cards and their related information on startup.

Running
-------

Testcases are implemented as python unittests and the execution of the
testcases is no different from the execution of other python unittests.

To run all tests, run the following command line from the top directory
of the pySim repository:

```
python3 -m unittest discover ./tests/pySim-shell_test/
```

It is also possible to run a specific test only:
```
python3 -m unittest discover -k export_fs ./tests/pySim-shell_test
```

Regenerating .ok files
----------------------

The testsuite ships with a set of .ok files. Those files are used to compare
the output of certain pySim-shell commands. In case the .ok files contain
card specific data, the comparison happens in such a way that this data is
ignored. This means a card with a different IMSI, ICCID, Ki etc. should work
with the included .ok files. However, there may be changes in the code or in
the file system structure that may cause a certain testcase to fial anyway.
In this case a regeneration of the .ok files may be necessary.

To instruct the testsuite to regenerate all .ok files, change the regenerate
field in config.yaml to True and run the testsuite once. The testsuite will
then overwrite the .ok files with the output it got from pySim-shell. When
the testcase execution is done, the regenerate field must be set back to False
and the new content of the .ok files must be reviewed.

Keeping temporary files
-----------------------

During development of new testcases or for debugging, it can be helpful not to
delete all temporary files after a test run. To keep the temporary files, the
keepfiles field in config.yaml can be set to True.

