"""Tests for multimedia-producer subagent configuration."""

import pytest

from deerflow.subagents.builtins import BUILTIN_SUBAGENTS
from deerflow.subagents.config import SubagentConfig


def test_multimedia_producer_in_registry():
    """Test that multimedia-producer is registered in BUILTIN_SUBAGENTS."""
    assert "multimedia-producer" in BUILTIN_SUBAGENTS


def test_multimedia_producer_config_type():
    """Test that multimedia-producer config is a SubagentConfig instance."""
    config = BUILTIN_SUBAGENTS["multimedia-producer"]
    assert isinstance(config, SubagentConfig)


def test_multimedia_producer_name():
    """Test that multimedia-producer has the correct name."""
    config = BUILTIN_SUBAGENTS["multimedia-producer"]
    assert config.name == "multimedia-producer"


def test_multimedia_producer_inherits_tools():
    """Test that multimedia-producer inherits tools (tools=None)."""
    config = BUILTIN_SUBAGENTS["multimedia-producer"]
    assert config.tools is None


def test_multimedia_producer_disallows_task():
    """Test that multimedia-producer disallows the 'task' tool."""
    config = BUILTIN_SUBAGENTS["multimedia-producer"]
    assert config.disallowed_tools is not None
    assert "task" in config.disallowed_tools


def test_multimedia_producer_system_prompt_not_empty():
    """Test that multimedia-producer has a non-empty system prompt."""
    config = BUILTIN_SUBAGENTS["multimedia-producer"]
    assert config.system_prompt is not None
    assert len(config.system_prompt) > 0


def test_multimedia_producer_max_turns():
    """Test that multimedia-producer has max_turns set to 50."""
    config = BUILTIN_SUBAGENTS["multimedia-producer"]
    assert config.max_turns == 50


def test_multimedia_producer_timeout():
    """timeout_seconds should be 30 minutes for complex video workflows."""
    config = BUILTIN_SUBAGENTS["multimedia-producer"]
    assert config.timeout_seconds == 1800
