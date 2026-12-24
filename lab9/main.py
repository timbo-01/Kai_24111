from io import BytesIO
from fastapi import FastAPI, File, UploadFile, HTTPException, status
from fastapi.responses import JSONResponse
from PIL import Image, UnidentifiedImageError

from model import predict, get_model

app = FastAPI(title="Image Classifier", version="1.0")


@app.on_event("startup")
def load_model_on_startup():
    """Прогреем модель при старте, чтобы первый запрос не ждал загрузки."""
    get_model()


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/classify")
async def classify(file: UploadFile = File(...), top_k: int = 3):
    """
    Принимает картинку (multipart/form-data, поле 'file').
    Возвращает топ-K предсказаний в JSON.
    """
    # 1. Проверяем, что это вообще картинка
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Файл должен быть изображением",
        )

    # 2. Читаем байты и пытаемся открыть Pillow
    raw = await file.read()
    if not raw:
        raise HTTPException(status_code=400, detail="Пустой файл")

    try:
        image = Image.open(BytesIO(raw))
        image.verify()                  # быстрая проверка целостности
        image = Image.open(BytesIO(raw))  # verify() «сжигает» объект — открываем заново
    except (UnidentifiedImageError, OSError):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Не удалось прочитать изображение",
        )

    # 3. Инференс
    try:
        predictions = predict(image, top_k=min(top_k, 10))
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ошибка инференса: {e}",
        )

    # 4. Ответ
    return JSONResponse(
        content={
            "filename": file.filename,
            "predictions": predictions,
        }
    )