import os
import subprocess
from google.genai import types
def run_python_file(
    working_directory: str, file_path: str, args: list[str] | None = None
) -> str:
    absolute_path = os.path.abspath(working_directory)
    target_directory = os.path.normpath(os.path.join(absolute_path, file_path))
    valid_target_dir = os.path.commonpath([absolute_path, target_directory]) == absolute_path
    if not valid_target_dir:
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
    if not os.path.isfile(target_directory):
        return f'Error: "{file_path}" does not exist or is not a regular file'
    if not target_directory.endswith(".py"):
        return f'Error: "{file_path}" is not a Python file'
    command = ["python", target_directory]
    if not args is None:
        command.extend(args)
    process = subprocess.run(command, cwd=absolute_path, capture_output=True, timeout=30, text=True)
    output_string = "" 
    if process.returncode != 0:
        output_string += f"process exited with code {output_string}"
    else:
        pass
    if (process.stdout is None and process.stderr is None):
        output_string += "No output produced"
    else:
        if process.stderr is None:
            output_string += f"STDOUT: {process.stdout}"
        elif process.stdout is None:
            output_string += f"STDERR: {process.stderr}"
        else:
            output_string += f"STDOUT: {process.stdout} \nSTDERR: {process.stderr}"
    return output_string

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes a Python file within the permitted directory and returns its output. Has a 30-second timeout limit.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The relative path to the Python file to execute within the permitted directory.",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(type=types.Type.STRING),
                description="Optional command-line arguments to pass to the Python script.",
            ),
        },
        required=["file_path"],
    ),
)