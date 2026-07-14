from pathlib import Path

def load_prompt(filename: str) -> str:
    # Define path to your prompts directory
    PROMPT_DIR = Path(__file__).parent.parent / "prompts"
    # 1. Load the system prompt
    system_path = PROMPT_DIR / f"{filename}.md"
    with open(system_path, "r", encoding="utf-8") as file:
        system_prompt = file.read()
    return system_prompt