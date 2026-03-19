from abc import ABC, abstractmethod
from typing import List, Dict, Union, Generator, AsyncGenerator, Any, Optional
from pydantic import BaseModel, Field
from aworld.config import ModelConfig

# 假设 Context 存在于 aworld.core.context.base
from aworld.core.context.base import Context


class ModelResponse(BaseModel):
    """统一模型响应对象"""
    content: str = Field(default="", description="模型返回的文本内容")
    usage: Dict[str, int] = Field(default_factory=dict, description="token 使用情况")
    finish_reason: str = Field(default="stop", description="模型完成原因")
    model_name: str = Field(default="", description="模型名称")
    raw_response: Dict[str, Any] = Field(default_factory=dict, description="原始模型响应")
    error_message: str = Field(default="", description="错误信息")
    error_code: int = Field(default=0, description="错误码")
    tool_calls: Optional[List[Dict[str, Any]]] = Field(default_factory=list, description="工具调用列表")


class LLMProviderBase(ABC):
    """LLM 提供商抽象基类"""

    def __init__(self, conf: 'ModelConfig' = None, **kwargs):
        self.model_name = kwargs.get("model_name", conf.llm_model_name if conf else "default-model")
        self.api_key = kwargs.get("api_key", conf.llm_api_key if conf else None)
        self.base_url = kwargs.get("base_url", conf.llm_base_url if conf else None)
        self.temperature = kwargs.get("temperature", conf.llm_temperature if conf else 0.0)

    @abstractmethod
    async def acompletion(self, messages: List[Dict[str, str]], **kwargs) -> ModelResponse:
        """异步调用模型生成响应"""
        pass

    async def astream_completion(self, messages: List[Dict[str, str]], **kwargs) -> AsyncGenerator[ModelResponse, None]:
        """异步调用模型生成流式响应"""
        raise NotImplementedError("Streaming not implemented for this provider.")

    def completion(self, messages: List[Dict[str, str]], **kwargs) -> ModelResponse:
        """同步调用模型生成响应"""
        raise NotImplementedError("Sync completion not implemented for this provider.")

    def stream_completion(self, messages: List[Dict[str, str]], **kwargs) -> Generator[ModelResponse, None, None]:
        """同步调用模型生成流式响应"""
        raise NotImplementedError("Sync streaming completion not implemented for this provider.")

    def speech_to_text(self, audio_file: str, language: str = None, prompt: str = None, **kwargs) -> ModelResponse:
        """语音转文本"""
        raise NotImplementedError("Speech to text not implemented for this provider.")

    async def aspeech_to_text(self, audio_file: str, language: str = None, prompt: str = None, **kwargs) -> ModelResponse:
        """异步语音转文本"""
        raise NotImplementedError("Async speech to text not implemented for this provider.")

    def apply_chat_template(self, messages: List[Dict[str, str]]) -> List[int]:
        """应用聊天模板"""
        raise NotImplementedError("Apply chat template not implemented for this provider.")

