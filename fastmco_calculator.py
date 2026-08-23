from fastmcp import FastMCP

mcp = FastMCP("calculator")


@mcp.tool()
def multiply(a:float , b:float)->float:
    """Multiplies two numbers
    args:a (float): first number
         b (float): second number
    returns: (float): product of a and b"""
    return a * b

@mcp.tool(
    name = "addition",
    description = "Add two numbers",
    tags = {"math", "arthimetic"}
)
def addition(x:float,y:float)->float:
    """Adds two numbers
    args:x (float): first number
         y (float): second number
    returns: (float): sum of x and y"""
    return x + y


@mcp.tool()
def subtract(a:float,b:float)->float:
    """
    Subtracts two numbers
    args:a (float): first number
         b (float): second number
    returns: (float): difference of a and b"""
    return a - b

@mcp.tool(
    name = "division",
    description = "Divides two numbers",
    tags = {"math", "arthimetic"}
)
def division(x:float,y:float)->float:
    """Divides two numbers
    args:x (float): first number
         y (float): second number
    returns: (float): quotient of x and y"""
    if y ==0:
        raise ValueError("cannot divide by zero")

    return x / y

if __name__ == '__main__':
    mcp.run() #STDIO by default