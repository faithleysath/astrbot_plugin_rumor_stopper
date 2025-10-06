# AstrBot 框架完整开发指南

## 项目概述
这是一个基于 AstrBot 框架的插件开发项目，用于开发谣言识别和阻止功能的插件。

## 框架核心架构

### 插件基础架构
AstrBot 采用事件驱动的插件架构，所有插件必须：
1. **继承 `Star` 基类** - 获得框架提供的所有属性和方法
2. **使用 `@register` 装饰器** - 注册插件元数据信息
3. **实现 `terminate()` 方法** - 用于资源清理和插件卸载
4. **主文件命名为 `main.py`** - 框架自动识别和加载

### 插件开发环境准备

#### 获取插件模板
1. 打开 AstrBot 插件模板: [helloworld](https://github.com/Soulter/helloworld)
2. 点击右上角的 `Use this template`
3. 点击 `Create new repository`
4. 在 `Repository name` 处填写插件名（推荐以 `astrbot_plugin_` 开头）
5. 点击 `Create repository`

#### Clone 和开发
```bash
git clone https://github.com/AstrBotDevs/AstrBot
mkdir -p AstrBot/data/plugins
cd AstrBot/data/plugins
git clone 插件仓库地址
```

#### 调试插件
- 启动 AstrBot 本体
- 在 WebUI 的插件管理处找到插件，点击 `管理` -> `重载插件`
- 代码修改后重载即可生效

#### 依赖管理
- 在插件目录下创建 `requirements.txt` 文件
- 写入所使用的依赖库，防止用户安装插件时出现 Module Not Found 错误

**requirements.txt 示例：**
```
aiohttp>=3.8.0
httpx>=0.24.0
pydantic>=1.10.0
```

**版本要求建议：**
- 使用 `>=` 指定最低版本要求
- 避免使用 `==` 锁定确切版本（除非有特殊兼容性要求）
- 定期更新依赖版本以获得安全修复

#### 代码格式化要求
**使用 ruff 格式化代码：**
```bash
# 安装 ruff
pip install ruff

# 格式化代码
ruff format .

# 检查代码质量
ruff check .
```

**代码风格规范：**
1. **使用 ruff 进行代码格式化** - 保持代码风格一致
2. **异步编程规范** - 所有网络操作和耗时操作使用 async/await
3. **导入顺序** - 标准库 → 第三方库 → 本地模块
4. **行长度限制** - 建议不超过 88 字符（ruff 默认）
5. **类型注解** - 为函数参数和返回值添加类型注解

### 插件开发原则（强制规则）
1. **功能需经过测试**
2. **需包含良好的注释**
3. **持久化数据存储于 `data` 目录下**，而非插件自身目录
4. **良好的错误处理机制**，不要让插件因错误而崩溃
5. **使用 ruff 工具格式化代码**
6. **不要使用 `requests` 库**，使用 `aiohttp`, `httpx` 等异步库
7. **优先给原插件提交 PR** 而不是单独写插件（除非原插件停止维护）

### 核心类和接口

#### Star 基类
```python
class Star:
    def __init__(self, context: Context):
        super().__init__(context)
        # context: 暴露给插件的上下文对象

    # 核心方法
    async def text_to_image(text: str, return_url=True) -> str:
        """将文本转换为图片"""

    async def html_render(tmpl: str, data: dict, return_url: bool = True, options: dict = None) -> str:
        """将 Jinja2 模板渲染为图片"""

    async def terminate(self):
        """必须实现的抽象方法，用于资源清理"""
```

#### Context 上下文对象
提供插件与框架交互的所有接口：

**插件管理：**
- `get_registered_star(star_name: str) -> StarMetadata` - 获取指定插件元数据
- `get_all_stars() -> List[StarMetadata]` - 获取所有插件元数据

**LLM 工具管理：**
- `get_llm_tool_manager() -> FuncCall` - 获取函数工具管理器
- `activate_llm_tool(name: str) -> bool` - 激活指定工具
- `deactivate_llm_tool(name: str) -> bool` - 停用指定工具

**提供商管理：**
- `register_provider(provider: Provider)` - 注册新的文本生成提供商
- `get_provider_by_id(provider_id: str) -> Provider` - 根据ID获取提供商
- `get_all_providers() -> List[Provider]` - 获取所有文本生成提供商
- `get_using_provider() -> Provider` - 获取当前使用的提供商
- `get_all_tts_providers() -> List[TTSProvider]` - 获取所有TTS提供商
- `get_all_stt_providers() -> List[STTProvider]` - 获取所有STT提供商
- `get_using_tts_provider() -> TTSProvider` - 获取当前使用的TTS提供商
- `get_using_stt_provider() -> STTProvider` - 获取当前使用的STT提供商

**系统接口：**
- `get_config() -> AstrBotConfig` - 获取配置对象
- `get_db() -> BaseDatabase` - 获取数据库对象
- `get_event_queue() -> Queue` - 获取事件队列
- `get_platform(platform_type) -> Platform` - 获取指定平台适配器
- `send_message(session, message_chain: MessageChain) -> bool` - 主动发送消息

#### AstrMessageEvent 事件对象
消息事件的核心对象，包含所有消息相关信息：

**消息属性：**
- `message_str: str` - 纯文本消息内容
- `message_obj: AstrBotMessage` - 完整消息对象
- `is_at_or_wake_command: bool` - 是否@机器人或包含唤醒词
- `role: str` - 用户角色("member" or "admin")
- `platform_meta: PlatformMetadata` - 平台元数据
- `session_id: str` - 会话ID（不含平台）
- `session: MessageSession` - 会话对象
- `unified_msg_origin: str` - 统一会话ID（推荐使用）
- `is_wake: bool` - 机器人是否被唤醒
- `call_llm: bool` - 是否调用默认LLM请求

**核心方法：**

#### 消息相关方法
```python
get_message_str() -> str
# 获取纯文本消息字符串，等同于 self.message_str

get_message_outline() -> str
# 获取消息概要，将图片等转换为占位符如"[图片]"

get_messages() -> List[BaseMessageComponent]
# 返回消息链列表，包含所有消息组件

get_message_type() -> MessageType
# 获取消息类型（群聊/私聊/其他）

is_private_chat() -> bool
# 判断是否为私聊消息

is_admin() -> bool
# 判断发送者是否为管理员，等同于 self.role == "admin"
```

#### 平台和ID相关方法
```python
get_platform_name() -> str
# 获取平台名称，如 "aiocqhttp"

get_self_id() -> str
# 获取机器人自身ID（如QQ号）

get_sender_id() -> str
# 获取消息发送者ID

get_sender_name() -> str
# 获取消息发送者昵称（可能为空）

get_group_id() -> str
# 获取群组ID，私聊时返回 None

get_session_id() -> str
# 获取当前会话ID，格式为 platform_name:message_type:session_id
```

#### 会话和群组方法
```python
get_group(group_id: str = None, **kwargs) -> Optional[Group]
# 获取群聊数据，不填参数默认返回当前群聊
# 仅适配 gewechat 与 aiocqhttp
```

#### 事件状态控制方法
```python
is_wake_up() -> bool
# 判断事件是否唤醒Bot，等同于 self.is_wake

stop_event()
# 停止事件传播，后续所有步骤不会执行

continue_event()
# 继续事件传播

is_stopped() -> bool
# 判断事件是否已经停止传播
```

#### 事件结果管理方法
```python
set_result(result: Union[MessageEventResult, str])
# 设置消息事件的结果，可以是MessageEventResult或字符串

get_result() -> MessageEventResult
# 获取消息事件的结果

clear_result()
# 清除消息事件的结果

make_result() -> MessageEventResult
# 创建一个空的消息事件结果
```

#### 消息发送方法
```python
plain_result(text: str) -> MessageEventResult
# 创建纯文本消息结果

image_result(url_or_path: str) -> MessageEventResult
# 创建图片消息结果，支持URL或本地路径

chain_result(chain: List[BaseMessageComponent]) -> MessageEventResult
# 创建消息链结果，支持复杂消息结构

send(message: MessageChain)
# 直接发送消息，使用 await event.send(message)
# 注意：此方法不需要使用 yield
```

#### LLM 交互方法
```python
request_llm(
    prompt: str,
    func_tool_manager=None,
    session_id: str = None,
    image_urls: List[str] = [],
    contexts: List = [],
    system_prompt: str = "",
    conversation: Conversation = None,
) -> ProviderRequest
# 创建LLM请求，支持图片、上下文、系统提示词等

should_call_llm(call_llm: bool)
# 设置是否在此消息事件中禁止默认的LLM请求
```

#### 额外数据管理方法
```python
set_extra(key, value)
# 设置事件的额外信息，用于分阶段处理

get_extra(key=None) -> any
# 获取额外信息，不传key返回所有信息（字典）

clear_extra()
# 清除所有额外信息
```

#### AstrBotMessage 消息对象
统一的消息容器，所有平台消息都转换为该格式：

```python
class AstrBotMessage:
    type: MessageType              # 消息类型（群聊/私聊/其他）
    self_id: str                   # 机器人自身ID
    session_id: str                # 会话ID
    message_id: str                # 消息唯一ID
    group_id: str                  # 群组ID（私聊为空）
    sender: MessageMember          # 发送者信息
    message: List[BaseMessageComponent]  # 消息链
    message_str: str               # 纯文本内容
    raw_message: object            # 原始消息对象
    timestamp: int                 # 时间戳
```

#### MessageType 消息类型枚举
```python
from astrbot.api.platform import MessageType

class MessageType(Enum):
    GROUP_MESSAGE = "group_message"    # 群聊消息
    FRIEND_MESSAGE = "friend_message"  # 私聊消息
    OTHER_MESSAGE = "other_message"    # 其他消息（如系统消息）

# 使用示例
if event.get_message_type() == MessageType.GROUP_MESSAGE:
    print("这是群聊消息")
```

#### MessageMember 消息发送者对象
```python
class MessageMember:
    user_id: str      # 消息发送者ID（如QQ号）
    nickname: str     # 发送者昵称（可能为空）

# 使用示例
sender = event.message_obj.sender
print(f"发送者：{sender.nickname}({sender.user_id})")
```

#### PlatformMetadata 平台元数据
```python
class PlatformMetadata:
    name: str                    # 平台名称
    description: str             # 平台描述
    id: str                      # 平台唯一标识符
    default_config_tmpl: dict    # 平台默认配置模板
    adapter_display_name: str    # WebUI中显示的平台名称

# 使用示例
platform_info = event.platform_meta
print(f"平台：{platform_info.name} - {platform_info.description}")
```

#### StarMetadata 插件元数据
包含插件的完整信息：

**基础属性：**
- `name: str` - 插件名称
- `author: str` - 插件作者
- `desc: str` - 插件描述
- `version: str` - 插件版本
- `repo: str` - 仓库地址

**类和模块属性：**
- `star_cls_type: type` - 插件类类型
- `star_cls: object` - 插件类实例
- `module_path: str` - 模块路径
- `module: ModuleType` - 模块对象
- `root_dir_name: str` - 插件目录名

**状态属性：**
- `reserved: bool` - 是否为框架保留插件
- `activated: bool` - 是否被激活
- `config: AstrBotConfig` - 插件配置对象
- `star_handler_full_names: List[str]` - 注册的Handler列表

## 事件处理系统

### 事件过滤器体系

**重要导入说明：**
```python
from astrbot.api.event import filter, AstrMessageEvent
# 注意：所有枚举类型（EventMessageType、PlatformAdapterType、PermissionType等）
# 都是 filter 模块内部的，无需单独导入，通过 filter.枚举名 访问
```

#### 指令过滤器
**重要提示：指令不能带空格，否则 AstrBot 会将其解析到第二个参数**

```python
@filter.command("指令名", alias={'别名1', '别名2'})
async def command_handler(self, event: AstrMessageEvent):
    """处理指令 - 这是 Handler 的描述，会被解析方便用户了解插件内容，建议填写"""
    yield event.plain_result("回复内容")

# 带参数指令
@filter.command("echo")
async def echo_handler(self, event: AstrMessageEvent, message: str):
    yield event.plain_result(f"你说了: {message}")

# 多参数指令（自动类型转换）
@filter.command("add")
async def add_handler(self, event: AstrMessageEvent, a: int, b: int):
    # /add 1 2 -> 结果是: 3
    yield event.plain_result(f"结果: {a + b}")
```

#### 指令组过滤器
当用户没有输入子指令时，AstrBot 会报错并渲染出该指令组的树形结构，以提示可用指令。

**指令组函数内不需要实现任何函数，请直接 `pass` 或者添加函数内注释**

```python
@filter.command_group("math")
def math_group():
    pass

@math_group.command("add")
async def math_add(self, event: AstrMessageEvent, a: int, b: int):
    # /math add 1 2 -> 结果是: 3
    yield event.plain_result(f"结果: {a + b}")

@math_group.group("calc")
def calc_group():
    pass

@calc_group.command("multiply")
async def calc_multiply(self, event: AstrMessageEvent, a: int, b: int):
    # /math calc multiply 3 4
    yield event.plain_result(f"结果: {a * b}")

# 指令组可以无限嵌套！
'''
math
├── calc
│   ├── add (a(int),b(int),)
│   ├── sub (a(int),b(int),)
│   ├── help (无参数指令)
'''
```

**指令别名（v3.4.28 后支持）：**
```python
@filter.command("help", alias={'帮助', 'helpme'})
async def help_handler(self, event: AstrMessageEvent):
    yield event.plain_result("帮助信息")
```

#### 消息类型过滤器
**重要提示：** EventMessageType、PlatformAdapterType、PermissionType 都是 filter 模块内部的枚举，无需单独导入，通过 `filter.枚举名` 访问。

```python
from astrbot.api.event import filter, AstrMessageEvent

@filter.event_message_type(filter.EventMessageType.ALL)
async def all_messages(self, event: AstrMessageEvent):
    """接收所有消息"""

@filter.event_message_type(filter.EventMessageType.PRIVATE_MESSAGE)
async def private_messages(self, event: AstrMessageEvent):
    """仅接收私聊消息"""

@filter.event_message_type(filter.EventMessageType.GROUP_MESSAGE)
async def group_messages(self, event: AstrMessageEvent):
    """仅接收群聊消息"""
```

#### 平台过滤器
```python
@filter.platform_adapter_type(filter.PlatformAdapterType.AIOCQHTTP)
async def qq_handler(self, event: AstrMessageEvent):
    """仅处理QQ个人号消息"""

@filter.platform_adapter_type(
    filter.PlatformAdapterType.AIOCQHTTP |
    filter.PlatformAdapterType.QQOFFICIAL
)
async def qq_combined_handler(self, event: AstrMessageEvent):
    """处理多种QQ平台消息"""
```

#### 权限过滤器
```python
@filter.permission_type(filter.PermissionType.ADMIN)
async def admin_command(self, event: AstrMessageEvent):
    """仅管理员可使用"""
```

#### 组合过滤器
```python
@filter.command("admin_cmd")
@filter.permission_type(filter.PermissionType.ADMIN)
@filter.event_message_type(filter.EventMessageType.GROUP_MESSAGE)
async def admin_group_cmd(self, event: AstrMessageEvent):
    """组合多个过滤条件"""
```

#### 优先级设置（大于等于 v3.4.21）
```python
@filter.command("priority_cmd", priority=10)
async def high_priority_cmd(self, event: AstrMessageEvent):
    """高优先级指令，先于其他指令执行，默认优先级是 0"""
```

**多过滤器逻辑：** 支持同时使用多个过滤器，使用 `AND` 逻辑。只有所有过滤器都通过，才会执行函数。

### 事件钩子系统
**重要提示：事件钩子不支持与 @filter.command, @filter.command_group, @filter.event_message_type, @filter.platform_adapter_type, @filter.permission_type 一起使用**

#### 生命周期钩子（v3.4.34 后支持）
```python
@filter.on_astrbot_loaded()
async def on_bot_loaded(self):
    """Bot初始化完成时触发"""
    print("AstrBot 已完全加载")
```

#### LLM 交互钩子
```python
@filter.on_llm_request()
async def before_llm(self, event: AstrMessageEvent, req: ProviderRequest):
    """LLM请求前钩子，可以获取 ProviderRequest 对象并进行修改"""
    req.system_prompt += "\n请友好回复"
    # 这里不能使用 yield 来发送消息。如需发送，请直接使用 event.send() 方法

@filter.on_llm_response()
async def after_llm(self, event: AstrMessageEvent, resp: LLMResponse):
    """LLM请求完成后钩子，可以获取 LLMResponse 对象并进行修改"""
    print(f"LLM回复: {resp.completion_text}")
    # 这里不能使用 yield 来发送消息。如需发送，请直接使用 event.send() 方法
```

#### 消息处理钩子
```python
@filter.on_decorating_result()
async def decorate_message(self, event: AstrMessageEvent):
    """发送消息前装饰钩子，可以实现消息的装饰，比如转语音、转图片、加前缀等"""
    result = event.get_result()
    chain = result.chain
    print(chain)  # 打印消息链
    chain.append(Plain("!"))  # 在消息链的最后添加一个感叹号
    # 这里不能使用 yield 来发送消息。这个钩子只是用来装饰 event.get_result().chain 的

@filter.after_message_sent()
async def message_sent(self, event: AstrMessageEvent):
    """在发送消息给消息平台后触发"""
    print("消息已发送")
    # 这里不能使用 yield 来发送消息。如需发送，请直接使用 event.send() 方法
```

## 消息系统详解

### 消息链结构
AstrBot 使用 Nakuru 项目格式的消息链：

```python
import astrbot.api.message_components as Comp

# 消息链示例
message_chain = [
    Comp.Plain(text="Hello"),           # 文本消息
    Comp.At(qq="123456789"),          # @用户
    Comp.Image.fromURL("图片URL"),     # 网络图片
    Comp.Image.fromFileSystem("路径"), # 本地图片
    Comp.Face(id=21),                  # QQ表情
    Comp.Record(file="语音路径"),      # 语音消息
    Comp.Video.fromURL("视频URL"),     # 视频消息
    Comp.File(file="文件路径"),        # 文件消息
    Comp.Reply(message_id="回复消息ID"), # 回复消息
    Comp.Node(uin="QQ号", name="昵称", content=[...]) # 转发节点
]
```

### 支持的消息类型
```python
ComponentTypes = {
    "plain": Plain,        # 文本消息
    "text": Plain,         # 文本消息，同上
    "face": Face,          # QQ 表情
    "record": Record,      # 语音
    "video": Video,        # 视频
    "at": At,              # At 消息发送者
    "music": Music,        # 音乐
    "image": Image,        # 图片
    "reply": Reply,        # 回复消息
    "forward": Forward,    # 转发消息
    "node": Node,          # 转发消息中的节点
    "nodes": Nodes,        # Node 的列表，用于支持一个转发消息中的多个节点
    "poke": Poke,          # 戳一戳
}
```

#### EventMessageType 事件消息类型枚举
```python
from astrbot.api.event import filter

# EventMessageType 是 filter 模块内部的枚举
class EventMessageType(Enum):
    ALL = "all"                      # 接收所有消息类型
    PRIVATE_MESSAGE = "private"      # 仅私聊消息
    GROUP_MESSAGE = "group"          # 仅群聊消息

# 使用示例
@filter.event_message_type(filter.EventMessageType.GROUP_MESSAGE)
async def handle_group_message(self, event: AstrMessageEvent):
    # 仅处理群聊消息
    pass

# 注意：不需要单独导入 EventMessageType，它通过 filter 模块访问
```

#### PlatformAdapterType 平台适配器类型枚举
```python
# PlatformAdapterType 也是 filter 模块内部的枚举
class PlatformAdapterType(Enum):
    AIOCQHTTP = "aiocqhttp"          # QQ个人号
    QQOFFICIAL = "qqofficial"        # QQ官方接口
    GEWECHAT = "gewechat"            # 微信
    TELEGRAM = "telegram"            # Telegram
    ALL = "all"                      # 所有平台

# 使用示例（可组合使用）
@filter.platform_adapter_type(
    filter.PlatformAdapterType.AIOCQHTTP |
    filter.PlatformAdapterType.QQOFFICIAL
)
async def handle_qq_platforms(self, event: AstrMessageEvent):
    # 处理QQ相关平台
    pass

# 注意：同样无需单独导入，通过 filter.PlatformAdapterType 访问
```

#### PermissionType 权限类型枚举
```python
# PermissionType 同样是 filter 模块内部的枚举
class PermissionType(Enum):
    ADMIN = "admin"                  # 仅管理员
    MEMBER = "member"                # 所有用户（默认）

# 使用示例
@filter.permission_type(filter.PermissionType.ADMIN)
@filter.command("admin_only")
async def admin_command(self, event: AstrMessageEvent):
    # 仅管理员可用
    pass

# 注意：同样无需单独导入，通过 filter.PermissionType 访问
```

### 调试消息结构
**善于使用 debug 来了解消息结构：**
```python
@filter.event_message_type(filter.EventMessageType.ALL)
async def debug_message(self, event: AstrMessageEvent):
    print(event.message_obj.raw_message)    # 平台下发的原始消息
    print(event.message_obj.message)        # AstrBot 解析出来的消息链内容
```

### 消息发送方式

#### 被动回复（生成器模式）
```python
@filter.command("test")
async def test_reply(self, event: AstrMessageEvent):
    yield event.plain_result("文本回复")
    yield event.image_result("图片路径")
    yield event.chain_result([Comp.Plain("富文本")])
```

#### 主动发送（直接调用）
```python
@filter.command("active_send")
async def active_send(self, event: AstrMessageEvent):
    # 存储会话ID供后续使用
    umo = event.unified_msg_origin

    # 构建消息链
    from astrbot.api.event import MessageChain
    chain = MessageChain().message("Hello").file_image("图片路径")

    # 主动发送
    await self.context.send_message(umo, chain)
```

#### 直接发送（事件方法）
```python
@filter.command("direct_send")
async def direct_send(self, event: AstrMessageEvent):
    message_chain = [Comp.Plain("直接发送")]
    await event.send(message_chain)  # 不能使用yield
```

## 平台适配系统

### 支持的平台
| 平台 | At | Plain | Image | Record | Video | Reply | 主动消息 | 特殊功能 |
|------|----|-------|-------|--------|-------|-------|----------|----------|
| QQ个人号(aiocqhttp) | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | 支持所有类型 |
| Telegram | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | 基础功能完整 |
| QQ官方接口 | ❌ | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ | 功能受限 |
| 飞书 | ✅ | ✅ | ✅ | ❌ | ❌ | ✅ | ✅ | 部分功能 |
| 企业微信 | ❌ | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ | 功能受限 |
| 钉钉 | ❌ | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ | 仅支持HTTP图片 |

**平台特殊说明：**
- **QQ个人号(aiocqhttp)**: 支持所有消息类型，包括 `Poke`（戳一戳）、`Node(s)`(合并转发)
- **QQ官方接口、钉钉**: 在发送消息时平台强制带 `At`
- **钉钉**: 图片仅支持 http 链接的图片
- **主动消息**: 指的是机器人主动发送的消息
- **注意**: `send_message` 方法不支持 qq_official 平台！

### 平台特定功能

#### QQ个人号高级功能
```python
# 发送合并转发消息
@filter.command("forward")
async def send_forward(self, event: AstrMessageEvent):
    from astrbot.api.message_components import Node, Plain, Image
    node = Node(
        uin=905617992,
        name="用户名",
        content=[
            Plain("转发内容"),
            Image.fromFileSystem("图片路径")
        ]
    )
    yield event.chain_result([node])

# 发送QQ表情
@filter.command("face")
async def send_face(self, event: AstrMessageEvent):
    from astrbot.api.message_components import Face, Plain
    yield event.chain_result([Face(id=21), Plain("表情消息")])

# 发送视频
@filter.command("video")
async def send_video(self, event: AstrMessageEvent):
    from astrbot.api.message_components import Video
    video = Video.fromFileSystem("视频路径")
    yield event.chain_result([video])
```

#### 调用协议端API
##### QQ个人号(aiocqhttp) API调用
```python
@filter.command("delete_msg")
async def delete_message(self, event: AstrMessageEvent):
    if event.get_platform_name() == "aiocqhttp":
        from astrbot.core.platform.sources.aiocqhttp.aiocqhttp_message_event import AiocqhttpMessageEvent
        assert isinstance(event, AiocqhttpMessageEvent)
        client = event.bot
        payload = {"message_id": event.message_obj.message_id}
        result = await client.api.call_action('delete_msg', **payload)
        logger.info(f"删除消息结果: {result}")

@filter.command("send_forward")
async def send_forward_message(self, event: AstrMessageEvent):
    """发送合并转发消息"""
    if event.get_platform_name() == "aiocqhttp":
        from astrbot.core.platform.sources.aiocqhttp.aiocqhttp_message_event import AiocqhttpMessageEvent
        client = event.bot

        # 构建转发消息
        forward_payload = {
            "messages": [
                {
                    "type": "node",
                    "data": {
                        "name": "用户1",
                        "uin": "123456789",
                        "content": [{"type": "text", "data": {"text": "转发消息1"}}]
                    }
                },
                {
                    "type": "node",
                    "data": {
                        "name": "用户2",
                        "uin": "987654321",
                        "content": [{"type": "text", "data": {"text": "转发消息2"}}]
                    }
                }
            ]
        }

        result = await client.api.call_action('send_forward_msg', **forward_payload)
        logger.info(f"转发消息结果: {result}")

@filter.command("get_group_info")
async def get_group_info(self, event: AstrMessageEvent, group_id: str = None):
    """获取群信息"""
    if event.get_platform_name() == "aiocqhttp":
        from astrbot.core.platform.sources.aiocqhttp.aiocqhttp_message_event import AiocqhttpMessageEvent
        client = event.bot

        if not group_id:
            group_id = event.get_group_id()

        if group_id:
            payload = {"group_id": int(group_id)}
            result = await client.api.call_action('get_group_info', **payload)
            yield event.plain_result(f"群信息: {result}")
```

##### 获取平台适配器实例
```python
@filter.command("platform_info")
async def get_platform_info(self, event: AstrMessageEvent):
    """获取当前平台适配器信息"""
    from astrbot.api.platform import AiocqhttpAdapter

    # 获取指定平台适配器
    platform = self.context.get_platform("aiocqhttp")
    if platform:
        yield event.plain_result(f"平台适配器: {type(platform).__name__}")

    # 获取事件对应的平台适配器
    event_platform = event.get_platform_name()
    yield event.plain_result(f"事件来源平台: {event_platform}")
```

##### 支持的API文档链接
- **Napcat API文档**: https://napcat.apifox.cn/
- **Lagrange API文档**: https://lagrange-onebot.apifox.cn/
- **OneBot v11标准**: https://github.com/botuniverse/onebot-11

**注意事项：**
1. 调用平台API前必须检查平台类型 `event.get_platform_name()`
2. 部分API仅在特定平台可用
3. 需要处理API调用失败的情况
4. 某些操作需要相应的权限（如管理员权限）

## 配置管理系统

### 配置模式定义
创建 `_conf_schema.json` 文件定义配置结构：

```json
{
  "基础配置项": {
    "type": "string|int|float|bool|object|list|text",
    "description": "配置项描述",
    "hint": "提示信息",
    "default": "默认值",
    "obvious_hint": true,
    "invisible": false,
    "options": ["选项1", "选项2"],
    "editor_mode": true,
    "editor_language": "json",
    "editor_theme": "vs-dark",
    "_special": "select_provider|select_persona|select_knowledgebase"
  },
  "嵌套配置": {
    "type": "object",
    "description": "嵌套配置示例",
    "items": {
      "子配置项": {
        "type": "string",
        "description": "子配置项描述"
      }
    }
  }
}
```

### 配置类型说明
- `string` - 字符串输入框
- `text` - 大文本区域（可拖拽调整大小）
- `int/float` - 数字输入框
- `bool` - 布尔开关
- `object` - 对象配置（支持嵌套）
- `list` - 列表配置
- `options` - 下拉选择框
- `editor_mode` - 代码编辑器模式（需要 AstrBot >= v3.5.10）
- `editor_language` - 代码编辑器的代码语言，默认为 `json`
- `editor_theme` - 代码编辑器的主题，可选值有 `vs-light`（默认）， `vs-dark`
- `_special` - 特殊功能（仅 v4.0.0 之后可用），用于调用 AstrBot 提供的可视化功能：

**_special 支持的值：**
- `select_provider` - 选取文本生成提供商
- `select_provider_tts` - 选取TTS提供商
- `select_provider_stt` - 选取STT提供商
- `select_persona` - 选取人格设定
- `select_knowledgebase` - 选取知识库

### 配置使用方式
```python
@register("config_demo", "作者", "配置示例插件", "1.0.0")
class ConfigPlugin(Star):
    def __init__(self, context: Context, config: AstrBotConfig):  # AstrBotConfig 继承自 Dict，拥有字典的所有方法
        super().__init__(context)
        self.config = config

        # 读取配置
        api_key = self.config.get("api_key", "")
        enable_feature = self.config.get("enable_feature", False)

        # 支持直接保存配置
        # self.config.save_config()

    async def initialize(self):
        """可选择实现异步的插件初始化方法，当实例化该插件类之后会自动调用该方法"""
        pass
```

### 配置版本管理
**重要规则：**
- AstrBot 会递归检查 Schema 的配置项
- 如果发现配置文件中缺失了某个配置项，会自动添加默认值
- **AstrBot 不会删除配置文件中多余的配置项**，即使这个配置项在新的 Schema 中不存在

**配置文件位置：**
- Schema: `_conf_schema.json`（插件目录下）
- 实体配置: `data/config/<plugin_name>_config.json`（框架自动生成）

### 会话级配置
```python
# 获取会话特定配置
umo = event.unified_msg_origin
session_config = self.context.get_config(umo=umo)

# 获取全局配置
global_config = self.context.get_config()
```

## AI集成系统

### LLM提供商调用

#### 获取提供商
```python
# 获取当前使用的提供商
provider = self.context.get_using_provider(umo=event.unified_msg_origin)

# 根据ID获取提供商
provider = self.context.get_provider_by_id("provider_id")

# 获取所有提供商
providers = self.context.get_all_providers()
```

#### 文本生成调用
```python
@filter.command("chat")
async def chat_with_llm(self, event: AstrMessageEvent, prompt: str):
    provider = self.context.get_using_provider(umo=event.unified_msg_origin)
    if provider:
        response = await provider.text_chat(
            prompt=prompt,
            context=[
                {"role": "user", "content": "历史消息1"},
                {"role": "assistant", "content": "历史回复1"}
            ],
            system_prompt="你是一个有用的助手",
            image_urls=["图片URL1", "图片URL2"],
            model="gpt-3.5-turbo",
            func_tool=tool_set
        )
        yield event.plain_result(response.completion_text)
```

### 函数工具系统

#### 装饰器方式注册
```python
@filter.llm_tool(name="get_weather")
async def get_weather_tool(self, event: AstrMessageEvent, location: str) -> MessageEventResult:
    '''获取天气信息。

    Args:
        location(string): 要查询天气的地点
    '''
    weather_info = await self.fetch_weather(location)
    yield event.plain_result(f"{location}的天气: {weather_info}")
```

#### 类方式定义工具
```python
from astrbot.api import ToolSet, FunctionTool
from dataclasses import dataclass, field

@dataclass
class SearchTool(FunctionTool):
    name: str = "search_web"
    description: str = "在网络上搜索信息"
    parameters: dict = field(default_factory=lambda: {
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": "搜索关键词"
            }
        },
        "required": ["query"]
    })

    async def run(self, event: AstrMessageEvent, query: str):
        # 实现搜索逻辑
        results = await self.search(query)
        return results

# 工具集使用
tool = SearchTool()
tool_set = ToolSet([tool])
```

### 对话管理系统

#### 获取对话信息
```python
from astrbot.core.conversation_mgr import Conversation

# 获取当前对话ID
uid = event.unified_msg_origin
conv_mgr = self.context.conversation_manager
curr_cid = await conv_mgr.get_curr_conversation_id(uid)

# 获取对话对象
conversation = await conv_mgr.get_conversation(uid, curr_cid)

# 对话操作
new_cid = await conv_mgr.new_conversation(
    unified_msg_origin=uid,
    title="新对话标题",
    persona_id="persona_id"
)

await conv_mgr.switch_conversation(uid, "conversation_id")
await conv_mgr.delete_conversation(uid, "conversation_id")
await conv_mgr.update_conversation(uid, "conversation_id", history=new_history)
```

#### 人格管理系统
```python
# 获取人格管理器
persona_mgr = self.context.persona_manager

# 获取人格
persona = persona_mgr.get_persona("persona_id")

# 获取所有人格
all_personas = persona_mgr.get_all_personas()

# 创建人格
new_persona = persona_mgr.create_persona(
    persona_id="new_persona",
    system_prompt="你是一个友善的助手",
    begin_dialogs=["你好", "你好！有什么可以帮你的吗？"],
    tools=["tool1", "tool2"]
)

# 更新人格
updated_persona = persona_mgr.update_persona(
    persona_id="persona_id",
    system_prompt="新的系统提示词"
)

# 删除人格
persona_mgr.delete_persona("persona_id")
```

## 会话控制系统

### 基础会话控制
```python
from astrbot.core.utils.session_waiter import session_waiter, SessionController
import astrbot.api.message_components as Comp

@filter.command("成语接龙")
async def idiom_game(self, event: AstrMessageEvent):
    yield event.plain_result("请发送一个成语~")

    @session_waiter(timeout=60, record_history_chains=False)
    async def idiom_waiter(controller: SessionController, event: AstrMessageEvent):
        idiom = event.message_str

        if idiom == "退出":
            await event.send(event.plain_result("已退出成语接龙~"))
            controller.stop()
            return

        if len(idiom) != 4:
            await event.send(event.plain_result("成语必须是四个字的呢~"))
            return

        # 游戏逻辑
        next_idiom = self.get_next_idiom(idiom)
        message_result = event.make_result()
        message_result.chain = [Comp.Plain(next_idiom)]
        await event.send(message_result)

        controller.keep(timeout=60, reset_timeout=True)

    try:
        await idiom_waiter(event)
    except TimeoutError:
        yield event.plain_result("你超时了！")
    except Exception as e:
        yield event.plain_result(f"发生错误: {str(e)}")
    finally:
        event.stop_event()
```

### 自定义会话过滤器
```python
from astrbot.core.utils.session_waiter import SessionFilter

class GroupSessionFilter(SessionFilter):
    def filter(self, event: AstrMessageEvent) -> str:
        # 将整个群作为一个会话
        return event.get_group_id() if event.get_group_id() else event.unified_msg_origin

# 使用自定义过滤器
await idiom_waiter(event, session_filter=GroupSessionFilter())
```

## 文转图系统

### 基础文转图
```python
@filter.command("text2img")
async def text_to_image(self, event: AstrMessageEvent, text: str):
    # 获取图片URL
    image_url = await self.text_to_image(text)

    # 或获取本地路径
    # image_path = await self.text_to_image(text, return_url=False)

    yield event.image_result(image_url)
```

### HTML模板渲染
```python
@filter.command("custom_img")
async def custom_image(self, event: AstrMessageEvent):
    template = '''
    <div style="font-size: 32px; padding: 20px; background: linear-gradient(45deg, #ff6b6b, #4ecdc4);">
        <h1 style="color: white; text-align: center;">自定义标题</h1>
        <p style="color: #333;">{{ content }}</p>
        <ul>
        {% for item in items %}
            <li>{{ item }}</li>
        {% endfor %}
        </ul>
    </div>
    '''

    # 渲染选项
    options = {
        "type": "png",
        "omit_background": False,
        "full_page": True,
        "quality": 90
    }

    url = await self.html_render(
        template,
        {
            "content": "这是渲染的内容",
            "items": ["项目1", "项目2", "项目3"]
        },
        options=options
    )

    yield event.image_result(url)
```

## 异步任务系统

### 后台任务创建
```python
import asyncio
import threading

@register("async_plugin", "作者", "异步任务示例", "1.0.0")
class AsyncTaskPlugin(Star):
    def __init__(self, context: Context):
        super().__init__(context)

        # 创建异步任务
        asyncio.create_task(self.background_task())

        # 创建线程任务（适用于阻塞操作）
        threading.Thread(target=self.blocking_task, daemon=True).start()

    async def background_task(self):
        """后台异步任务"""
        while True:
            try:
                # 定时执行的逻辑
                await self.periodic_check()
                await asyncio.sleep(60)  # 每分钟执行一次
            except Exception as e:
                logger.error(f"后台任务错误: {e}")
                await asyncio.sleep(10)

    def blocking_task(self):
        """阻塞任务（在线程中运行）"""
        import time
        while True:
            try:
                # 耗时的阻塞操作
                time.sleep(5)
                logger.info("阻塞任务执行完成")
            except Exception as e:
                logger.error(f"阻塞任务错误: {e}")

    async def periodic_check(self):
        """定时检查逻辑"""
        logger.info("执行定时检查")
        # 实现具体的检查逻辑
```

## 当前项目配置

### 插件元数据
- **插件名称**: rumor_stopper
- **插件版本**: v0.1
- **作者**: faithleysath
- **仓库地址**: https://github.com/faithleysath/astrbot_plugin_rumor_stopper
- **功能描述**: 用于识别和阻止谣言的插件

## 语言和编码规范
- **开发语言**：简体中文注释，英文变量名
- **编码规范**：严格遵循 PEP 8 Python 代码风格
- **文档标准**：所有公共接口提供完整的中文文档
- **日志规范**：使用框架提供的 logger 接口记录日志