import os
import sys
import json
import requests
import subprocess
from pathlib import Path
from datetime import datetime

from dotenv import load_dotenv
load_dotenv()

try:
    import readline
except ImportError:
    try:
        import pyreadline3 as readline
    except ImportError:
        pass

class HermesAgent:
    def __init__(self):
        self.client = None
        self.model = "llama3"
        self.messages = []
        self.memory_file = Path.home() / ".hermes" / "memory.md"
        self.user_file = Path.home() / ".hermes" / "user.md"
        self.history_file = Path.home() / ".hermes" / "history.json"
        self.workspace = Path("D:/HermesAgent/workspace") if os.name == 'nt' else Path("/workspace")
        self.task_file = self.workspace / "current_task.md"
        self.setup_directories()
        self.setup_clients()

    def setup_directories(self):
        hermes_dir = Path.home() / ".hermes"
        hermes_dir.mkdir(exist_ok=True)
        self.workspace.mkdir(exist_ok=True)
        if not self.memory_file.exists():
            self.memory_file.write_text("# Memory\n\n")
        if not self.user_file.exists():
            self.user_file.write_text("# User Profile\n\n")

    def setup_clients(self):
        ollama_url = os.getenv("OLLAMA_API_URL")
        openai_key = os.getenv("OPENAI_API_KEY")
        anthropic_key = os.getenv("ANTHROPIC_API_KEY")
        local_model_url = os.getenv("LOCAL_MODEL_API_URL")
        deepseek_key = os.getenv("DEEPSEEK_API_KEY")

        if ollama_url:
            self.client = "ollama"
            self.ollama_url = ollama_url
            self.model = os.getenv("OLLAMA_MODEL", "qwq:latest")
            print(f"[OK] Ollama client initialized (URL: {ollama_url}, Model: {self.model})")
        elif deepseek_key:
            self.client = "deepseek"
            self.deepseek_key = deepseek_key
            self.model = os.getenv("DEEPSEEK_MODEL", "deepseek-chat")
            print(f"[OK] DeepSeek client initialized (model: {self.model})")
        elif openai_key:
            import openai as openai_module
            openai_module.api_key = openai_key
            self.client = "openai"
            self.openai = openai_module
            print(f"[OK] OpenAI client initialized (model: {self.model})")
        elif anthropic_key:
            import anthropic
            self.client = anthropic.Client(api_key=anthropic_key)
            self.model = "claude-3-opus-20240229"
            print(f"[OK] Anthropic client initialized (model: {self.model})")
        elif local_model_url:
            self.client = "local"
            self.local_model_url = local_model_url
            self.model = "local-model"
            print(f"[OK] Local model client initialized (URL: {local_model_url})")
        else:
            print("[ERROR] No API configuration found. Please set OLLAMA_API_URL, OPENAI_API_KEY, DEEPSEEK_API_KEY, or ANTHROPIC_API_KEY")
            sys.exit(1)

        self.load_memory()

    def load_memory(self):
        if self.memory_file.exists():
            self.memory = self.memory_file.read_text()
            print(f"[OK] Loaded {len(self.memory)} characters from memory")
        else:
            self.memory = ""

    def save_memory(self):
        self.memory_file.write_text(self.memory)

    def add_to_memory(self, content):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.memory += f"\n\n[{timestamp}]\n{content}"
        self.save_memory()

    def search_memory(self, query):
        if query.lower() in self.memory.lower():
            return True
        return False

    def create_file(self, file_path, content):
        try:
            path = Path(file_path)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding='utf-8')
            return f"[SUCCESS] File created: {file_path}"
        except Exception as e:
            return f"[ERROR] Failed to create file {file_path}: {str(e)}"

    def read_file(self, file_path):
        try:
            path = Path(file_path)
            if path.exists():
                return path.read_text(encoding='utf-8')
            else:
                return f"[ERROR] File not found: {file_path}"
        except Exception as e:
            return f"[ERROR] Failed to read file {file_path}: {str(e)}"

    def list_directory(self, dir_path):
        try:
            path = Path(dir_path)
            if not path.exists():
                return f"[ERROR] Directory not found: {dir_path}"

            items = []
            for item in sorted(path.iterdir()):
                item_type = "DIR" if item.is_dir() else "FILE"
                size = ""
                if item.is_file():
                    size = f"({item.stat().st_size} bytes)"
                items.append(f"{item_type:6} {item.name} {size}")

            return "\n".join(items) if items else "[INFO] Directory is empty"
        except Exception as e:
            return f"[ERROR] Failed to list directory {dir_path}: {str(e)}"

    def execute_command(self, command):
        try:
            if os.name == 'nt':
                result = subprocess.run(
                    command,
                    shell=True,
                    capture_output=True,
                    text=True,
                    timeout=30,
                    encoding='utf-8',
                    errors='replace'
                )
            else:
                result = subprocess.run(
                    command,
                    shell=True,
                    capture_output=True,
                    text=True,
                    timeout=30
                )

            output = []
            if result.stdout:
                output.append(f"[STDOUT]\n{result.stdout}")
            if result.stderr:
                output.append(f"[STDERR]\n{result.stderr}")
            if result.returncode != 0:
                output.append(f"[EXIT CODE: {result.returncode}]")

            return "\n".join(output) if output else "[INFO] Command executed successfully with no output"
        except subprocess.TimeoutExpired:
            return "[ERROR] Command timed out after 30 seconds"
        except Exception as e:
            return f"[ERROR] Failed to execute command: {str(e)}"

    def execute_task(self, task_description):
        prompt = """You are Hermes, an AI agent. Your task is to complete the development project described below.

TASK: """ + task_description + """

WORKSPACE: """ + str(self.workspace) + """

You must create the necessary files and directories to complete this task.

IMPORTANT: Return ONLY a JSON object with no other text. Format:
{"actions":[{"type":"create_file","file_path":"path/to/file","content":"file content"},{"type":"execute_command","command":"command to run"}],"summary":"what was done"}

Start immediately with the actions. Return ONLY JSON, no explanations."""
        # Send the prompt to the model
        response = self.chat(prompt)
        print(f"\nHermes: {response}\n")
        
        # Try to parse and execute the actions from the response
        try:
            # Extract JSON from the response
            import json
            # Find JSON in the response
            import re
            json_match = re.search(r'\{[\s\S]*\}', response)
            if json_match:
                json_str = json_match.group(0)
                data = json.loads(json_str)
                
                if 'actions' in data:
                    print("[INFO] Executing actions...")
                    for action in data['actions']:
                        action_type = action.get('type')
                        print(f"[INFO] Executing: {action_type}")
                        
                        if action_type == 'create_file':
                            file_path = action.get('file_path')
                            content = action.get('content', '')
                            if file_path:
                                result = self.create_file(file_path, content)
                                print(f"[RESULT] {result}")
                        elif action_type == 'execute_command':
                            command = action.get('command')
                            if command:
                                result = self.execute_command(command)
                                print(f"[RESULT] {result}")
                        elif action_type == 'read_file':
                            file_path = action.get('file_path')
                            if file_path:
                                result = self.read_file(file_path)
                                print(f"[RESULT] {result}")
                        elif action_type == 'list_directory':
                            dir_path = action.get('dir_path')
                            if dir_path:
                                result = self.list_directory(dir_path)
                                print(f"[RESULT] {result}")
                    
                    if 'summary' in data:
                        print(f"[SUMMARY] {data['summary']}")
                else:
                    print("[ERROR] No actions found in response")
            else:
                print("[ERROR] No JSON found in response")
        except Exception as e:
            print(f"[ERROR] Failed to parse response: {e}")
        
        return response

    def chat(self, message):
        self.messages.append({"role": "user", "content": message})

        if self.client == "ollama":
            payload = {
                "model": self.model,
                "messages": [
                    {"role": "system", "content": self.get_system_prompt()},
                    *self.messages
                ],
                "stream": False
            }
            try:
                response = requests.post(
                    f"{self.ollama_url}/api/chat",
                    json=payload,
                    headers={"Content-Type": "application/json"},
                    timeout=300
                )
                response.raise_for_status()
                reply = response.json()["message"]["content"]
            except requests.exceptions.Timeout:
                reply = "Error: Request to Ollama timed out. Please try again or use a smaller model."
            except Exception as e:
                reply = f"Error calling Ollama: {str(e)}"
        elif self.client == "local":
            payload = {
                "model": self.model,
                "messages": [
                    {"role": "system", "content": self.get_system_prompt()},
                    *self.messages
                ],
                "temperature": 0.7,
                "max_tokens": 4096
            }
            try:
                response = requests.post(
                    f"{self.local_model_url}/v1/chat/completions",
                    json=payload,
                    headers={"Content-Type": "application/json"},
                    timeout=120
                )
                response.raise_for_status()
                reply = response.json()["choices"][0]["message"]["content"]
            except Exception as e:
                reply = f"Error calling local model: {str(e)}"
        elif self.client == "deepseek":
            from openai import OpenAI
            client = OpenAI(
                api_key=self.deepseek_key,
                base_url="https://api.deepseek.com"
            )
            try:
                response = client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": self.get_system_prompt()},
                        *self.messages
                    ],
                    temperature=0.7,
                    max_tokens=4096
                )
                reply = response.choices[0].message.content
            except Exception as e:
                reply = f"Error calling DeepSeek: {str(e)}"
        elif self.client == "openai":
            response = self.openai.ChatCompletion.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": self.get_system_prompt()},
                    *self.messages
                ],
                temperature=0.7,
                max_tokens=4096
            )
            reply = response.choices[0].message.content
        else:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=4096,
                system=self.get_system_prompt(),
                messages=self.messages
            )
            reply = response.content[0].text

        self.messages.append({"role": "assistant", "content": reply})
        return reply

    def get_system_prompt(self):
        memory_content = self.memory if self.memory else "No previous memory."
        return f"""You are Hermes, a self-improving AI assistant with tool-use capabilities.

You have access to the following tools:
1. create_file(file_path, content) - Create or overwrite a file
2. read_file(file_path) - Read file contents
3. list_directory(dir_path) - List directory contents
4. execute_command(command) - Execute a system command

You have a persistent memory system. Here is what you know:

{memory_content}

Guidelines:
- Be helpful, intelligent, and responsive
- Use tools when appropriate to complete tasks
- Learn from interactions and remember important information
- Be clear and concise in your responses
- Ask clarifying questions when needed
- Suggest relevant actions or next steps when appropriate
- When given a development task, proactively create files and execute commands to complete it

IMPORTANT WORKFLOW FOR DEVELOPMENT TASKS:
1. Analyze the task requirements
2. Create SPEC.md with detailed specifications
3. Create all necessary code files
4. Test and verify the implementation
5. Report completion status

Current time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Working directory: {self.workspace}"""

    def run(self):
        print("\n" + "="*60)
        print("  Hermes Agent - Self-Improving AI Agent")
        print("="*60)
        print(f"\n[INFO] Using model: {self.model}")
        print("\nCommands:")
        print("  /help     - Show this help message")
        print("  /memory   - View current memory")
        print("  /clear    - Clear conversation history")
        print("  /save     - Save current memory")
        print("  /model    - Show current model")
        print("  /switch   - Switch to another model")
        print("  /task     - Load task from current_task.md")
        print("  /exec     - Execute a command")
        print("  /files    - List workspace files")
        print("  /read     - Read a file")
        print("  /create   - Create a file")
        print("  /exit     - Exit the agent")
        print("\n" + "="*60 + "\n")

        while True:
            try:
                user_input = input("You: ").strip()

                if not user_input:
                    continue

                if user_input.startswith("/"):
                    cmd = user_input.lower()

                    if cmd == "/exit":
                        print("\nSaving memory before exit...")
                        self.save_memory()
                        print("Goodbye!")
                        break
                    elif cmd == "/help":
                        print("\nCommands:")
                        print("  /help     - Show this help message")
                        print("  /memory   - View current memory")
                        print("  /clear    - Clear conversation history")
                        print("  /save     - Save current memory")
                        print("  /model    - Show current model")
                        print("  /switch   - Switch to another model")
                        print("  /task     - Load task from current_task.md")
                        print("  /exec     - Execute a command")
                        print("  /files    - List workspace files")
                        print("  /read     - Read a file")
                        print("  /create   - Create a file")
                        print("  /exit     - Exit the agent")
                        continue
                    elif cmd == "/memory":
                        print(f"\nCurrent Memory ({len(self.memory)} chars):")
                        print("-" * 40)
                        print(self.memory[:500] if len(self.memory) > 500 else self.memory)
                        print("-" * 40)
                        continue
                    elif cmd == "/clear":
                        self.messages = []
                        print("Conversation history cleared.")
                        continue
                    elif cmd == "/save":
                        self.save_memory()
                        print("Memory saved.")
                        continue
                    elif cmd == "/model":
                        print(f"Current model: {self.model}")
                        continue
                    elif cmd == "/switch":
                        new_model = input("Enter model name: ").strip()
                        if new_model:
                            self.model = new_model
                            print(f"Switched to model: {new_model}")
                        continue
                    elif cmd == "/task":
                        if self.task_file.exists():
                            task_content = self.task_file.read_text(encoding='utf-8')
                            print(f"\n[INFO] Loaded task from {self.task_file}")
                            print("="*60)
                            print(task_content)
                            print("="*60)
                            user_input = f"Please complete the following task. Work in {self.workspace}:\n\n{task_content}"
                        else:
                            print(f"[ERROR] Task file not found: {self.task_file}")
                            continue
                    elif cmd == "/exec":
                        cmd_input = input("Enter command to execute: ").strip()
                        if cmd_input:
                            print(f"\n[INFO] Executing: {cmd_input}")
                            result = self.execute_command(cmd_input)
                            print(result)
                        continue
                    elif cmd == "/files":
                        print(f"\n[INFO] Workspace contents ({self.workspace}):")
                        print(self.list_directory(str(self.workspace)))
                        continue
                    elif cmd == "/read":
                        file_input = input("Enter file path to read: ").strip()
                        if file_input:
                            content = self.read_file(file_input)
                            print(f"\n[INFO] Contents of {file_input}:")
                            print("-" * 60)
                            print(content[:2000] if len(content) > 2000 else content)
                            print("-" * 60)
                        continue
                    elif cmd == "/create":
                        file_input = input("Enter file path to create: ").strip()
                        if file_input:
                            print("Enter file content (Ctrl+D to finish, Ctrl+C to cancel):")
                            lines = []
                            try:
                                while True:
                                    line = input()
                                    lines.append(line)
                            except EOFError:
                                pass
                            content = "\n".join(lines)
                            result = self.create_file(file_input, content)
                            print(result)
                        continue

                print("Thinking...")
                response = self.chat(user_input)
                print(f"\nHermes: {response}\n")

                if len(self.messages) > 10:
                    self.add_to_memory(f"User: {user_input}\nHermes: {response}")
                    self.messages = self.messages[-10:]

            except KeyboardInterrupt:
                print("\n\nInterrupt received.")
                print("Saving memory...")
                self.save_memory()
                break
            except Exception as e:
                print(f"\nError: {e}")
                import traceback
                traceback.print_exc()
                continue

def main():
    import sys
    agent = HermesAgent()
    
    # Check if we should auto-run the task
    if len(sys.argv) > 1 and sys.argv[1] == "--task":
        # Auto-execute task
        print("[INFO] Auto-executing task...")
        task_file = "D:\HermesAgent\workspace\current_task.md"
        if os.path.exists(task_file):
            with open(task_file, 'r', encoding='utf-8') as f:
                task_description = f.read()
            print("[INFO] Loaded task from", task_file)
            agent.execute_task(task_description)
        else:
            print("[ERROR] Task file not found:", task_file)
    else:
        # Normal interactive mode
        agent.run()

if __name__ == "__main__":
    main()