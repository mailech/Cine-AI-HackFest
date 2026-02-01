import google.generativeai as genai
import PIL.Image
import os

def get_style():
    genai.configure(api_key='AIzaSyA63IMb5zHCQTaGsVg6nx-O336Xl8sAJ-w')
    model = genai.GenerativeModel('gemini-1.5-flash')
    
    img1 = PIL.Image.open('ref_frame_1.jpg')
    img2 = PIL.Image.open('ref_frame_2.jpg')
    
    prompt = (
        "Analyze these two frames from a high-end action movie sequence. "
        "I need to recreate this EXACT visual style in a text-to-image generator. "
        "Describe the lighting (e.g., volumetric, high contrast), the camera work (e.g., anamorphic, shutter speed), "
        "the texture (e.g., film grain, lens dirt, grit), and the color palette (e.g., teal and orange, desaturated). "
        "Provide a single, powerful 'Style Block' of keywords separated by commas that I can add to any prompt."
    )
    
    response = model.generate_content([prompt, img1, img2])
    print("STYLE_BLOCK_START")
    print(response.text)
    print("STYLE_BLOCK_END")

if __name__ == "__main__":
    get_style()
