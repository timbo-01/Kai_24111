import ssl
ssl._create_default_https_context = ssl._create_unverified_context
import torch
from torchvision import models, transforms
from PIL import Image
import numpy as np
import json
from pathlib import Path

# Классы ImageNet — 1000 названий. Скачаем один раз и положим рядом.
IMAGENET_CLASSES_URL = "https://raw.githubusercontent.com/pytorch/hub/master/imagenet_classes.txt"
CLASSES_FILE = Path(__file__).parent / "imagenet_classes.txt"


def _load_classes() -> list[str]:
    if not CLASSES_FILE.exists():
        import urllib.request
        urllib.request.urlretrieve(IMAGENET_CLASSES_URL, CLASSES_FILE)
    return [line.strip() for line in CLASSES_FILE.read_text(encoding="utf-8").splitlines()]


# --- Модель и трансформации ---

_model = None
_classes = None

# Трансформации, под которые обучали MobileNetV2
_transform = transforms.Compose([
    transforms.Resize(256),
    transforms.CenterCrop(224),
    transforms.ToTensor(),
    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225],
    ),
])


def get_model():
    global _model, _classes
    if _model is None:
        _model = models.mobilenet_v2(weights=models.MobileNet_V2_Weights.IMAGENET1K_V1)
        _model.eval()  # режим инференса: отключает dropout/batchnorm-обновления
        _classes = _load_classes()
    return _model, _classes


def predict(image: Image.Image, top_k: int = 3) -> list[dict]:
    """Возвращает top_k предсказаний: [{label, probability}, ...]."""
    model, classes = get_model()

    # 1. Pillow-картинка → RGB → тензор [3, 224, 224]
    image = image.convert("RGB")
    tensor = _transform(image)

    # 2. Добавляем batch-измерение: [3, 224, 224] → [1, 3, 224, 224]
    batch = tensor.unsqueeze(0)

    # 3. Инференс без градиентов — быстрее и экономнее по памяти
    with torch.no_grad():
        logits = model(batch)[0]              # [1000]
        probs = torch.nn.functional.softmax(logits, dim=0)  # вероятности

    # 4. Берём top_k
    top_probs, top_idx = torch.topk(probs, top_k)

    return [
        {"label": classes[idx.item()], "probability": round(prob.item(), 4)}
        for prob, idx in zip(top_probs, top_idx)
    ]