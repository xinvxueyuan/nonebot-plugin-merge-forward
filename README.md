# nonebot-plugin-merge-forward

合并群消息转发工具库（抽取自 [zhenxun_bot](https://github.com/zhenxun-org/zhenxun_bot) 的 `MessageUtils` 与广播模块），提供 OneBot V11 合并转发 node 构造与发送 API，供其他 NoneBot 插件 `import` 调用。

> **qbot 插件** · 宿主仓库：[xinvxueyuan/qbot](https://github.com/xinvxueyuan/qbot)

> **纯工具库形态**：不注册任何指令、不监听事件，插件加载零副作用，可直接 `import`
> 或被 `nonebot.require()` 加载。
> 核心仅依赖 `nonebot2` + `nonebot-adapter-onebot`；alconna 跨平台增强为可选 extra，
> 未安装时 `uni` 模块的函数在**调用时**才抛出带安装指引的 `ImportError`。

## 功能特性

- **不提供任何指令**（`__plugin_meta__.type = "library"`，`usage` 注明「作为工具库被其他插件 import 调用，不提供任何指令」）——功能全部体现为下面导出的 API。
- V11 核心 API（`nonebot_plugin_merge_forward`）：`to_v11_content`、`build_node`、`build_nodes`、`send_group_forward_msg`、`send_forward`。
- alconna 增强 API（`nonebot_plugin_merge_forward.uni`，需 `[alconna]` extra）：`alc_forward_msg`、`custom_nodes_to_v11_nodes`、`uni_message_to_v11_list_of_dicts`、`uni_segment_to_v11_segment_dict`。
- content 归一化：str（CQ 码）/ `Message` / `MessageSegment` / dict / 分段字典列表统一转成 V11 `content` 字段。
- 图片支持：V11 模式直接传 `MessageSegment.image(...)` 或带 `file` 的 dict；alconna 模式支持 url / base64 / 本地路径（图片、视频通用）。
- 嵌套转发防死循环：`uni_segment_to_v11_segment_dict` 默认 `max_depth=3`，超深时降级为「[嵌套转发层数过多，内容已省略]」文本。

### 设计要点

- **零强制依赖**：核心仅依赖 `nonebot2` + `nonebot-adapter-onebot`；alconna 为可选 extra，
  未安装时 `uni` 模块函数在调用时抛出带安装指引的 `ImportError`。
- **无副作用**：插件加载不注册任何 Matcher / Hook，纯库形态可安全被
  `nonebot.require()` 或直接 import。

## 安装

### 依赖

- 运行依赖（以 `pyproject.toml` 为准）：`nonebot2 >= 2.5.0`、`nonebot-adapter-onebot >= 2.4.6`
- Python：`>= 3.10`
- （可选）额外依赖：`nonebot-plugin-alconna >= 0.56.0`（extra `alconna`，跨平台合并消息；未安装时仅 `uni` 模块函数在调用时报错）

### pip 安装

```bash
pip install nonebot-plugin-merge-forward              # 核心（纯 OneBot V11）
pip install 'nonebot-plugin-merge-forward[alconna]'   # 附 alconna 跨平台增强
```

也可以把 `src/plugins/nonebot_plugin_merge_forward/` 拷入目标工程的 plugins 目录。

### 宿主以 git 子模块引入

本仓库为源码权威（`uv` 工程）：

```bash
git submodule add -b main https://github.com/xinvxueyuan/nonebot-plugin-merge-forward.git \
  vendor/nonebot-plugin-merge-forward
git -C vendor/nonebot-plugin-merge-forward checkout <钉定的 SHA>
```

- 宿主 `[tool.nonebot] plugin_dirs` 加一行 `vendor/nonebot-plugin-merge-forward/src/plugins`

## 配置

本插件**不读取任何配置项**：源码中没有 `get_plugin_config` / `Config` 模型，也没有 `.env` 键或环境变量前缀，因此无需在宿主的 `.env` 里加任何字段。与运行形态相关的只有下面三点，且都不是本插件的配置项：

- **适配器**：核心 API 依赖 OneBot V11。宿主 `[tool.nonebot.adapters]` 需启用 `nonebot-adapter-onebot`（本仓 `pyproject.toml` 中已声明为 `OneBot V11`）。
- **可选能力开关**：是否安装 extra `alconna` 决定 `uni` 模块的函数能否调用；未安装时这些函数在**调用时**抛 `ImportError`，其余 API 不受影响。
- **加载路径**：宿主 `[tool.nonebot] plugin_dirs` 指向 `vendor/nonebot-plugin-merge-forward/src/plugins`（见上文「安装」）。

## 使用 / 命令

本插件不注册任何指令或事件响应器，下面全部是供其他插件调用的库 API。

### 用法示例

```python
from nonebot import on_command
from nonebot.adapters.onebot.v11 import Bot, GroupMessageEvent
from nonebot_plugin_merge_forward import (
    build_nodes,
    send_forward,
    send_group_forward_msg,
)

matcher = on_command("日报")


@matcher.handle()
async def handle(bot: Bot, event: GroupMessageEvent):
    # 方式一：一步到位（同一昵称视角）
    await send_forward(
        bot,
        event.group_id,
        messages=["标题", "第一条内容", "第二条内容"],
        uin=event.user_id,
        name="日报生成器",
    )

    # 方式二：先构造节点，再发送（适合不同发送者昵称/多用户视角）
    nodes = [
        *build_nodes(["内容A", "内容B"], uin="123456", name="Alice"),
        *build_nodes(["内容C"], uin="654321", name="Bob"),
    ]
    await send_group_forward_msg(bot, event.group_id, nodes)
```

> 注意：`send_forward` 的 `messages` 参数接收的是「消息内容列表」（str/Message/分段），
> 内部统一按 `uin/name` 构造节点；若已有构造好的 node 列表，直接用
> `send_group_forward_msg(bot, group_id, nodes)`。

### 纯 V11 核心（`nonebot_plugin_merge_forward`）

| 函数 | 说明 |
| --- | --- |
| `to_v11_content(content)` | 把 str / Message / MessageSegment / dict 归一化为 V11 `content` 字段 |
| `build_node(content, uin, name)` | 构造单个 V11 node 字典（`{"type": "node", "data": {user_id, nickname, content}}`） |
| `build_nodes(messages, uin, name)` | 批量构造 node 列表 |
| `send_group_forward_msg(bot, group_id, nodes)` | 发送合并转发到指定群（V11 原生 API） |
| `send_forward(bot, group_id, messages, uin, name)` | 一步完成：构造 + 发送 |

### alconna 增强（`nonebot_plugin_merge_forward.uni`，需 `[alconna]` extra）

| 函数 | 说明 |
| --- | --- |
| `alc_forward_msg(msg_list, uin, name)` | 跨平台合并消息（CustomNode + Reference），可直接 `.send()` |
| `custom_nodes_to_v11_nodes(nodes)` | alconna CustomNode 列表 → V11 node 列表 |
| `uni_message_to_v11_list_of_dicts(uni_msg)` | UniMessage → V11 分段字典列表 |
| `uni_segment_to_v11_segment_dict(seg)` | 单段 UniMessage → V11 分段字典 |

### 与 zhenxun_bot 的对应关系

| 本插件 | zhenxun_bot 来源 |
| --- | --- |
| `build_node` / `build_nodes` | `MessageUtils.custom_forward_msg`（另移植了简化版 `template2forward`） |
| `send_group_forward_msg` | 广播模块 `_broadcast_forward` 的发送调用 |
| `alc_forward_msg` | `MessageUtils.alc_forward_msg` |
| `custom_nodes_to_v11_nodes` 等 | `builtin_plugins/superuser/broadcast/utils.py` |

## 开发与测试

首次先装齐依赖组（`pyproject.toml` 的 `[dependency-groups]` 定义了 `dev` 与 `lint`）：

```bash
uv sync --all-groups
```

测试与门禁：

```bash
uv run python -m pytest tests/ -q
uv run ruff check . && uv run ruff format --check .
uv run pyright
```

- `tests/test_smoke.py` 为冒烟测试：在 NoneBot 下真实加载插件，覆盖 content 归一化、node 构造、alconna 路径与 `__plugin_meta__` 元数据（共 8 个用例）。
- 工具配置：ruff `line-length = 88`、`target-version = "py310"`、`preview = true`；pyright `typeCheckingMode = "strict"`、`include = ["src"]`；构建后端 `uv_build`（`module-root = "src/plugins"`）。

## 许可证与相关仓库

- **许可证**：`MIT`（见仓库根目录 `LICENSE` 文件，Copyright (c) 2026 新v学员 (xinvxueyuan)；`pyproject.toml` 的 `license = { text = "MIT" }`）。
- **相关仓库**：
  - [xinvxueyuan/qbot](https://github.com/xinvxueyuan/qbot) —— 宿主，以 `vendor/` 子模块引入本库。
  - [xinvxueyuan/nonebot-plugin-ciyuan-image](https://github.com/xinvxueyuan/nonebot-plugin-ciyuan-image) —— 使用本库的 `build_nodes` + `send_group_forward_msg` 发送合并转发图片卡片。
