import google.generativeai as genai
import time
import sys

def analyze():
    genai.configure(api_key='AIzaSyA63IMb5zHCQTaGsVg6nx-O336Xl8sAJ-w')
    file_path = 'c:/Users/SRIDHAR RAO/OneDrive/Desktop/Cine-AI/Train_Fight_Video_Generation.mp4'
    print(f"Uploading {file_path}...")
    video_file = genai.upload_file(path=file_path)
    
    while video_file.state.name == 'PROCESSING':
        time.sleep(2)
        video_file = genai.get_file(video_file.name)
        sys.stdout.write('.')
        sys.stdout.flush()
    print("\nProcessing complete.")
    
    model = genai.GenerativeModel('gemini-1.5-flash')
    response = model.generate_content([
        "Analyze this video and describe its visual style, cinematic techniques (angles, lighting, motion), and the specific aesthetic. "
        "Provide a long, detailed comma-separated list of keywords for a high-end text-to-image generator to recreate this exact look.",
        video_file
    ])
    
    print("ANALYSIS_START")
    print(response.text)
    print("ANALYSIS_END")

if __name__ == "__main__":
    analyze()
