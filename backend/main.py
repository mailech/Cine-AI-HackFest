import os
# --- CLEAN TERMINAL FOR HACKATHON ---
os.environ["GRPC_VERBOSITY"] = "ERROR"
os.environ["GLOG_minloglevel"] = "2"
# ------------------------------------

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Optional
import random
import traceback

# Import Mock Logic Modules (simulating AI services)
from intake import process_pitch
from understanding import analyze_scene
from variants import generate_variants
from images import generate_image_urls
from cameras import generate_camera_views
from risk import calculate_risks
from recommendation import generate_recommendation
from fastapi.responses import FileResponse
from video_engine import generate_video_clip

app = FastAPI(title="CineRisk AI Backend")

# CORS setup for React Frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all for hackathon demo
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class SceneRequest(BaseModel):
    scene_prompt: str

@app.post("/analyze-scene")
async def analyze_scene_endpoint(request: SceneRequest):
    # 1. Intake
    pitch = process_pitch(request.scene_prompt)
    
    # 2. Understanding
    scene_data = analyze_scene(pitch)
    scene_data["raw_prompt"] = pitch # Inject raw prompt for video engine context
    
    # 3. Variants (Location-based)
    variants = generate_variants(scene_data)
    
    # 4. Images (Previz)
    # Mutates variants to add image_url
    variants_with_images = generate_image_urls(pitch, variants)
    
    # 5. Camera Views
    # Mutates variants to add camera_views dictionary
    full_variants = generate_camera_views(pitch, variants_with_images)
    
    # 6. Risk & Feasibility
    # Mutates variants to add risk_analysis
    analyzed_variants = calculate_risks(scene_data, full_variants)
    
    # 7. Recommendation
    recommendation = generate_recommendation(analyzed_variants)
    
    return {
        "scene_data": scene_data,
        "variants": analyzed_variants,
        "recommendation": recommendation
    }

@app.post("/generate-video")
async def generate_video_endpoint(request: dict):
    # Expects {"scene_data": {...}, "variant_id": "A", "camera_view": "top_view"}
    try:
        scene = request.get("scene_data", {})
        vid = request.get("variant_id", "A")
        cam = request.get("camera_view", "eagle_view")
        
        # This now generates both the MP4 and the JSON report
        video_path = generate_video_clip(scene, vid, cam)
        
        if not video_path or not os.path.exists(video_path):
             raise HTTPException(status_code=500, detail="Failed to generate video file.")

        # Extract the unique ID from path to find the report
        # final_[id].mp4
        report_id = os.path.basename(video_path).replace("final_", "").replace(".mp4", "")
        
        return FileResponse(
            video_path, 
            media_type="video/mp4", 
            filename=f"preview_{vid}.mp4",
            headers={"X-Report-ID": report_id, "Access-Control-Expose-Headers": "X-Report-ID"}
        )
    except Exception as e:
        print(f"Video Gen Error: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/get-video-report/{report_id}")
async def get_video_report(report_id: str):
    path = os.path.abspath(f"temp_assets/risk_report_{report_id}.json")
    if os.path.exists(path):
        return FileResponse(path)
    raise HTTPException(status_code=404, detail="Report not found")

from regeneration import RegenerationRequest, generate_single_view
from fastapi import APIRouter # Ensure this wasn't missed if used

# ... existing code ...

@app.post("/regenerate-image")
async def regenerate_image_endpoint(request: RegenerationRequest):
    """
    Chained pipeline endpoint to regenerate a specific camera view.
    """
    try:
        new_url = generate_single_view(
            request.scene_prompt, 
            request.variant_id, 
            request.camera_view
        )
        return {"image_url": new_url}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
