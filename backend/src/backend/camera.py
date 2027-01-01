
import cv2
import numpy as np


class CameraError(RuntimeError):
    """Base exception for camera-related failures."""


class CameraUnavailableError(CameraError):
    """Raised when the webcam cannot be opened."""


class CameraReadError(CameraError):
    """Raised when a frame cannot be captured."""


class CameraReleasedError(CameraError):
    """Raised when an operation is attempted on a released camera."""


class Camera:
    """Capture video frames from a configurable webcam."""

    def __init__(
        self,
        device_index: int = 0,
        frame_width: int = 640,
        frame_height: int = 480,
        fps: int = 30,
        backend: int = cv2.CAP_V4L2,
        fourcc: str = "MJPG",
    ) -> None:
        """Initialise the webcam with configurable capture settings."""

        if device_index < 0:
            raise ValueError("Camera device index cannot be negative.")

        if frame_width <= 0 or frame_height <= 0:
            raise ValueError("Frame dimensions must be positive.")

        if fps <= 0:
            raise ValueError("Frame rate must be positive.")

        if len(fourcc) != 4:
            raise ValueError("FourCC format must contain exactly four characters.")

        self._released = False
        self._capture = cv2.VideoCapture(device_index, backend)

        if not self._capture.isOpened():
            self._capture.release()
            self._released = True
            raise CameraUnavailableError(
                f"Unable to open webcam at device index {device_index}."
            )

        try:
            # Configure capture format.
            self._capture.set(
                cv2.CAP_PROP_FOURCC,
                cv2.VideoWriter_fourcc(*fourcc),
            )

            # Configure capture resolution and frame rate.
            self._capture.set(cv2.CAP_PROP_FRAME_WIDTH, frame_width)
            self._capture.set(cv2.CAP_PROP_FRAME_HEIGHT, frame_height)
            self._capture.set(cv2.CAP_PROP_FPS, fps)

        except cv2.error as exc:
            self.release()
            raise CameraUnavailableError(
                "Unable to configure webcam capture settings."
            ) from exc

    def read(self) -> np.ndarray:
        """Capture and return a single video frame."""

        if self._released:
            raise CameraReleasedError("Cannot read from a released camera.")

        try:
            success, frame = self._capture.read()
        except cv2.error as exc:
            raise CameraReadError(
                "An OpenCV error occurred while capturing a frame."
            ) from exc

        if not success or frame is None:
            raise CameraReadError(
                "Unable to read a frame from the webcam."
            )

        return frame

    def release(self) -> None:
        """Release the webcam resource safely."""

        if not self._released:
            self._capture.release()
            self._released = True

    def __enter__(self) -> "Camera":
        """Allow camera usage through a context manager."""

        if self._released:
            raise CameraReleasedError(
                "Cannot enter a context with a released camera."
            )

        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: object | None,
    ) -> None:
        """Release the webcam when leaving the context."""

        self.release()
