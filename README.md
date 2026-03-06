# ASIS
## Installation

1. Clone the repository
```bash
git clone <your-repo>
cd speaker-identification
```

2. Create virtual environment
```bash
python -m venv .env
.env\Scripts\activate  # Windows
source .env/bin/activate  # Linux/Mac
```

3. Install dependencies
```bash
pip install -r requirements.txt
```

4. Download FFmpeg
- Windows: Download from https://ffmpeg.org/download.html
- Extract to `ffmpeg/` folder
- Or install system-wide

5. Run the application
```bash
python app.py
```

## Configuration

- Data will be stored in `data/` (auto-created)
- Uploads in `uploads/` (auto-created)
- Temp files in `temp/` (auto-created)

## Important Notes

- **Do NOT commit** `data/`, `uploads/`, `ssl/` folders
- **Do NOT commit** user profiles or audio files
- FFmpeg must be installed separately