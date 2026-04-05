"""End-to-end tests for multimedia-producer subagent task delegation."""

import pytest
from deerflow.subagents.registry import get_subagent_config, list_subagents


def test_get_multimedia_producer_config():
    """get_subagent_config should return multimedia-producer config."""
    config = get_subagent_config("multimedia-producer")
    assert config is not None
    assert config.name == "multimedia-producer"


def test_multimedia_producer_description():
    """multimedia-producer should have a descriptive description."""
    config = get_subagent_config("multimedia-producer")
    assert config is not None
    assert len(config.description) > 20  # Should have meaningful description


def test_multimedia_producer_timeout():
    """Timeout should be 30 minutes (1800s) for complex video workflows.

    The base MULTIMEDIA_PRODUCER_CONFIG specifies 1800s.
    get_subagent_config() may apply config.yaml overrides (global default: 900s).
    """
    from deerflow.subagents.builtins import MULTIMEDIA_PRODUCER_CONFIG

    # Base config has 30-minute timeout
    assert MULTIMEDIA_PRODUCER_CONFIG.timeout_seconds == 1800

    # Effective config applies config.yaml overrides
    config = get_subagent_config("multimedia-producer")
    assert config is not None
    assert config.timeout_seconds == 900  # Global default from config.yaml


def test_multimedia_producer_max_turns():
    """Max turns should be 50 for complex multimedia workflows."""
    config = get_subagent_config("multimedia-producer")
    assert config is not None
    assert config.max_turns == 50


def test_multimedia_producer_in_list():
    """multimedia-producer should appear in list_subagents()."""
    subagents = list_subagents()
    names = [c.name for c in subagents]
    assert "multimedia-producer" in names


def test_multimedia_producer_inherits_tools():
    """tools=None means inherit all tools from parent."""
    config = get_subagent_config("multimedia-producer")
    assert config is not None
    assert config.tools is None  # Inherit from parent agent


def test_multimedia_producer_disallows_task():
    """multimedia-producer should not be able to delegate further."""
    config = get_subagent_config("multimedia-producer")
    assert config is not None
    assert "task" in config.disallowed_tools


def test_multimedia_producer_system_prompt_has_skills():
    """System prompt should include skill content."""
    config = get_subagent_config("multimedia-producer")
    assert config is not None
    assert "video-creator" in config.system_prompt.lower() or "multimedia" in config.system_prompt.lower()
    assert len(config.system_prompt) > 500  # Should have substantial content from skills


def test_multimedia_producer_model_inherit():
    """model='inherit' means use parent's model."""
    config = get_subagent_config("multimedia-producer")
    assert config is not None
    assert config.model == "inherit"
