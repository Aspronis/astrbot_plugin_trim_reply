from astrbot.api.event import filter, AstrMessageEvent
from astrbot.api.star import Context, Star, register
import logging

logger = logging.getLogger("astrbot")

@register("trim_reply", "Owner", "自动裁切大模型回复末尾烦人的空行与换行符", "1.0.0")
class TrimReplyPlugin(Star):
    def __init__(self, context: Context):
        super().__init__(context)

    @filter.on_decorating_result()
    async def on_decorating_result(self, event: AstrMessageEvent):
        """
        在消息经过所有处理、即将打包发送给 QQ 前强行拦截
        """
        result = event.get_result()
        
        # 如果根本没有返回结果，或者消息链为空，直接跳过
        if not result or not result.chain:
            return

        # 倒序遍历消息组件（防止有些时候最后放了图片或者语音，我们要找最后一个文本）
        for comp in reversed(result.chain):
            # 只要组件有 text 属性（比如纯文本 Plain 组件），就对其执行右侧裁切
            if hasattr(comp, 'text') and isinstance(comp.text, str):
                orig_text = comp.text
                trimmed_text = orig_text.rstrip() # 核心：强行切掉右侧所有的空格、换行(\n)、回车(\r)
                
                if orig_text != trimmed_text:
                    comp.text = trimmed_text
                    logger.info("[修剪插件] 已成功为您切掉句尾的多余空行！")
                
                # 裁切完最后一个文本组件后，直接收工，不需要再往前找了
                break
