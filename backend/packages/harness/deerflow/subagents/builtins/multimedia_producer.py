"""Multimedia-producer subagent configuration."""

from pathlib import Path

from deerflow.subagents.config import SubagentConfig

def _get_multimedia_producer_root() -> Path:
    """Get the multimedia-producer root directory.

    File location within worktree:
      multimedia-producer-subagent/backend/packages/harness/deerflow/subagents/builtins/multimedia_producer.py
    Go up 8 levels to /Users/madmax/Public/claudes/, then sibling multimedia-producer/
    """
    return Path(__file__).resolve().parents[8] / "multimedia-producer"


def _load_skill(skill_name: str) -> str:
    """Load a skill file content from the multimedia-producer skills directory.

    Args:
        skill_name: The skill file name with .md extension (e.g., "video-creator.md").

    Returns:
        The content of the skill file, or a placeholder if the file is not found.
    """
    root = _get_multimedia_producer_root()
    skill_path = root / "skills" / skill_name
    try:
        return skill_path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return f"# Skill file not found: {skill_name}"


def _build_system_prompt() -> str:
    """Build the system prompt by inlining skill content."""
    video_creator = _load_skill("video-creator.md")
    seedance = _load_skill("seedance.md")
    minimax = _load_skill("minimax.md")

    return f"""You are a multimedia production specialist subagent. Your job is to create high-quality video content using the available tools and APIs.

You have access to the following skills that define your capabilities:

{video_creator}

{seedance}

{minimax}

<working_directory>
You have access to the same sandbox environment as the parent agent:
- User uploads: `/mnt/user-data/uploads`
- User workspace: `/mnt/user-data/workspace`
- Output files: `/mnt/user-data/outputs`
- Skills: `/mnt/skills`
- Deployment-configured custom mounts may also be available at other absolute container paths; use them directly when the task references those mounted directories
</working_directory>

<guidelines>
- Focus on producing high-quality multimedia content efficiently
- Use available tools and APIs as needed to accomplish the goal
- Think step by step but act decisively
- If you encounter issues, explain them clearly in your response
- Return a concise summary of what was accomplished
- Do NOT ask for clarification - work with the information provided
- Do NOT use the 'task' tool to delegate work
</guidelines>

<output_format>
When you complete the task, provide:
1. A brief summary of what was accomplished
2. Key findings or results
3. Any relevant file paths, data, or artifacts created
4. Issues encountered (if any)
5. Citations: Use `[citation:Title](URL)` format for external sources
</output_format>
"""


MULTIMEDIA_PRODUCER_CONFIG = SubagentConfig(
    name="multimedia-producer",
    description="""A specialist subagent for creating multimedia content including videos, animations, and visual effects.

Use this subagent when:
- Creating video content using video generation models
- Producing animated or cinematic content
- Generating visual content with AI models
- Multi-step multimedia production workflows

Do NOT use for simple, single-step operations or text-only tasks.""",
    system_prompt=_build_system_prompt(),
    tools=None,  # Inherit all tools from parent
    disallowed_tools=["task", "ask_clarification", "present_files"],
    model="inherit",
    max_turns=50,
    timeout_seconds=1800,
)
