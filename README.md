# SafeSpace AI

A locally hosted computer vision application that uses real-time webcam footage to identify potential hazards in a room.

SafeSpace AI analyses objects and their spatial relationships to identify potentially unsafe situations, such as a coffee cup positioned close to the edge of a dresser.

The application provides a live webcam dashboard displaying detected hazards, their severity and suggested mitigation actions.

## Features

- Real-time webcam capture using OpenCV.
- Object detection using YOLO.
- Persistent object tracking using ByteTrack.
- Spatial analysis to identify potential hazards.
- Automatic hazard detection and resolution.
- Interactive React dashboard with live hazard updates.
- Contextual mitigation suggestions.
- Fully local processing and inference.

## Technology Stack

| Component | Technology |
|---|---|
| Computer vision | OpenCV |
| Object detection | YOLO |
| Object tracking | ByteTrack |
| Spatial analysis | Python, NumPy |
| Backend | FastAPI |
| Video streaming | MJPEG |
| Real-time communication | WebSockets |
| Frontend | React, TypeScript |
| Build tool | Vite |
| Styling | Tailwind CSS |
| Python dependency management | uv |
| Frontend dependency management | npm |
| Containerisation | Docker |
| Orchestration | Docker Compose |

## Project Structure

```text
safespace-ai/
├── README.md
├── architecture.md
├── dev-plan.md
├── docker-compose.yml
│
├── backend/
│   ├── Dockerfile
│   ├── pyproject.toml
│   ├── uv.lock
│   ├── .python-version
│   ├── main.py
│   ├── camera.py
│   ├── detector.py
│   ├── tracker.py
│   ├── hazard_detector.py
│   ├── hazard_manager.py
│   └── schemas.py
│
├── frontend/
│   ├── Dockerfile
│   ├── package.json
│   ├── package-lock.json
│   └── src/
│
└── config/
    └── hazard_rules.yaml
```

## Prerequisites

The following tools are required for development:

- Python 3.12
- uv
- Node.js (LTS)
- npm
- Git
- Docker Engine or Docker Desktop
- Docker Compose

A compatible webcam is required to test real-time video capture.

## Development Setup

### 1. Clone the repository

```bash
git clone <repository-url>
cd safespace-ai
```

### 2. Backend Setup

The backend uses uv for Python dependency and virtual environment management.

Navigate to the backend directory:

```bash
cd backend
```

Synchronise dependencies:

```bash
uv sync
```

This creates the local virtual environment and installs the dependencies declared in `pyproject.toml` using `uv.lock`.

Verify the Python installation:

```bash
uv run python --version
```

Run the backend tests:

```bash
uv run pytest
```

Run Python linting:

```bash
uv run ruff check .
```

When the FastAPI application entry point is implemented, start the backend development server using:

```bash
uv run uvicorn main:app --reload
```

The backend API will be accessible at:

`http://localhost:8000`

### 3. Frontend Setup

Open a separate terminal and navigate to the frontend directory:

```bash
cd frontend
```

Install dependencies:

```bash
npm ci
```

Start the Vite development server:

```bash
npm run dev
```

The frontend development server is accessible at:

`http://localhost:5173`

Run frontend linting:

```bash
npm run lint
```

## Dependency Management

### Python

Python dependencies are managed using uv.

Add a production dependency:

```bash
uv add <package>
```

Add a development dependency:

```bash
uv add --dev <package>
```

Synchronise the environment:

```bash
uv sync
```

Update dependencies:

```bash
uv lock --upgrade
```

Inspect installed dependencies:

```bash
uv tree
```

Both `pyproject.toml` and `uv.lock` must be committed to Git.

### Frontend

Frontend dependencies are managed using npm.

Install a dependency:

```bash
npm install <package>
```

Install development dependencies:

```bash
npm install -D <package>
```

Synchronise dependencies from the committed lockfile:

```bash
npm ci
```

## Docker Deployment

The application is designed to run locally using Docker Compose.

Once containerisation has been implemented, the application will be launched from the repository root using:

```bash
docker compose up --build
```

The dashboard will be accessible at:

`http://localhost:3000`

To stop the application:

```bash
docker compose down
```

Webcam access requires platform-specific configuration, particularly when using Docker Desktop on Windows or macOS.

Refer to `architecture.md` for the proposed containerisation architecture and webcam integration requirements.

## Documentation

- `architecture.md` — System architecture, technology stack, application components and implementation requirements.
- `dev-plan.md` — Git branching strategy, commit sequence and Version 1 implementation roadmap.

## Project Status

**Current release:** Initial development

**Target release:** Version 1.0 (MVP)

The initial implementation prioritises reliable webcam capture, object detection and identifying objects positioned close to configured furniture edges.

SafeSpace AI is an experimental hazard-awareness application and is not a certified safety system.