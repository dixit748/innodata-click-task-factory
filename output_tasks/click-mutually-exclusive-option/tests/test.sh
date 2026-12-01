#!/bin/bash
pytest -W ignore::pytest.PytestRemovedIn10Warning tests/test_mutually_exclusive_option.py tests/test_basic.py
