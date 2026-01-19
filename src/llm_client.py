"""
LLM Client - 多模型支持
支持 MiniMax、智谱 AI、Anthropic Claude
"""
import os
import json
import httpx
import logging
import atexit
from typing import Optional
from enum import Enum

from src.logging_utils import setup_logger

# 配置日志
logger = setup_logger("LLM-Client")


class ModelType(Enum):
    """支持的模型类型"""
    MINIMAX = "minimax"
    ZHIPU = "zhipu"
    ANTHROPIC = "anthropic"


class LLMClient:
    """多模型 LLM 客户端"""

    # API 配置
    CONFIGS = {
        ModelType.MINIMAX: {
            "base_url": "https://api.minimax.chat/v1/text/chatcompletion_v2",
            "model": "abab6.5s-chat",
        },
        ModelType.ZHIPU: {
            "base_url": "https://open.bigmodel.cn/api/paas/v4/chat/completions",
            "model": "glm-4",
        },
        ModelType.ANTHROPIC: {
            "base_url": "https://api.anthropic.com/v1/messages",
            "model": "claude-sonnet-4-20250514",
        },
    }

    # 类级别的共享 HTTP 客户端（连接池）
    _http_client = None
    # HTTP 客户端配置
    _HTTP_TIMEOUT = 60.0
    _HTTP_LIMITS = httpx.Limits(
        max_keepalive_connections=5,
        max_connections=10,
        keepalive_expiry=30.0
    )

    def __init__(self, model_type: ModelType = None):
        """
        初始化 LLM 客户端

        Args:
            model_type: 模型类型，默认从环境变量读取
        """
        self.model_type = model_type or self._detect_model()
        self.config = self.CONFIGS[self.model_type]
        logger.info(f"LLMClient initialized, model: {self.model_type.value} ({self.config['model']})")

    @classmethod
    def _get_http_client(cls) -> httpx.Client:
        """获取或创建共享的 HTTP 客户端（连接池）"""
        if cls._http_client is None or cls._http_client.is_closed:
            cls._http_client = httpx.Client(
                timeout=cls._HTTP_TIMEOUT,
                limits=cls._HTTP_LIMITS
            )
            logger.debug("Created new HTTP client with connection pool")
        return cls._http_client

    @classmethod
    def close_http_client(cls):
        """关闭共享的 HTTP 客户端"""
        if cls._http_client is not None and not cls._http_client.is_closed:
            cls._http_client.close()
            cls._http_client = None
            logger.debug("HTTP client closed")

    def _detect_model(self) -> ModelType:
        """从环境变量检测使用的模型"""
        # 1. 优先检查显式指定的模型 (LIVESYNC_MODEL)
        model_name = os.environ.get("LIVESYNC_MODEL", "").lower()
        logger.debug(f"Detecting model, LIVESYNC_MODEL: {model_name}")

        if "minimax" in model_name:
            logger.info("Detected MiniMax via LIVESYNC_MODEL")
            return ModelType.MINIMAX
        if "zhipu" in model_name or "glm" in model_name:
            logger.info("Detected Zhipu AI via LIVESYNC_MODEL")
            return ModelType.ZHIPU
        if "claude" in model_name or "anthropic" in model_name:
            logger.info("Detected Anthropic via LIVESYNC_MODEL")
            return ModelType.ANTHROPIC

        # 2. 检查 API Key 环境变量
        if os.environ.get("ZHIPU_API_KEY"):
            logger.info("Detected Zhipu AI via ZHIPU_API_KEY")
            return ModelType.ZHIPU
        if os.environ.get("MINIMAX_API_KEY"):
            logger.info("Detected MiniMax via MINIMAX_API_KEY")
            return ModelType.MINIMAX
        if os.environ.get("ANTHROPIC_API_KEY"):
            logger.info("Detected Anthropic via ANTHROPIC_API_KEY")
            return ModelType.ANTHROPIC

        # 默认使用智谱 AI
        logger.info("No API Key detected, using default Zhipu AI")
        return ModelType.ZHIPU

    def _get_api_key(self) -> str:
        """获取 API Key"""
        if self.model_type == ModelType.MINIMAX:
            return os.environ.get("MINIMAX_API_KEY", "")
        elif self.model_type == ModelType.ZHIPU:
            return os.environ.get("ZHIPU_API_KEY", "")
        elif self.model_type == ModelType.ANTHROPIC:
            return os.environ.get("ANTHROPIC_API_KEY", "")
        return ""

    def generate(self, prompt: str, max_tokens: int = 500) -> str:
        """
        生成文本

        Args:
            prompt: 提示词
            max_tokens: 最大 token 数

        Returns:
            生成的文本
        """
        logger.info(f"Starting generation, max_tokens={max_tokens}")
        api_key = self._get_api_key()
        if not api_key:
            logger.warning("API Key not configured, using fallback response")
            return self._get_fallback_response(prompt)

        if self.model_type == ModelType.MINIMAX:
            return self._call_minimax(prompt, api_key, max_tokens)
        elif self.model_type == ModelType.ZHIPU:
            return self._call_zhipu(prompt, api_key, max_tokens)
        elif self.model_type == ModelType.ANTHROPIC:
            return self._call_anthropic(prompt, api_key, max_tokens)

        return self._get_fallback_response(prompt)

    def _call_minimax(self, prompt: str, api_key: str, max_tokens: int) -> str:
        """调用 MiniMax API"""
        logger.info("Calling MiniMax API...")
        try:
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            }

            data = {
                "model": self.config["model"],
                "messages": [
                    {"role": "user", "content": prompt}
                ],
                "max_tokens": max_tokens,
                "temperature": 0.7,
            }

            # 使用共享的 HTTP 客户端（连接池）
            client = self._get_http_client()
            response = client.post(
                self.config["base_url"],
                headers=headers,
                json=data
            )
            response.raise_for_status()
            result = response.json()

            # MiniMax 响应格式
            if "choices" in result:
                return result["choices"][0]["message"]["content"].strip()

            return self._get_fallback_response(prompt)

        except Exception as e:
            logger.error(f"MiniMax API 错误: {e}")
            return self._get_fallback_response(prompt)

    def _call_zhipu(self, prompt: str, api_key: str, max_tokens: int) -> str:
        """调用智谱 AI API"""
        logger.info("Calling Zhipu AI API...")
        try:
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            }

            data = {
                "model": self.config["model"],
                "messages": [
                    {"role": "user", "content": prompt}
                ],
                "max_tokens": max_tokens,
                "temperature": 0.7,
            }

            # 使用共享的 HTTP 客户端（连接池）
            client = self._get_http_client()
            response = client.post(
                self.config["base_url"],
                headers=headers,
                json=data
            )
            response.raise_for_status()
            result = response.json()

            # 智谱响应格式
            if "choices" in result:
                return result["choices"][0]["message"]["content"].strip()

            return self._get_fallback_response(prompt)

        except Exception as e:
            logger.error(f"智谱 AI API 错误: {e}")
            return self._get_fallback_response(prompt)

    def _call_anthropic(self, prompt: str, api_key: str, max_tokens: int) -> str:
        """调用 Anthropic Claude API"""
        logger.info("Calling Anthropic API...")
        try:
            import anthropic
            client = anthropic.Anthropic(api_key=api_key)
            response = client.messages.create(
                model=self.config["model"],
                max_tokens=max_tokens,
                messages=[{"role": "user", "content": prompt}]
            )
            logger.info("Anthropic API call successful")
            return response.content[0].text.strip()

        except ImportError:
            logger.warning("anthropic library not installed")
            return self._get_fallback_response(prompt)
        except Exception as e:
            logger.error(f"Anthropic API error: {e}")
            return self._get_fallback_response(prompt)

    def _get_fallback_response(self, prompt: str) -> str:
        """获取兜底响应"""
        return "这是测试语音。AI 集成功能需要配置相应的 API Key。"

    @staticmethod
    def get_model_info() -> dict:
        """获取当前模型信息"""
        client = LLMClient()
        return {
            "model_type": client.model_type.value,
            "model_name": client.config["model"],
        }


# 注册程序退出时关闭 HTTP 客户端
atexit.register(LLMClient.close_http_client)


def generate_script(prompt: str, model: str = None, max_tokens: int = 500) -> str:
    """
    便捷的脚本生成函数

    Args:
        prompt: 提示词
        model: 模型类型 ("minimax", "zhipu", "anthropic")
        max_tokens: 最大 token 数

    Returns:
        生成的脚本
    """
    if model:
        model_type = ModelType(model.lower())
    else:
        model_type = None

    client = LLMClient(model_type)
    return client.generate(prompt, max_tokens)


if __name__ == "__main__":
    # 测试代码
    print("LLM Client 测试")
    print("=" * 50)

    # 获取模型信息
    info = LLMClient.get_model_info()
    print(f"当前模型: {info['model_type']}")
    print(f"模型名称: {info['model_name']}")

    # 测试生成
    test_prompt = "用一句话介绍 Live-Sync"
    result = generate_script(test_prompt)
    print(f"\n测试生成结果: {result}")
