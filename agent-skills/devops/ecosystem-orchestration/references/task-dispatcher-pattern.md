# CrewAI Task Dispatcher — SBOS Integration Pattern

**Built Jul 28, 2026.** Executes pending SBOS tasks using CrewAI agents with DeepSeek LLM.

## Architecture

```
task_dispatcher.py (systemd, poll every 120s)
  → reads successbrian_os.tasks WHERE status='pending'
  → claims highest priority, marks in_progress
  → spawns CrewAI Agent + Task
  → on completion: marks done, logs, broadcasts to outbox
```

## API Key Pitfall

DeepSeek API key contains special characters that break Python string literals and bash heredocs. Three approaches failed before this worked:

1. ❌ Environment variable in systemd service file — key chars break heredoc
2. ❌ Embedded in Python source — key chars break string parsing
3. ❌ Grep + subprocess in Python — key chars break subprocess args
4. ✅ **Python `open()` + `readline()`** — read key from file, no embedding

## Working Pattern

```python
# start_dispatcher.py — wrapper that loads key safely
with open(os.path.expanduser("~/.hermes/.env")) as f:
    for line in f:
        if "DEEPSEEK" in line and "API" in line and "KEY" in line:
            key = line.strip().split("=", 1)[1]
            break

os.environ["OPENAI_API_KEY"] = key
os.environ["OPENAI_API_BASE"] = "https://api.deepseek.com/v1"
os.environ["OPENAI_MODEL_NAME"] = "deepseek-chat"

os.execve(sys.executable, [sys.executable, "task_dispatcher.py"], os.environ)
```

## CrewAI + DeepSeek Config

```python
from crewai import Agent, Task, Crew
agent = Agent(role='worker', goal='complete task', backstory='...', 
              verbose=False, allow_delegation=False)
task = Task(description='...', expected_output='...', agent=agent)
crew = Crew(agents=[agent], tasks=[task], verbose=False)
result = crew.kickoff()
```

## Memory Impact

~230MB peak per CrewAI execution. Set `MAX_CONCURRENT=1` on memory-constrained systems.
