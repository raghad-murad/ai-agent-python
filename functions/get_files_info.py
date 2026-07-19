import os
from google.genai import types

# To list the contents of a directory (names, sizes, dir/file)

# Like all tools, it is sandboxed to the working directory and always returns a string so the LLM can read the result

def get_files_info(working_directory: str, directory: str = ".") -> str:
    
    try:

        # Security check: resolve the path and make sure it stays
        # inside the working directory (blocks things like "../" or "/bin")
        working_dir_abs = os.path.abspath(working_directory)
        target_dir = os.path.normpath(os.path.join(working_dir_abs, directory))

        valid_target_dir = (
            os.path.commonpath([working_dir_abs, target_dir]) == working_dir_abs
        )
        if not valid_target_dir:
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'

        if not os.path.isdir(target_dir):
            return f'Error: "{directory}" is not a directory'

        # Build one line per item: name, size, and whether it's a directory
        lines = []
        for item in os.listdir(target_dir):
            item_path = os.path.join(target_dir, item)
            file_size = os.path.getsize(item_path)
            is_dir = os.path.isdir(item_path)
            lines.append(f"- {item}: file_size={file_size} bytes, is_dir={is_dir}")

        return "\n".join(lines)

    except Exception as e:
        # Errors are returned as strings, never raised, so the LLM can react
        return f"Error: {e}"


# Schema that tells the LLM how to call this tool
schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in a specified directory relative to the working directory, providing file size and directory status",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="Directory path to list files from, relative to the working directory (default is the working directory itself)",
            ),
        },
    ),
)