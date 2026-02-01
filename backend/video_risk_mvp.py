import torch
from diffusers import DiffusionPipeline
from diffusers.utils import export_to_video
import imageio

# ---------------------------------------------------------
# 1. RISK ANALYSIS MODULE
# ---------------------------------------------------------
def risk_analysis(text):
    text = text.lower()

    # Rule-based mapping
    risk_map = {
        "night": "Low visibility",
        "rain": "Slippery surface",
        "fire": "Burn hazard",
        "bike": "Accident risk",
        "construction": "Fall from height",
        "crowd": "Stampede risk",
        "water": "Drowning risk"
    }

    # Find risks
    risks = [risk for key, risk in risk_map.items() if key in text]

    # Determine level
    if len(risks) >= 3:
        level = "HIGH"
    elif len(risks) == 2:
        level = "MEDIUM"
    elif len(risks) == 1:
        level = "LOW"
    else:
        level = "MINIMAL"

    return {
        "risk_level": level,
        "risks": risks
    }

# ---------------------------------------------------------
# 2. TEXT-TO-VIDEO GENERATION
# ---------------------------------------------------------
def generate_video_with_risks(prompt, output_filename="output.mp4"):
    print(f"🔄 Initializing ModelScope 1.7B for: '{prompt}'...")
    
    # Load Pipeline (Pretrained)
    # Note: Requires CUDA (GPU). If CPU, remove torch_dtype and device call.
    device = "cuda" if torch.cuda.is_available() else "cpu"
    dtype = torch.float16 if device == "cuda" else torch.float32
    
    try:
        pipe = DiffusionPipeline.from_pretrained(
            "damo-vilab/text-to-video-ms-1.7b",
            torch_dtype=dtype,
            variant="fp16" if device == "cuda" else None
        )
        pipe = pipe.to(device)
        pipe.enable_model_cpu_offload() # Saves VRAM
    except Exception as e:
        print(f"❌ Model Load Error: {e}")
        return

    # Generate
    print("🎬 Generating frames...")
    video_frames = pipe(
        prompt,
        num_frames=16,
        height=256,
        width=256,
        num_inference_steps=25
    ).frames[0] # pipe returns a batch, take first

    # Save
    print(f"💾 Saving to {output_filename}...")
    export_to_video(video_frames, output_filename, fps=8)
    
    # 3. REPORT
    report = risk_analysis(prompt)
    print("\n" + "="*30)
    print("✅ GENERATION COMPLETE")
    print("="*30)
    print(f"🎥 Video File: {output_filename}")
    print(f"⚠️ Risk Level: {report['risk_level']}")
    print(f"📋 Detected Risks: {', '.join(report['risks']) if report['risks'] else 'None'}")
    print("="*30)

# ---------------------------------------------------------
# MAIN EXECUTION
# ---------------------------------------------------------
if __name__ == "__main__":
    # Example usage
    user_prompt = input("Enter scene description (or press Enter for default): ")
    if not user_prompt:
        user_prompt = "A man riding a bike at night in rain"
    
    generate_video_with_risks(user_prompt)
