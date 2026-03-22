"""
Tests for web/framework_presets.py

Tests cover get_framework_preset() and build_framework_config().
"""

import os
import sys

import pytest

os.environ.setdefault("OPENAI_API_KEY", "test-placeholder")
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from web.framework_presets import get_framework_preset, build_framework_config
from web.template_schema import FrameworkConfig


# =============================================================================
# get_framework_preset()
# =============================================================================

def test_get_framework_preset_5ms_returns_5_dicts():
    result = get_framework_preset("5ms")
    assert isinstance(result, list)
    assert len(result) == 5
    for dim in result:
        assert "display_name" in dim
        assert "description" in dim


def test_get_framework_preset_4pillars_returns_4_dicts():
    result = get_framework_preset("4pillars")
    assert isinstance(result, list)
    assert len(result) == 4


def test_get_framework_preset_unknown_returns_none():
    result = get_framework_preset("unknown_framework_xyz")
    assert result is None


# =============================================================================
# build_framework_config()
# =============================================================================

def test_build_framework_config_5ms_returns_valid_framework_config():
    result = build_framework_config("5ms", "management_team")
    assert result is not None
    assert isinstance(result, FrameworkConfig)
    assert len(result.dimensions) == 5


def test_build_framework_config_custom_3_dims_returns_valid_framework_config():
    result = build_framework_config({"custom": ["A", "B", "C"]}, "management_team")
    assert result is not None
    assert isinstance(result, FrameworkConfig)
    assert len(result.dimensions) == 3


def test_build_framework_config_none_returns_none():
    result = build_framework_config(None, "management_team")
    assert result is None


def test_build_framework_config_empty_custom_list_returns_none():
    result = build_framework_config({"custom": []}, "management_team")
    assert result is None


def test_build_framework_config_each_dimension_has_correct_source_sections():
    result = build_framework_config("5ms", "management_team")
    assert result is not None
    for dim in result.dimensions:
        assert dim.source_sections == ["management_team"]


def test_build_framework_config_4pillars_returns_4_dimensions():
    result = build_framework_config("4pillars", "management_team")
    assert result is not None
    assert len(result.dimensions) == 4


def test_build_framework_config_unknown_preset_returns_none():
    result = build_framework_config("unknown_framework", "management_team")
    assert result is None


def test_build_framework_config_custom_source_sections_are_set():
    result = build_framework_config({"custom": ["Alpha", "Beta", "Gamma"]}, "executive_summary")
    assert result is not None
    for dim in result.dimensions:
        assert dim.source_sections == ["executive_summary"]
