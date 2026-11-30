"""Unit tests for Groq configuration and GroqLLMService."""

import logging
from types import SimpleNamespace
from unittest.mock import MagicMock

import httpx
import pytest
from openai import (
    APIConnectionError,
    APITimeoutError,
    BadRequestError,
    OpenAIError,
    RateLimitError,
)

from backend.app.config import Settings
from backend.app.services.exceptions import (
    LLMProviderError,
    LLMServiceUnavailableError,
)
from backend.app.services.llm_service import (
    DEFAULT_ASSISTANT_INSTRUCTIONS,
    GroqLLMService,
    LLMMessage,
)


def _dummy_request() -> httpx.Request:
    return httpx.Request("POST", "https://api.groq.com/openai/v1/chat/completions")


def _dummy_response(status_code: int) -> httpx.Response:
    return httpx.Response(status_code=status_code, request=_dummy_request())


def _completion_response(content: str | None) -> SimpleNamespace:
    return SimpleNamespace(
        choices=[SimpleNamespace(message=SimpleNamespace(content=content))]
    )


def test_groq_settings_defaults_and_secret_masking() -> None:
    """Verify Groq settings defaults, validation, and SecretStr masking."""
    default_settings = Settings(_env_file=None)
    assert default_settings.groq_api_key.get_secret_value() == ""
    assert default_settings.groq_model == "openai/gpt-oss-20b"
    assert default_settings.groq_base_url == "https://api.groq.com/openai/v1"
    assert default_settings.llm_timeout_seconds == 30.0
    assert default_settings.chat_context_message_limit == 20

    configured = Settings(
        _env_file=None,
        groq_api_key="gsk-test-secret-value",
        groq_model="openai/gpt-oss-120b",
        groq_base_url="https://api.groq.com/openai/v1/",
        llm_timeout_seconds=15.0,
        chat_context_message_limit=10,
    )
    assert configured.groq_model == "openai/gpt-oss-120b"
    assert configured.groq_base_url == "https://api.groq.com/openai/v1"
    assert configured.llm_timeout_seconds == 15.0
    assert configured.chat_context_message_limit == 10
    assert "gsk-test-secret-value" not in repr(configured)


def test_groq_service_successful_response_and_payload_format() -> None:
    """Verify GroqLLMService calls Chat Completions with system instructions and history."""
    mock_client = MagicMock()
    mock_client.chat.completions.create.return_value = _completion_response(
        "Hello! I am ready to help."
    )
    settings = Settings(
        _env_file=None,
        groq_model="openai/gpt-oss-20b",
        llm_timeout_seconds=25.0,
    )
    service = GroqLLMService(app_settings=settings, client=mock_client)

    history: list[LLMMessage] = [
        {"role": "user", "content": "Hi"},
        {"role": "assistant", "content": "Hello!"},
        {"role": "user", "content": "Who are you?"},
    ]
    reply = service.generate_reply(history)

    assert reply == "Hello! I am ready to help."
    mock_client.chat.completions.create.assert_called_once_with(
        model="openai/gpt-oss-20b",
        messages=[
            {"role": "system", "content": DEFAULT_ASSISTANT_INSTRUCTIONS},
            {"role": "user", "content": "Hi"},
            {"role": "assistant", "content": "Hello!"},
            {"role": "user", "content": "Who are you?"},
        ],
        timeout=25.0,
    )


def test_groq_service_rejects_empty_or_missing_choices_response() -> None:
    """Verify empty, whitespace, or missing choices output raises LLMProviderError."""
    for bad_response in [
        _completion_response("   \n "),
        _completion_response(None),
        SimpleNamespace(choices=[]),
    ]:
        mock_client = MagicMock()
        mock_client.chat.completions.create.return_value = bad_response
        service = GroqLLMService(app_settings=Settings(_env_file=None), client=mock_client)
        with pytest.raises(LLMProviderError):
            service.generate_reply([{"role": "user", "content": "Hello"}])


def test_groq_service_handles_missing_api_key_without_logging_secret(
    caplog: pytest.LogCaptureFixture,
) -> None:
    """Verify missing Groq API key raises LLMServiceUnavailableError cleanly."""
    service = GroqLLMService(app_settings=Settings(_env_file=None, groq_api_key=""))

    with caplog.at_level(logging.WARNING):
        with pytest.raises(LLMServiceUnavailableError):
            service.generate_reply([{"role": "user", "content": "Hello"}])


def test_groq_service_handles_errors_without_leaking_key(
    caplog: pytest.LogCaptureFixture,
) -> None:
    """Verify timeout, rate-limit, connection, invalid model, and API errors map safely."""
    fake_secret = "gsk-never-leak-this-key-12345"
    settings = Settings(_env_file=None, groq_api_key=fake_secret)

    # Timeout error
    timeout_client = MagicMock()
    timeout_client.chat.completions.create.side_effect = APITimeoutError(
        request=_dummy_request()
    )
    timeout_service = GroqLLMService(app_settings=settings, client=timeout_client)
    with caplog.at_level(logging.WARNING):
        with pytest.raises(LLMProviderError) as timeout_exc:
            timeout_service.generate_reply([{"role": "user", "content": "Hello"}])
    assert fake_secret not in str(timeout_exc.value)

    # Rate-limit error (HTTP 429) -> single call, no retry loop, mapped to 503
    rate_client = MagicMock()
    rate_client.chat.completions.create.side_effect = RateLimitError(
        message="Rate limit exceeded",
        response=_dummy_response(429),
        body=None,
    )
    rate_service = GroqLLMService(app_settings=settings, client=rate_client)
    with caplog.at_level(logging.WARNING):
        with pytest.raises(LLMServiceUnavailableError) as rate_exc:
            rate_service.generate_reply([{"role": "user", "content": "Hello"}])
    assert rate_client.chat.completions.create.call_count == 1
    assert fake_secret not in str(rate_exc.value)

    # Connection error
    conn_client = MagicMock()
    conn_client.chat.completions.create.side_effect = APIConnectionError(
        request=_dummy_request()
    )
    conn_service = GroqLLMService(app_settings=settings, client=conn_client)
    with caplog.at_level(logging.WARNING):
        with pytest.raises(LLMServiceUnavailableError) as conn_exc:
            conn_service.generate_reply([{"role": "user", "content": "Hello"}])
    assert fake_secret not in str(conn_exc.value)

    # Invalid model (400 BadRequestError)
    bad_model_client = MagicMock()
    bad_model_client.chat.completions.create.side_effect = BadRequestError(
        message="Invalid model",
        response=_dummy_response(400),
        body=None,
    )
    bad_model_service = GroqLLMService(app_settings=settings, client=bad_model_client)
    with caplog.at_level(logging.WARNING):
        with pytest.raises(LLMProviderError) as bad_model_exc:
            bad_model_service.generate_reply([{"role": "user", "content": "Hello"}])
    assert fake_secret not in str(bad_model_exc.value)

    # Generic OpenAIError mentioning secret string
    api_err_client = MagicMock()
    api_err_client.chat.completions.create.side_effect = OpenAIError(
        f"Upstream error mentioning {fake_secret}"
    )
    api_err_service = GroqLLMService(app_settings=settings, client=api_err_client)
    with caplog.at_level(logging.WARNING):
        with pytest.raises(LLMProviderError) as api_exc:
            api_err_service.generate_reply([{"role": "user", "content": "Hello"}])
    assert fake_secret not in str(api_exc.value)
    assert fake_secret not in caplog.text


def test_groq_service_configures_base_url_and_reuses_client(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify OpenAI client uses Groq base_url, max_retries=0, and is reused."""
    captured_kwargs: list[dict[str, object]] = []

    def fake_openai_ctor(**kwargs: object) -> MagicMock:
        captured_kwargs.append(kwargs)
        mock = MagicMock()
        mock.chat.completions.create.return_value = _completion_response("OK")
        return mock

    monkeypatch.setattr("backend.app.services.llm_service.OpenAI", fake_openai_ctor)

    settings = Settings(
        _env_file=None,
        groq_api_key="gsk-reuse-test",
        groq_base_url="https://api.groq.com/openai/v1",
        groq_model="openai/gpt-oss-20b",
        llm_timeout_seconds=20.0,
    )
    service = GroqLLMService(app_settings=settings)

    assert len(captured_kwargs) == 0
    assert service.generate_reply([{"role": "user", "content": "One"}]) == "OK"
    assert service.generate_reply([{"role": "user", "content": "Two"}]) == "OK"
    assert len(captured_kwargs) == 1
    assert captured_kwargs[0] == {
        "api_key": "gsk-reuse-test",
        "base_url": "https://api.groq.com/openai/v1",
        "timeout": 20.0,
        "max_retries": 0,
    }
