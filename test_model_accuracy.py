"""
Test model accuracy on known images from each class
"""

import torch
import torch.nn as nn
from torchvision import models, transforms
from PIL import Image
import os
from pathlib import Path

# Configuration
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
MODEL_PATH = r"C:\Users\PRIYANSHU SHARMA\ET\solar\best_model.pth"
DATA_DIR = r"C:\Users\PRIYANSHU SHARMA\ET\solar\Faulty_solar_panel\train"

# Class names (alphabetical order)
CLASS_NAMES = ['Bird-drop', 'Clean', 'Dusty', 'Electrical-damage', 'Physical-Damage', 'Snow-Covered']

# Load model
model = models.efficientnet_b0(weights=models.EfficientNet_B0_Weights.DEFAULT)
num_features = model.classifier[1].in_features
model.classifier[1] = nn.Linear(num_features, len(CLASS_NAMES))

checkpoint = torch.load(MODEL_PATH, map_location=DEVICE)
if isinstance(checkpoint, dict) and 'model_state_dict' in checkpoint:
    model.load_state_dict(checkpoint['model_state_dict'])
elif isinstance(checkpoint, dict) and 'state_dict' in checkpoint:
    model.load_state_dict(checkpoint['state_dict'])
else:
    model.load_state_dict(checkpoint)

model.to(DEVICE)
model.eval()

# Transform
transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
])

print("="*70)
print("MODEL ACCURACY TEST - Testing one image per class")
print("="*70)

# Test one image from each class
correct = 0
for true_class_idx, true_class in enumerate(CLASS_NAMES):
    class_dir = os.path.join(DATA_DIR, true_class)
    images = os.listdir(class_dir)
    
    if images:
        test_image = os.path.join(class_dir, images[0])
        
        # Load and predict
        img = Image.open(test_image).convert('RGB')
        img_tensor = transform(img).unsqueeze(0).to(DEVICE)
        
        with torch.no_grad():
            output = model(img_tensor)
            probs = torch.softmax(output, dim=1)[0]
            pred_idx = torch.argmax(probs).item()
            confidence = probs[pred_idx].item() * 100
        
        pred_class = CLASS_NAMES[pred_idx]
        is_correct = pred_idx == true_class_idx
        if is_correct:
            correct += 1
        
        status = "[CORRECT]" if is_correct else "[WRONG]"
        print(f"\n{status}")
        print(f"  True Class:     {true_class}")
        print(f"  Predicted:      {pred_class}")
        print(f"  Confidence:     {confidence:.2f}%")
        print(f"  Test Image:     {images[0]}")
        print(f"  Full Probabilities:")
        for i, prob in enumerate(probs):
            print(f"     {i}. {CLASS_NAMES[i]}: {prob.item()*100:.2f}%")

print("\n" + "="*70)
print(f"Accuracy: {correct}/{len(CLASS_NAMES)} ({correct*100/len(CLASS_NAMES):.1f}%)")
print("="*70)

