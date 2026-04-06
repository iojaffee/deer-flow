# multimedia-producer 集成 DeerFlow Subagent 总结

## 实现思路

```
用户消息 → Lead Agent (Ultra模式) → task() 工具 → multimedia-producer 子代理 → minimax/seedance 等工具 → Docker沙箱执行
```

核心思路：**零侵入式集成** — 不修改 DeerFlow 核心代码，只通过注册机制添加新子代理。

---

## 修改的代码

### 1. `Dockerfile.aio-sandbox`
**位置**: `worktree/Dockerfile.aio-sandbox`

构建自定义沙箱镜像，预装 5 个 CLI 工具：
```dockerfile
FROM enterprise-public-cn-beijing.cr.volces.com/vefaas-public/all-in-one-sandbox:latest
COPY docker-tools/minimax       /usr/local/bin/minimax
COPY docker-tools/seedance      /usr/local/bin/seedance
COPY docker-tools/seedream      /usr/local/bin/seedream
COPY docker-tools/short-drama   /usr/local/bin/short-drama
COPY docker-tools/video-creator /usr/local/bin/video-creator
RUN chmod +x /usr/local/bin/{all tools}
RUN test -x /usr/local/bin/{all tools}
```

### 2. `multimedia_producer.py`
**位置**: `worktree/backend/packages/harness/deerflow/subagents/builtins/multimedia_producer.py`

子代理核心实现：
```python
def _get_multimedia_producer_root() -> Path:
    return Path(__file__).resolve().parents[8] / "multimedia-producer"

MULTIMEDIA_PRODUCER_CONFIG = SubagentConfig(
    name="multimedia-producer",
    description="Multimedia content creation agent (images, videos)",
    system_prompt=_build_system_prompt(),  # 内联 skill 内容
    tools=None,  # 继承父代理所有工具
    max_turns=50,
    timeout_seconds=1800,  # 30分钟
    disallowed_tools=["task"],  # 禁止再委托
    model="inherit",  # 使用父代理模型
)
```

关键设计：
- `parents[8]` 从文件路径向上找到 worktree 根目录
- `tools=None` 表示继承父代理的所有工具（minimax 生图、bash 等）
- `disallowed_tools=["task"]` 禁止继续委托，避免无限递归

### 3. `builtins/__init__.py`
**位置**: `worktree/backend/packages/harness/deerflow/subagents/builtins/__init__.py`

注册到 BUILTIN_SUBAGENTS 字典：
```python
from deerflow.subagents.builtins.multimedia_producer import MULTIMEDIA_PRODUCER_CONFIG

BUILTIN_SUBAGENTS: dict[str, SubagentConfig] = {
    "general-purpose": GENERAL_PURPOSE_CONFIG,
    "bash": BASH_CONFIG,
    "multimedia-producer": MULTIMEDIA_PRODUCER_CONFIG,  # 新增
}
```

### 4. `config.yaml`
**位置**: `worktree/config.yaml`

两处修改：

**a) 沙箱镜像配置**:
```yaml
sandbox:
  use: deerflow.community.aio_sandbox:AioSandboxProvider
  image: deerflow-aio-sandbox:latest  # 指向自定义镜像
  env:
    MINIMAX_API_KEY: $MINIMAX_API_KEY
    ARK_API_KEY: $ARK_API_KEY
```

**b) MiniMax M2.7 模型**:
```yaml
models:
  - name: minimax-m2.7
    display_name: MiniMax M2.7
    use: langchain_openai:ChatOpenAI
    model: MiniMax-M2.7
    api_key: $MINIMAX_API_KEY
    base_url: https://api.minimaxi.com/v1
    supports_thinking: true
    supports_vision: true
```

### 5. `backend/CLAUDE.md`
**位置**: `worktree/backend/CLAUDE.md`

添加日志查看文档（Logs 章节）。

---

## 修复的问题

| 问题 | 原因 | 解决方案 |
|------|------|----------|
| Docker COPY 失败 | 绝对路径不在 build context | 改用相对路径 `docker-tools/` |
| `parents[4]` 路径错误 | 层级计算错误 | 改为 `parents[8]` |
| BUILTIN_SUBAGENTS 缺失注册 | 只定义了 config，未加入 dict | 在 `__init__.py` 添加 |
| config.yaml YAML 语法错误 | `subagent_enabled: true` 孤立在根级别 | 恢复为注释行 |
| API 500 错误 | YAML 解析失败 | 修复语法后 API 恢复正常 |

---

## 调试命令

```bash
# 查看 LangGraph 日志（实时）
tail -f logs/langgraph.log

# 查看 subagent 调用日志
grep -i "subagent\|multimedia" logs/langgraph.log

# 查看当前线程状态
uv run python -c "
import asyncio
from langgraph_sdk import get_client
async def check():
    client = get_client(url='http://localhost:2024')
    threads = await client.threads.search()
    for t in threads[:3]:
        print(t['thread_id'], t['status'])
asyncio.run(check())
"
```

---

## 重要文件路径

| 文件 | 绝对路径 |
|------|----------|
| Dockerfile | `/Users/madmax/Public/claudes/worktrees/multimedia-producer-subagent/Dockerfile.aio-sandbox` |
| 子代理实现 | `/Users/madmax/Public/claudes/worktrees/multimedia-producer-subagent/backend/packages/harness/deerflow/subagents/builtins/multimedia_producer.py` |
| 子代理注册 | `/Users/madmax/Public/claudes/worktrees/multimedia-producer-subagent/backend/packages/harness/deerflow/subagents/builtins/__init__.py` |
| 配置文件 | `/Users/madmax/Public/claudes/worktrees/multimedia-producer-subagent/config.yaml` |
| 日志目录 | `/Users/madmax/Public/claudes/worktrees/multimedia-producer-subagent/logs/` |
