# backend/main.py
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from ai_router import generate_cad_script
from cad_compiler import compile_and_export

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

@app.post("/generate")
async def generate_component(
    model: str = Form(...),           # e.g., "deepseek/deepseek-chat", "gemini/gemini-2.5-pro", "openrouter/anthropic/claude-3.7-sonnet"
    api_key: str = Form(""),
    base_url: str = Form(""),
    category: str = Form(...),
    prompt: str = Form(...),
    name: str = Form("BIM_Component"),
    image: UploadFile | None = File(None)
):
    try:
        img_bytes = await image.read() if image else None
        img_mime = image.content_type if image else "image/png"

        code = generate_cad_script(
            provider_model=model,
            api_key=api_key,
            base_url=base_url or None,
            category=category,
            prompt=prompt,
            image_bytes=img_bytes,
            image_mime=img_mime
        )
        files = compile_and_export(code, category, name)
        return {"status": "ok", "code": code, "files": files}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/download")
def download_file(path: str):
    return FileResponse(path)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8765)