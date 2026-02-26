from google.adk.models import BaseLlm
from google.adk.models.llm_request import LlmRequest
from google.adk.models.llm_response import LlmResponse
from typing import AsyncIterator

class MockGeminiModel(BaseLlm):
    """一个完全本地的模拟模型，不进行任何API调用。"""
    
    def __init__(self, model_name: str = "mock-gemini-model"):
        self._model_name = model_name
        # 添加 model 属性，ADK 框架可能会访问它
        self.model = model_name

    @property
    def model_name(self) -> str:
        return self._model_name

    async def generate_content_async(
        self, llm_request: LlmRequest, stream: bool = False
    ) -> AsyncIterator[LlmResponse]:
        """模拟生成内容。"""
        # 可以打印调试信息，看看框架传入了什么
        print(f"--- Mock模型被调用，请求: {llm_request} ---")
        
        # 返回一个空响应
        yield LlmResponse(
            content="",  # 空内容，因为我们的回答将由工具直接提供
            turn_complete=True,
        )