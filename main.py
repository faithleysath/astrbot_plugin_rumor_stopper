from astrbot.api.event import filter, AstrMessageEvent, MessageEventResult
from astrbot.api.star import Context, Star, register
from astrbot.api import logger
import json

@register("rumor_stopper", "faithleysath", "用于识别和阻止谣言的插件", "0.1")
class MyPlugin(Star):
    def __init__(self, context: Context):
        super().__init__(context)

    async def initialize(self):
        """可选择实现异步的插件初始化方法，当实例化该插件类之后会自动调用该方法。"""
    
    # 注册指令的装饰器。指令名为 helloworld。注册成功后，发送 `/helloworld` 就会触发这个指令，并回复 `你好, {user_name}!`
    @filter.command("helloworld")
    async def helloworld(self, event: AstrMessageEvent):
        """这是一个 hello world 指令""" # 这是 handler 的描述，将会被解析方便用户了解插件内容。建议填写。
        user_name = event.get_sender_name()
        message_str = event.message_str # 用户发的纯文本消息字符串
        message_chain = event.get_messages() # 用户所发的消息的消息链 # from astrbot.api.message_components import *
        logger.info(message_chain)
        yield event.plain_result(f"Hello, {user_name}, 你发了 {message_str}!") # 发送一条纯文本消息

    @filter.event_message_type(filter.EventMessageType.ALL)
    async def debug_message(self, event: AstrMessageEvent):
        """调试所有消息的原始格式和解析格式"""
        try:
            # 获取消息基本信息
            platform_name = event.get_platform_name()
            message_type = event.get_message_type()
            sender_id = event.get_sender_id()
            sender_name = event.get_sender_name()
            group_id = event.get_group_id()
            session_id = event.get_session_id()
            is_wake = event.is_wake_up()
            is_admin = event.is_admin()

            # 获取消息内容
            message_str = event.get_message_str()
            message_outline = event.get_message_outline()
            message_chain = event.get_messages()

            # 构建调试信息
            debug_info = "🔍 **消息调试信息**\n\n"
            debug_info += "**基础信息:**\n"
            debug_info += f"• 平台: {platform_name}\n"
            debug_info += f"• 消息类型: {message_type.value if message_type else 'unknown'}\n"
            debug_info += f"• 发送者: {sender_name}({sender_id})\n"
            debug_info += f"• 群组ID: {group_id if group_id else '私聊'}\n"
            debug_info += f"• 会话ID: {session_id}\n"
            debug_info += f"• 是否唤醒: {is_wake}\n"
            debug_info += f"• 是否管理员: {is_admin}\n\n"

            debug_info += "**消息内容:**\n"
            debug_info += f"• 纯文本: `{message_str}`\n"
            debug_info += f"• 消息概要: `{message_outline}`\n\n"

            debug_info += "**消息链结构:**\n"
            debug_info += "```json\n"
            try:
                # 将消息链转换为可序列化的格式
                chain_data = []
                for comp in message_chain:
                    comp_dict = {
                        "type": type(comp).__name__,
                        "data": vars(comp) if hasattr(comp, '__dict__') else str(comp)
                    }
                    chain_data.append(comp_dict)
                debug_info += json.dumps(chain_data, ensure_ascii=False, indent=2)
            except Exception as e:
                debug_info += f"序列化失败: {str(e)}\n"
            debug_info += "\n```\n\n"

            debug_info += "**原始消息对象:**\n"
            debug_info += "```json\n"
            try:
                # 安全地序列化原始消息对象
                raw_dict = {
                    "type": type(event.message_obj.raw_message).__name__,
                    "data": str(event.message_obj.raw_message)
                }
                debug_info += json.dumps(raw_dict, ensure_ascii=False, indent=2, default=str)
            except Exception as e:
                debug_info += f"序列化失败: {str(e)}\n"
            debug_info += "\n```"

            # 发送调试信息
            yield event.plain_result(debug_info)

            # 同时记录到日志
            logger.info(f"调试消息 - 平台: {platform_name}, 发送者: {sender_name}({sender_id}), 内容: {message_str}")

        except Exception as e:
            error_msg = f"❌ 调试过程中发生错误: {str(e)}"
            logger.error(error_msg)
            yield event.plain_result(error_msg)

    async def terminate(self):
        """可选择实现异步的插件销毁方法，当插件被卸载/停用时会调用。"""
