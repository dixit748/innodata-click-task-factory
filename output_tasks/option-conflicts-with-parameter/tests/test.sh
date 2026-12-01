#!/bin/bash
pytest -W ignore::pytest.PytestRemovedIn10Warning tests/test_conflicts.py tests/test_basic.py
