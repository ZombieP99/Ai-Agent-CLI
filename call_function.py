from collections.abc import Callable
from google.genai import types

# استيراد الدوال الفعلية من مجلد functions
from functions.get_files_info import get_files_info
from functions.get_file_content import get_file_content
from functions.write_file import write_file
from functions.run_python_file import run_python_file

# استيراد الـ schemas (التعريفات) للدوال
from functions.get_files_info import schema_get_files_info
from functions.get_file_content import schema_get_file_content
from functions.write_file import schema_write_file
from functions.run_python_file import schema_run_python_file

# تعريف الدوال المتاحة للـ LLM
available_functions = types.Tool(
    function_declarations=[
        schema_get_files_info,
        schema_get_file_content,
        schema_write_file,
        schema_run_python_file,
    ],
)

# خريطة أسماء الدوال إلى الدوال الفعلية
function_map: dict[str, Callable[..., str]] = {
    "get_files_info": get_files_info,
    "get_file_content": get_file_content,
    "write_file": write_file,
    "run_python_file": run_python_file,
}

def call_function(
    function_call: types.FunctionCall, verbose: bool = False
) -> types.Content:
    """
    استدعاء الدالة المناسبة بناءً على كائن FunctionCall
    """
    # الحصول على اسم الدالة
    function_name = function_call.name or ""
    
    # طباعة معلومات استدعاء الدالة
    if verbose:
        print(f"Calling function: {function_name}({function_call.args})")
    else:
        print(f" - Calling function: {function_name}")
    
    # التحقق من وجود الدالة في الخريطة
    if function_name not in function_map:
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_name,
                    response={"error": f"Unknown function: {function_name}"},
                )
            ],
        )
    
    # نسخ المعاملات وتعيين working_directory
    args = dict(function_call.args) if function_call.args else {}
    args["working_directory"] = "./calculator"
    
    # استدعاء الدالة
    try:
        function_result = function_map[function_name](**args)
    except Exception as e:
        # معالجة أي أخطاء أثناء تنفيذ الدالة
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_name,
                    response={"error": f"Function execution failed: {str(e)}"},
                )
            ],
        )
    
    # إرجاع نتيجة الدالة
    return types.Content(
        role="tool",
        parts=[
            types.Part.from_function_response(
                name=function_name,
                response={"result": function_result},
            )
        ],
    )
