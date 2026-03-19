from aworld.models.core_model_defs import LLMProviderBase, ModelResponse
from aworld.config import ModelConfig
from typing import List, Dict, Union, AsyncGenerator, Any
from aworld.logs.util import logger

# 导入 Google Gemini SDK
# pip install google-generativeai
import google.generativeai as genai

class GeminiProvider(LLMProviderBase):
    def __init__(self, conf: ModelConfig = None, **kwargs):
        super().__init__(conf=conf, **kwargs)
        self.model_name = kwargs.get("model_name", conf.llm_model_name if conf else "gemini-pro")
        self.api_key = kwargs.get("api_key", conf.llm_api_key if conf else None)
        self.base_url = kwargs.get("base_url", conf.llm_base_url if conf else None)
        self.temperature = kwargs.get("temperature", conf.llm_temperature if conf else 0.7)

        if not self.api_key:
            raise ValueError("Gemini API key is not provided.")

        genai.configure(api_key=self.api_key)
        self.client = genai.GenerativeModel(self.model_name)

    async def acompletion(self, messages: List[Dict[str, str]], **kwargs) -> ModelResponse:
        try:
            # 将 AWorld 消息格式转换为 Gemini 消息格式
            gemini_messages = []
            for msg in messages:
                if msg["role"] == "system":
                    # Gemini 没有明确的系统消息角色，通常会将其合并到第一个用户消息中，或作为上下文
                    # 这里简化处理，直接作为用户消息的一部分
                    gemini_messages.append({"role": "user", "parts": [msg["content"]]})
                elif msg["role"] == "user":
                    gemini_messages.append({"role": "user", "parts": [msg["content"]]})
                elif msg["role"] == "assistant":
                    gemini_messages.append({"role": "model", "parts": [msg["content"]]})

            # 如果第一条消息是系统消息，Gemini 可能会要求第一条是用户消息，这里做简单处理
            if gemini_messages and gemini_messages[0]["role"] == "model":
                gemini_messages.insert(0, {"role": "user", "parts": ["Hello!"]})

            response = await self.client.generate_content_async(
                gemini_messages,
                generation_config=genai.GenerationConfig(
                    temperature=kwargs.get("temperature", self.temperature),
                    max_output_tokens=kwargs.get("max_tokens"),
                )
            )
            return ModelResponse(
                content=response.text,
                finish_reason="stop", # Gemini response may have different finish reasons
                model_name=self.model_name
            )
        except Exception as e:
            logger.error(f"Error calling Gemini API: {e}")
            raise

    async def astream_completion(self, messages: List[Dict[str, str]], **kwargs) -> AsyncGenerator[ModelResponse, None]:
        try:
            gemini_messages = []
            for msg in messages:
                if msg["role"] == "system":
                    gemini_messages.append({"role": "user", "parts": [msg["content"]]})
                elif msg["role"] == "user":
                    gemini_messages.append({"role": "user", "parts": [msg["content"]]})
            
            if gemini_messages and gemini_messages[0]["role"] == "model":
                gemini_messages.insert(0, {"role": "user", "parts": ["Hello!"]})

            response_stream = await self.client.generate_content_async(
                gemini_messages,
                generation_config=genai.GenerationConfig(
                    temperature=kwargs.get("temperature", self.temperature),
                    max_output_tokens=kwargs.get("max_tokens"),
                ),
                stream=True
            )
            async for chunk in response_stream:
                if chunk.text:
                    yield ModelResponse(
                        content=chunk.text,
                        finish_reason="stop",
                        model_name=self.model_name
                    )
        except Exception as e:
            logger.error(f"Error streaming from Gemini API: {e}")
            raise
