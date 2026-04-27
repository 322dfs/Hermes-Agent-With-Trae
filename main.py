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
            cwd = str(self.workspace)
            if os.name == 'nt':
                result = subprocess.run(
                    command,
                    shell=True,
                    capture_output=True,
                    text=True,
                    timeout=30,
                    encoding='utf-8',
                    errors='replace',
                    cwd=cwd
                )
            else:
                result = subprocess.run(
                    command,
                    shell=True,
                    capture_output=True,
                    text=True,
                    timeout=30,
                    cwd=cwd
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

IMPORTANT: You MUST respond with actions in one of these formats:

Format 1 - JSON (preferred):
{"actions":[{"type":"create_file","file_path":"path/to/file","content":"file content"},{"type":"execute_command","command":"command to run"}],"summary":"what was done"}

Format 2 - XML tags:
<create_file><file_path>path/to/file</file_path><content>file content</content></create_file>
<execute_command><command>command to run</command></execute_command>

CRITICAL: You MUST include a create_file action for every file that needs to be created. Do NOT assume files are already created.
Start immediately with the actions."""
        saved_messages = self.messages[:]
        self.messages = []
        response = self.chat(prompt)
        self.messages = saved_messages
        print(f"\nHermes: {response}\n")

        try:
            import json
            import re

            json_match = re.search(r'\{[\s\S]*\}', response)
            if json_match:
                try:
                    json_str = json_match.group(0)
                    data = json.loads(json_str)

                    if 'actions' in data:
                        print("[INFO] Executing actions from JSON...")
                        for action in data['actions']:
                            action_type = action.get('type')
                            print(f"[INFO] Executing: {action_type}")

                            if action_type == 'create_file':
                                file_path = action.get('file_path')
                                content = action.get('content', '')
                                if file_path:
                                    if not os.path.isabs(file_path):
                                        file_path = str(self.workspace / file_path)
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
                        print("[WARN] JSON found but no 'actions' key, trying XML parsing...")
                        self._parse_xml_response(response)
                except json.JSONDecodeError:
                    print("[WARN] Invalid JSON format, trying XML parsing...")
                    self._parse_xml_response(response)
            else:
                has_xml = '<create_file>' in response or '<execute_command>' in response or '<read_file>' in response
                has_tool = '```tool' in response
                if has_xml:
                    print("[INFO] Found XML format, parsing...")
                    self._parse_xml_response(response)
                elif has_tool:
                    print("[INFO] Found tool format, parsing...")
                    self._parse_tool_response(response)
                else:
                    print("[INFO] No structured format found, trying natural language parsing...")
                    self._parse_natural_language_response(response)
        except Exception as e:
            print(f"[ERROR] Failed to parse response: {e}")
            import traceback
            traceback.print_exc()
            has_xml = '<create_file>' in response or '<execute_command>' in response
            if has_xml:
                print("[INFO] Retrying with XML parsing...")
                try:
                    self._parse_xml_response(response)
                except Exception as e2:
                    print(f"[ERROR] XML parsing also failed: {e2}")

        return response

    def _parse_xml_response(self, response):
        """Parse XML tool calls from response and execute actions"""
        import re

        executed = False

        create_file_tags = re.findall(r'<create_file>([\s\S]*?)</create_file>', response)
        for tag_content in create_file_tags:
            file_path_match = re.search(r'<file_path>(.+?)</file_path>', tag_content)
            content_match = re.search(r'<content>([\s\S]*?)</content>', tag_content)
            if file_path_match and content_match:
                file_path = file_path_match.group(1).strip()
                content = content_match.group(1).strip()
                if not os.path.isabs(file_path):
                    file_path = str(self.workspace / file_path)
                print(f"[INFO] Executing: create_file -> {file_path}")
                result = self.create_file(file_path, content)
                print(f"[RESULT] {result}")
                executed = True
            else:
                print(f"[WARN] create_file tag missing file_path or content")

        execute_command_tags = re.findall(r'<execute_command>([\s\S]*?)</execute_command>', response)
        for tag_content in execute_command_tags:
            command_match = re.search(r'<command>(.+?)</command>', tag_content)
            if command_match:
                command = command_match.group(1).strip()
                print(f"[INFO] Executing: execute_command -> {command}")
                result = self.execute_command(command)
                print(f"[RESULT] {result}")
                executed = True
            else:
                print(f"[WARN] execute_command tag missing command")

        read_file_tags = re.findall(r'<read_file>([\s\S]*?)</read_file>', response)
        for tag_content in read_file_tags:
            file_path_match = re.search(r'<file_path>(.+?)</file_path>', tag_content)
            if file_path_match:
                file_path = file_path_match.group(1).strip()
                print(f"[INFO] Executing: read_file -> {file_path}")
                result = self.read_file(file_path)
                print(f"[RESULT] {result}")
                executed = True

        list_directory_tags = re.findall(r'<list_directory>([\s\S]*?)</list_directory>', response)
        for tag_content in list_directory_tags:
            dir_path_match = re.search(r'<dir_path>(.+?)</dir_path>', tag_content)
            if dir_path_match:
                dir_path = dir_path_match.group(1).strip()
                print(f"[INFO] Executing: list_directory -> {dir_path}")
                result = self.list_directory(dir_path)
                print(f"[RESULT] {result}")
                executed = True

        if not executed:
            print("[WARN] XML format detected but no actionable tags found")
            print(f"[DEBUG] Response preview: {response[:300]}")

    def _parse_tool_response(self, response):
        """Parse tool format responses and execute actions"""
        import re
        
        print("[DEBUG] Parsing tool format response...")
        print(f"[DEBUG] Response length: {len(response)}")
        
        # Extract tool calls from ```tool format with more flexible matching
        # Match any code block that contains tool calls
        tool_matches = re.findall(r'```\s*tool\s*[\s\S]*?```', response)
        
        print(f"[DEBUG] Found {len(tool_matches)} tool blocks")
        
        if tool_matches:
            print("[INFO] Executing actions from tool format...")
            for i, tool_block in enumerate(tool_matches):
                print(f"[DEBUG] Tool block {i+1}: {tool_block[:100]}...")
                # Remove tool block markers
                tool_content = tool_block.replace('```tool', '').replace('```', '').strip()
                tool_content = tool_content.replace('```\ntool', '').strip()
                
                # Extract tool name and parameters
                lines = tool_content.strip().split('\n')
                print(f"[DEBUG] Extracted lines: {lines}")
                
                if lines:
                    # First line is tool name
                    tool_name = lines[0].strip()
                    print(f"[INFO] Executing: {tool_name}")
                    
                    # Extract parameters
                    params = {}
                    for line in lines[1:]:
                        line = line.strip()
                        if ':' in line:
                            key, value = line.split(':', 1)
                            params[key.strip()] = value.strip()
                    
                    print(f"[DEBUG] Extracted params: {params}")
                    
                    if tool_name == 'execute_command':
                        command = params.get('command')
                        if command:
                            result = self.execute_command(command)
                            print(f"[RESULT] {result}")
                    elif tool_name == 'create_file':
                        file_path = params.get('file_path')
                        content = params.get('content', '')
                        if file_path:
                            # Convert to absolute path if needed
                            if not os.path.isabs(file_path):
                                file_path = str(self.workspace / file_path)
                            print(f"[DEBUG] Creating file: {file_path}")
                            result = self.create_file(file_path, content)
                            print(f"[RESULT] {result}")
                    elif tool_name == 'read_file':
                        file_path = params.get('file_path')
                        if file_path:
                            result = self.read_file(file_path)
                            print(f"[RESULT] {result}")
                    elif tool_name == 'list_directory':
                        dir_path = params.get('dir_path')
                        if dir_path:
                            result = self.list_directory(dir_path)
                            print(f"[RESULT] {result}")
        else:
            print("[ERROR] No tool calls found in tool format response")
            # Try alternative pattern matching
            print("[DEBUG] Trying alternative pattern matching...")
            # Look for any code blocks with tool-like content
            all_code_blocks = re.findall(r'```[\s\S]*?```', response)
            print(f"[DEBUG] Found {len(all_code_blocks)} total code blocks")
            for i, block in enumerate(all_code_blocks):
                print(f"[DEBUG] Code block {i+1}: {block[:100]}...")
    
    def _parse_natural_language_response(self, response):
        """Parse natural language response and execute actions"""
        import re
        
        # Try to extract file creation information from task description first
        import os
        task_file = "D:\HermesAgent\workspace\current_task.md"
        if os.path.exists(task_file):
            with open(task_file, 'r', encoding='utf-8') as f:
                task_content = f.read()
            
            # Extract file name from task description
            file_name_match = re.search(r'创建一个名为 `(.+?)` 的文件', task_content)
            if file_name_match:
                file_name = file_name_match.group(1).strip()
                
                # Extract Python code from response
                content_matches = re.findall(r'```python[\s\S]*?```', response)
                if content_matches:
                    content = content_matches[0].replace('```python', '').replace('```', '').strip()
                    
                    # Convert to absolute path
                    file_path = str(self.workspace / file_name)
                    
                    print(f"[INFO] Creating file from task description: {file_path}")
                    result = self.create_file(file_path, content)
                    print(f"[RESULT] {result}")
                    return
        
        # Fallback: try to extract from natural language
        file_matches = re.findall(r'```python[\s\S]*?#\s*(.+?)\s*[\s\S]*?```', response)
        content_matches = re.findall(r'```python[\s\S]*?```', response)
        
        if file_matches and content_matches:
            for file_name, content_block in zip(file_matches, content_matches):
                # Extract file path
                file_path = file_name.strip()
                # Extract content (remove markdown code block)
                content = content_block.replace('```python', '').replace('```', '').strip()
                
                # Convert to absolute path
                if not os.path.isabs(file_path):
                    file_path = str(self.workspace / file_path)
                
                print(f"[INFO] Creating file from natural language: {file_path}")
                result = self.create_file(file_path, content)
                print(f"[RESULT] {result}")
        
        # Extract command execution
        command_matches = re.findall(r'\`\`\`\s*(.+?)\s*\`\`\`', response)
        if command_matches:
            for command in command_matches:
                if command.strip() and not command.strip().startswith('#'):
                    print(f"[INFO] Executing command from natural language: {command}")
                    result = self.execute_command(command)
                    print(f"[RESULT] {result}")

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
                            print("Thinking...")
                            self.execute_task(task_content)
                            continue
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