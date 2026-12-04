# NVIDIA Jetson - System Specifications
Collected: 2026-12-03T22:32:23-08:00

## Hardware Identification


### bash -c tr -d "\000" < /proc/device-tree/model

```text
NVIDIA Jetson Orin Nano Engineering Reference Developer Kit Super
```

### bash -c tr "\000" "\n" < /proc/device-tree/compatible

```text
nvidia,p3768-0000+p3767-0005-super
nvidia,p3767-0005
nvidia,tegra234

```

### uname -m

```text
aarch64

```

## Operating System and Kernel


### cat /etc/os-release

```text
PRETTY_NAME="Ubuntu 22.04.5 LTS"
NAME="Ubuntu"
VERSION_ID="22.04"
VERSION="22.04.5 LTS (Jammy Jellyfish)"
VERSION_CODENAME=jammy
ID=ubuntu
ID_LIKE=debian
HOME_URL="https://www.ubuntu.com/"
SUPPORT_URL="https://help.ubuntu.com/"
BUG_REPORT_URL="https://bugs.launchpad.net/ubuntu/"
PRIVACY_POLICY_URL="https://www.ubuntu.com/legal/terms-and-policies/privacy-policy"
UBUNTU_CODENAME=jammy

```

### uname -sr

```text
Linux 5.15.148-tegra

```

### cat /etc/nv_tegra_release

```text
# R36 (release), REVISION: 4.7, GCID: 42132812, BOARD: generic, EABI: aarch64, DATE: Thu Sep 18 22:54:44 UTC 2025
# KERNEL_VARIANT: oot
TARGET_USERSPACE_LIB_DIR=nvidia
TARGET_USERSPACE_LIB_DIR_PATH=usr/lib/aarch64-linux-gnu/nvidia

```

### uptime

```text
 22:32:23 up 1 day, 11:11,  1 user,  load average: 0.60, 0.64, 0.30

```

## CPU Specifications


### lscpu

```text
Architecture:                       aarch64
CPU op-mode(s):                     32-bit, 64-bit
Byte Order:                         Little Endian
CPU(s):                             6
On-line CPU(s) list:                0-5
Vendor ID:                          ARM
Model name:                         Cortex-A78AE
Model:                              1
Thread(s) per core:                 1
Core(s) per cluster:                3
Socket(s):                          -
Cluster(s):                         2
Stepping:                           r0p1
CPU max MHz:                        1728.0000
CPU min MHz:                        115.2000
BogoMIPS:                           62.50
Flags:                              fp asimd evtstrm aes pmull sha1 sha2 crc32 atomics fphp asimdhp cpuid asimdrdm lrcpc dcpop asimddp uscat ilrcpc flagm paca pacg
L1d cache:                          384 KiB (6 instances)
L1i cache:                          384 KiB (6 instances)
L2 cache:                           1.5 MiB (6 instances)
L3 cache:                           4 MiB (2 instances)
NUMA node(s):                       1
NUMA node0 CPU(s):                  0-5
Vulnerability Gather data sampling: Not affected
Vulnerability Itlb multihit:        Not affected
Vulnerability L1tf:                 Not affected
Vulnerability Mds:                  Not affected
Vulnerability Meltdown:             Not affected
Vulnerability Mmio stale data:      Not affected
Vulnerability Retbleed:             Not affected
Vulnerability Spec rstack overflow: Not affected
Vulnerability Spec store bypass:    Mitigation; Speculative Store Bypass disabled via prctl
Vulnerability Spectre v1:           Mitigation; __user pointer sanitization
Vulnerability Spectre v2:           Mitigation; CSV2, BHB
Vulnerability Srbds:                Not affected
Vulnerability Tsx async abort:      Not affected

```

### nproc

```text
6

```

### cat /sys/devices/system/cpu/online

```text
0-5

```

### bash -c 
for f in /sys/devices/system/cpu/cpu0/cpufreq/{cpuinfo_min_freq,cpuinfo_max_freq,scaling_governor}; do
    if [ -r "$f" ]; then
        echo "$(basename "$f"): $(cat "$f")"
    fi
done

```text
cpuinfo_min_freq: 115200
cpuinfo_max_freq: 1728000
scaling_governor: schedutil

```

## GPU Specifications


### bash -c 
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
done

```text
GPU device: 17000000.gpu
available_frequencies: 306000000 408000000 510000000 612000000 714000000 816000000 918000000 1020000000
min_freq: 306000000
max_freq: 918000000
cur_freq: 306000000
governor: nvhost_podgov

```

### bash -c glxinfo -B 2>/dev/null || echo "OpenGL information unavailable"

```text
OpenGL information unavailable

```

## RAM and Swap


### free -h

```text
               total        used        free      shared  buff/cache   available
Mem:           7.4Gi       3.5Gi       579Mi       141Mi       3.4Gi       3.6Gi
Swap:          3.7Gi       1.0Mi       3.7Gi

```

### cat /proc/meminfo

```text
MemTotal:        7802812 kB
MemFree:          593608 kB
MemAvailable:    3765300 kB
Buffers:          300128 kB
Cached:          2949228 kB
SwapCached:           40 kB
Active:          1684064 kB
Inactive:        4558172 kB
Active(anon):      16500 kB
Inactive(anon):  3157224 kB
Active(file):    1667564 kB
Inactive(file):  1400948 kB
Unevictable:       35400 kB
Mlocked:               0 kB
SwapTotal:       3901392 kB
SwapFree:        3899856 kB
Dirty:               236 kB
Writeback:             0 kB
AnonPages:       2898864 kB
Mapped:           672344 kB
Shmem:            145272 kB
KReclaimable:     310180 kB
Slab:             434440 kB
SReclaimable:     310180 kB
SUnreclaim:       124260 kB
KernelStack:       13028 kB
PageTables:        44712 kB
NFS_Unstable:          0 kB
Bounce:                0 kB
WritebackTmp:          0 kB
CommitLimit:     7802796 kB
Committed_AS:   12426912 kB
VmallocTotal:   133143592960 kB
VmallocUsed:       75132 kB
VmallocChunk:          0 kB
Percpu:             5544 kB
HardwareCorrupted:     0 kB
AnonHugePages:   1343488 kB
ShmemHugePages:        0 kB
ShmemPmdMapped:        0 kB
FileHugePages:         0 kB
FilePmdMapped:         0 kB
CmaTotal:         262144 kB
CmaFree:            6060 kB
HugePages_Total:       0
HugePages_Free:        0
HugePages_Rsvd:        0
HugePages_Surp:        0
Hugepagesize:       2048 kB
Hugetlb:               0 kB

```

### swapon --show

```text
NAME       TYPE      SIZE USED PRIO
/dev/zram0 partition 635M 256K    5
/dev/zram1 partition 635M 256K    5
/dev/zram2 partition 635M 256K    5
/dev/zram3 partition 635M 256K    5
/dev/zram4 partition 635M 256K    5
/dev/zram5 partition 635M 256K    5

```

## Storage Specifications


### lsblk -o NAME,SIZE,TYPE,FSTYPE,ROTA,MODEL

```text
NAME           SIZE TYPE FSTYPE   ROTA MODEL
loop0            4K loop             0 
loop1        178.5M loop             0 
loop2        182.2M loop             0 
loop3        188.2M loop             0 
loop4           69M loop             0 
loop5         61.9M loop             0 
loop6         61.9M loop             0 
loop7         69.1M loop             0 
loop8         46.6M loop squashfs    0 
loop9          503M loop squashfs    0 
loop10         614M loop squashfs    0 
loop11       552.9M loop squashfs    0 
loop12        91.7M loop squashfs    0 
loop13       174.6M loop squashfs    0 
loop14        44.3M loop squashfs    0 
loop15        42.6M loop squashfs    0 
loop16          16M loop             0 
loop17        54.7M loop             0 
loop18        46.8M loop squashfs    0 
mmcblk0      119.1G disk             0 
|-mmcblk0p1  117.6G part ext4        0 
|-mmcblk0p2    128M part             0 
|-mmcblk0p3    768K part             0 
|-mmcblk0p4   31.6M part             0 
|-mmcblk0p5    128M part             0 
|-mmcblk0p6    768K part             0 
|-mmcblk0p7   31.6M part             0 
|-mmcblk0p8     80M part             0 
|-mmcblk0p9    512K part             0 
|-mmcblk0p10    64M part vfat        0 
|-mmcblk0p11    80M part             0 
|-mmcblk0p12   512K part             0 
|-mmcblk0p13    64M part             0 
|-mmcblk0p14   400M part             0 
`-mmcblk0p15 479.5M part             0 
zram0          635M disk             0 
zram1          635M disk             0 
zram2          635M disk             0 
zram3          635M disk             0 
zram4          635M disk             0 
zram5          635M disk             0 

```

### df -h -l

```text
Filesystem       Size  Used Avail Use% Mounted on
/dev/mmcblk0p1   116G   28G   82G  26% /
tmpfs            3.8G  100M  3.7G   3% /dev/shm
tmpfs            1.5G   27M  1.5G   2% /run
tmpfs            5.0M  4.0K  5.0M   1% /run/lock
/dev/mmcblk0p10   63M  110K   63M   1% /boot/efi
tmpfs            762M  140K  762M   1% /run/user/1000

```

## JetPack and NVIDIA Software


### bash -c 
dpkg-query -W -f="\${Package}\t\${Version}\n" 2>/dev/null |
grep -E "^(nvidia-jetpack|nvidia-l4t|cuda-|libcudnn|libnvinfer|tensorrt|libopencv|vpi|libnvvpi)"


```text
cuda-cccl-12-6	12.6.37-1
cuda-command-line-tools-12-6	12.6.11-1
cuda-compiler-12-6	12.6.11-1
cuda-crt-12-6	12.6.68-1
cuda-cudart-12-6	12.6.68-1
cuda-cudart-dev-12-6	12.6.68-1
cuda-cuobjdump-12-6	12.6.68-1
cuda-cupti-12-6	12.6.68-1
cuda-cupti-dev-12-6	12.6.68-1
cuda-cuxxfilt-12-6	12.6.68-1
cuda-documentation-12-6	12.6.68-1
cuda-driver-dev-12-6	12.6.68-1
cuda-gdb-12-6	12.6.68-1
cuda-libraries-12-6	12.6.11-1
cuda-libraries-dev-12-6	12.6.11-1
cuda-nsight-compute-12-6	12.6.11-1
cuda-nvcc-12-6	12.6.68-1
cuda-nvdisasm-12-6	12.6.68-1
cuda-nvml-dev-12-6	12.6.68-1
cuda-nvprune-12-6	12.6.68-1
cuda-nvrtc-12-6	12.6.68-1
cuda-nvrtc-dev-12-6	12.6.68-1
cuda-nvtx-12-6	12.6.68-1
cuda-nvvm-12-6	12.6.68-1
cuda-profiler-api-12-6	12.6.68-1
cuda-sanitizer-12-6	12.6.68-1
cuda-toolkit-12-6	12.6.11-1
cuda-toolkit-12-6-config-common	12.6.68-1
cuda-toolkit-12-config-common	12.6.68-1
cuda-toolkit-config-common	12.6.68-1
cuda-tools-12-6	12.6.11-1
cuda-visual-tools-12-6	12.6.11-1
libnvinfer-bin	10.3.0.30-1+cuda12.5
libnvinfer-dev	10.3.0.30-1+cuda12.5
libnvinfer-dispatch-dev	10.3.0.30-1+cuda12.5
libnvinfer-dispatch10	10.3.0.30-1+cuda12.5
libnvinfer-headers-dev	10.3.0.30-1+cuda12.5
libnvinfer-headers-plugin-dev	10.3.0.30-1+cuda12.5
libnvinfer-lean-dev	10.3.0.30-1+cuda12.5
libnvinfer-lean10	10.3.0.30-1+cuda12.5
libnvinfer-plugin-dev	10.3.0.30-1+cuda12.5
libnvinfer-plugin10	10.3.0.30-1+cuda12.5
libnvinfer-samples	10.3.0.30-1+cuda12.5
libnvinfer-vc-plugin-dev	10.3.0.30-1+cuda12.5
libnvinfer-vc-plugin10	10.3.0.30-1+cuda12.5
libnvinfer10	10.3.0.30-1+cuda12.5
nvidia-l4t-3d-core	36.4.7-20250918154033
nvidia-l4t-apt-source	36.4.7-20250918154033
nvidia-l4t-bootloader	36.4.7-20250918154033
nvidia-l4t-camera	36.4.7-20250918154033
nvidia-l4t-configs	36.4.7-20250918154033
nvidia-l4t-core	36.4.7-20250918154033
nvidia-l4t-cuda	36.4.7-20250918154033
nvidia-l4t-cuda-utils	36.4.7-20250918154033
nvidia-l4t-display-kernel	5.15.148-tegra-36.4.7-20250918154033
nvidia-l4t-firmware	36.4.7-20250918154033
nvidia-l4t-gbm	36.4.7-20250918154033
nvidia-l4t-graphics-demos	36.4.7-20250918154033
nvidia-l4t-init	36.4.7-20250918154033
nvidia-l4t-initrd	36.4.7-20250918154033
nvidia-l4t-jetson-io	36.4.7-20250918154033
nvidia-l4t-jetsonpower-gui-tools	36.4.7-20250918154033
nvidia-l4t-kernel	5.15.148-tegra-36.4.7-20250918154033
nvidia-l4t-kernel-dtbs	5.15.148-tegra-36.4.7-20250918154033
nvidia-l4t-kernel-headers	5.15.148-tegra-36.4.7-20250918154033
nvidia-l4t-kernel-oot-headers	5.15.148-tegra-36.4.7-20250918154033
nvidia-l4t-kernel-oot-modules	5.15.148-tegra-36.4.7-20250918154033
nvidia-l4t-libwayland-client0	36.4.7-20250918154033
nvidia-l4t-libwayland-cursor0	36.4.7-20250918154033
nvidia-l4t-libwayland-egl1	36.4.7-20250918154033
nvidia-l4t-libwayland-server0	36.4.7-20250918154033
nvidia-l4t-multimedia	36.4.7-20250918154033
nvidia-l4t-multimedia-utils	36.4.7-20250918154033
nvidia-l4t-nvfancontrol	36.4.7-20250918154033
nvidia-l4t-nvml	36.4.7-20250918154033
nvidia-l4t-nvpmodel	36.4.7-20250918154033
nvidia-l4t-nvpmodel-gui-tools	36.4.7-20250918154033
nvidia-l4t-nvsci	36.4.7-20250918154033
nvidia-l4t-oem-config	36.4.7-20250918154033
nvidia-l4t-openwfd	36.4.7-20250918154033
nvidia-l4t-optee	36.4.7-20250918154033
nvidia-l4t-pva	36.4.7-20250918154033
nvidia-l4t-tools	36.4.7-20250918154033
nvidia-l4t-vulkan-sc	36.4.7-20250918154033
nvidia-l4t-vulkan-sc-dev	36.4.7-20250918154033
nvidia-l4t-vulkan-sc-samples	36.4.7-20250918154033
nvidia-l4t-vulkan-sc-sdk	36.4.7-20250918154033
nvidia-l4t-wayland	36.4.7-20250918154033
nvidia-l4t-weston	36.4.7-20250918154033
nvidia-l4t-x11	36.4.7-20250918154033
nvidia-l4t-xusb-firmware	36.4.7-20250918154033
tensorrt	10.3.0.30-1+cuda12.5
tensorrt-libs	10.3.0.30-1+cuda12.5

```

## CUDA Environment


### nvcc --version

```text
nvcc: NVIDIA (R) Cuda compiler driver
Copyright (c) 2005-2024 NVIDIA Corporation
Built on Wed_Aug_14_10:14:07_PDT_2024
Cuda compilation tools, release 12.6, V12.6.68
Build cuda_12.6.r12.6/compiler.34714021_0

```

### bash -c ls -ld /usr/local/cuda*

```text
lrwxrwxrwx  1 root root   22 Apr 23  2026 /usr/local/cuda -> /etc/alternatives/cuda
lrwxrwxrwx  1 root root   25 Apr 23  2026 /usr/local/cuda-12 -> /etc/alternatives/cuda-12
drwxr-xr-x 12 root root 4096 Apr 23  2026 /usr/local/cuda-12.6

```

### bash -c ldconfig -p | grep -E "libcuda|libcudart|libcudnn|libnvinfer"

```text
	libnvinfer_vc_plugin.so.10 (libc6,AArch64) => /lib/aarch64-linux-gnu/libnvinfer_vc_plugin.so.10
	libnvinfer_vc_plugin.so (libc6,AArch64) => /lib/aarch64-linux-gnu/libnvinfer_vc_plugin.so
	libnvinfer_plugin.so.10 (libc6,AArch64) => /lib/aarch64-linux-gnu/libnvinfer_plugin.so.10
	libnvinfer_plugin.so (libc6,AArch64) => /lib/aarch64-linux-gnu/libnvinfer_plugin.so
	libnvinfer_lean.so.10 (libc6,AArch64) => /lib/aarch64-linux-gnu/libnvinfer_lean.so.10
	libnvinfer_lean.so (libc6,AArch64) => /lib/aarch64-linux-gnu/libnvinfer_lean.so
	libnvinfer_dispatch.so.10 (libc6,AArch64) => /lib/aarch64-linux-gnu/libnvinfer_dispatch.so.10
	libnvinfer_dispatch.so (libc6,AArch64) => /lib/aarch64-linux-gnu/libnvinfer_dispatch.so
	libnvinfer.so.10 (libc6,AArch64) => /lib/aarch64-linux-gnu/libnvinfer.so.10
	libnvinfer.so (libc6,AArch64) => /lib/aarch64-linux-gnu/libnvinfer.so
	libcudart.so.12 (libc6,AArch64) => /usr/local/cuda/targets/aarch64-linux/lib/libcudart.so.12
	libcudart.so (libc6,AArch64) => /usr/local/cuda/targets/aarch64-linux/lib/libcudart.so
	libcuda.so.1 (libc6,AArch64) => /usr/lib/aarch64-linux-gnu/nvidia/libcuda.so.1
	libcuda.so (libc6,AArch64) => /lib/aarch64-linux-gnu/libcuda.so
	libcuda.so (libc6,AArch64) => /usr/lib/aarch64-linux-gnu/nvidia/libcuda.so

```

## Power and Clock Configuration


### sudo nvpmodel -q

```text
NV Power Mode: 25W
1

```

### sudo jetson_clocks --show

```text
SOC family:tegra234  Machine:NVIDIA Jetson Orin Nano Engineering Reference Developer Kit Super
Online CPUs: 0-5
cpu0:  Online=1 Governor=schedutil MinFreq=729600 MaxFreq=1344000 CurrentFreq=1267200 IdleStates: WFI=1 c7=1 
cpu1:  Online=1 Governor=schedutil MinFreq=729600 MaxFreq=1344000 CurrentFreq=1344000 IdleStates: WFI=1 c7=1 
cpu2:  Online=1 Governor=schedutil MinFreq=729600 MaxFreq=1344000 CurrentFreq=1344000 IdleStates: WFI=1 c7=1 
cpu3:  Online=1 Governor=schedutil MinFreq=729600 MaxFreq=1344000 CurrentFreq=1344000 IdleStates: WFI=1 c7=1 
cpu4:  Online=1 Governor=schedutil MinFreq=729600 MaxFreq=1344000 CurrentFreq=1190400 IdleStates: WFI=1 c7=1 
cpu5:  Online=1 Governor=schedutil MinFreq=729600 MaxFreq=1344000 CurrentFreq=729600 IdleStates: WFI=1 c7=1 
GPU MinFreq=306000000 MaxFreq=918000000 CurrentFreq=306000000
Active GPU TPCs: 4
EMC MinFreq=204000000 MaxFreq=3199000000 CurrentFreq=665600000 FreqOverride=0
FAN Dynamic Speed Control=nvfancontrol hwmon0_pwm1=62
NV Power Mode: 25W

```

## Thermal Information


### bash -c 
for z in /sys/class/thermal/thermal_zone*; do
    if [ -r "$z/type" ] && [ -r "$z/temp" ]; then
        awk -v name="$(cat "$z/type")" \
        "{printf \"%s: %.2f C\n\", name, \$1/1000}" "$z/temp"
    fi
done

```text
cpu-thermal: 46.56 C
gpu-thermal: 46.94 C
awk: read error (Resource temporarily unavailable)
awk: read error (Resource temporarily unavailable)
awk: read error (Resource temporarily unavailable)
soc0-thermal: 47.25 C
soc1-thermal: 45.97 C
soc2-thermal: 46.34 C
tj-thermal: 47.19 C

```

## Resource Utilization Snapshot


### timeout 6s tegrastats --interval 1000

```text
12-03-2026 22:32:25 RAM 3868/7620MB (lfb 14x4MB) SWAP 1/3810MB (cached 0MB) CPU [17%@883,7%@883,6%@883,41%@883,10%@729,5%@729] GR3D_FREQ 29% cpu@46.593C soc2@46.25C soc0@47.25C gpu@47.25C tj@47.25C soc1@45.937C VDD_IN 4046mW/4046mW VDD_CPU_GPU_CV 800mW/800mW VDD_SOC 1160mW/1160mW
12-03-2026 22:32:26 RAM 3868/7620MB (lfb 14x4MB) SWAP 1/3810MB (cached 0MB) CPU [27%@729,15%@729,23%@729,21%@729,4%@729,13%@729] GR3D_FREQ 7% cpu@46.343C soc2@46.156C soc0@47.25C gpu@47.312C tj@47.312C soc1@45.968C VDD_IN 4046mW/4046mW VDD_CPU_GPU_CV 800mW/800mW VDD_SOC 1160mW/1160mW
12-03-2026 22:32:27 RAM 3874/7620MB (lfb 14x4MB) SWAP 1/3810MB (cached 0MB) CPU [22%@1344,31%@1344,51%@1344,31%@1344,20%@729,23%@729] GR3D_FREQ 7% cpu@46.812C soc2@46.281C soc0@47.406C gpu@47C tj@47.406C soc1@46.031C VDD_IN 4360mW/4151mW VDD_CPU_GPU_CV 1078mW/893mW VDD_SOC 1158mW/1159mW
12-03-2026 22:32:28 RAM 3872/7620MB (lfb 14x4MB) SWAP 1/3810MB (cached 0MB) CPU [26%@729,17%@729,45%@729,40%@729,38%@729,28%@729] GR3D_FREQ 7% cpu@46.781C soc2@46.343C soc0@47.25C gpu@47.031C tj@47.25C soc1@46.156C VDD_IN 4465mW/4229mW VDD_CPU_GPU_CV 1074mW/938mW VDD_SOC 1196mW/1169mW
12-03-2026 22:32:29 RAM 3879/7620MB (lfb 14x4MB) SWAP 1/3810MB (cached 0MB) CPU [45%@1344,42%@1344,30%@1344,31%@1344,43%@960,12%@960] GR3D_FREQ 20% cpu@46.656C soc2@46.375C soc0@47.25C gpu@47.25C tj@47.281C soc1@45.968C VDD_IN 4968mW/4377mW VDD_CPU_GPU_CV 1309mW/1012mW VDD_SOC 1269mW/1189mW

```

## Peripheral Hardware


### lsusb

```text
Bus 002 Device 002: ID 0bda:0489 Realtek Semiconductor Corp. 4-Port USB 3.0 Hub
Bus 002 Device 001: ID 1d6b:0003 Linux Foundation 3.0 root hub
Bus 001 Device 003: ID 13d3:3549 IMC Networks Bluetooth Radio
Bus 001 Device 004: ID 046d:c534 Logitech, Inc. Unifying Receiver
Bus 001 Device 002: ID 0bda:5489 Realtek Semiconductor Corp. 4-Port USB 2.0 Hub
Bus 001 Device 001: ID 1d6b:0002 Linux Foundation 2.0 root hub

```

### lspci

```text
0001:00:00.0 PCI bridge: NVIDIA Corporation Device 229e (rev a1)
0001:01:00.0 Network controller: Realtek Semiconductor Co., Ltd. RTL8822CE 802.11ac PCIe Wireless Network Adapter
0008:00:00.0 PCI bridge: NVIDIA Corporation Device 229c (rev a1)
0008:01:00.0 Ethernet controller: Realtek Semiconductor Co., Ltd. RTL8111/8168/8411 PCI Express Gigabit Ethernet Controller (rev 15)

```

## Networking Hardware


### bash -c ls /sys/class/net

```text
can0
enP8p1s0
l4tbr0
lo
usb0
usb1
wlP1p1s0

```

### bash -c lspci | grep -iE "ethernet|network|wireless"

```text
0001:01:00.0 Network controller: Realtek Semiconductor Co., Ltd. RTL8822CE 802.11ac PCIe Wireless Network Adapter
0008:01:00.0 Ethernet controller: Realtek Semiconductor Co., Ltd. RTL8111/8168/8411 PCI Express Gigabit Ethernet Controller (rev 15)

```

## Development Tools


### gcc --version

```text
gcc (Ubuntu 11.4.0-1ubuntu1~22.04.3) 11.4.0
Copyright (C) 2021 Free Software Foundation, Inc.
This is free software; see the source for copying conditions.  There is NO
warranty; not even for MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.


```

### g++ --version

```text
g++ (Ubuntu 11.4.0-1ubuntu1~22.04.3) 11.4.0
Copyright (C) 2021 Free Software Foundation, Inc.
This is free software; see the source for copying conditions.  There is NO
warranty; not even for MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.


```

### cmake --version

```text
cmake version 3.22.1

CMake suite maintained and supported by Kitware (kitware.com/cmake).

```

### make --version

```text
GNU Make 4.3
Built for aarch64-unknown-linux-gnu
Copyright (C) 1988-2020 Free Software Foundation, Inc.
License GPLv3+: GNU GPL version 3 or later <http://gnu.org/licenses/gpl.html>
This is free software: you are free to change and redistribute it.
There is NO WARRANTY, to the extent permitted by law.

```

### git --version

```text
git version 2.34.1

```

### python3 --version

```text
Python 3.10.12

```

### python3 -m pip --version

```text
pip 22.0.2 from /usr/lib/python3/dist-packages/pip (python 3.10)

```

## Installed Python Libraries


### python3 -m pip list

```text
Package                Version
---------------------- ----------------
appdirs                1.4.4
apturl                 0.5.2
attrs                  21.2.0
bcrypt                 3.2.0
beniget                0.4.1
blinker                1.4
Brlapi                 0.8.3
Brotli                 1.0.9
certifi                2020.6.20
chardet                4.0.0
click                  8.0.3
colorama               0.4.4
coloredlogs            15.0.1
cpuset                 1.6
cryptography           3.4.8
cuda-bindings          13.2.0
cuda-pathfinder        1.5.3
cuda-toolkit           13.0.2
cupshelpers            1.0
cycler                 0.11.0
dbus-python            1.2.18
decorator              4.4.2
defer                  1.0.6
distro                 1.7.0
distro-info            1.1+ubuntu0.2
duplicity              0.8.21
fasteners              0.14.1
filelock               3.29.0
flatbuffers            25.12.19
fonttools              4.29.1
fs                     2.4.12
fsspec                 2026.3.0
future                 0.18.2
gast                   0.5.2
httplib2               0.20.2
humanfriendly          10.0
idna                   3.3
importlib-metadata     4.6.4
jeepney                0.7.1
Jetson.GPIO            2.1.7
Jinja2                 3.1.6
keyring                23.5.0
kiwisolver             1.3.2
language-selector      0.1
launchpadlib           1.10.16
lazr.restfulclient     0.14.4
lazr.uri               1.0.6
lockfile               0.12.2
louis                  3.20.0
lxml                   4.8.0
lz4                    3.1.3+dfsg
macaroonbakery         1.3.1
Mako                   1.1.3
MarkupSafe             2.0.1
matplotlib             3.5.1
ml_dtypes              0.5.4
monotonic              1.6
more-itertools         8.10.0
mpmath                 1.3.0
networkx               3.4.2
numpy                  2.2.6
nvidia-cublas          13.1.0.3
nvidia-cuda-cupti      13.0.85
nvidia-cuda-nvrtc      13.0.88
nvidia-cuda-runtime    13.0.96
nvidia-cudnn-cu13      9.19.0.56
nvidia-cufft           12.0.0.61
nvidia-cufile          1.15.1.6
nvidia-curand          10.4.0.35
nvidia-cusolver        12.0.4.66
nvidia-cusparse        12.6.3.3
nvidia-cusparselt-cu13 0.8.0
nvidia-nccl-cu13       2.28.9
nvidia-nvjitlink       13.0.88
nvidia-nvshmem-cu13    3.4.5
nvidia-nvtx            13.0.85
oauthlib               3.2.0
olefile                0.46
onboard                1.4.1
onnx                   1.21.0
onnxruntime            1.23.2
onnxslim               0.1.91
opencv-python          4.13.0.92
packaging              21.3
pandas                 1.3.5
paramiko               2.9.3
pexpect                4.8.0
Pillow                 9.0.1
pip                    22.0.2
ply                    3.11
polars                 1.40.1
polars-runtime-32      1.40.1
protobuf               7.34.1
psutil                 7.2.2
ptyprocess             0.7.0
pycairo                1.20.1
pycups                 2.0.1
PyGObject              3.42.1
PyJWT                  2.3.0
pymacaroons            0.13.0
PyNaCl                 1.5.0
PyOpenGL               3.1.5
pyparsing              2.4.7
PyQt5                  5.15.6
PyQt5-sip              12.9.1
pyRFC3339              1.1
python-apt             2.4.0+ubuntu4.1
python-dateutil        2.8.1
python-dbusmock        0.27.5
python-debian          0.1.43+ubuntu1.1
pythran                0.10.0
pytz                   2022.1
pyxdg                  0.27
PyYAML                 5.4.1
requests               2.25.1
scipy                  1.8.0
SecretStorage          3.3.1
setuptools             59.6.0
six                    1.16.0
sympy                  1.14.0
systemd-python         234
tensorrt               10.3.0
tensorrt_dispatch      10.3.0
tensorrt_lean          10.3.0
torch                  2.11.0
torchvision            0.26.0
tqdm                   4.67.3
triton                 3.6.0
typing_extensions      4.15.0
ubuntu-drivers-common  0.0.0
ubuntu-pro-client      8001
ufoLib2                0.13.1
ultralytics            8.4.36
ultralytics-thop       2.0.18
unicodedata2           14.0.0
urllib3                1.26.5
urwid                  2.1.2
wadllib                1.3.6
wheel                  0.37.1
xdg                    5
xkit                   0.0.0
zipp                   1.0.0

```

## AI and Computer Vision Frameworks


### python3 -

```text
/usr/lib/python3/dist-packages/scipy/__init__.py:146: UserWarning: A NumPy version >=1.17.3 and <1.25.0 is required for this version of SciPy (detected version 2.2.6
  warnings.warn(f"A NumPy version >={np_minversion} and <{np_maxversion}"
[0;93m2026-12-03 22:32:57.177442481 [W:onnxruntime:Default, device_discovery.cc:164 DiscoverDevicesForPlatform] GPU device discovery failed: device_discovery.cc:89 ReadFileContents Failed to open file: "/sys/class/drm/card1/device/vendor"[m
numpy: 2.2.6
scipy: 1.8.0
cv2: 4.13.0
torch: 2.11.0+cu130
torchvision: 0.26.0+cu130
tensorflow: Unavailable (ModuleNotFoundError)
tensorrt: Unavailable (ImportError)
onnx: 1.21.0
onnxruntime: 1.23.2
pycuda: Unavailable (ModuleNotFoundError)
cupy: Unavailable (ModuleNotFoundError)
jetson_utils: Unavailable (ModuleNotFoundError)
jtop: Unavailable (ModuleNotFoundError)

```

## PyTorch GPU Capabilities


### python3 -

```text
/home/acv5/.local/lib/python3.10/site-packages/torch/cuda/__init__.py:180: UserWarning: CUDA initialization: The NVIDIA driver on your system is too old (found version 12060). Please update your GPU driver by downloading and installing a new version from the URL: http://www.nvidia.com/Download/index.aspx Alternatively, go to: https://pytorch.org to install a PyTorch version that has been compiled with your version of the CUDA driver. (Triggered internally at /pytorch/c10/cuda/CUDAFunctions.cpp:119.)
  return torch._C._cuda_getDeviceCount() > 0
PyTorch version: 2.11.0+cu130
CUDA available: False
CUDA build version: 13.0
cuDNN version: 91900

```

## Container Environment


### docker --version

```text
./collectspecs.sh: line 13: docker: command not found

```

### docker compose version

```text
./collectspecs.sh: line 13: docker: command not found

```

### containerd --version

```text
./collectspecs.sh: line 13: containerd: command not found

```

### runc --version

```text
./collectspecs.sh: line 13: runc: command not found

```

### nvidia-container-cli --version

```text
./collectspecs.sh: line 13: nvidia-container-cli: command not found

```

## Kernel Capabilities


### bash -c 
zcat /proc/config.gz 2>/dev/null |
grep -E "^CONFIG_(CGROUPS|NAMESPACES|NET_NS|PID_NS|USER_NS|MEMCG|SECCOMP|SECURITY_APPARMOR|SECURITY_SELINUX|OVERLAY_FS|PREEMPT)"


```text
CONFIG_PREEMPT=y
CONFIG_PREEMPT_COUNT=y
CONFIG_PREEMPTION=y
CONFIG_PREEMPT_RCU=y
CONFIG_CGROUPS=y
CONFIG_MEMCG=y
CONFIG_MEMCG_SWAP=y
CONFIG_MEMCG_KMEM=y
CONFIG_NAMESPACES=y
CONFIG_USER_NS=y
CONFIG_PID_NS=y
CONFIG_NET_NS=y
CONFIG_SECCOMP=y
CONFIG_SECCOMP_FILTER=y
CONFIG_PREEMPT_NOTIFIERS=y
CONFIG_OVERLAY_FS=y
CONFIG_OVERLAY_FS_REDIRECT_ALWAYS_FOLLOW=y
CONFIG_SECURITY_SELINUX=y
CONFIG_SECURITY_SELINUX_DEVELOP=y
CONFIG_SECURITY_SELINUX_AVC_STATS=y
CONFIG_SECURITY_SELINUX_CHECKREQPROT_VALUE=0
CONFIG_SECURITY_SELINUX_SIDTAB_HASH_BITS=9
CONFIG_SECURITY_SELINUX_SID2STR_CACHE_SIZE=256

```

## OpenCV Build Configuration


### python3 -c import cv2; print(cv2.getBuildInformation())

```text

General configuration for OpenCV 4.13.0 =====================================
  Version control:               4.13.0-1-gb4c5ec4042-dirty

  Platform:
    Timestamp:                   2026-02-03T09:23:14Z
    Host:                        Linux 6.8.0-51-generic aarch64
    CMake:                       4.2.1
    CMake generator:             Unix Makefiles
    CMake build tool:            /bin/gmake
    Configuration:               Release
    Algorithm Hint:              ALGO_HINT_ACCURATE

  CPU/HW features:
    Baseline:                    NEON FP16
      requested:                 DETECT
    Dispatched code generation:  NEON_DOTPROD NEON_FP16 NEON_BF16
      requested:                 NEON_FP16 NEON_BF16 NEON_DOTPROD
      NEON_DOTPROD (2 files):    + NEON_DOTPROD
      NEON_FP16 (2 files):       + NEON_FP16
      NEON_BF16 (0 files):       + NEON_BF16

  C/C++:
    Built as dynamic libs?:      NO
    C++ standard:                11
    C++ Compiler:                /opt/rh/gcc-toolset-14/root/usr/bin/c++  (ver 14.2.1)
    C++ flags (Release):         -Wl,-strip-all   -fsigned-char -W -Wall -Wreturn-type -Wnon-virtual-dtor -Waddress -Wsequence-point -Wformat -Wformat-security -Wmissing-declarations -Wundef -Winit-self -Wpointer-arith -Wshadow -Wsign-promo -Wuninitialized -Wsuggest-override -Wno-delete-non-virtual-dtor -Wno-comment -Wimplicit-fallthrough=3 -Wno-strict-overflow -fdiagnostics-show-option -pthread -fomit-frame-pointer -ffunction-sections -fdata-sections  -fvisibility=hidden -fvisibility-inlines-hidden -O3 -DNDEBUG  -DNDEBUG
    C++ flags (Debug):           -Wl,-strip-all   -fsigned-char -W -Wall -Wreturn-type -Wnon-virtual-dtor -Waddress -Wsequence-point -Wformat -Wformat-security -Wmissing-declarations -Wundef -Winit-self -Wpointer-arith -Wshadow -Wsign-promo -Wuninitialized -Wsuggest-override -Wno-delete-non-virtual-dtor -Wno-comment -Wimplicit-fallthrough=3 -Wno-strict-overflow -fdiagnostics-show-option -pthread -fomit-frame-pointer -ffunction-sections -fdata-sections  -fvisibility=hidden -fvisibility-inlines-hidden -g  -O0 -DDEBUG -D_DEBUG
    C Compiler:                  /opt/rh/gcc-toolset-14/root/usr/bin/cc
    C flags (Release):           -Wl,-strip-all   -fsigned-char -W -Wall -Wreturn-type -Waddress -Wsequence-point -Wformat -Wformat-security -Wmissing-declarations -Wmissing-prototypes -Wstrict-prototypes -Wundef -Winit-self -Wpointer-arith -Wshadow -Wuninitialized -Wno-comment -Wimplicit-fallthrough=3 -Wno-strict-overflow -fdiagnostics-show-option -pthread -fomit-frame-pointer -ffunction-sections -fdata-sections  -fvisibility=hidden -O3 -DNDEBUG  -DNDEBUG
    C flags (Debug):             -Wl,-strip-all   -fsigned-char -W -Wall -Wreturn-type -Waddress -Wsequence-point -Wformat -Wformat-security -Wmissing-declarations -Wmissing-prototypes -Wstrict-prototypes -Wundef -Winit-self -Wpointer-arith -Wshadow -Wuninitialized -Wno-comment -Wimplicit-fallthrough=3 -Wno-strict-overflow -fdiagnostics-show-option -pthread -fomit-frame-pointer -ffunction-sections -fdata-sections  -fvisibility=hidden -g  -O0 -DDEBUG -D_DEBUG
    Linker flags (Release):      -L/ffmpeg_build/lib  -Wl,--gc-sections -Wl,--as-needed -Wl,--no-undefined  
    Linker flags (Debug):        -L/ffmpeg_build/lib  -Wl,--gc-sections -Wl,--as-needed -Wl,--no-undefined  
    ccache:                      YES
    Precompiled headers:         NO
    Extra dependencies:          /usr/lib64/libopenblasp.so Qt5::Core Qt5::Gui Qt5::Widgets Qt5::Test Qt5::Concurrent avif /usr/local/lib/libpng.so /usr/lib64/libz.so dl m pthread rt
    3rdparty dependencies:       libprotobuf ade ittnotify libjpeg-turbo libwebp libtiff libopenjp2 IlmImf tegra_hal kleidicv_hal kleidicv kleidicv_thread

  OpenCV modules:
    To be built:                 calib3d core dnn features2d flann gapi highgui imgcodecs imgproc ml objdetect photo python3 stitching video videoio
    Disabled:                    world
    Disabled by dependency:      -
    Unavailable:                 java python2 ts
    Applications:                -
    Documentation:               NO
    Non-free algorithms:         NO

  GUI:                           QT5
    QT:                          YES (ver 5.15.18 )
      QT OpenGL support:         NO
    GTK+:                        NO
    VTK support:                 NO

  Media I/O: 
    ZLib:                        /usr/lib64/libz.so (ver 1.2.11)
    JPEG:                        build-libjpeg-turbo (ver 3.1.2-70)
      SIMD Support Request:      YES
      SIMD Support:              YES
    WEBP:                        build (ver decoder: 0x0210, encoder: 0x0210, demux: 0x0107)
    AVIF:                        avif (ver 1.3.0)
    PNG:                         /usr/local/lib/libpng.so (ver 1.6.48)
    TIFF:                        build (ver 42 - 4.7.1)
    JPEG 2000:                   build (ver 2.5.3)
    OpenEXR:                     build (ver 2.3.0)
    GIF:                         YES
    HDR:                         YES
    SUNRASTER:                   YES
    PXM:                         YES
    PFM:                         YES

  Video I/O:
    FFMPEG:                      YES
      avcodec:                   YES (59.37.100)
      avformat:                  YES (59.27.100)
      avutil:                    YES (57.28.100)
      swscale:                   YES (6.7.100)
      avdevice:                  YES (59.7.100)
    GStreamer:                   NO
    v4l/v4l2:                    YES (linux/videodev2.h)
    Orbbec:                      YES

  Parallel framework:            pthreads

  Trace:                         YES (with Intel ITT(3.25.4))

  Other third-party libraries:
    Lapack:                      YES (/usr/lib64/libopenblasp.so)
    Eigen:                       NO
    Custom HAL:                  YES (carotene (ver 0.0.1) KleidiCV (ver 0.7.0))
    Protobuf:                    build (3.19.1)
    Flatbuffers:                 builtin/3rdparty (25.9.23)

  OpenCL:                        YES (no extra features)
    Include path:                /io/opencv/3rdparty/include/opencl/1.2
    Link libraries:              Dynamic load

  Python 3:
    Interpreter:                 /opt/python/cp39-cp39/bin/python3.9 (ver 3.9.25)
    Libraries:                   libpython3.9m.a (ver 3.9.25)
    Limited API:                 YES (ver 0x03060000)
    numpy:                       /home/ci/.local/lib/python3.9/site-packages/numpy/_core/include (ver 2.0.2)
    install path:                python/cv2/python-3

  Python (for build):            /opt/python/cp39-cp39/bin/python3.9

  Java:                          
    ant:                         NO
    Java:                        NO
    JNI:                         NO
    Java wrappers:               NO
    Java tests:                  NO

  Install to:                    /io/_skbuild/linux-aarch64-3.9/cmake-install
-----------------------------------------------------------------



```

---
System specification collection completed.
