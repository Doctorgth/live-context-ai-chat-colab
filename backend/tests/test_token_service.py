import pytest
from app.services.token_service import TokenService


def test_token_service_count_tokens():
    service = TokenService()

    assert service.count_tokens("") == 0
    assert service.count_tokens("Hello world") > 0

    # Проверка того, что более длинный текст дает больше токенов
    t1 = service.count_tokens("Short text")
    t2 = service.count_tokens("Short text with extra long sentence for verification")
    assert t2 > t1


def test_calculate_request_tokens():
    service = TokenService()

    system_instruction = "You are an AI assistant."
    history = [
        {"role": "user", "content": "Hi", "images": []},
        {"role": "assistant", "content": "Hello! How can I help?", "images": []}
    ]
    current_text = "What is Python?"

    tokens_no_images = service.calculate_request_tokens(
        system_instruction=system_instruction,
        chat_history=history,
        current_text=current_text,
        current_images_count=0
    )

    tokens_with_images = service.calculate_request_tokens(
        system_instruction=system_instruction,
        chat_history=history,
        current_text=current_text,
        current_images_count=2
    )

    # Каждая картинка дает ~258 токенов
    assert tokens_with_images >= tokens_no_images + (2 * 258)


def test_is_within_limit():
    service = TokenService()
    assert service.is_within_limit(100, limit=1000) is True
    assert service.is_within_limit(2000, limit=1000) is False