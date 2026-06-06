import os
from google.genai import types
def get_file_content(working_directory: str, file_path: str) -> str:
    try:
        absolute_path = os.path.abspath(working_directory)
        target_directory = os.path.normpath(os.path.join(absolute_path, file_path))
        valid_target_dir = os.path.commonpath([absolute_path, target_directory]) == absolute_path
        if not valid_target_dir:
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
        if not os.path.isfile(target_directory):
            return f'Error: File not found or is not a regular file: "{file_path}"'
        MAX_CHARS = 10000

        with open(target_directory, "r") as f:
            file_content_string = f.read(MAX_CHARS)
        
            if f.read(1):
                file_content_string += f'[...File "{file_path}" truncated at {MAX_CHARS} characters]'
        
    except:
        return f"Error: encountered an error when getting the contents of file {file_path}"
    return file_content_string
schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Reads and returns the contents of a file. Returns up to 10,000 characters and indicates if the file was truncated.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The relative path to the file to read within the permitted directory.",
            ),
        },
        required=["file_path"],
    ),
)