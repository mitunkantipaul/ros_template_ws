# 🤖 ROS 2 Workspace Template for VS Code

A modern, fully-configured ROS 2 workspace template designed for efficient development in Visual Studio Code. This template provides everything you need to start building ROS 2 applications with best practices, automation tools, and a sample camera publisher node.

## 🎯 Purpose

This repository serves as a **production-ready template** for ROS 2 development with:

- **Pre-configured VS Code environment** with recommended extensions
- **Automated build system** using Make targets
- **Python virtual environment** integration
- **Sample camera publisher node** as a starting reference
- **Development tools** (linting, formatting, testing)
- **Comprehensive documentation** and best practices

## 🚀 Quick Start

### 1. Clone and Setup

```bash
# Clone this template (replace 'my_ros_project' with your project name)
git clone https://github.com/mitunkantipaul/ros_template_ws.git my_ros_project
cd my_ros_project

# Initial setup (creates venv, installs dependencies)
make setup
```

### 2. Build the Workspace

```bash
# Build all packages
make build

# Or build specific package
make build-pkg PKG=your_package
```

### 3. Run Sample Node

```bash
# Run the camera publisher (example node)
make run

# Or with debug mode
make run-debug
```

### 4. Start Development

```bash
# Open development environment
make env

# Or directly in VS Code
code .
```

## 📁 Project Structure

```text
ros_template_ws/
├── .vscode/                    # VS Code configuration
│   ├── settings.json          # Editor settings
│   ├── launch.json            # Debug configurations
│   └── tasks.json             # Build/run tasks
├── src/                       # ROS 2 packages source
│   └── camera_publisher/      # Sample package
│       ├── camera_publisher/  # Python module
│       ├── launch/            # Launch files
│       ├── package.xml        # Package metadata
│       └── setup.py           # Python package setup
├── build/                     # Build artifacts (auto-generated)
├── install/                   # Installed packages (auto-generated)
├── log/                       # Build/test logs (auto-generated)
├── .venv/                     # Python virtual environment
├── Makefile                   # Automation commands
├── requirements.txt           # Python dependencies
├── .gitignore                 # Git ignore rules
└── README.md                  # This file
```

## 🛠️ Available Make Commands

| Command | Alias | Description |
|---------|-------|-------------|
| `make setup` | `make s` | Create venv and install dependencies |
| `make build` | `make b` | Build all packages |
| `make build-pkg` | `make bp` | Build specific package |
| `make test` | `make t` | Run tests |
| `make run` | `make r` | Run default node |
| `make run-debug` | `make rd` | Run with debug parameters |
| `make launch` | `make l` | Run launch file |
| `make clean` | `make c` | Clean build directories |
| `make env` | `make e` | Open development shell |
| `make help` | `make h` | Show all commands |

### Examples

```bash
# Build specific package
make build-pkg PKG=my_new_package

# Run specific node
make run-node PKG=my_package NODE=my_node

# Run with custom parameters
ros2 run camera_publisher camera_publisher --ros-args -p fps:=15.0 -p debug:=true
```

## 📦 Creating New Packages

### Python Package

```bash
# Navigate to src directory
cd src

# Create new Python package
ros2 pkg create --build-type ament_python my_new_package \
    --dependencies rclpy sensor_msgs geometry_msgs

# Build the new package
make build-pkg PKG=my_new_package
```

### C++ Package

```bash
# Create new C++ package
ros2 pkg create --build-type ament_cmake my_cpp_package \
    --dependencies rclcpp sensor_msgs geometry_msgs

# Build the new package
make build-pkg PKG=my_cpp_package
```

## 🔧 Development Tools

### Included Tools

- **Black**: Python code formatting
- **Ruff**: Fast Python linter
- **pytest**: Python testing framework
- **Python LSP Server**: IntelliSense and code analysis
- **Type checking**: Static type analysis

### VS Code Extensions (Recommended)

- **Python Extension Pack**: Full Python development support
- **ROS Extension**: ROS-specific tools and debugging
- **GitLens**: Enhanced Git integration
- **Thunder Client**: API testing (for ROS services)

## 🎥 Sample Camera Publisher

The template includes a fully-documented camera publisher node demonstrating:

- **Robust camera handling** with error recovery
- **Parameter management** for configuration
- **Performance monitoring** and statistics
- **Debug capabilities** and logging
- **Proper resource cleanup**

### Usage

```bash
# Basic usage
make run

# With custom camera device
ros2 run camera_publisher camera_publisher --ros-args -p device_id:=1

# Debug mode with statistics
ros2 run camera_publisher camera_publisher --ros-args -p debug:=true -p stats_interval:=2.0
```

## 🐛 Troubleshooting

### Common Issues

**"Permission denied" for camera device:**

```bash
# Add user to video group
sudo usermod -a -G video $USER
# Then logout/login or reboot
```

**Python module not found:**

```bash
# Ensure workspace is sourced
source install/setup.bash
# Or use make commands which handle this automatically
```

**Build failures:**

```bash
# Clean and rebuild
make clean
make setup
make build
```

**Camera device busy:**

```bash
# Check what's using the camera
lsof /dev/video0
# Kill the process or use different device_id
```

## 🤝 Contributing to Your Project

1. **Fork/Clone** this template for your project
2. **Modify** the camera_publisher package or create new packages
3. **Update** package.xml and setup.py with your information
4. **Customize** VS Code settings for your team
5. **Add** your specific dependencies to requirements.txt

## 📚 Next Steps

1. **Customize the template** for your specific use case
2. **Add your packages** to the `src/` directory
3. **Configure parameters** in launch files
4. **Set up CI/CD** for your project
5. **Deploy** using Docker or direct installation

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

**Note for Template Users**: You're free to change this license to suit your project's needs. The MIT License is chosen for maximum permissiveness in template usage.

## 🆘 Support

- **ROS 2 Documentation**: [docs.ros.org](https://docs.ros.org)
- **Colcon Documentation**: [colcon.readthedocs.io](https://colcon.readthedocs.io)
- **VS Code ROS**: [github.com/ms-iot/vscode-ros](https://github.com/ms-iot/vscode-ros)

---

**Happy ROS 2 Development! 🤖✨**
