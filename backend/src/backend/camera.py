
import cv2
import numpy as np


class Camera:
    """Capture video frames from a webcam."""

    def __init__(self) -> None:
        """Initialise the webcam using the V4L2 backend."""

        self._capture = cv2.VideoCapture(0, cv2.CAP_V4L2)

        # Request MJPEG to reduce USB bandwidth usage.
        self._capture.set(
            cv2.CAP_PROP_FOURCC,
            cv2.VideoWriter_fourcc(*"MJPG"),
        )

        # Configure capture resolution.
        self._capture.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self._capture.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

        if not self._capture.isOpened():
            self._capture.release()
            raise RuntimeError("Unable to open the default webcam.")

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
