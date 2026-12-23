import requests

class OllamaClient:
    """Client for communicating with a locally running Ollama server."""

    def __init__(
        self,
        model: str = "qwen2.5-coder:1.5b",
        base_url: str = "http://localhost:11434",
        timeout: int = 180,
    ):
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def is_available(self) -> bool:
        """Check whether Ollama server is reachable."""

        try:
            response = requests.get(
                f"{self.base_url}/api/tags",
                timeout=5,
            )
            response.raise_for_status()
            return True

        except requests.RequestException:
            return False

    def list_models(self) -> list[str]:
        """Retrieve locally available Ollama models."""

        response = requests.get(
            f"{self.base_url}/api/tags",
            timeout=10,
        )
        response.raise_for_status()

        return [
            model["name"]
            for model in response.json().get("models", [])
        ]

    def chat(
        self,
        prompt: str,
        system_prompt: str = "You are a helpful software engineering assistant.",
    ) -> str:
        """Send a prompt to Ollama and return the generated response."""

        payload: dict[str, str | list[dict[str, str]] | bool] = {
            "model": self.model,
            "messages": [
                {
                    "role": "system",
                    "content": system_prompt,
                },
                {
                    "role": "user",
                    "content": prompt,
                },
            ],
            "stream": False,
        }

        response = requests.post(
            f"{self.base_url}/api/chat",
            json=payload,
            timeout=self.timeout,
        )

        response.raise_for_status()

        return response.json()["message"]["content"].strip()