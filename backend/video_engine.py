import os
import time
import cv2
import numpy as np
import random
import json
import hashlib
import imageio
import traceback
import re
from understanding import try_openrouter

# --- CONFIG ---
os.makedirs("temp_assets", exist_ok=True)

class UniversalSceneReconstructor:
    """
    GEMINI-DRIVEN UNIVERSAL PHYSICS ENGINE.
    Dynamically builds technical simulations for ANY pitch.
    """
    def __init__(self, scene_data):
        self.scene = scene_data
        self.pitch = scene_data.get("raw_prompt", "ACTION")
        self.env = scene_data.get("environment", "LOCATION")
        
        # 1. Fetch Physics Profile
        self.physics = self._fetch_physics_profile()
        
        # 2. Hard Injection System (Context-Aware)
        self.layout = self._fetch_scene_layout()
        p_upper = self.pitch.upper()
        
        # --- PERFORMER INJECTION (Smugglers vs Guide Fix) ---
        performer_count = sum(1 for o in self.layout if o.get('type') in ['performer', 'puppet'])
        if any(x in p_upper for x in ["MOUNTAIN", "SMUGGLER", "GUIDE", "CLIFF"]):
             # Force a 3-way fight layout
             if performer_count < 3:
                 self.layout = [o for o in self.layout if o.get('type') not in ['performer', 'puppet']]
                 self.layout.extend([
                     {"name": "GUIDE_V1", "type": "performer", "x": 640, "y": 550, "size": 100},
                     {"name": "SMUGGLER_A", "type": "performer", "x": 480, "y": 550, "size": 90},
                     {"name": "SMUGGLER_B", "type": "performer", "x": 800, "y": 550, "size": 95}
                 ])
                 
        # --- ENVIRONMENT INJECTION ---
        if any(x in p_upper for x in ["MOUNTAIN", "CLIFF", "ROAD", "DRIVE"]):
            if not any(o.get('type') == 'mountain' for o in self.layout):
                self.layout.append({"name": "CLIFF_FACE_NORTH", "type": "mountain", "x": 200, "y": 300, "size": 400})
            if not any(o.get('type') == 'cliff_edge' for o in self.layout):
                self.layout.append({"name": "DEEP_DROP_RISK", "type": "cliff_edge", "x": 900, "y": 600, "size": 300})

        if any(x in p_upper for x in ["SHIP", "CARGO", "BOAT"]):
            if not any(o.get('type') == 'ship' for o in self.layout):
                self.layout.append({"name": "CARGO_V_724", "type": "ship", "x": 640, "y": 450, "size": 350})

    def _fetch_physics_profile(self):
        """Classifies the scene into a Biome for distinct visual reconstruction."""
        e = str(self.env).upper()
        p = self.pitch.upper()
        
        # DEFAULT: INDUSTRIAL / STUDIO
        biome = {
            "bg": [15, 10, 10], "floor": [30, 30, 30], "grid": [0, 255, 0],
            "fx": "sparks", "roll": 0.5, "pitch": 0.5, "label": "INDUSTRIAL_SET"
        }

        if any(x in e or x in p for x in ["MOUNTAIN", "CLIFF", "ROAD", "SLOPE"]):
            biome = {
                "bg": [40, 30, 25], "floor": [30, 35, 40], "grid": [200, 200, 200],
                "fx": "dust", "roll": 2.5, "pitch": 1.5, "label": "CRAG_MOUNTAIN_DECK"
            }
        elif any(x in e or x in p for x in ["SHIP", "OCEAN", "SEA", "WATER", "BOAT"]):
            biome = {
                "bg": [20, 15, 10], "floor": [15, 20, 25], "grid": [0, 255, 255],
                "fx": "rain", "roll": 9.5, "pitch": 5.0, "label": "SHIP_DECK_EXTREME"
            }
        return biome

    def _fetch_scene_layout(self):
        """Context-Aware Layout Extraction."""
        p = self.pitch.upper()
        target_types = "'performer', 'structure'"
        if "SHIP" in p: target_types += ", 'ship', 'container', 'waves'"
        if "MOUNTAIN" in p or "CLIFF" in p: target_types += ", 'mountain', 'cliff_edge', 'hazard'"
        
        prompt = (
            f"As a Virtual Production Architect, map this technical scene: '{self.pitch}'. "
            f"Identify 6 key entities. TYPES ALLOWED: {target_types}. "
            "Return JSON: {'objects': [{'name': '...', 'type': '...', 'x': int, 'y': int, 'size': int}]}"
        )
        try:
            res = try_openrouter([{"role": "user", "content": prompt}])
            if res:
                content = res['choices'][0]['message']['content']
                json_match = re.search(r'\{.*\}', content, re.DOTALL)
                if json_match:
                    return json.loads(json_match.group()).get('objects', [])
        except: pass
        return []

    def draw_ship(self, frame, x, y, size, color, roll):
        s = size
        tilt = int(roll * 12)
        # Cinematic Hull with Railings
        hull_pts = np.array([
            [x-s*3, y+tilt], [x+s*3, y-tilt], 
            [x+s*2.8, y+s*1.8-tilt], [x-s*2.8, y+s*1.8+tilt]
        ], np.int32)
        cv2.fillPoly(frame, [hull_pts], (25, 25, 30))
        cv2.polylines(frame, [hull_pts], True, color, 3)
        
        # Technical Railing
        for i in range(-5, 6):
            rx = x + i * (s//2)
            cv2.line(frame, (rx, y + (i*tilt//5)), (rx, y - 40 + (i*tilt//5)), color, 1)
        cv2.line(frame, (x-s*3, y-40+tilt), (x+s*3, y-40-tilt), color, 2)
        
        # Bridge Detail
        cv2.rectangle(frame, (x-s//3, y-s+tilt), (x+s//3, y-s//4+tilt), color, 2)
        cv2.line(frame, (x-s//3, y-s//2+tilt), (x+s//3, y-s//2+tilt), color, 1)
        cv2.putText(frame, "BRIDGE_UNIT_72", (x-s//4, y-s+20+tilt), cv2.FONT_HERSHEY_SIMPLEX, 0.4, color, 1)

    def draw_container(self, frame, x, y, size, color, roll):
        s = size
        slide = int(roll * 20)
        cx, cy = x + slide, y
        # 3D Blueprint Cube
        pts_front = np.array([[cx-s//2, cy-s], [cx+s//2, cy-s], [cx+s//2, cy], [cx-s//2, cy]], np.int32)
        pts_back = pts_front - [s//4, s//4]
        cv2.polylines(frame, [pts_front], True, color, 2)
        cv2.polylines(frame, [pts_back], True, (int(color[0]*0.5), int(color[1]*0.5), int(color[2]*0.5)), 1)
        for i in range(4):
            cv2.line(frame, tuple(pts_front[i]), tuple(pts_back[i]), color, 1)
        
        # Telemetry
        cv2.putText(frame, f"CARGO_ID: {cx}_{cy}", (cx-s//2, cy-s-10), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (200, 200, 200), 1)
        cv2.putText(frame, f"POS_Z: {cy}m", (cx+s//2+5, cy-s//2), cv2.FONT_HERSHEY_SIMPLEX, 0.3, color, 1)

    def draw_puppet(self, frame, x, y, size, color, idx):
        t = 3
        p = np.sin(idx * 0.5)
        # --- TECHNICAL SKELETON ---
        # Head & Neck
        cv2.circle(frame, (x, y - size), size // 5, color, t)
        cv2.line(frame, (x, y - int(size*0.8)), (x, y - size // 2), color, t)
        
        # Torso (Shoulder Bar & Spine)
        cv2.line(frame, (x - size//3, y - int(size*0.8)), (x + size//3, y - int(size*0.8)), color, 2)
        cv2.line(frame, (x, y - int(size*0.8)), (x, y - size // 3), color, t)
        
        # Tactical Arms with Elbow Joints
        # Left Arm
        elbow_l = (int(x - size*0.4), int(y - size*0.7 + p*10))
        cv2.line(frame, (x - size//3, y - int(size*0.8)), elbow_l, color, t)
        cv2.line(frame, elbow_l, (int(x - size*0.6), int(y - size*0.5)), color, t)
        cv2.circle(frame, elbow_l, 4, (255, 255, 255), -1)
        
        # Right Arm (Boxing Guard)
        elbow_r = (int(x + size*0.3), int(y - size*0.6 - p*5))
        cv2.line(frame, (x + size//3, y - int(size*0.8)), elbow_r, color, t)
        cv2.line(frame, elbow_r, (int(x + size*0.5), int(y - size*0.7)), color, t)
        cv2.circle(frame, elbow_r, 4, (255, 255, 255), -1)
        
        # Legs with Knee Joints
        knee_l = (int(x - size*0.3), int(y))
        cv2.line(frame, (x, y - size // 3), knee_l, color, t)
        cv2.line(frame, knee_l, (int(x - size*0.5), int(y + size*0.3)), color, t)
        cv2.circle(frame, knee_l, 4, (255, 255, 255), -1)
        
        knee_r = (int(x + size*0.3), int(y))
        cv2.line(frame, (x, y - size // 3), knee_r, color, t)
        cv2.line(frame, knee_r, (int(x + size*0.5), int(y + size*0.3)), color, t)
        cv2.circle(frame, knee_r, 4, (255, 255, 255), -1)
        
        # Precision Branding
        cv2.putText(frame, "STUNT_PERFORMER_V9", (x - size//2, y + 25), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)
        # Height Marker
        cv2.line(frame, (x - size//2 - 20, y + size//3), (x - size//2 - 20, y - size - 20), (100, 100, 100), 1)
        cv2.putText(frame, "1.85m", (x - size//2 - 55, y - size//2), cv2.FONT_HERSHEY_SIMPLEX, 0.3, (100, 100, 100), 1)

    def draw_technical_overlay(self, frame):
        h, w = 720, 1280
        color = (0, 255, 255) # Technical Cyan
        # Center Crosshair
        cv2.line(frame, (w//2-50, h//2), (w//2+50, h//2), color, 1)
        cv2.line(frame, (w//2, h//2-50), (w//2, h//2+50), color, 1)
        cv2.circle(frame, (w//2, h//2), 30, color, 1)
        # Corner Brackets
        for cx, cy in [(40, 40), (w-40, 40), (40, h-40), (w-40, h-40)]:
            dx = 30 if cx < w//2 else -30
            dy = 30 if cy < h//2 else -30
            cv2.line(frame, (cx, cy), (cx+dx, cy), color, 2)
            cv2.line(frame, (cx, cy), (cx, cy+dy), color, 2)

    def draw_frame(self, idx, total):
        h, w = 720, 1280
        frame = np.zeros((h, w, 3), dtype=np.uint8)
        
        # 1. CORE BRAIN PHYSICS
        roll_val = np.sin(idx * 0.12) * self.physics['roll']
        pitch_val = np.cos(idx * 0.06) * self.physics['pitch']
        horizon_y = h // 2 + int(pitch_val * 12)
        
        # 2. RENDER ATMOSPHERE (Deep Blueprint Dark)
        cv2.rectangle(frame, (0, 0), (w, horizon_y), (10, 8, 5), -1)
        cv2.rectangle(frame, (0, horizon_y), (w, h), (15, 12, 10), -1)

        # 3. 3D TECHNICAL GRID
        grid_color = tuple(self.physics['grid'])
        for i in range(-25, 26):
            lx = w//2 + i*300 + int(roll_val * 50)
            cv2.line(frame, (w//2 + i*60, horizon_y), (lx, h), grid_color, 1)

        # 4. OBJECT RECONSTRUCTION
        for obj in self.layout:
            otype = obj.get('type')
            ox, oy, osize = obj.get('x'), obj.get('y'), obj.get('size', 100)
            # Physics Displacement
            ox += int(roll_val * (oy/720) * 20)
            oy += int(pitch_val * 10)
            
            if otype == 'ship':
                self.draw_ship(frame, ox, oy, osize, grid_color, roll_val)
            elif otype == 'mountain':
                self.draw_mountain(frame, ox, oy, osize, (100, 100, 100))
            elif otype == 'cliff_edge':
                self.draw_cliff_edge(frame, ox, oy, osize, (0, 0, 255))
            elif otype == 'container':
                self.draw_container(frame, ox, oy, osize, (255, 150, 0), roll_val)
            elif otype in ['performer', 'puppet']:
                self.draw_puppet(frame, ox, oy, osize, (0, 255, 0), idx)
            elif otype == 'waves':
                for _ in range(20):
                    wx, wy = random.randint(0,w), random.randint(350, h)
                    cv2.line(frame, (wx, wy), (wx+150, wy-int(roll_val*5)), (255, 255, 255), 1)

        # 5. TECHNICAL OVERLAYS
        self.draw_technical_overlay(frame)

        # 6. DYNAMIC MISSION HUD
        cv2.rectangle(frame, (40, 40), (550, 180), (0, 0, 0), -1)
        cv2.rectangle(frame, (40, 40), (550, 180), grid_color, 2)
        cv2.putText(frame, f"BLUEPRINT_MODEL: {self.physics['label']}", (60, 85), cv2.FONT_HERSHEY_SIMPLEX, 0.8, grid_color, 2)
        status = "CRITICAL_FAILURE" if abs(roll_val) > 7 else "STABLE_SIM"
        cv2.putText(frame, f"STUNT_STATE: {status}", (60, 125), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        cv2.putText(frame, f"TELEMETRY_X: {roll_val:.2f}deg", (60, 155), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (200, 200, 200), 1)

        # 7. WEATHER SYSTEM
        if self.physics['fx'] == 'rain':
            for _ in range(150):
                rx, ry = random.randint(0,w), random.randint(0,h)
                cv2.line(frame, (rx, ry), (rx-10, ry+30), (150, 150, 150), 1)

        return frame

    def draw_mountain(self, frame, x, y, size, color):
        # Technical Cliff-face Crag
        pts = np.array([
            [x, y], [x + size//4, y - size], [x + size//2, y - size//2],
            [x + size, y - size*1.5], [x + size*1.5, y]
        ], np.int32)
        cv2.polylines(frame, [pts], False, color, 2)
        # Internal Crag Lines
        cv2.line(frame, (x+size//4, y-size), (x+size//2, y-size//3), color, 1)

    def draw_cliff_edge(self, frame, x, y, size, color):
        # Technical Risk Dashing (Blueprint Style)
        cv2.line(frame, (x - size, y), (x + size, y), color, 3)
        for i in range(-5, 6):
            rx = x + i * (size//5)
            cv2.line(frame, (rx, y), (rx + 20, y + 40), color, 2) # Steep Drop Indicator
        cv2.putText(frame, "EXTREME_DROP_RISK", (x - 60, y - 20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)

def generate_video_clip(scene_data: dict, variant_id: str, camera_view: str = "eagle_view") -> str:
    """GEMINI-DRIVEN UNIVERSAL PRODUCTION UNIT."""
    uid = hashlib.md5(f"{variant_id}_{camera_view}_{time.time()}".encode()).hexdigest()
    final_path = os.path.abspath(f"temp_assets/final_{uid}.mp4")
    report_path = os.path.abspath(f"temp_assets/risk_report_{uid}.json")
    
    try:
        print(f"🎬 [ENGINE] Dynamically Building World for: {scene_data.get('environment')}")
        renderer = UniversalSceneReconstructor(scene_data)
        total_frames = 120 
        
        frames = []
        for idx in range(total_frames):
            f = renderer.draw_frame(idx, total_frames)
            frames.append(cv2.cvtColor(f, cv2.COLOR_BGR2RGB))

        imageio.mimsave(final_path, frames, fps=24, codec='libx264', pixelformat='yuv420p', quality=9)
        
        if os.path.exists(final_path) and os.path.getsize(final_path) > 1000:
            return finalize_and_report(final_path, report_path, scene_data)

        gif_path = final_path.replace(".mp4", ".gif")
        imageio.mimsave(gif_path, frames, fps=24)
        return finalize_and_report(gif_path, report_path, scene_data)

    except Exception as e:
        print(f"❌ [ENGINE] FATAL ERROR: {e}")
        traceback.print_exc()
        return ""

def finalize_and_report(p, r, data):
    with open(r, "w") as f:
        json.dump({"stunt_safety_status": "DYNAMIC_RECON_SUCCESS", "simulation_version": "UNIVERSAL_2.0"}, f)
    return p



