"""Image-processing pipeline shared by all application entry points."""

from pathlib import Path

from .config import (
    LAST_IMAGE,
    RUNTIME_DIR,
    SHAPE_PREDICTOR,
    U2NET_MODEL,
    ensure_directories,
)
from .m_dlib import ai_crop
from .to_background import to_background, to_standard_trimap
from .u_2_net import my_u2net_test


def generate_id_photo(
    org_img,
    color,
    size_width,
    size_height,
    size3,
    output_path,
    work_dir=None,
):
    ensure_directories()

    if not SHAPE_PREDICTOR.exists():
        raise FileNotFoundError(
            f"缺少 dlib 模型：{SHAPE_PREDICTOR}。请按 README 下载后放到 assets/models/。"
        )
    if not U2NET_MODEL.exists():
        raise FileNotFoundError(
            f"缺少 U2-Net 模型：{U2NET_MODEL}。请按 README 下载后放到 assets/models/u2net/。"
        )

    work_dir = Path(work_dir) if work_dir else RUNTIME_DIR
    work_dir.mkdir(parents=True, exist_ok=True)

    alpha_img = str(work_dir / "alpha.png")
    alpha_resize_img = str(work_dir / "alpha_resize.png")

    # 通过 U2-Net 获取 alpha
    my_u2net_test.seg_trimap(org_img, alpha_img, alpha_resize_img)

    print("-----------------------------")
    # 通过 alpha 获取 trimap
    trimap = str(work_dir / "trimap.png")
    to_standard_trimap.to_standard_trimap(alpha_resize_img, trimap)

    # 证件照添加纯色背景
    id_image = str(work_dir / "id_base.png")
    to_background.to_background(
        org_img,
        trimap,
        id_image,
        color,
        background_temp=work_dir / "background.png",
    )

    # 通过识别人脸关键点，裁剪图像
    ai_crop.crop_photo(
        id_image,
        str(output_path),
        size_width,
        size_height,
        color,
        size3,
    )
    return Path(output_path)


def deal(img_path, color, size1, size2, size3):
    """Backward-compatible helper that writes to the default runtime preview."""
    return generate_id_photo(
        org_img=img_path,
        color=color,
        size_width=size1,
        size_height=size2,
        size3=size3,
        output_path=str(LAST_IMAGE),
        work_dir=RUNTIME_DIR,
    )
