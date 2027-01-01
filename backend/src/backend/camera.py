
import cv2
import numpy as np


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

        self._capture = cv2.VideoCapture(device_index, backend)

        if not self._capture.isOpened():
            self._capture.release()
            raise RuntimeError(
                f"Unable to open webcam at device index {device_index}."
            )

        # Configure capture format.
        self._capture.set(
            cv2.CAP_PROP_FOURCC,
            cv2.VideoWriter_fourcc(*fourcc),
        )

        # Configure capture resolution and frame rate.
        self._capture.set(cv2.CAP_PROP_FRAME_WIDTH, frame_width)
        self._capture.set(cv2.CAP_PROP_FRAME_HEIGHT, frame_height)
        self._capture.set(cv2.CAP_PROP_FPS, fps)

    def read(self) -> np.ndarray:
        """Capture and return a single video frame."""

        success, frame = self._capture.read()

        if not success or frame is None:
            raise RuntimeError("Unable to read a frame from the webcam.")

        return frame

    def release(self) -> None:
        """Release the webcam resource."""

        self._capture.release()

    def __enter__(self) -> "Camera":
        """Allow camera usage through a context manager."""

        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: object | None,
    ) -> None:
        """Release the webcam when leaving the context."""

        self.release()
