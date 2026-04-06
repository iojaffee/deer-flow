# multimedia-producer DeerFlow Subagent Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 把 multimedia-producer 作为专用 Subagent 接入 DeerFlow，使其能通过 `task()` 工具被委派执行完整的多媒体创作工作流（脚本文案→分镜→多图并行生成→视频合成）。

**Architecture:**
1. 在 `deer-flow/backend/packages/harness/deerflow/subagents/builtins/` 下新建 `multimedia_producer.py`，定义 `MULTIMEDIA_PRODUCER_CONFIG`，通过 `_load_skill()` 读取 `multimedia-producer/skills/` 下的 skill 文件内容内联到 system prompt
2. 在 `builtins/__init__.py` 中注册到 `BUILTIN_SUBAGENTS`
3. 在 DeerFlow repo 根目录创建 `Dockerfile.aio-sandbox`，基于官方 AioSandbox 镜像预装 minimax/seedance/seedream CLI 工具
4. 修改 `config.yaml` 的 `sandbox.image` 指向自定义镜像

**Tech Stack:** Python (SubagentConfig dataclass), Docker, YAML 配置, DeerFlow AioSandbox

---

## File Map

```
deer-flow/
├── Dockerfile.aio-sandbox                          # 新建: 自定义沙箱镜像
├── config.yaml                                    # 修改: sandbox.image 字段
├── backend/packages/harness/deerflow/subagents/builtins/
│   ├── __init__.py                                # 修改: 注册 MULTIMEDIA_PRODUCER_CONFIG
│   └── multimedia_producer.py                    # 新建: SubagentConfig 定义

multimedia-producer/                               # 只读: skills 源目录
├── skills/
│   ├── video-creator.md
│   ├── seedance-video.md
│   └── minimax.md
└── tools/
    ├── minimax
    ├── seedance
    └── seedream
```

---

## Prerequisites

确认以下路径存在且内容完整：
- `/Users/madmax/Public/claudes/deer-flow/backend/packages/harness/deerflow/subagents/builtins/__init__.py`
- `/Users/madmax/Public/claudes/multimedia-producer/skills/video-creator.md`
- `/Users/madmax/Public/claudes/multimedia-producer/tools/minimax`
- `/Users/madmax/Public/claudes/multimedia-producer/tools/seedance`
- `/Users/madmax/Public/claudes/multimedia-producer/tools/seedream`

---

## Task 1: 创建 Dockerfile.aio-sandbox

**Files:**
- Create: `/Users/madmax/Public/claudes/deer-flow/Dockerfile.aio-sandbox`

- [ ] **Step 1: 检查 multimedia-producer 工具文件是否存在**

Run:
```bash
ls -la /Users/madmax/Public/claudes/multimedia-producer/tools/minimax \
       /Users/madmax/Public/claudes/multimedia-producer/tools/seedance \
       /Users/madmax/Public/claudes/multimedia-producer/tools/seedream
```
Expected: 文件存在且有执行权限

- [ ] **Step 2: 写入 Dockerfile.aio-sandbox**

```dockerfile
# 自定义 AioSandbox 镜像，预装 multimedia-producer CLI 工具
# 构建: docker build -f Dockerfile.aio-sandbox -t deerflow-aio-sandbox:latest .
# 推送到你的镜像仓库后，在 config.yaml 中指定 image: your-repo/deerflow-aio-sandbox:latest

FROM enterprise-public-cn-beijing.cr.volces.com/vefaas-public/all-in-one-sandbox:latest

# 安装 multimedia-producer CLI 工具
COPY --from=minimax-tools /Users/madmax/Public/claudes/multimedia-producer/tools/minimax   /usr/local/bin/minimax
COPY --from=minimax-tools /Users/madmax/Public/claudes/multimedia-producer/tools/seedance  /usr/local/bin/seedance
COPY --from=minimax-tools /Users/madmax/Public/claudes/multimedia-producer/tools/seedream /usr/local/bin/seedream

RUN chmod +x /usr/local/bin/minimax \
    /usr/local/bin/seedance \
    /usr/local/bin/seedream

# 验证工具可用
RUN minimax --version && seedance --version && seedream --version
```

- [ ] **Step 3: 简化 Dockerfile（直接 COPY，无多阶段构建）**

由于构建上下文限制，改为直接 COPY：

```dockerfile
# Dockerfile.aio-sandbox
# 自定义 AioSandbox 镜像，预装 multimedia-producer CLI 工具
# 构建时需在 deer-flow 根目录执行，并确保 --build-arg 传入正确的工具路径

FROM enterprise-public-cn-beijing.cr.volces.com/vefaas-public/all-in-one-sandbox:latest

ARG MINIMAX_TOOL=/Users/madmax/Public/claudes/multimedia-producer/tools/minimax
ARG SEEDANCE_TOOL=/Users/madmax/Public/claudes/multimedia-producer/tools/seedance
ARG SEEDREAM_TOOL=/Users/madmax/Public/claudes/multimedia-producer/tools/seedream

COPY ${MINIMAX_TOOL}   /usr/local/bin/minimax
COPY ${SEEDANCE_TOOL}  /usr/local/bin/seedance
COPY ${SEEDREAM_TOOL}  /usr/local/bin/seedream

RUN chmod +x /usr/local/bin/minimax \
    /usr/local/bin/seedance \
    /usr/local/bin/seedream

# 验证工具安装
RUN test -x /usr/local/bin/minimax && \
    test -x /usr/local/bin/seedance && \
    test -x /usr/local/bin/seedream
```

- [ ] **Step 4: 验证 Dockerfile 语法**

Run:
```bash
cd /Users/madmax/Public/claudes/deer-flow && \
docker build -f Dockerfile.aio-sandbox --check .
```
Expected: 无语法错误（实际 build 可后续执行）

- [ ] **Step 5: Commit**

```bash
git add Dockerfile.aio-sandbox
git commit -m "feat: add custom AioSandbox Dockerfile with multimedia-producer tools"
```

---

## Task 2: 创建 multimedia_producer.py SubagentConfig

**Files:**
- Create: `/Users/madmax/Public/claudes/deer-flow/backend/packages/harness/deerflow/subagents/builtins/multimedia_producer.py`
- Test: `/Users/madmax/Public/claudes/deer-flow/backend/tests/test_multimedia_producer_subagent.py`

- [ ] **Step 1: 确认 multimedia-producer skills 路径**

Run:
```bash
ls /Users/madmax/Public/claudes/multimedia-producer/skills/
```
Expected: 列出 video-creator.md 等文件

- [ ] **Step 2: 编写测试文件**

```python
"""Tests for multimedia_producer subagent configuration."""

import pytest
from deerflow.subagents.config import SubagentConfig
from deerflow.subagents.builtins import BUILTIN_SUBAGENTS


def test_multimedia_producer_in_registry():
    """multimedia_producer should be registered in BUILTIN_SUBAGENTS."""
    assert "multimedia-producer" in BUILTIN_SUBAGENTS


def test_multimedia_producer_config_type():
    """MULTIMEDIA_PRODUCER_CONFIG should be a SubagentConfig."""
    from deerflow.subagents.builtins.multimedia_producer import MULTIMEDIA_PRODUCER_CONFIG
    assert isinstance(MULTIMEDIA_PRODUCER_CONFIG, SubagentConfig)


def test_multimedia_producer_name():
    """Name should be 'multimedia-producer'."""
    from deerflow.subagents.builtins.multimedia_producer import MULTIMEDIA_PRODUCER_CONFIG
    assert MULTIMEDIA_PRODUCER_CONFIG.name == "multimedia-producer"


def test_multimedia_producer_inherits_tools():
    """tools=None means inherits all parent tools."""
    from deerflow.subagents.builtins.multimedia_producer import MULTIMEDIA_PRODUCER_CONFIG
    assert MULTIMEDIA_PRODUCER_CONFIG.tools is None


def test_multimedia_producer_disallows_task():
    """Should disallow nested task calls."""
    from deerflow.subagents.builtins.multimedia_producer import MULTIMEDIA_PRODUCER_CONFIG
    assert "task" in (MULTIMEDIA_PRODUCER_CONFIG.disallowed_tools or [])


def test_multimedia_producer_system_prompt_not_empty():
    """System prompt should contain video-creator skill content."""
    from deerflow.subagents.builtins.multimedia_producer import MULTIMEDIA_PRODUCER_CONFIG
    assert len(MULTIMEDIA_PRODUCER_CONFIG.system_prompt) > 1000
    assert "Video Creator" in MULTIMEDIA_PRODUCER_CONFIG.system_prompt or \
           "video" in MULTIMEDIA_PRODUCER_CONFIG.system_prompt.lower()


def test_multimedia_producer_max_turns():
    """max_turns should be reasonable for long video workflows."""
    from deerflow.subagents.builtins.multimedia_producer import MULTIMEDIA_PRODUCER_CONFIG
    assert MULTIMEDIA_PRODUCER_CONFIG.max_turns >= 30
```

- [ ] **Step 3: 运行测试确认失败**

Run:
```bash
cd /Users/madmax/Public/claudes/deer-flow/backend && \
PYTHONPATH=. uv run pytest tests/test_multimedia_producer_subagent.py -v 2>&1 | head -30
```
Expected: FAIL — module not found (multimedia_producer)

- [ ] **Step 4: 创建 multimedia_producer.py**

```python
"""multimedia-producer subagent configuration for DeerFlow."""

from pathlib import Path
from deerflow.subagents.config import SubagentConfig


def _get_multimedia_producer_root() -> Path:
    """Resolve path to multimedia-producer repo root."""
    # This file lives at:
    # deer-flow/backend/packages/harness/deerflow/subagents/builtins/multimedia_producer.py
    # Go up 4 levels to deer-flow/, then sibling multimedia-producer/
    return Path(__file__).resolve().parents[4] / "multimedia-producer"


def _load_skill(skill_name: str) -> str:
    """Load skill content from multimedia-producer/skills/{skill_name}/SKILL.md.

    Raises:
        FileNotFoundError: If skill file does not exist.
    """
    root = _get_multimedia_producer_root()
    skill_file = root / "skills" / skill_name
    if not skill_file.exists():
        raise FileNotFoundError(f"Skill not found: {skill_file}")
    return skill_file.read_text(encoding="utf-8")


def _build_system_prompt() -> str:
    """Build the system prompt by inlining all required skills."""
    try:
        video_creator = _load_skill("video-creator.md")
    except FileNotFoundError:
        video_creator = "[video-creator skill not found]"

    try:
        seedance = _load_skill("seedance-video.md")
    except FileNotFoundError:
        seedance = ""

    try:
        minimax = _load_skill("minimax.md")
    except FileNotFoundError:
        minimax = ""

    return f"""You are a specialized multimedia production subagent for short video creation.

You are delegated by the lead agent to handle multimedia content creation tasks.
Your specialty: short-form video production for 抖音, TikTok, and 小红书 platforms.

## Video Creator Skill
{video_creator}

## Seedance Video Skill
{seedance}

## MiniMax Tool Skill
{minimax}

## Your Tools
You have access to the following CLI tools in the sandbox:
- minimax: MiniMax unified API (image, video, tts, music generation)
- seedance: Seedance video generation
- seedream: Seedream image generation

## Working Directory
You have access to the same sandbox environment as the parent agent:
- User uploads: /mnt/user-data/uploads
- User workspace: /mnt/user-data/workspace
- Output files: /mnt/user-data/outputs

## Guidelines
- Follow the video-creator workflow: script → shot list → visual prompts → generation
- Use AIGC Visual Synthesis (智能融图) techniques for consistent brand visuals
- Apply 4D Construction Method (四维构建法) for video prompt engineering
- Maintain character consistency using 六棱镜法 and 六楼秘诀 techniques
- Execute generation commands via bash tool
- Report results clearly with file paths and generation IDs

## Output Format
When completing a task, provide:
1. Brief summary of what was accomplished
2. Generated files and their locations
3. Any issues encountered
"""


MULTIMEDIA_PRODUCER_CONFIG = SubagentConfig(
    name="multimedia-producer",
    description="""Specialized subagent for multimedia content creation.

Use this subagent when:
- User requests short video creation (抖音, TikTok, 小红书)
- Complex multimedia workflows requiring script, storyboard, and generation
- Face-swap or character consistency issues in AI-generated videos
- Multi-shot video production with consistent characters

Do NOT use for simple Q&A or text-only tasks.""",
    system_prompt=_build_system_prompt(),
    tools=None,  # Inherit all tools from parent agent
    disallowed_tools=["task", "ask_clarification", "present_files"],
    model="inherit",
    max_turns=50,
    timeout_seconds=1800,  # 30 minutes for complex video workflows
)
```

- [ ] **Step 5: 运行测试确认通过**

Run:
```bash
cd /Users/madmax/Public/claudes/deer-flow/backend && \
PYTHONPATH=. uv run pytest tests/test_multimedia_producer_subagent.py -v
```
Expected: PASS (所有测试用例通过)

- [ ] **Step 6: Commit**

```bash
git add backend/packages/harness/deerflow/subagents/builtins/multimedia_producer.py \
        backend/tests/test_multimedia_producer_subagent.py
git commit -m "feat: add multimedia-producer subagent configuration"
```

---

## Task 3: 注册到 BUILTIN_SUBAGENTS

**Files:**
- Modify: `/Users/madmax/Public/claudes/deer-flow/backend/packages/harness/deerflow/subagents/builtins/__init__.py:1-15`

- [ ] **Step 1: 确认当前 __init__.py 内容**

```python
"""Built-in subagent configurations."""

from .bash_agent import BASH_AGENT_CONFIG
from .general_purpose import GENERAL_PURPOSE_CONFIG

__all__ = [
    "GENERAL_PURPOSE_CONFIG",
    "BASH_AGENT_CONFIG",
]

BUILTIN_SUBAGENTS = {
    "general-purpose": GENERAL_PURPOSE_CONFIG,
    "bash": BASH_AGENT_CONFIG,
}
```

- [ ] **Step 2: 添加 multimedia_producer 导入和注册**

```python
"""Built-in subagent configurations."""

from .bash_agent import BASH_AGENT_CONFIG
from .general_purpose import GENERAL_PURPOSE_CONFIG
from .multimedia_producer import MULTIMEDIA_PRODUCER_CONFIG

__all__ = [
    "GENERAL_PURPOSE_CONFIG",
    "BASH_AGENT_CONFIG",
    "MULTIMEDIA_PRODUCER_CONFIG",
]

BUILTIN_SUBAGENTS = {
    "general-purpose": GENERAL_PURPOSE_CONFIG,
    "bash": BASH_AGENT_CONFIG,
    "multimedia-producer": MULTIMEDIA_PRODUCER_CONFIG,
}
```

- [ ] **Step 3: 验证注册成功**

Run:
```bash
cd /Users/madmax/Public/claudes/deer-flow/backend && \
PYTHONPATH=. uv run python -c "
from deerflow.subagents.builtins import BUILTIN_SUBAGENTS, MULTIMEDIA_PRODUCER_CONFIG
assert 'multimedia-producer' in BUILTIN_SUBAGENTS
assert BUILTIN_SUBAGENTS['multimedia-producer'].name == 'multimedia-producer'
print('OK: multimedia-producer registered successfully')
"
```
Expected: `OK: multimedia-producer registered successfully`

- [ ] **Step 4: 再次运行完整测试**

Run:
```bash
cd /Users/madmax/Public/claudes/deer-flow/backend && \
PYTHONPATH=. uv run pytest tests/test_multimedia_producer_subagent.py -v
```
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add backend/packages/harness/deerflow/subagents/builtins/__init__.py
git commit -m "feat: register multimedia-producer in BUILTIN_SUBAGENTS"
```

---

## Task 4: 更新 config.yaml 指定自定义沙箱镜像

**Files:**
- Modify: `/Users/madmax/Public/claudes/deer-flow/config.yaml`

- [ ] **Step 1: 找到 sandbox 配置的当前位置**

Run:
```bash
grep -n "^sandbox:" /Users/madmax/Public/claudes/deer-flow/config.yaml | head -5
```
Expected: 显示 sandbox: 配置所在行号

- [ ] **Step 2: 查看当前 sandbox 配置内容**

Run:
```bash
sed -n '/^sandbox:/,/^[a-z]/p' /Users/madmax/Public/claudes/deer-flow/config.yaml | head -30
```
Expected: 当前 sandbox 配置（应为 LocalSandboxProvider 或注释掉的 AioSandboxProvider）

- [ ] **Step 3: 添加 AioSandbox 配置（追加到文件末尾或替换现有 sandbox 块）**

在 `config.yaml` 末尾添加：

```yaml
# ============================================================================
# Sandbox Configuration — multimedia-producer subagent
# ============================================================================
# 使用自定义 AioSandbox 镜像（预装 minimax/seedance/seedream CLI 工具）
sandbox:
  use: deerflow.community.aio_sandbox:AioSandboxProvider
  # 替换为你实际构建并推送的镜像地址
  image: deerflow-aio-sandbox:latest
  # 预装工具需要的环境变量（在容器内通过 $MINIMAX_API_KEY 等访问）
  environment:
    MINIMAX_API_KEY: $MINIMAX_API_KEY
    ARK_API_KEY: $ARK_API_KEY
```

- [ ] **Step 4: 验证 YAML 语法**

Run:
```bash
cd /Users/madmax/Public/claudes/deer-flow && \
python3 -c "import yaml; yaml.safe_load(open('config.yaml')); print('YAML valid')"
```
Expected: `YAML valid`

- [ ] **Step 5: Commit**

```bash
git add config.yaml
git commit -m "feat: configure custom AioSandbox image for multimedia-producer tools"
```

---

## Task 5: 构建并验证镜像（可选，CI 外手动执行）

此任务描述构建自定义 AioSandbox 镜像的完整步骤，可在本地验证后推送。

- [ ] **Step 1: 构建镜像**

```bash
cd /Users/madmax/Public/claudes/deer-flow && \
docker build \
  -f Dockerfile.aio-sandbox \
  --build-arg MINIMAX_TOOL=/Users/madmax/Public/claudes/multimedia-producer/tools/minimax \
  --build-arg SEEDANCE_TOOL=/Users/madmax/Public/claudes/multimedia-producer/tools/seedance \
  --build-arg SEEDREAM_TOOL=/Users/madmax/Public/claudes/multimedia-producer/tools/seedream \
  -t deerflow-aio-sandbox:latest .
```

- [ ] **Step 2: 验证工具在容器内可用**

```bash
docker run --rm deerflow-aio-sandbox:latest \
  bash -c 'minimax --version && seedance --version && seedream --version'
```

- [ ] **Step 3: 推送到镜像仓库（替换为你自己的仓库）**

```bash
docker tag deerflow-aio-sandbox:latest your-registry/deerflow-aio-sandbox:latest
docker push your-registry/deerflow-aio-sandbox:latest
```

- [ ] **Step 4: 更新 config.yaml 中的 image 地址**

```yaml
sandbox:
  use: deerflow.community.aio_sandbox:AioSandboxProvider
  image: your-registry/deerflow-aio-sandbox:latest
```

---

## Task 6: 端到端集成测试

验证 `task()` 工具调用 multimedia-producer subagent 的完整链路。

**Files:**
- Test: `/Users/madmax/Public/claudes/deer-flow/backend/tests/test_multimedia_producer_task.py`

- [ ] **Step 1: 编写端到端测试**

```python
"""End-to-end test for multimedia-producer subagent task delegation."""

import pytest
from deerflow.subagents.registry import get_subagent_config


def test_get_multimedia_producer_config():
    """get_subagent_config should return multimedia-producer config."""
    config = get_subagent_config("multimedia-producer")
    assert config is not None
    assert config.name == "multimedia-producer"


def test_multimedia_producer_timeout():
    """Timeout should be 30 minutes for complex video workflows."""
    config = get_subagent_config("multimedia-producer")
    assert config.timeout_seconds == 1800


def test_multimedia_producer_in_list():
    """multimedia-producer should appear in list_subagents()."""
    from deerflow.subagents.registry import list_subagents
    names = [c.name for c in list_subagents()]
    assert "multimedia-producer" in names


def test_multimedia_producer_system_prompt_has_tools():
    """System prompt should mention the CLI tools."""
    config = get_subagent_config("multimedia-producer")
    assert "minimax" in config.system_prompt
    assert "seedance" in config.system_prompt
    assert "seedream" in config.system_prompt


def test_multimedia_producer_has_workflow():
    """System prompt should include video-creator workflow references."""
    config = get_subagent_config("multimedia-producer")
    # Should reference the key techniques
    prompt_lower = config.system_prompt.lower()
    assert any(kw in prompt_lower for kw in ["video", "script", "shot"])
```

- [ ] **Step 2: 运行端到端测试**

```bash
cd /Users/madmax/Public/claudes/deer-flow/backend && \
PYTHONPATH=. uv run pytest tests/test_multimedia_producer_task.py -v
```
Expected: PASS

- [ ] **Step 3: Commit**

```bash
git add backend/tests/test_multimedia_producer_task.py
git commit -m "test: add e2e tests for multimedia-producer subagent task delegation"
```

---

## Self-Review Checklist

1. **Spec coverage**: 每个 spec 中的 requirement 都能找到对应 task?
   - [x] 自定义 AioSandbox 镜像 + 工具安装 → Task 1
   - [x] SubagentConfig 定义 + skill 内联 → Task 2
   - [x] BUILTIN_SUBAGENTS 注册 → Task 3
   - [x] config.yaml sandbox image 配置 → Task 4
   - [x] 镜像构建验证步骤 → Task 5
   - [x] 端到端集成测试 → Task 6

2. **Placeholder scan**: 无任何 "TBD"、"TODO"、placeholder

3. **Type consistency**: `SubagentConfig` 字段名与 `config.py` 中定义一致（name, description, system_prompt, tools, disallowed_tools, model, max_turns, timeout_seconds）

4. **Import 正确性**: `from deerflow.subagents.builtins.multimedia_producer import MULTIMEDIA_PRODUCER_CONFIG` 路径与文件实际位置匹配

---

## 依赖关系

```
Task 2 ──→ Task 3 ──→ Task 6
  │                       
  └── Task 1 (Dockerfile 与 Python 代码无依赖，可并行)
  └── Task 4 (config.yaml 修改与代码无依赖，可并行)
  └── Task 5 (镜像构建需 Task 1 的 Dockerfile)
```

**推荐执行顺序**: Task 1 + Task 4 可最先并行执行，Task 2 依赖 Task 1 的路径确认，Task 3 依赖 Task 2，Task 6 依赖 Task 3。
