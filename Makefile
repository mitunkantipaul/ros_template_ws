# Makefile for ROS 2 Workspace Automation

# Force bash shell for all commands
SHELL := /bin/bash

ROS_DISTRO ?= humble
PKG ?= camera_publisher
NODE ?= $(PKG)   # Default node name same as package
VENV_DIR := .venv

# Common activation
ACTIVATE = . $(VENV_DIR)/bin/activate && . /opt/ros/$(ROS_DISTRO)/setup.bash
ACTIVATE_WS = $(ACTIVATE) && . install/setup.bash

# Default target
.DEFAULT_GOAL := help

# ---------------------------------
# Targets (format: target alias: ## description)
# ---------------------------------

setup s: ## Create venv and install dependencies
	@echo "[INFO] Creating venv and installing dependencies..."
	@if [ ! -d "$(VENV_DIR)" ]; then python3 -m venv $(VENV_DIR); fi
	@$(ACTIVATE) && pip install --upgrade pip setuptools wheel
	@if [ -f requirements.txt ]; then $(ACTIVATE) && pip install -r requirements.txt; fi

build b: ## Build all packages
	@echo "[INFO] Building workspace..."
	@$(ACTIVATE) && colcon build --symlink-install --event-handlers console_cohesion+

build-pkg bp: ## Build only one package (use: make build-pkg PKG=my_package)
	@echo "[INFO] Building package: $(PKG)"
	@$(ACTIVATE) && colcon build --packages-select $(PKG) --symlink-install --event-handlers console_cohesion+

test t: ## Run colcon tests
	@echo "[INFO] Running tests..."
	@$(ACTIVATE) && colcon test --event-handlers console_cohesion+

env e: ## Open environment shell with venv + workspace sourced
	@echo "[INFO] Sourcing environment..."
	@$(ACTIVATE_WS) && bash

run r: ## Run default node (PKG=package NODE=node)
	@$(ACTIVATE_WS) && ros2 run $(PKG) $(NODE)

run-debug rd: ## Run node with debug params (example: camera_publisher)
	@$(ACTIVATE_WS) && ros2 run $(PKG) $(NODE) --ros-args -p debug:=true -p device_id:=0

run-node rn: ## Run any node (use: make run-node PKG=my_pkg NODE=my_node)
	@$(ACTIVATE_WS) && ros2 run $(PKG) $(NODE)

launch l: ## Run Camera Publisher launch file
	@$(ACTIVATE_WS) && ros2 launch $(PKG) camera.launch.py

clean c: ## Remove build, install, and log directories
	@echo "[INFO] Cleaning build/install/log directories..."
	@rm -rf build/ install/ log/

help h: ## Show this help (auto-detected from targets)
	@echo "Usage: make <target>"
	@echo ""
	@awk '\
		/^[a-zA-Z0-9_-]+([[:space:]]+[a-zA-Z0-9_-]+)*:[[:space:]]*##/ { \
			split($$0, parts, "##"); \
			main=parts[1]; \
			sub(/:[[:space:]]*$$/, "", main); \
			desc=parts[2]; \
			gsub(/^[[:space:]]+|[[:space:]]+$$/, "", desc); \
			n=split(main, names, /[[:space:]]+/); \
			target=names[1]; \
			aliases=""; \
			if(n>1){ \
				aliases="("; \
				for(i=2;i<=n;i++) { \
					aliases=aliases names[i]; \
					if(i<n) aliases=aliases ", "; \
				} \
				aliases=aliases ")"; \
			} \
			target_col = sprintf("\033[1m%-12s\033[0m", target); \
			alias_col = aliases ? sprintf("\033[33m%-8s\033[0m", aliases) : sprintf("%-8s", ""); \
			printf "  %s %s  %s\n", target_col, alias_col, desc; \
		}' $(MAKEFILE_LIST)
