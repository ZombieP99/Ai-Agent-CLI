import subprocess
import os

def run_python_file(working_directory: str, file_path: str, args: list[str] = []) -> str:
    # Security check
    abs_working = os.path.abspath(working_directory)
    full_path = os.path.join(abs_working, file_path)
    
    if not os.path.abspath(full_path).startswith(abs_working):
        return f"Error: Cannot access '{file_path}' as it is outside the permitted working directory"
    
    if not os.path.exists(full_path):
        return f"Error: File not found or is not a regular file: \"{file_path}\""
    
    if not file_path.endswith(".py"):
        return f"Error: '{file_path}' is not a Python file"

    try:
        result = subprocess.run(
            ["python3", file_path] + args,
            cwd=abs_working,
            capture_output=True,
            text=True,
            timeout=30
        )
        output = ""
        if result.stdout:
            output += result.stdout
        if result.stderr:
            output += result.stderr
        return output if output else f"File '{file_path}' executed successfully with no output"
    except subprocess.TimeoutExpired:
        return "Error: Execution timed out"
    except Exception as e:
        return f"Error: {str(e)}"

from google.genai import types
schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Run a Python file and return its output",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path to the Python file to run",
            ),
        },
        required=["file_path"],
    ),
)
