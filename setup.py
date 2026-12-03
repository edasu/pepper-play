# -*- coding: utf-8 -*-
"""Setup for pepper-play.

Requirements
------------
Python:   2.7 only (the NAOqi Python SDK does not support Python 3)
NAOqi:    pynaoqi 2.5.x (Pepper / NAOqi OS 2.5), e.g. pynaoqi-python2.7-2.5.7.1

The NAOqi SDK ("naoqi" module) is NOT on PyPI, so pip cannot install it.
Download it from the SoftBank / Aldebaran developer site, unpack it, and add
its lib folder to PYTHONPATH, for example:

    export PYTHONPATH=$PYTHONPATH:/path/to/pynaoqi-python2.7-2.5.7.1-mac64/lib/python2.7/site-packages
    export DYLD_LIBRARY_PATH=$DYLD_LIBRARY_PATH:/path/to/pynaoqi-python2.7-2.5.7.1-mac64/lib

Check it works with:  python2 -c "import naoqi"
"""
from setuptools import setup, find_packages

# Packages pip can install. Add new ones here with a pinned version,
# e.g. "numpy==1.16.6".
INSTALL_REQUIRES = []

setup(
    name="pepper-play",
    version="0.1.0",
    description="Python scripts and Choregraphe projects for the Pepper robot",
    packages=find_packages(where="python"),
    package_dir={"": "python"},
    scripts=["python/hello.py"],
    python_requires=">=2.7, <3",
    install_requires=INSTALL_REQUIRES,
)
