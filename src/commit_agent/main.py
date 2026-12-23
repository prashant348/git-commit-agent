from commit_agent.llm.ollama_client import OllamaClient


def main():
    print("\n===================================")
    print("       OLLAMA CLIENT TEST")
    print("===================================")

    client = OllamaClient()

    if not client.is_available():
        print("Ollama server is not available.")
        return

    print("\nOllama server: Connected")

    print("\nAvailable Models:")

    for model in client.list_models():
        print(f"  - {model}")

    print("\nGenerating response...")

    try:
        response = client.chat(
            prompt=(
                "Explain the purpose of a Git staged diff "
                "in software development. Give a concise answer."
            ),
            system_prompt=(
                "You are an experienced software engineer. "
                "Provide technically accurate and clear answers."
            ),
        )

        print("\nQwen Response:")
        print(response)

    except Exception as error:
        print(f"\nOllama request failed: {error}")


if __name__ == "__main__":
    main()