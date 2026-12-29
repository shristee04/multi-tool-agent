import ast
import operator
from ddgs import DDGS
from pathlib import Path

folder= (Path(__file__).parent/"workspace").resolve()
folder.mkdir(exist_ok=True)

math_operators= {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul, 
        ast.Div: operator.truediv, 
        ast.USub: operator.neg
        
    }

def solve(part):
    if isinstance(part, ast.Constant) and type(part.value) in (int, float):
        return part.value

    if isinstance(part, ast.UnaryOp) and isinstance(part.op, ast.USub):
        return -solve(part.operand)

    if isinstance(part, ast.BinOp) and type(part.op) in math_operators:
        left = solve(part.left)
        right = solve(part.right)
        do_math = math_operators[type(part.op)]
        return do_math(left, right)

    raise ValueError("unsupported expression")


def calculator(expression):
    tree = ast.parse(expression, mode="eval")
    return str(solve(tree.body))


def web_search(query):
    results = DDGS().text(query, max_results=4)
    lines=[]
    for item in results:
        lines.append(f"{item['title']}: {item['body']}, {item['href']}")
    return "\n".join(lines)

def get_path(name):
    path= (folder/ name).resolve()
    if not path.is_relative_to(folder):
        raise ValueError("file is outside workspace")
    return path

def read_file(name):
    return get_path(name).read_text(encoding="utf-8")


def write_file( name, content):
    path= get_path(name)
    if path.exists():
        return "path already exists"
    path.write_text(content, encoding="utf-8")
    return "saved"

functions= {
    "calculator": calculator,
    "web_search": web_search,
    "read_file": read_file,
    "write_file": write_file
}

def describe_tools(name, description, inputs):
    properties={}
    for item in inputs:
        properties[item]= {"type": "string"}

    return {
        "type": "function",
        "function": {
            "name": name,
            "description": description,
            "parameters": {
                "type": "object", 
                "properties": properties,
                "required": inputs
            },
        },
    }


tool_list= [
    describe_tools("calculator", "Use the calculator tool to solve a math expression", ["expression"]),
    describe_tools("web_search", "search the query", ['query']),
    describe_tools("read_file", "read a file", ['name']),
    describe_tools("write_file", "create a new file", ['name', 'content']),


]
