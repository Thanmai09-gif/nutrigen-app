# nutrigen_api.py
from fastapi import FastAPI, File, UploadFile, Form
from fastapi.middleware.cors import CORSMiddleware
import numpy as np
import cv2
import torch
import math
import sys
import os

sys.path.append("/Users/gthanmai/nutrigen/Depth-Anything-V2")
from depth_anything_v2.dpt import DepthAnythingV2

app = FastAPI(title="NutriGEN API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load model 
MODEL = None

@app.on_event("startup")
async def startup():
    global MODEL
    print("Loading depth model...")
    model = DepthAnythingV2(
        encoder="vits",
        features=64,
        out_channels=[48, 96, 192, 384]
    )
    model.load_state_dict(
        torch.load(
            "checkpoints/depth_anything_v2_vits.pth",
            map_location="cpu"
        )
    )
    model.eval()
    MODEL = model
    print("Model ready!")

DENSITY = {
    "white_rice_cooked": 0.85,
    "chicken_breast_cooked": 0.90,
    "broccoli_cooked": 0.45,
    "brown_rice_cooked": 0.80,
    "salmon_fillet": 0.97,
    "lentils_cooked": 0.95,
    "pasta_cooked": 0.80,
    "egg_whole": 1.03,
    "potato_boiled": 1.00,
    "banana_raw": 0.94,
    "apple_raw": 0.75,
    "default": 0.80,
}

@app.post("/v1/analyze/image")
async def analyze_image(
    file: UploadFile = File(...),
    food_label: str = Form("default"),
    reference_width_cm: float = Form(26.0),
):
    # Read image
    contents = await file.read()
    arr = np.frombuffer(contents, np.uint8)
    bgr = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    h, w = bgr.shape[:2]

    # Preprocess
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0
    resized = cv2.resize(rgb, (518, 518))
    mean = np.array([0.485, 0.456, 0.406])
    std  = np.array([0.229, 0.224, 0.225])
    normalised = (resized - mean) / std
    tensor = torch.from_numpy(
        normalised.transpose(2, 0, 1)
    ).unsqueeze(0).float()

    # Run depth model
    with torch.no_grad():
        depth = MODEL(tensor)

    depth_np = depth.squeeze().numpy()
    d_min, d_max = depth_np.min(), depth_np.max()
    if d_max - d_min > 1e-6:
        depth_np = (depth_np - d_min) / (d_max - d_min)

    # Estimate volume simply
    food_region = depth_np[depth_np > 0.5]
    if len(food_region) == 0:
        volume_cm3 = 100.0
    else:
        hfov = math.radians(70)
        focal = (518 / 2.0) / math.tan(hfov / 2.0)
        ref_px = 518 * 0.60
        ref_depth = focal * reference_width_cm / ref_px
        heights = np.clip(0.8 - food_region, 0, None) * ref_depth
        pixel_area = (ref_depth / focal) ** 2
        volume_cm3 = float(np.sum(heights * pixel_area))

    label = food_label.replace(" ", "_")
    density = DENSITY.get(label, DENSITY["default"])
    weight_grams = round(volume_cm3 * density, 1)

    return {
        "food_label": food_label,
        "weight_grams": weight_grams,
        "volume_cm3": round(volume_cm3, 2),
        "density_g_per_cm3": density,
        "estimated_calories": round(weight_grams * 1.5, 1),
        "message": "Analysis complete!"
    }

@app.get("/v1/health")
async def health():
    return {"status": "ok", "model_loaded": MODEL is not None}

@app.get("/")
async def root():
    return {"message": "NutriGEN API is running!"}
