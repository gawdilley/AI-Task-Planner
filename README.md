# 🧠 AI Task Planner (CLI)

A command-line task manager powered by OpenAI that intelligently breaks high-level goals into actionable tasks.

This project demonstrates production-oriented Python engineering patterns including:

- Structured domain modeling with `dataclasses`
- JSON persistence with atomic file writes
- Input validation and defensive programming
- AI output normalization and safe parsing
- Clear separation between domain, persistence, and application logic

---

## 🚀 Features

### ✅ Core Task Management
- Add tasks
- List tasks
- Mark tasks as done
- Delete tasks
- Persistent storage using `tasks.json`

### 🤖 AI-Assisted Task Planning
- Use `ai <goal>` to generate structured tasks from a high-level objective
- AI responses are validated before being added
- Handles malformed AI output safely
- Ignores invalid or corrupted entries

### 🛡 Reliability & Engineering Patterns
- Atomic file writes (prevents data corruption)
- Corrupted JSON recovery
- Defensive parsing of external data (disk + AI)
- Strict internal `Task` model
- Type-annotated functions
- Clean command routing logic

---

## 🏗 Architecture Overview

The application follows a layered structure:

### 1️⃣ Domain Layer
`Task` dataclass represents validated internal task objects.

```python
@dataclass
class Task:
    title: str
    done: bool = False
```

All internal operations use `Task` objects instead of raw dictionaries.

---

### 2️⃣ Conversion Layer

- `task_to_dict()` — converts `Task → dict`
- `task_from_dict()` — validates and converts `dict → Task`

This ensures:
- No invalid data enters the system
- AI output cannot corrupt internal state
- Disk data is normalized before use

---

### 3️⃣ Persistence Layer

- `load_tasks()` — safe loading with validation
- `save_tasks()` — atomic write pattern using temp file + `os.replace`

Atomic saving ensures:
- The file is never partially written
- Data corruption from crashes is prevented

---

### 4️⃣ AI Integration Layer

- Structured prompting
- Strict JSON-only output requirement
- Defensive parsing via `parse_ai_tasks()`
- Normalization of strings and dictionaries into valid `Task` objects

Even if the model returns malformed output, the application remains stable.

---

## ▶️ Usage

Run the program:

```bash
python main.py
```

### Available Commands

```
add <task>        Add a new task
list              List all tasks
done <number>     Mark a task as complete
delete <number>   Delete a task
ai <goal>         Generate tasks from a goal using AI
quit              Exit the program
```

---

## 🧪 Example

```
Enter a task: ai Build a personal portfolio website
```

AI may generate:

```
[ ] 1. Define site structure
[ ] 2. Design layout mockups
[ ] 3. Implement homepage
[ ] 4. Deploy to hosting provider
```

---

## 🛠 Engineering Highlights

This project demonstrates:

- Safe handling of untrusted AI output
- Domain-driven thinking
- Separation of concerns
- Atomic file operations
- Type hints and structured modeling
- Defensive programming practices
- CLI command parsing and routing

---

## 📈 Future Improvements

Potential upgrades:

- Task IDs (UUIDs)
- Due dates and priorities
- AI-based task prioritization
- Structured OpenAI response schema enforcement
- Unit testing
- Migration to SQLite
- Web interface (FastAPI or Flask)
- Dockerization

---

## 🎯 Purpose

Built as part of an AI Engineering learning roadmap to practice:

- Prompt engineering
- AI integration patterns
- Production-ready Python structure
- Robust error handling
- Safe AI output validation
