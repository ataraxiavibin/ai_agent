# run_python_file.py
#

from google import genai
from google.genai import types

import os
import subprocess

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes a python file with optional arguments",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        required=["file_path"],
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="A path to the .py file to be executed",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(
                    type=types.Type.STRING,
                ),
                description="Optional arguments to be passed",
            ),
        },
    ),
)

def run_python_file(working_directory, file_path, args=None):
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_file_path = os.path.normpath(os.path.join(working_dir_abs, file_path))
        valid_target = os.path.commonpath([working_dir_abs, target_file_path]) == working_dir_abs

        if not valid_target:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        if not os.path.isfile(target_file_path):
            return f'Error: "{file_path}" does not exist or is not a regular file'
        if not target_file_path.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'
        
        command = ["python", target_file_path]
        if args is not None:
            command.extend(args)
        str_command = " ".join(command)
        target_dir = os.path.dirname(target_file_path)

        proc = subprocess.run(str_command, shell=True, capture_output=True, text=True, timeout=30, cwd=target_dir)

        output = []
        if proc.returncode != 0:
            output.extend(f"Process exited with code {proc.returncode}")
        if proc.stdout is None and proc.stderr is None:
            output.extend("No output produced")
        else:
            output.extend(f"STDOUT: {proc.stdout}\n")
            output.extend(f"STDERR: {proc.stderr}")

        return "".join(output)
    except Exception as e:
        return f"Error: executing Python file: {e}"
