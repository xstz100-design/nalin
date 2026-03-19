# coding: utf-8
# Copyright (c) 2025 inclusionAI.
import abc
from collections import Counter
from typing import (
    Any,
    List,
    Dict,
    Generator,
    AsyncGenerator,
    Optional,
)

from aworld.models.model_response import ModelResponse
from aworld.core.context.base import Context
from aworld.logs.util import logger


class LLMProviderBase(abc.ABC):
    """Base class for large language model providers, defines unified interface."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        model_name: Optional[str] = None,
        sync_enabled: Optional[bool] = None,
        async_enabled: Optional[bool] = None,
        **kwargs: Any,
    ) -> None:
        """Initialize provider with enhanced type checking.

        Args:
            api_key: API key.
            base_url: Service URL.
            model_name: Model name.
            sync_enabled: Enable sync provider.
            async_enabled: Enable async provider.
            **kwargs: Other parameters.
            
        Raises:
            TypeError: If parameters are of wrong type.
        """
        # Type validation
        if api_key is not None and not isinstance(api_key, str):
            raise TypeError(f"api_key must be string or None, got {type(api_key).__name__}")
        if base_url is not None and not isinstance(base_url, str):
            raise TypeError(f"base_url must be string or None, got {type(base_url).__name__}")
        if model_name is not None and not isinstance(model_name, str):
            raise TypeError(f"model_name must be string or None, got {type(model_name).__name__}")
        if sync_enabled is not None and not isinstance(sync_enabled, bool):
            raise TypeError(f"sync_enabled must be bool or None, got {type(sync_enabled).__name__}")
        if async_enabled is not None and not isinstance(async_enabled, bool):
            raise TypeError(f"async_enabled must be bool or None, got {type(async_enabled).__name__}")
        
        self.api_key = api_key
        self.base_url = base_url
        self.model_name = model_name
        self.kwargs = kwargs
        
        # Determine whether to initialize sync and async providers
        self.need_sync = sync_enabled if sync_enabled is not None else async_enabled is not True
        self.need_async = async_enabled if async_enabled is not None else sync_enabled is not True

        # Initialize providers based on flags with exception handling
        try:
            self.provider = self._init_provider() if self.need_sync else None
        except Exception as e:
            logger.error(f"Failed to initialize sync provider: {str(e)}")
            self.provider = None
            
        try:
            self.async_provider = self._init_async_provider() if self.need_async else None
        except Exception as e:
            logger.error(f"Failed to initialize async provider: {str(e)}")
            self.async_provider = None
            
        self.stream_tool_buffer: List[Any] = []

    @abc.abstractmethod
    def _init_provider(self) -> Any:
        """Initialize specific provider instance, to be implemented by subclasses.
        
        Returns:
            Provider instance.
            
        Raises:
            NotImplementedError: Must be implemented by subclass.
        """

    def _init_async_provider(self) -> Optional[Any]:
        """Initialize async provider instance. Optional for subclasses that don't need async support.
        Only called if async provider is needed.

        Returns:
            Async provider instance or None.
        """
        return None

    @classmethod
    def supported_models(cls) -> List[str]:
        """Get list of supported models.
        
        Returns:
            List of supported model names.
        """
        return []

    def preprocess_messages(self, messages: List[Dict[str, str]]) -> Any:
        """Preprocess messages, convert OpenAI format messages to specific provider required format.

        Args:
            messages: OpenAI format message list [{"role": "system", "content": "..."}, ...].

        Returns:
            Converted messages, format determined by specific provider.
            
        Raises:
            TypeError: If messages is not a list of dicts.
        """
        if not isinstance(messages, list):
            raise TypeError(f"messages must be list, got {type(messages).__name__}")
        if messages and not all(isinstance(m, dict) for m in messages):
            raise TypeError("All messages must be dictionaries")
        return messages

    @abc.abstractmethod
    def postprocess_response(self, response: Any) -> ModelResponse:
        """Post-process response, convert provider response to unified ModelResponse.

        Args:
            response: Original response from provider.

        Returns:
            ModelResponse: Unified format response object.

        Raises:
            Exception: When LLM response error occurs.
        """

    def postprocess_stream_response(self, chunk: Any) -> ModelResponse:
        """Post-process streaming response chunk, convert provider chunk to unified ModelResponse.

        Args:
            chunk: Original response chunk from provider.

        Returns:
            ModelResponse: Unified format response object for the chunk.

        Raises:
            Exception: When LLM response error occurs.
        """

    async def acompletion(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.0,
        max_tokens: Optional[int] = None,
        stop: Optional[List[str]] = None,
        context: Optional[Context] = None,
        **kwargs: Any,
    ) -> ModelResponse:
        """Asynchronously call model to generate response with enhanced error handling.

        Args:
            messages: Message list, format is [{"role": "system", "content": "..."}, ...].
            temperature: Temperature parameter (0.0-1.0).
            max_tokens: Maximum number of tokens to generate.
            stop: List of stop sequences.
            context: runtime context.
            **kwargs: Other parameters.

        Returns:
            ModelResponse: Unified model response object.

        Raises:
            RuntimeError: When async provider is not initialized.
            TypeError: If parameters are of wrong type.
        """
        # Type validation
        if not isinstance(messages, list):
            raise TypeError(f"messages must be list, got {type(messages).__name__}")
        if not isinstance(temperature, (int, float)):
            raise TypeError(f"temperature must be float, got {type(temperature).__name__}")
        if max_tokens is not None and not isinstance(max_tokens, int):
            raise TypeError(f"max_tokens must be int or None, got {type(max_tokens).__name__}")
            
        if not self.async_provider:
            raise RuntimeError(
                "Async provider not initialized. Make sure 'async_enabled' parameter is set to True in initialization."
            )

    @abc.abstractmethod
    def completion(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.0,
        max_tokens: Optional[int] = None,
        stop: Optional[List[str]] = None,
        context: Optional[Context] = None,
        **kwargs: Any,
    ) -> ModelResponse:
        """Synchronously call model to generate response with enhanced error handling.

        Args:
            messages: Message list, format is [{"role": "system", "content": "..."}, ...].
            temperature: Temperature parameter (0.0-1.0).
            max_tokens: Maximum number of tokens to generate.
            stop: List of stop sequences.
            context: runtime context.
            **kwargs: Other parameters.

        Returns:
            ModelResponse: Unified model response object.

        Raises:
            RuntimeError: When sync provider is not initialized.
            TypeError: If parameters are of wrong type.
        """

    def stream_completion(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.0,
        max_tokens: Optional[int] = None,
        stop: Optional[List[str]] = None,
        context: Optional[Context] = None,
        **kwargs: Any,
    ) -> Generator[ModelResponse, None, None]:
        """Synchronously call model to generate streaming response.

        Args:
            messages: Message list, format is [{"role": "system", "content": "..."}, ...].
            temperature: Temperature parameter (0.0-1.0).
            max_tokens: Maximum number of tokens to generate.
            stop: List of stop sequences.
            context: runtime context.
            **kwargs: Other parameters.

        Returns:
            Generator yielding ModelResponse chunks.

        Raises:
            RuntimeError: When sync provider is not initialized.
            TypeError: If parameters are of wrong type.
        """

    async def astream_completion(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.0,
        max_tokens: Optional[int] = None,
        stop: Optional[List[str]] = None,
        context: Optional[Context] = None,
        **kwargs: Any,
    ) -> AsyncGenerator[ModelResponse, None]:
        """Asynchronously call model to generate streaming response.

        Args:
            messages: Message list, format is [{"role": "system", "content": "..."}, ...].
            temperature: Temperature parameter (0.0-1.0).
            max_tokens: Maximum number of tokens to generate.
            stop: List of stop sequences.
            context: runtime context.
            **kwargs: Other parameters.

        Returns:
            AsyncGenerator yielding ModelResponse chunks.

        Raises:
            RuntimeError: When async provider is not initialized.
            TypeError: If parameters are of wrong type.
        """

    def _accumulate_chunk_usage(
        self,
        usage: Dict[str, int],
        chunk_usage: Dict[str, int],
    ) -> None:
        """Accumulate usage statistics from chunk into the main usage dictionary with validation.

        Args:
            usage: Dictionary to accumulate usage into (will be modified).
            chunk_usage: Usage statistics from the current chunk.
            
        Raises:
            TypeError: If parameters are not dicts.
        """
        if not isinstance(usage, dict):
            raise TypeError(f"usage must be dict, got {type(usage).__name__}")
        if not isinstance(chunk_usage, dict):
            raise TypeError(f"chunk_usage must be dict, got {type(chunk_usage).__name__}")
            
        if not chunk_usage:
            return

        try:
            usage.update(dict(Counter(usage) + Counter(chunk_usage)))
        except Exception as e:
            logger.error(f"Failed to accumulate chunk usage: {str(e)}")

    def speech_to_text(
        self,
        audio_file: Any,
        language: str,
        prompt: str,
        **kwargs: Any,
    ) -> ModelResponse:
        """Convert speech to text."""
        pass

    async def aspeech_to_text(
        self,
        audio_file: Any,
        language: str,
        prompt: str,
        **kwargs: Any,
    ) -> ModelResponse:
        """Asynchronously convert speech to text."""
        pass

    def apply_chat_template(self, messages: List[Dict[str, str]]) -> List[int]:
        """Apply chat template to messages."""
        pass
