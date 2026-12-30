import tiktoken
from typing import Any, Dict, List


class TokenService:
    """
    Сервис для оценки потребления токенов (cl100k_base).
    """

    def __init__(self) -> None:
        try:
            self.encoder = tiktoken.get_encoding("cl100k_base")
        except Exception:
            self.encoder = tiktoken.get_encoding("gpt2")

    def count_tokens(self, text: str) -> int:
        if not text:
            return 0
        return len(self.encoder.encode(text))

    def calculate_request_tokens(
        self,
        system_instruction: str,
        chat_history: List[Dict[str, Any]],
        current_text: str,
        current_images_count: int = 0,
    ) -> int:
        total = self.count_tokens(system_instruction)

        for msg in chat_history:
            total += self.count_tokens(msg.get("content", ""))
            total += len(msg.get("images", [])) * 258
            total += 4

        total += self.count_tokens(current_text)
        total += current_images_count * 258
        total += 4
        return total

    def is_within_limit(self, total_tokens: int, limit: int = 8192) -> bool:
        return total_tokens < limit