"""Web-facing image processing operations built on the original algorithms."""

from pathlib import Path

import cv2
import numpy as np
from PIL import Image

from .config import FACE_CASCADE, SHAPE_PREDICTOR, U2NET_MODEL, UI_DIR
from .errors import MissingModelError
from .face_beauty import beauty
from .m_dlib import face_marks
from .pipeline import generate_id_photo
from .presets import CLOTHES, SIZE_PRESETS


def _require_models():
    missing = [path for path in (SHAPE_PREDICTOR, U2NET_MODEL) if not path.exists()]
    if missing:
        names = "、".join(path.name for path in missing)
        raise MissingModelError(
            f"缺少模型文件：{names}。请按 README 将模型放入 assets/models/ 后重试。"
        )


def read_image(path):
    data = np.fromfile(str(path), dtype=np.uint8)
    image = cv2.imdecode(data, cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError("无法读取图片，请更换图片格式后重试")
    return image


def write_image(path, image):
    path = Path(path)
    if isinstance(image, Image.Image):
        image.convert("RGB").save(path, "JPEG", quality=95)
        return
    success, buffer = cv2.imencode(".jpg", image, [cv2.IMWRITE_JPEG_QUALITY, 95])
    if not success:
        raise ValueError("图片编码失败")
    buffer.tofile(str(path))


def _whiten_face(image):
    value = 10
    imgw = image.copy()
    midtones_add = np.zeros(256)
    for index in range(256):
        midtones_add[index] = 0.667 * (
            1 - ((index - 127.0) / 127) * ((index - 127.0) / 127)
        )

    lookup = np.zeros(256, dtype="uint8")
    for index in range(256):
        red = index
        red += np.uint8(value * midtones_add[red])
        red = max(0, min(0xFF, red))
        lookup[index] = np.uint8(red)

    cascade = cv2.CascadeClassifier(str(FACE_CASCADE))
    if cascade.empty():
        raise ValueError("人脸检测器文件损坏，请重新下载 haarcascade 模型")
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    faces = cascade.detectMultiScale(gray, 1.3, 5)
    if len(faces) == 0:
        return imgw

    for (x, y, w, h) in faces:
        x = int(max(x - (w * np.sqrt(2) - w) / 2, 0))
        y = int(max(y - (h * np.sqrt(2) - h) / 2, 0))
        w = int(w * np.sqrt(2))
        h = int(h * np.sqrt(2))

        rows, cols, _ = image.shape
        rows = min(rows, y + h)
        cols = min(cols, x + w)

        for row in range(y, rows):
            for col in range(x, cols):
                imgw[row, col, 0] = lookup[imgw[row, col, 0]]
                imgw[row, col, 1] = lookup[imgw[row, col, 1]]
                imgw[row, col, 2] = lookup[imgw[row, col, 2]]

        process_width = max(min(rows - y, cols - x) // 8, 2)
        for index in range(1, process_width):
            alpha = (index - 1) / process_width
            for row in range(y, rows):
                imgw[row, x + index - 1] = np.uint8(
                    imgw[row, x + index - 1] * alpha
                    + image[row, x + index - 1] * (1 - alpha)
                )
                imgw[row, cols - index] = np.uint8(
                    imgw[row, cols - index] * alpha
                    + image[row, cols - index] * (1 - alpha)
                )
            for col in range(x + process_width, cols - process_width):
                imgw[y + index - 1, col] = np.uint8(
                    imgw[y + index - 1, col] * alpha
                    + image[y + index - 1, col] * (1 - alpha)
                )
                imgw[rows - index, col] = np.uint8(
                    imgw[rows - index, col] * alpha
                    + image[rows - index, col] * (1 - alpha)
                )
    return imgw


def _overlay_clothes(image, cloth_key, temp_path):
    cloth = CLOTHES[cloth_key]
    cloth_path = UI_DIR / cloth["file"]
    write_image(temp_path, image)
    try:
        _, face_box = face_marks.predictor_face(str(temp_path))
        face_image = Image.open(str(temp_path)).convert("RGBA")
        clothes_image = Image.open(str(cloth_path)).convert("RGBA")

        face_width = face_box.right() - face_box.left()
        face_height = face_box.bottom() - face_box.top()
        face_center_x = face_box.left() + face_width // 2

        clothes_width, clothes_height = clothes_image.size
        scale_factor_width = face_width * 2.5 / clothes_width
        scale_factor_height = face_height * 2.2 / clothes_height
        scale_factor = max(scale_factor_width, scale_factor_height)
        new_width = int(clothes_width * scale_factor)
        new_height = int(clothes_height * scale_factor)
        resized_clothes = clothes_image.resize(
            (new_width, new_height), Image.LANCZOS
        )

        offset_x = face_center_x - new_width // 2
        offset_y = face_box.bottom() - new_height // 2

        final_image = Image.new("RGBA", face_image.size)
        final_image.paste(face_image, (0, 0), face_image)
        final_image.paste(resized_clothes, (offset_x, offset_y), resized_clothes)
        return cv2.cvtColor(np.array(final_image.convert("RGB")), cv2.COLOR_RGB2BGR)
    finally:
        Path(temp_path).unlink(missing_ok=True)


def process_portrait(source_path, output_path, color, size_key, beautify, cloth, work_dir):
    """Generate one ID photo from the original upload and selected options."""
    _require_models()

    size = SIZE_PRESETS[size_key]
    base_path = Path(work_dir) / "id_base.jpg"
    generate_id_photo(
        source_path=str(source_path),
        color=color,
        size_width=size["width"],
        size_height=size["height"],
        size3=size["crop"],
        output_path=str(base_path),
        work_dir=work_dir,
    )

    image = read_image(base_path)
    selected = set(beautify)
    if "smooth" in selected:
        image = beauty.mopi(image)
    if "whiten" in selected:
        image = _whiten_face(image)
    if "eyes" in selected:
        image = beauty.big_eye(image, 30, 0.1)
    if cloth in CLOTHES:
        image = _overlay_clothes(image, cloth, Path(work_dir) / "cloth_temp.jpg")

    write_image(output_path, image)
    return Path(output_path)
