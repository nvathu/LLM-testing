# Evaluating LLM-Based Test Generation Using Mutation Testing

Benchmarking human-written unit tests, one-shot LLM test generation, and agentic test generation on `more-itertools` using `mutmut`.

## From clean clone to first agent run

1. **Clone the repository and create a Python virtual environment:**
   ```bash
   git clone https://github.com/nvathu/LLM-testing.git
   cd m1_mutation
   python3 -m venv .venv
   source .venv/bin/activate
   pip install --upgrade pip pytest mutmut
   ```

2. **Install Antigravity CLI (`agy`) and log in:**
   ```bash
   curl -fsSL https://antigravity.google | bash
   source ~/.bashrc
   ```

3. **Apply the permission configuration:**
   Copy `.agents/settings.json` to `~/.gemini/antigravity-cli/settings.json` so `agy` can read `more_itertools/`, write only to `tests/ai/`, and run `pytest` (while denying writes to `more_itertools/`, reads/writes to `tests/human/`, and execution of `mutmut`).

4. **Verify baseline tests and start the first agent run:**
   ```bash
   export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
   pytest
   agy
   ```
