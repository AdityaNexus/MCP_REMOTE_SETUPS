import uvicorn
from fastapi import FastAPI
from fastapi_mcp import FastAPIMCP

app = FastAPI(title="calculator API")
mcp=FastAPIMCP(app)
@app.post("/multiply")
def multiply(a:float,b:float):
    return a*b
    
@app.post("/addition")
def addition(a:float,b:float):
    return a+b

@app.post("/subtract")
def subtract(a:float,b:float):
    return a-b

@app.post("/division")
def division(a:float,b:float):
    if b==0:
        raise ValueError("Cannot divide by zero")
    return a/b

mcp = FastAPIMCP(app,name = "calculator MCP")
mcp.mount()


if __name__ == "__main__":
    uvicorn.run(app,host = "localhost",port = 8000)