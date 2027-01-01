from unittest.mock import patch

import cv2
import numpy as np
import pytest

from backend.camera import (
    Camera,
    CameraError,
    CameraReadError,
    CameraReleasedError,
    CameraUnavailableError,
)


@pytest.fixture
def mock_capture():
    """Provide a mocked OpenCV capture device."""

    with patch("backend.camera.cv2.VideoCapture") as video_capture:
        capture = video_capture.return_value
        capture.isOpened.return_value = True

        yield video_capture, capture


def test_camera_initialisation(mock_capture):
    """Test default camera initialisation."""

    video_capture, capture = mock_capture

    camera = Camera()

    video_capture.assert_called_once_with(0, cv2.CAP_V4L2)
    assert not camera._released

    capture.set.assert_any_call(
        cv2.CAP_PROP_FOURCC,
        cv2.VideoWriter_fourcc(*"MJPG"),
    )
    capture.set.assert_any_call(cv2.CAP_PROP_FRAME_WIDTH, 640)
    capture.set.assert_any_call(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    capture.set.assert_any_call(cv2.CAP_PROP_FPS, 30)


def test_camera_custom_configuration(mock_capture):
    """Test custom camera settings."""

    video_capture, capture = mock_capture

    Camera(
        device_index=1,
        frame_width=1280,
        frame_height=720,
        fps=60,
        backend=cv2.CAP_V4L2,
        fourcc="YUYV",
    )

    video_capture.assert_called_once_with(1, cv2.CAP_V4L2)

    capture.set.assert_any_call(
        cv2.CAP_PROP_FOURCC,
        cv2.VideoWriter_fourcc(*"YUYV"),
    )
    capture.set.assert_any_call(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    capture.set.assert_any_call(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    capture.set.assert_any_call(cv2.CAP_PROP_FPS, 60)


@pytest.mark.parametrize(
    ("settings", "message"),
    [
        ({"device_index": -1}, "device index"),
        ({"frame_width": 0}, "dimensions"),
        ({"frame_height": -1}, "dimensions"),
        ({"fps": 0}, "frame rate"),
        ({"fourcc": "MJ"}, "FourCC"),
        ({"fourcc": "MJPEG"}, "FourCC"),
    ],
)
def test_invalid_camera_configuration(settings, message, mock_capture):
    """Test that invalid configuration values are rejected."""

    video_capture, _ = mock_capture

    with pytest.raises(ValueError, match=f"(?i){message}"):
        Camera(**settings)

    video_capture.assert_not_called()


def test_camera_unavailable(mock_capture):
    """Test handling of an unavailable webcam."""

    _, capture = mock_capture
    capture.isOpened.return_value = False

    with pytest.raises(CameraUnavailableError):
        Camera()

    capture.release.assert_called_once()


def test_camera_configuration_failure(mock_capture):
    """Test cleanup when camera configuration fails."""

    _, capture = mock_capture
    capture.set.side_effect = cv2.error("Configuration failed")

    with pytest.raises(CameraUnavailableError):
        Camera()

    capture.release.assert_called_once()


def test_read_frame_success(mock_capture):
    """Test successful frame capture."""

    _, capture = mock_capture

    expected_frame = np.zeros((480, 640, 3), dtype=np.uint8)
    capture.read.return_value = (True, expected_frame)

    with Camera() as camera:
        frame = camera.read()

        np.testing.assert_array_equal(frame, expected_frame)

    capture.release.assert_called_once()


@pytest.mark.parametrize(
    "read_result",
    [
        (False, None),
        (False, np.zeros((480, 640, 3), dtype=np.uint8)),
        (True, None),
    ],
)
def test_read_frame_failure(mock_capture, read_result):
    """Test handling of unsuccessful frame capture."""

    _, capture = mock_capture
    capture.read.return_value = read_result

    camera = Camera()

    with pytest.raises(CameraReadError):
        camera.read()


def test_read_opencv_error(mock_capture):
    """Test handling of OpenCV exceptions during frame capture."""

    _, capture = mock_capture
    capture.read.side_effect = cv2.error("Frame capture failed")

    camera = Camera()

    with pytest.raises(CameraReadError) as error:
        camera.read()

    assert isinstance(error.value.__cause__, cv2.error)


def test_release_camera(mock_capture):
    """Test camera resource release."""

    _, capture = mock_capture
    camera = Camera()

    camera.release()

    assert camera._released
    capture.release.assert_called_once()


def test_release_camera_multiple_times(mock_capture):
    """Test that repeated release calls are safe."""

    _, capture = mock_capture
    camera = Camera()

    camera.release()
    camera.release()

    capture.release.assert_called_once()


def test_read_after_release(mock_capture):
    """Test that reading from a released camera is prevented."""

    _, capture = mock_capture
    camera = Camera()

    camera.release()

    with pytest.raises(CameraReleasedError):
        camera.read()

    capture.read.assert_not_called()


def test_context_manager_releases_camera(mock_capture):
    """Test automatic camera release when leaving a context."""

    _, capture = mock_capture

    with Camera() as camera:
        assert not camera._released

    assert camera._released
    capture.release.assert_called_once()


def test_context_manager_releases_after_exception(mock_capture):
    """Test camera release when an exception occurs inside the context."""

    _, capture = mock_capture

    with pytest.raises(ValueError):
        with Camera():
            raise ValueError("Test exception")

    capture.release.assert_called_once()


def test_enter_released_camera(mock_capture):
    """Test that a released camera cannot enter a context."""

    _, capture = mock_capture
    camera = Camera()

    camera.release()

    with pytest.raises(CameraReleasedError):
        camera.__enter__()

    capture.release.assert_called_once()


def test_camera_exceptions_inherit_from_camera_error():
    """Test the camera exception hierarchy."""

    assert issubclass(CameraUnavailableError, CameraError)
    assert issubclass(CameraReadError, CameraError)
    assert issubclass(CameraReleasedError, CameraError)
