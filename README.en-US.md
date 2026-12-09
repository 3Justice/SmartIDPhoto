# Smart ID Photo Web

The Smart ID Photo system has been refactored from a PyQt desktop application into a Flask web application. Users can register, sign in, upload a portrait, choose a size and background, apply beautification or clothing replacement, preview the result, and download it in the browser.

The interface follows an Apple-inspired design language: an SF font stack, restrained colors, rounded cards, a frosted-glass navigation bar, soft shadows, and clear Material-style interaction feedback. The desktop entry points and PyQt dependency have been removed.

## Features

- Browser-based registration, login, and logout
- User center with balance, recharge, password, and avatar management
- Upload a local image or use a bundled sample
- White, red, and blue backgrounds
- Five common ID photo sizes
- Skin smoothing, whitening, and eye enlargement
- Three clothing templates
- Live preview and download
- Each download costs 10 credits
- Portrait processing runs locally

## Interface Design

- Apple-style SF font stack and tight display typography
- Frosted-glass sticky navigation
- Large headings, generous whitespace, and soft gradients
- Rounded cards with layered shadows
- Material-style status feedback and loading states
- Two-column desktop editor with a responsive single-column layout

## Project Structure

```text
SmartIDPhoto/
├── smart_id_photo/
│   ├── web_main.py            # Flask routes, sessions, upload and download
│   ├── user_store.py          # Users, balances, login records
│   ├── image_ops.py           # Web beautification and outfit operations
│   ├── pipeline.py            # U2-Net segmentation, background, crop
│   ├── presets.py             # Size, color, and outfit options
│   ├── errors.py              # Shared exceptions
│   ├── config.py              # Centralized resource and data paths
│   ├── templates/             # Login, register, editor, account pages
│   ├── static/                # Apple-inspired CSS and interaction JS
│   ├── face_beauty/           # Beautification algorithms
│   ├── m_dlib/                # Face landmarks and cropping
│   ├── to_background/         # Background replacement and trimap
│   └── u_2_net/               # U2-Net portrait segmentation
├── assets/
│   ├── ui/                    # Outfit assets and avatar placeholder
│   ├── models/                # Haar, dlib, and U2-Net models
│   └── samples/               # Sample portraits
├── data/
│   ├── users/                 # Users, balance, and login records
│   ├── uploads/               # Web uploads and avatars
│   ├── web/                   # Per-session previews and results
│   └── runtime/               # Pipeline temporary files
├── docs/screenshots/          # Algorithm examples
├── main.py                    # Web launcher
├── requirements-web.txt       # UI-only dependencies
├── requirements.txt           # Full processing dependencies
└── pyproject.toml
```

## Requirements

- Python 3.9 - 3.12; Python 3.10 or 3.11 is recommended
- macOS, Linux, or Windows
- Flask is enough to inspect the web interface
- Full image generation also needs OpenCV, NumPy, Pillow, dlib, mediapipe, pymatting, and PyTorch

## Installation

### 1. Create a virtual environment

```bash
python3.11 -m venv .venv
source .venv/bin/activate
```

Windows PowerShell:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 2. Start the web interface only

```bash
pip install -r requirements-web.txt
```

This mode supports browsing login, registration, the editor, the user center, uploads, and sample previews. Clicking "生成证件照" will report that the full processing dependencies are missing.

### 3. Install full processing dependencies

```bash
pip install -r requirements.txt
```

To use the `smart-id-photo` command:

```bash
pip install -e .
```

Notes for `dlib`:

- macOS: run `brew install cmake` first.
- Windows: install the C++ desktop workload in Visual Studio Build Tools.
- Conda is also a reliable fallback for a compatible `dlib` build.

### 4. Model files

> Placing the model files alone is not enough. The full image-processing dependencies from the previous step must also be installed.

After downloading the models, place them here:

```text
assets/models/shape_predictor_68_face_landmarks.dat
assets/models/u2net/u2net.pth
```

Download link:

<https://pan.baidu.com/s/1MG8IFymIweS1KsmN-hSk3g?pwd=39pq>

Extraction code: `39pq`

`haarcascade_frontalface_default.xml` is already included.

## Running

```bash
python main.py
```

or:

```bash
python -m smart_id_photo
```

```bash
python -m smart_id_photo.web_main
```

```bash
smart-id-photo
```

Open:

```text
http://127.0.0.1:5000/
```

Change the address or port with environment variables:

```bash
HOST=127.0.0.1 PORT=5001 python main.py
```

## Usage

1. Sign in with the sample account or register a new one.
2. Upload a local image or click a sample thumbnail.
3. Choose a background color and ID photo size.
4. Optionally enable skin smoothing, whitening, or eye enlargement.
5. Optionally choose an outfit template.
6. Click "生成证件照" and wait for the preview.
7. Click "下载"; each download costs 10 credits.

Sample account:

```text
Username: bupt
Password: 123456
```

## Main Routes

| Route | Purpose |
| --- | --- |
| `/login` | Login |
| `/register` | Registration |
| `/` | ID photo editor |
| `/account` | User center |
| `/api/upload` | Upload an image |
| `/api/sample` | Use a sample image |
| `/api/process` | Generate an ID photo |
| `/download` | Download and deduct balance |
| `/media/<work_id>/<filename>` | Current session preview |
| `/avatar/<username>` | User avatar |

## Data

- Users, passwords, avatars, and balances are stored as plain text in `data/users/`.
- Images for each browser session are stored in `data/web/<work_id>/`.
- Uploads and avatars are stored in `data/uploads/`.
- `data/.secret_key` signs Flask sessions and is ignored by Git.

> Passwords and data use local plain-text storage. This is intended for the course project and local demos only, not for production.

## Troubleshooting

### Missing model error

Place `shape_predictor_68_face_landmarks.dat` and `u2net.pth` in the documented directories, then restart the server.

### Missing `cv2` or `torch`

Only UI dependencies are installed. Run:

```bash
pip install -r requirements.txt
```

### Port is already in use

```bash
PORT=5001 python main.py
```

### Forgot the password

There is no password recovery flow. For local testing, reset the account in `data/users/registered_users.txt`.

## Algorithm Examples

![Skin smoothing](docs/screenshots/show_1.png)

![Eye enlargement](docs/screenshots/show_2.png)

![Whitening](docs/screenshots/show_3.png)

![Clothing replacement](docs/screenshots/show_4.png)

## Notes

- Sample portraits are for course demonstration only.
- The original segmentation, beautification, outfit, and cropping algorithms are reused by the web application.
