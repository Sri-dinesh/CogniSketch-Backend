import base64
import binascii
from io import BytesIO

from fastapi import APIRouter, HTTPException, status
from PIL import Image, UnidentifiedImageError

from apps.calculator.utils import analyze_image
from schema import ImageData

router = APIRouter()


@router.post('')
async def run(data: ImageData):
    raw_image = (data.image or "").strip()
    if not raw_image:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Image payload is required.",
        )

    encoded = raw_image.split(",", 1)[1] if "," in raw_image else raw_image
    try:
        image_data = base64.b64decode(encoded, validate=True)
        image = Image.open(BytesIO(image_data))
        image.verify()
        image = Image.open(BytesIO(image_data))
    except (binascii.Error, ValueError, UnidentifiedImageError) as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid base64 image payload.",
        ) from exc

    responses = analyze_image(image, dict_of_vars=data.dict_of_vars) or []
    results = list(responses)
    return {"message": "Image processed", "data": results, "status": "success"}
