from fastapi import FastAPI


app = FastAPI(
    title="SupportOps AI Agent",
    description="An AI-powered customer support assistant.",
    version="0.1.0",
)


@app.get("/") #home page
async def root() -> dict[str, str]:
    return {"message": "SupportOps AI Agent is running"}


@app.get("/health") #health page
async def health_check() -> dict[str, str]:
    return {"status": "healthy"}
#Learn about decorators