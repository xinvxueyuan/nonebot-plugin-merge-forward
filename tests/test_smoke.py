"""冒烟测试：验证插件可被 NoneBot 加载 + API 行为正确。

运行: uv run pytest tests/ -q
"""

import nonebot
from nonebot.adapters.onebot.v11 import Message, MessageSegment
import pytest

nonebot.init()
nonebot.load_plugin("nonebot_plugin_merge_forward")


def test_to_v11_content_str() -> None:
    from nonebot_plugin_merge_forward import to_v11_content

    assert to_v11_content("纯文本") == "纯文本"


def test_to_v11_content_image() -> None:
    from nonebot_plugin_merge_forward import to_v11_content

    seg = to_v11_content(MessageSegment.image("http://x/a.png"))
    assert seg[0]["type"] == "image"
    assert seg[0]["data"]["file"] == "http://x/a.png"


def test_to_v11_content_message_and_dict() -> None:
    from nonebot_plugin_merge_forward import to_v11_content

    assert to_v11_content(Message("hello")) == [
        {"type": "text", "data": {"text": "hello"}}
    ]
    assert to_v11_content([{"type": "text", "data": {"text": "d"}}]) == [
        {"type": "text", "data": {"text": "d"}}
    ]


def test_to_v11_content_invalid() -> None:
    from nonebot_plugin_merge_forward import to_v11_content

    with pytest.raises(TypeError):
        to_v11_content(123)  # type: ignore[arg-type]


def test_build_node() -> None:
    from nonebot_plugin_merge_forward import build_node

    node = build_node("你好", uin="123456", name="测试")
    assert node["type"] == "node"
    assert node["data"]["user_id"] == "123456"
    assert node["data"]["nickname"] == "测试"
    assert node["data"]["content"] == "你好"


def test_build_nodes() -> None:
    from nonebot_plugin_merge_forward import build_nodes

    nodes = build_nodes(["a", "b"], uin="1", name="n")
    assert len(nodes) == 2
    assert all(n["type"] == "node" for n in nodes)


def test_uni_alc_forward_msg() -> None:
    from nonebot_plugin_merge_forward.uni import (
        alc_forward_msg,
        uni_message_to_v11_list_of_dicts,
    )

    uni = alc_forward_msg(["第一条", "第二条"], uin="42", name="阿列")
    assert uni is not None
    assert uni_message_to_v11_list_of_dicts("text") == [
        {"type": "text", "data": {"text": "text"}}
    ]


def test_plugin_metadata() -> None:
    loaded = [
        p
        for p in nonebot.get_loaded_plugins()
        if p.name == "nonebot_plugin_merge_forward"
    ]
    assert loaded, "插件未加载"
    assert loaded[0].metadata.name == "合并转发工具库"
    assert loaded[0].metadata.type == "library"
