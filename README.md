# nonebot-plugin-merge-forward

合并群消息转发工具库（抽取自 [zhenxun_bot](https://github.com/zhenxun-org/zhenxun_bot) 的
`MessageUtils` 与广播模块）。**纯工具库形态**：不注册任何指令、不监听事件，
只提供 API 供其他 NoneBot 插件 `import` 调用。

## 安装

```bash
pip install nonebot-plugin-merge-forward          # 核心（纯 OneBot V11）
pip install 'nonebot-plugin-merge-forward[alconna]'  # 附 alconna 跨平台增强
```

本仓库为源码权威（`uv` 工程），直接集成时也可把
`src/plugins/nonebot_plugin_merge_forward/` 拷入目标工程的 plugins 目录。

## 快速开始

```python
from nonebot import on_command
from nonebot_plugin_merge_forward import build_nodes, send_group_forward_msg, send_forward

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

## API

### 纯 V11 核心（`nonebot_plugin_merge_forward`）

| 函数 | 说明 |
| --- | --- |
| `to_v11_content(content)` | 把 str / Message / MessageSegment / dict 归一化为 V11 `content` 字段 |
| `build_node(content, uin, name)` | 构造单个 V11 node 字典 |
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

## 与 zhenxun_bot 的对应关系

| 本插件 | zhenxun_bot 来源 |
| --- | --- |
| `build_node` / `build_nodes` | `MessageUtils.custom_forward_msg` |
| `send_group_forward_msg` | 广播模块 `_broadcast_forward` 的发送调用 |
| `alc_forward_msg` | `MessageUtils.alc_forward_msg` |
| `custom_nodes_to_v11_nodes` 等 | `builtin_plugins/superuser/broadcast/utils.py` |

## 设计要点

- **零强制依赖**：核心仅依赖 `nonebot2` + `nonebot-adapter-onebot`；alconna 为可选 extra，
  未安装时 `uni` 模块函数在调用时抛出带安装指引的 `ImportError`。
- **无副作用**：插件加载不注册任何 Matcher / Hook，纯库形态可安全被
  `nonebot.require()` 或直接 import。
- 图片支持：V11 模式直接传 `MessageSegment.image(...)` 或带 `file` 的 dict；
  alconna 模式支持 url / base64 / 本地路径。
