from fastapi import FastAPI, UploadFile, HTTPException
import os
import shutil
import sys

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ocr import extract_text
from ner import fintech_ner, classify_doc

app = FastAPI()

@app.post("/api/upload")
@app.post("/api/upload/")
async def upload(file: UploadFile):
    """Upload and process financial documents"""
    try:
        # Use /tmp for Vercel serverless (ephemeral filesystem)
        temp_dir = "/tmp/nlp_uploads"
        os.makedirs(temp_dir, exist_ok=True)
        
        filename = os.path.basename(file.filename) if file.filename else "document"
        if not filename:
            raise HTTPException(status_code=400, detail="Invalid filename")

        path = os.path.join(temp_dir, filename)
        
        # Save uploaded file
        with open(path, "wb") as f:
            content = await file.read()
            f.write(content)

        # Process document
        text = extract_text(path)
        entities = fintech_ner(text)
        doc_type = classify_doc(text)

        # Clean up temp file
        if os.path.exists(path):
            os.remove(path)

        return {
            "status": "success",
            "type": doc_type,
            "entities": entities,
            "text": text
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Processing error: {str(e)}")

@app.get("/api/health")
async def health():
    """Health check endpoint"""
    return {"status": "healthy", "service": "FinTech Document Parser"}

@app.get("/")
async def root():
    """Root endpoint"""
    return {"message": "FinTech Document Parser API - Use /api/upload or /api/health"}
