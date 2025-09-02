#!/usr/bin/env python3
"""
Camera Publisher Node for ROS 2

This module provides a ROS 2 node that captures video frames from a camera device
and publishes them as sensor_msgs/Image messages. It includes robust error handling,
performance monitoring, and debugging capabilities.

Author: Mitun Kanti Paul
Date: September 2, 2025
License: MIT

Dependencies:
    - rclpy: ROS 2 Python client library
    - cv2: OpenCV for camera access and image processing
    - cv_bridge: ROS-OpenCV bridge for image conversion
    - sensor_msgs: ROS 2 message types for sensor data

Usage:
    # Basic usage with default parameters
    ros2 run camera_publisher camera_publisher
    
    # With custom parameters
    ros2 run camera_publisher camera_publisher --ros-args \
        -p device_id:=1 -p fps:=15.0 -p debug:=true

Topics Published:
    /camera/image_raw (sensor_msgs/msg/Image): Raw camera images

Parameters:
    device_id (int, default=0): Camera device ID (/dev/videoX)
    fps (float, default=30.0): Target frames per second
    debug (bool, default=False): Enable debug logging
    stats_interval (float, default=5.0): Statistics reporting interval in seconds
"""

import os
import time

import cv2
import rclpy
from cv_bridge import CvBridge
from rclpy.node import Node
from sensor_msgs.msg import Image


class CameraPublisher(Node):
    """
    A ROS 2 node that captures video frames from a camera and publishes them.

    This class provides a robust camera interface with error handling, performance
    monitoring, and debugging capabilities. It captures frames from a specified
    camera device and publishes them as ROS 2 Image messages.

    Attributes:
        frame_count (int): Total number of successfully captured frames
        failed_frames (int): Total number of failed capture attempts
        last_stats_time (float): Timestamp of last statistics report
        start_time (float): Node initialization timestamp
        publisher_ (Publisher): ROS 2 publisher for camera images
        cap (cv2.VideoCapture): OpenCV camera capture object
        bridge (CvBridge): OpenCV-ROS bridge for image conversion
        timer (Timer): ROS 2 timer for frame capture callbacks
        stats_timer (Timer): ROS 2 timer for statistics reporting

    Parameters:
        device_id (int): Camera device identifier (/dev/videoX)
        fps (float): Target publishing rate in frames per second
        debug (bool): Enable verbose debug logging
        stats_interval (float): Interval for statistics reporting (seconds)
    """

    def __init__(self) -> None:
        """
        Initialize the CameraPublisher node.

        Sets up the camera device, configures parameters, creates publishers
        and timers, and performs initial device validation.

        Raises:
            RuntimeError: If camera device cannot be opened or accessed
        """
        super().__init__("camera_publisher")

        # Initialize statistics
        self.frame_count = 0
        self.failed_frames = 0
        self.last_stats_time = time.time()
        self.start_time = time.time()

        # Create publisher
        self.publisher_ = self.create_publisher(Image, "camera/image_raw", 10)
        self.get_logger().info("Created publisher for topic: /camera/image_raw")

        # Parameters with debugging
        self.declare_parameter("device_id", 0)
        self.declare_parameter("fps", 30.0)
        self.declare_parameter("debug", False)
        self.declare_parameter("stats_interval", 5.0)

        device_id = int(self.get_parameter("device_id").value)
        self.fps = float(self.get_parameter("fps").value)
        self.debug = bool(self.get_parameter("debug").value)
        self.stats_interval = float(self.get_parameter("stats_interval").value)

        self.get_logger().info(
            f"Parameters: device_id={device_id}, fps={self.fps}, debug={self.debug}"
        )

        # Check if device exists
        device_path = f"/dev/video{device_id}"
        if not os.path.exists(device_path):
            self.get_logger().error(f"Camera device {device_path} does not exist!")
            self._list_available_devices()
            raise RuntimeError(f"Camera device {device_path} not found")

        # Check device permissions
        if not os.access(device_path, os.R_OK):
            self.get_logger().error(
                f"No read permission for {device_path}. User may not be in 'video' group."
            )
            raise RuntimeError(f"Permission denied for {device_path}")

        self.get_logger().info(f"Attempting to open camera device: {device_path}")

        # Initialize camera with detailed error checking
        self.cap = cv2.VideoCapture(device_id)
        if not self.cap.isOpened():
            self.get_logger().error(f"Failed to open camera device {device_id}")
            self._list_available_devices()
            self._check_device_usage(device_id)
            raise RuntimeError(f"Cannot open camera device {device_id}")

        # Get and log camera properties
        self._log_camera_properties()

        self.bridge = CvBridge()

        # Setup timer
        timer_period = 1.0 / self.fps
        self.timer = self.create_timer(timer_period, self.timer_callback)

        # Setup stats timer
        if self.stats_interval > 0:
            self.stats_timer = self.create_timer(
                self.stats_interval, self.stats_callback
            )

        self.get_logger().info("Camera publisher initialized successfully!")
        self.get_logger().info("Publishing at {self.fps} FPS to /camera/image_raw")

    def timer_callback(self) -> None:
        """
        Main callback for capturing and publishing camera frames.

        This method is called periodically by the ROS 2 timer to:
        1. Capture a frame from the camera device
        2. Convert the frame to a ROS Image message
        3. Add timestamp and frame ID headers
        4. Publish the message to the /camera/image_raw topic
        5. Update frame statistics and handle errors

        The method includes error handling for capture failures and
        optional debug logging for monitoring frame processing.
        """
        ret, frame = self.cap.read()

        if ret:
            try:
                # Convert and publish frame
                msg = self.bridge.cv2_to_imgmsg(frame, encoding="bgr8")
                msg.header.stamp = self.get_clock().now().to_msg()
                msg.header.frame_id = "camera_frame"
                self.publisher_.publish(msg)

                self.frame_count += 1

                if self.debug and (
                    self.frame_count % 30 == 0
                ):  # Log every 30 frames when debug is on
                    self.get_logger().info(
                        f"Published frame {self.frame_count}, size: {frame.shape}"
                    )

            except Exception as e:
                self.get_logger().error(f"Failed to convert/publish frame: {e}")
                self.failed_frames += 1
        else:
            self.failed_frames += 1
            if self.debug or (
                self.failed_frames % 10 == 0
            ):  # Log every 10 failures, or all if debug
                self.get_logger().warn(
                    f"Failed to capture frame (total failures: {self.failed_frames})"
                )

    def stats_callback(self) -> None:
        """
        Periodic statistics reporting callback.

        This method is called at regular intervals (defined by stats_interval)
        to log performance metrics including:
        - Total frames captured and failed attempts
        - Actual frame rate vs target frame rate
        - Success rate percentage
        - Number of active subscribers

        The statistics help monitor node performance and diagnose issues
        with camera capture or network connectivity.
        """
        current_time = time.time()
        elapsed = current_time - self.last_stats_time
        total_elapsed = current_time - self.start_time

        if elapsed > 0:
            actual_fps = self.frame_count / total_elapsed if total_elapsed > 0 else 0
            success_rate = (
                (self.frame_count / (self.frame_count + self.failed_frames) * 100)
                if (self.frame_count + self.failed_frames) > 0
                else 0
            )

            self.get_logger().info(
                f"Stats - Frames: {self.frame_count}, Failed: {self.failed_frames}, "
                f"Actual FPS: {actual_fps:.1f}, Success Rate: {success_rate:.1f}%, "
                f"Subscribers: {self.publisher_.get_subscription_count()}"
            )

        self.last_stats_time = current_time

    def _log_camera_properties(self) -> None:
        """
        Log detailed camera properties for debugging and monitoring.

        Retrieves and logs camera capabilities including:
        - Frame resolution (width x height)
        - Frame rate capabilities
        - Video format (FOURCC code)
        - Brightness and contrast settings

        This information is useful for debugging camera issues and
        understanding the capabilities of the connected device.

        Note:
            Some properties may not be available on all camera devices.
            Warnings are logged if properties cannot be retrieved.
        """
        try:
            width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            fps = self.cap.get(cv2.CAP_PROP_FPS)
            fourcc = int(self.cap.get(cv2.CAP_PROP_FOURCC))
            brightness = self.cap.get(cv2.CAP_PROP_BRIGHTNESS)
            contrast = self.cap.get(cv2.CAP_PROP_CONTRAST)

            # Convert fourcc to readable format
            fourcc_str = "".join([chr((fourcc >> 8 * i) & 0xFF) for i in range(4)])

            self.get_logger().info("Camera Properties:")
            self.get_logger().info(f"  Resolution: {width}x{height}")
            self.get_logger().info(f"  FPS: {fps}")
            self.get_logger().info(f"  Format: {fourcc_str}")
            self.get_logger().info(f"  Brightness: {brightness}")
            self.get_logger().info(f"  Contrast: {contrast}")

        except Exception as e:
            self.get_logger().warn(f"Could not retrieve camera properties: {e}")

    def _list_available_devices(self) -> None:
        """
        Scan and list all available video devices for debugging.

        Checks for the existence of /dev/videoX devices (where X is 0-9)
        and logs the available devices. This is useful for troubleshooting
        when the specified device_id is not available.

        The function helps users identify which camera devices are
        accessible on the system.
        """
        self.get_logger().info("Scanning for available video devices...")
        devices = []
        for i in range(10):  # Check first 10 devices
            device_path = f"/dev/video{i}"
            if os.path.exists(device_path):
                devices.append(device_path)

        if devices:
            self.get_logger().info(f"Available video devices: {', '.join(devices)}")
        else:
            self.get_logger().warn("No video devices found!")

    def _check_device_usage(self, device_id: int) -> None:
        """
        Check if camera device is being used by another process.

        Uses the 'lsof' command to identify processes that have the
        video device open. This helps diagnose "device busy" errors
        when the camera cannot be opened.

        Args:
            device_id: The camera device ID to check (/dev/videoX)

        The function logs information about processes using the device
        and provides suggestions for resolving conflicts.

        Note:
            Requires 'lsof' to be installed on the system. If not available,
            a warning is logged but execution continues.
        """
        try:
            import subprocess

            result = subprocess.run(
                ["lsof", f"/dev/video{device_id}"], capture_output=True, text=True
            )
            if result.stdout:
                self.get_logger().error(
                    f"Device /dev/video{device_id} is being used by:"
                )
                for line in result.stdout.strip().split("\n")[1:]:  # Skip header
                    self.get_logger().error(f"  {line}")
                self.get_logger().info(
                    "Try stopping other applications using the camera"
                )
            else:
                self.get_logger().info(
                    f"No other processes detected using /dev/video{device_id}"
                )
        except Exception as e:
            self.get_logger().warn(f"Could not check device usage: {e}")

    def cleanup(self) -> None:
        """
        Perform clean shutdown with proper resource cleanup.

        This method handles graceful shutdown by:
        1. Logging final performance statistics
        2. Releasing the camera device properly
        3. Cleaning up OpenCV resources

        Called automatically during node shutdown to ensure
        camera resources are properly released and available
        for other applications.

        The method includes error handling to ensure cleanup
        proceeds even if some operations fail.
        """
        self.get_logger().info("Shutting down camera publisher...")

        # Log final statistics
        if hasattr(self, "frame_count"):
            total_time = time.time() - self.start_time
            avg_fps = self.frame_count / total_time if total_time > 0 else 0
            self.get_logger().info(
                f"Final stats - Total frames: {self.frame_count}, "
                f"Failed: {self.failed_frames}, Average FPS: {avg_fps:.1f}"
            )

        # Release camera
        if hasattr(self, "cap") and self.cap.isOpened():
            self.cap.release()
            self.get_logger().info("Camera device released successfully")


def main(args=None) -> None:
    """
    Main entry point for the camera publisher node.

    This function handles:
    1. ROS 2 initialization and node creation
    2. Node execution with proper error handling
    3. Graceful shutdown on keyboard interrupt
    4. Resource cleanup and ROS 2 shutdown

    Args:
        args: Command line arguments (typically None for ROS 2 nodes)

    The function includes comprehensive error handling for:
    - Initialization failures
    - Runtime exceptions
    - Keyboard interrupts (Ctrl+C)
    - Proper cleanup in all scenarios
    """
    rclpy.init(args=args)
    node = None
    try:
        node = CameraPublisher()
        rclpy.spin(node)
    except KeyboardInterrupt:
        if node:
            node.get_logger().info("Received keyboard interrupt, shutting down...")
    except Exception as e:
        if node:
            node.get_logger().error(f"Unexpected error: {e}")
        else:
            print(f"Error during initialization: {e}")
    finally:
        if node:
            node.cleanup()
            node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == "__main__":
    main()
