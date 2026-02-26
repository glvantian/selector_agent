from google.adk.agents import BaseAgent
from google.adk.agents.invocation_context import InvocationContext
from google.adk.events import Event, EventActions
from google.adk.tools import FunctionTool, BaseTool
from google.genai import types
from typing import AsyncGenerator, List

# 工具函数
def parse_requirement(query: str) -> dict:
    """解析用户需求，提取关键参数"""
    print(f"--- 工具被调用: 解析需求 '{query}' ---")
    result = {
        "voltage": "5V" if "5V" in query else "未知",
        "package": "SOT-223" if "SOT" in query else "未知",
        "current": "1A" if "电流" in query else "未知",
        "original_query": query
    }
    return result

def recommend_part(requirements: dict) -> dict:
    """根据需求推荐元器件（本地模式，直接返回格式化文本）"""
    print(f"--- 工具被调用: 根据需求 '{requirements}' 推荐元器件 ---")

    parts_db = [
        {"name": "AMS1117", "voltage": "5V", "current": "1A", "package": "SOT-223", "price": 0.28},
        {"name": "LM7805", "voltage": "5V", "current": "1.5A", "package": "TO-220", "price": 0.35},
        {"name": "XC6206", "voltage": "5V", "current": "0.5A", "package": "SOT-23", "price": 0.15},
    ]

    matches = [part for part in parts_db if requirements.get("voltage") in part["voltage"]]

    if matches:
        reply = "根据您的需求，我推荐以下器件：\n"
        for part in matches[:2]:
            reply += f"- {part['name']} ({part['voltage']}/{part['current']}, {part['package']}封装, ${part['price']})\n"
        reply += "如需更详细的信息或对比，请告诉我。"
        return {"status": "success", "recommendations": matches[:2], "reply": reply}
    else:
        return {"status": "error", "message": "未找到完全匹配的器件，请调整需求。"}

class SimpleHardwareAgent(BaseAgent):
    """一个简单的硬件选型助手，不调用任何模型"""
    
    tools: List[BaseTool] = [
        FunctionTool(func=parse_requirement),
        FunctionTool(func=recommend_part)
    ]
    
    def __init__(self, name: str = "hardware_selector"):
        super().__init__(name=name)
    
    async def run_async(
        self, ctx: InvocationContext  # ← 正确缩进：4个空格
    ) -> AsyncGenerator[Event, None]:  # ← 正确缩进：4个空格
        # 获取用户输入  # ← 再缩进4个空格（共8个）
        user_query = ""
        if ctx.session and ctx.session.events:
            for event in reversed(ctx.session.events):
                if event.author == "user" and event.content and event.content.parts:
                    for part in event.content.parts:
                        if part.text:
                            user_query = part.text
                            break
                if user_query:
                    break
        
        if not user_query:
            return
        
        print(f"处理用户查询: {user_query}")
        
        # 直接调用函数
        requirements = parse_requirement(user_query)
        result = recommend_part(requirements)
        
        # 提取回复
        reply_text = result.get("reply", result.get("message", "无法处理您的请求"))
        
        # 创建事件
        event = Event(
            author=self.name,
            content=types.Content(
                parts=[types.Part(text=reply_text)]
            ),
            actions=EventActions(state_delta={})
        )
        
        yield event

# 创建实例
root_agent = SimpleHardwareAgent(name="hardware_selector")
__all__ = ['root_agent']