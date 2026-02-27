"""
AI Task Planner (CLI)

A command-line task manager with:
- Persistent storage (JSON file with atomic writes)
- Data validation layer
- AI-assisted task generation using OpenAI
- Structured internal Task model using dataclasses

This project demonstrates production-style patterns:
- Input validation
- Data normalization
- Separation of domain model and persistence
- Defensive handling of AI outputs
"""

import os
import json
from dotenv import load_dotenv
from openai import OpenAI
from dataclasses import dataclass

# Load environment variables from .env
load_dotenv()

# Initialize OpenAI client using API key from environment
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


# ----------------------------
# Domain Model
# ----------------------------

@dataclass
class Task:
    """
    Internal representation of a task.

    This ensures our application always works with validated,
    structured objects instead of raw dictionaries.
    """
    title: str
    done: bool = False


# Path to persistent task storage
TASKS_PATH = "tasks.json"


# ----------------------------
# Conversion Helpers
# ----------------------------

def task_to_dict(task: Task) -> dict:
    """
    Convert a Task object into a JSON-serializable dictionary.
    Used when saving tasks to disk.
    """
    return {"title": task.title, "done": task.done}


def task_from_dict(d: dict):
    """
    Convert a raw dictionary (from disk or AI output)
    into a validated Task object.

    Returns:
        Task if valid
        None if invalid (invalid entries are safely ignored)
    """
    if not isinstance(d, dict):
        return None

    title = d.get("title")
    if not isinstance(title, str):
        return None

    title = title.strip()
    if not title:
        return None

    done = d.get("done", False)
    if not isinstance(done, bool):
        done = False

    return Task(title=title, done=done)


# ----------------------------
# AI Output Normalization
# ----------------------------

def parse_ai_tasks(data):
    """
    Normalize AI output into a list of validated Task objects.

    Accepts either:
        {"tasks": [...]}
        [...]
    
    Each item may be:
        - string (treated as task title)
        - dict (validated via task_from_dict)
    
    Invalid items are ignored safely.
    """
    if isinstance(data, dict):
        items = data.get("tasks")
        if not isinstance(items, list):
            return []
    elif isinstance(data, list):
        items = data
    else:
        return []

    tasks: list[Task] = []

    for item in items:
        if isinstance(item, str):
            title = item.strip()
            if title:
                tasks.append(Task(title=title))
        elif isinstance(item, dict):
            task = task_from_dict(item)
            if task is not None:
                tasks.append(task)

    return tasks


# ----------------------------
# Persistence Layer
# ----------------------------

def load_tasks(path):
    """
    Load tasks from JSON file.

    - Returns empty list if file missing.
    - Returns empty list if file corrupted.
    - Filters out invalid task entries safely.
    """
    try:
        with open(path, "r") as file:
            raw_data = json.load(file)

        if not isinstance(raw_data, list):
            print("Warning: tasks.json does not contain a list. Starting empty.")
            return []

        tasks: list[Task] = []

        for item in raw_data:
            task = task_from_dict(item)
            if task is not None:
                tasks.append(task)

        return tasks

    except FileNotFoundError:
        return []

    except json.JSONDecodeError:
        print("Warning: tasks.json is corrupted. Starting with empty task list.")
        return []


def save_tasks(path, tasks):
    """
    Save tasks to disk using atomic write pattern.

    Steps:
    1. Write to temporary file
    2. Replace original file

    This prevents data corruption if the program crashes mid-write.
    """
    temp_path = path + ".tmp"

    with open(temp_path, "w") as file:
        dict_tasks = [task_to_dict(t) for t in tasks]
        json.dump(dict_tasks, file, indent=2)

    os.replace(temp_path, path)


# ----------------------------
# CLI Application
# ----------------------------

def main():
    """
    Main CLI loop.

    Handles:
    - User input parsing
    - Command routing
    - State mutation
    - Persistence
    - AI task generation
    """
    task_list = load_tasks(TASKS_PATH)
    print("AI Task Planner")

    while True:
        user_input = input("Enter a task: ")
        line = user_input.strip()

        if line == "":
            continue

        parts = line.split()
        cmd = parts[0].lower()
        args = parts[1:]

        # ------------------------
        # Help Command
        # ------------------------
        if cmd == "help":
            print("Available Commands:")
            print("  add <task>")
            print("  list")
            print("  done <number>")
            print("  delete <number>")
            print("  ai <goal>")
            print("  quit")

        # ------------------------
        # List Tasks
        # ------------------------
        elif cmd == "list":
            if not task_list:
                print("No tasks yet.")
            else:
                for index, task in enumerate(task_list, 1):
                    marker = "[x]" if task.done else "[ ]"
                    print(marker, f"{index}.", task.title)

        # ------------------------
        # Add Task
        # ------------------------
        elif cmd == "add":
            if not args:
                print("Please provide a task description.")
            else:
                title = " ".join(args).strip()
                if not title:
                    print("Please provide a task description.")
                    continue

                task_list.append(Task(title=title))
                print("Task Added.")
                save_tasks(TASKS_PATH, task_list)

        # ------------------------
        # Mark Task Done
        # ------------------------
        elif cmd == "done":
            if len(args) != 1:
                print("Error: Please enter a single number.")
                continue

            try:
                number = int(args[0])
            except ValueError:
                print("Invalid number")
                continue

            index = number - 1

            if index >= len(task_list) or index < 0:
                print("Error: Task number not found.")
            else:
                task_list[index].done = True
                print("Task marked as done.")
                save_tasks(TASKS_PATH, task_list)

        # ------------------------
        # Delete Task
        # ------------------------
        elif cmd == "delete":
            if len(args) != 1:
                print("Error: Please enter a single number.")
                continue

            try:
                number = int(args[0])
            except ValueError:
                print("Invalid number")
                continue

            index = number - 1

            if index >= len(task_list) or index < 0:
                print("Error: Task number not found.")
            else:
                del task_list[index]
                print("Task deleted.")
                save_tasks(TASKS_PATH, task_list)

        # ------------------------
        # AI Task Generation
        # ------------------------
        elif cmd == "ai":
            if not args:
                print("Please enter a task description")
                continue

            instruction = " ".join(args).strip()

            # Convert internal Task objects to JSON for model context
            current_tasks_json = json.dumps(
                [task_to_dict(t) for t in task_list],
                indent=2
            )

            resp = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You help break goals into actionable tasks. "
                            "Return ONLY JSON. If returning tasks, return an object with key 'tasks' "
                            "where 'tasks' is a list of items. Each item should be an object with "
                            "a string 'title' and optional boolean 'done'."
                        ),
                    },
                    {
                        "role": "user",
                        "content": (
                            f"Goal:\n{instruction}\n\n"
                            f"Current tasks (JSON list of objects):\n{current_tasks_json}\n\n"
                            "Return JSON only."
                        ),
                    },
                ],
            )

            raw_content = resp.choices[0].message.content or ""
            print("AI:", raw_content)

            # Remove potential Markdown code fences
            lines = raw_content.strip().splitlines()
            if lines and lines[0].startswith("```") and lines[-1].startswith("```"):
                clean_content = "\n".join(lines[1:-1]).strip()
            else:
                clean_content = raw_content.strip()

            try:
                data = json.loads(clean_content)
            except json.JSONDecodeError:
                print("AI response was not valid JSON. No tasks added.")
                continue

            new_tasks = parse_ai_tasks(data)

            if not new_tasks:
                print("AI response missing a valid tasks list. No tasks added.")
                continue

            task_list.extend(new_tasks)
            print(f"Added {len(new_tasks)} tasks.")
            save_tasks(TASKS_PATH, task_list)

        # ------------------------
        # Exit
        # ------------------------
        elif cmd == "quit":
            break

        else:
            print("Unknown Command")


if __name__ == "__main__":
    main()