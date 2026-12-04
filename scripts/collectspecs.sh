#!/bin/bash

export LC_ALL=C
export PATH="/usr/local/cuda/bin:$PATH"

section() {
    printf '\n## %s\n\n' "$1"
}

run() {
    printf '\n### %s\n\n' "$*"
    printf '```text\n'
    "$@" 2>&1
    printf '\n```\n'
}

echo "# NVIDIA Jetson - System Specifications"
echo "Collected: $(date -Iseconds)"

# 1. Hardware identification
section "Hardware Identification"

run bash -c 'tr -d "\000" < /proc/device-tree/model'
run bash -c 'tr "\000" "\n" < /proc/device-tree/compatible'
run uname -m

# 2. Operating system and kernel
section "Operating System and Kernel"

run cat /etc/os-release
run uname -sr
run cat /etc/nv_tegra_release
run uptime

# 3. CPU
section "CPU Specifications"

run lscpu
run nproc
run cat /sys/devices/system/cpu/online

run bash -c '
for f in /sys/devices/system/cpu/cpu0/cpufreq/{cpuinfo_min_freq,cpuinfo_max_freq,scaling_governor}; do
    if [ -r "$f" ]; then
        echo "$(basename "$f"): $(cat "$f")"
    fi
done'

# 4. GPU
section "GPU Specifications"

run bash -c '
for d in /sys/class/devfreq/*; do
    case "$d" in
        *gpu*|*gv11b*|*ga10b*|*gp10b*|*gm20b*)
            echo "GPU device: $(basename "$d")"
            for f in available_frequencies min_freq max_freq cur_freq governor; do
                if [ -r "$d/$f" ]; then
                    echo "$f: $(cat "$d/$f")"
                fi
            done
        ;;
    esac
done'

run bash -c 'glxinfo -B 2>/dev/null || echo "OpenGL information unavailable"'

# 5. Memory
section "RAM and Swap"

run free -h
run cat /proc/meminfo
run swapon --show

# 6. Storage
section "Storage Specifications"

run lsblk -o NAME,SIZE,TYPE,FSTYPE,ROTA,MODEL
run df -h -l

# 7. JetPack and NVIDIA software
section "JetPack and NVIDIA Software"

run bash -c '
dpkg-query -W -f="\${Package}\t\${Version}\n" 2>/dev/null |
grep -E "^(nvidia-jetpack|nvidia-l4t|cuda-|libcudnn|libnvinfer|tensorrt|libopencv|vpi|libnvvpi)"
'

# 8. CUDA
section "CUDA Environment"

run nvcc --version
run bash -c 'ls -ld /usr/local/cuda*'
run bash -c 'ldconfig -p | grep -E "libcuda|libcudart|libcudnn|libnvinfer"'

# 9. Power and clock configuration
section "Power and Clock Configuration"

run sudo nvpmodel -q
run sudo jetson_clocks --show

# 10. Thermal sensors
section "Thermal Information"

run bash -c '
for z in /sys/class/thermal/thermal_zone*; do
    if [ -r "$z/type" ] && [ -r "$z/temp" ]; then
        awk -v name="$(cat "$z/type")" \
        "{printf \"%s: %.2f C\n\", name, \$1/1000}" "$z/temp"
    fi
done'

# 11. Live resource utilization
section "Resource Utilization Snapshot"

run timeout 6s tegrastats --interval 1000

# 12. Peripheral hardware
section "Peripheral Hardware"

run lsusb
run lspci

# 13. Networking hardware
section "Networking Hardware"

run bash -c 'ls /sys/class/net'
run bash -c 'lspci | grep -iE "ethernet|network|wireless"'

# 14. Development tools
section "Development Tools"

run gcc --version
run g++ --version
run cmake --version
run make --version
run git --version
run python3 --version
run python3 -m pip --version

# 15. Python libraries
section "Installed Python Libraries"

run python3 -m pip list

# 16. AI and computer vision frameworks
section "AI and Computer Vision Frameworks"

run python3 - <<'PYTHON'
import importlib

modules = [
    "numpy",
    "scipy",
    "cv2",
    "torch",
    "torchvision",
    "tensorflow",
    "tensorrt",
    "onnx",
    "onnxruntime",
    "pycuda",
    "cupy",
    "jetson_utils",
    "jtop"
]

for name in modules:
    try:
        module = importlib.import_module(name)
        print("{}: {}".format(
            name, getattr(module, "__version__", "Installed")
        ))
    except Exception as e:
        print("{}: Unavailable ({})".format(name, type(e).__name__))
PYTHON

# 17. PyTorch CUDA capabilities
section "PyTorch GPU Capabilities"

run python3 - <<'PYTHON'
try:
    import torch

    print("PyTorch version:", torch.__version__)
    print("CUDA available:", torch.cuda.is_available())
    print("CUDA build version:", torch.version.cuda)
    print("cuDNN version:", torch.backends.cudnn.version())

    if torch.cuda.is_available():
        print("GPU count:", torch.cuda.device_count())

        for i in range(torch.cuda.device_count()):
            print(torch.cuda.get_device_properties(i))

except Exception as e:
    print("Unavailable:", type(e).__name__)
PYTHON

# 18. Container environment
section "Container Environment"

run docker --version
run docker compose version
run containerd --version
run runc --version
run nvidia-container-cli --version

# 19. Kernel capabilities
section "Kernel Capabilities"

run bash -c '
zcat /proc/config.gz 2>/dev/null |
grep -E "^CONFIG_(CGROUPS|NAMESPACES|NET_NS|PID_NS|USER_NS|MEMCG|SECCOMP|SECURITY_APPARMOR|SECURITY_SELINUX|OVERLAY_FS|PREEMPT)"
'

# 20. OpenCV build configuration
section "OpenCV Build Configuration"

run python3 -c 'import cv2; print(cv2.getBuildInformation())'

printf '\n---\n'
echo "System specification collection completed."
