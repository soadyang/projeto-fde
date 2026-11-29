import httpx

# shortcut: a chamada ao LiteLLM espera a resposta inteira, upgrade se o tempo até o primeiro token importar na banca.


class GatewayError(Exception):
    pass


class LiteLLMGateway:
    def __init__(self, base_url: str, api_key: str, timeout: float = 180):
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.timeout = timeout

    def complete(self, model_id: str, messages: list[dict]) -> tuple[str, int, int]:
        try:
            response = httpx.post(
                f"{self.base_url}/v1/chat/completions",
                json={"model": model_id, "messages": messages, "stream": False},
                headers={"Authorization": f"Bearer {self.api_key}"},
                timeout=self.timeout,
            )
            response.raise_for_status()
            body = response.json()
            text = body["choices"][0]["message"]["content"]
            usage = body["usage"]
            prompt_tokens = int(usage["prompt_tokens"])
            completion_tokens = int(usage["completion_tokens"])
        except (httpx.HTTPError, KeyError, TypeError, ValueError, IndexError):
            raise GatewayError("modelo indisponível") from None
        if not isinstance(text, str) or prompt_tokens < 0 or completion_tokens < 0:
            raise GatewayError("modelo indisponível")
        return text, prompt_tokens, completion_tokens
