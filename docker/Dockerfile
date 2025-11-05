# AV-Security-Data-Poisoning Dockerfile
# Base image with CUDA support for GPU acceleration

FROM nvidia/cuda:11.8.0-cudnn8-devel-ubuntu22.04

# Metadata
LABEL maintainer="av-security-team"
LABEL description="AV Security Data Poisoning Research Environment"
LABEL version="1.0"

# Set environment variables
ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONUNBUFFERED=1
ENV CUDA_HOME=/usr/local/cuda
ENV PATH=${CUDA_HOME}/bin:${PATH}
ENV LD_LIBRARY_PATH=${CUDA_HOME}/lib64:${LD_LIBRARY_PATH}

# Set working directory
WORKDIR /workspace

# Install system dependencies
RUN apt-get update && apt-get install -y \
    # Build tools
    build-essential \
    cmake \
    git \
    wget \
    curl \
    unzip \
    # Python dependencies
    python3.9 \
    python3.9-dev \
    python3-pip \
    python3-setuptools \
    # Computer vision libraries
    libopencv-dev \
    libgl1-mesa-glx \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgomp1 \
    # Graphics libraries (for CARLA)
    libomp5 \
    libpng16-16 \
    libtiff5 \
    libvulkan1 \
    vulkan-utils \
    # Audio libraries
    libsndfile1 \
    # Other utilities
    vim \
    nano \
    htop \
    tmux \
    screen \
    && rm -rf /var/lib/apt/lists/*

# Upgrade pip
RUN python3.9 -m pip install --upgrade pip setuptools wheel

# Install Python dependencies
COPY requirements.txt /workspace/requirements.txt
RUN pip3 install --no-cache-dir -r requirements.txt

# Install PyTorch with CUDA 11.8 support
RUN pip3 install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

# Install detectron2 from source
RUN pip3 install 'git+https://github.com/facebookresearch/detectron2.git'

# Install MMDetection (optional, for comparisons)
RUN pip3 install openmim && \
    mim install mmengine && \
    mim install "mmcv>=2.0.0" && \
    mim install "mmdet>=3.0.0"

# Create necessary directories
RUN mkdir -p /workspace/data /workspace/models /workspace/results /workspace/logs

# Set Python path
ENV PYTHONPATH=/workspace:$PYTHONPATH

# Expose ports for Jupyter, TensorBoard, MLflow
EXPOSE 8888 6006 5000

# Default command (can be overridden)
CMD ["/bin/bash"]
