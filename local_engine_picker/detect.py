# Best-effort OS / GPU detection. Failures are reported, never invented.
from __future__ import annotations

import platform
import re
import shutil
import subprocess
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class MachineProfile:
    os: str
    arch: str
    gpu_vendor: Optional[str] = None
    gpu_name: Optional[str] = None
    vram_gb: Optional[float] = None
    sm: Optional[str] = None
    detected: bool = False
    detection_notes: list[str] = field(default_factory=list)
    source: str = "flags"

    def label(self) -> str:
        parts = [self.os, self.arch]
        if self.gpu_name:
            parts.append(self.gpu_name)
        elif self.gpu_vendor:
            parts.append(self.gpu_vendor)
        if self.vram_gb is not None:
            parts.append(f"{self.vram_gb:g}GB VRAM")
        return " / ".join(parts)


def normalize_os(value: Optional[str]) -> str:
    if not value:
        return "unknown"
    v = value.strip().lower()
    if v in ("win", "windows", "win32", "win64"):
        return "windows"
    if v == "linux":
        return "linux"
    if v in ("mac", "macos", "darwin", "osx"):
        return "macos"
    return "unknown"


def normalize_arch(value: Optional[str]) -> str:
    if not value:
        return "unknown"
    v = value.strip().lower().replace("-", "_")
    if v in ("x86_64", "amd64", "x64"):
        return "x86_64"
    if v in ("arm64", "aarch64", "arm64e"):
        return "arm64"
    return "unknown"


def infer_vendor_from_name(name: str) -> Optional[str]:
    n = name.lower()
    if any(x in n for x in ("nvidia", "geforce", "rtx", "gtx", "quadro", "tesla", "blackwell")):
        return "nvidia"
    if any(x in n for x in ("amd", "radeon", "rx ", "instinct")):
        return "amd"
    if any(x in n for x in ("intel", "arc ", "uhd", "iris")):
        return "intel"
    if any(x in n for x in ("apple", "m1", "m2", "m3", "m4", "m5", "metal")):
        return "apple"
    return None


def infer_sm_from_gpu_name(name: str) -> Optional[str]:
    n = name.lower().replace("-", " ")
    if re.search(r"rtx\s*50\d{2}", n) or any(x in n for x in ("5060", "5070", "5080", "5090")):
        return "120"
    if re.search(r"rtx\s*40\d{2}", n) or any(x in n for x in ("4090", "4080", "4070", "4060")):
        return "89"
    if re.search(r"rtx\s*30\d{2}", n):
        return "86"
    if "blackwell" in n:
        return "120"
    return None


def detect_os_arch() -> tuple[str, str, list[str]]:
    notes: list[str] = []
    sysname = platform.system()
    if sysname == "Windows":
        os_name = "windows"
    elif sysname == "Linux":
        os_name = "linux"
    elif sysname == "Darwin":
        os_name = "macos"
    else:
        os_name = "unknown"
        notes.append(f"无法识别 platform.system()={sysname!r}")
    machine = platform.machine()
    arch = normalize_arch(machine)
    if arch == "unknown":
        notes.append(f"无法识别 platform.machine()={machine!r}")
    return os_name, arch, notes


def _run(cmd: list[str], timeout: float = 8.0) -> tuple[int, str, str]:
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, check=False)
        return p.returncode, p.stdout or "", p.stderr or ""
    except FileNotFoundError:
        return 127, "", "not found"
    except subprocess.TimeoutExpired:
        return 124, "", "timeout"
    except OSError as e:
        return 1, "", str(e)


def detect_nvidia() -> tuple[Optional[str], Optional[float], list[str]]:
    notes: list[str] = []
    if not shutil.which("nvidia-smi"):
        notes.append("未找到 nvidia-smi，无法自动探测 NVIDIA GPU")
        return None, None, notes
    code, out, err = _run(
        ["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader,nounits"]
    )
    if code != 0:
        notes.append(f"nvidia-smi 失败（exit {code}）: {(err or out).strip()[:200]}")
        return None, None, notes
    line = out.strip().splitlines()[0] if out.strip() else ""
    if not line:
        notes.append("nvidia-smi 无输出")
        return None, None, notes
    parts = [p.strip() for p in line.split(",")]
    name = parts[0] if parts else None
    vram = None
    if len(parts) >= 2:
        try:
            vram = round(float(parts[1]) / 1024.0, 1)
        except ValueError:
            notes.append(f"无法解析显存字段: {parts[1]!r}")
    return name, vram, notes


def detect_apple_gpu() -> tuple[Optional[str], list[str]]:
    notes: list[str] = []
    if platform.system() != "Darwin":
        return None, notes
    code, out, err = _run(["system_profiler", "SPDisplaysDataType"])
    if code != 0:
        notes.append(f"system_profiler 失败: {(err or out).strip()[:200]}")
        return None, notes
    m = re.search(r"Chipset Model:\s*(.+)", out)
    if m:
        return m.group(1).strip(), notes
    notes.append("system_profiler 未给出 Chipset Model")
    return None, notes


def auto_detect() -> MachineProfile:
    os_name, arch, notes = detect_os_arch()
    vendor = None
    name = None
    vram = None
    sm = None
    n_name, n_vram, n_notes = detect_nvidia()
    notes.extend(n_notes)
    if n_name:
        vendor = "nvidia"
        name = n_name
        vram = n_vram
        sm = infer_sm_from_gpu_name(n_name)
    if vendor is None and os_name == "macos":
        a_name, a_notes = detect_apple_gpu()
        notes.extend(a_notes)
        if a_name:
            vendor = "apple"
            name = a_name
    if vendor is None and os_name != "macos":
        notes.append("未探测到 GPU；可用 --gpu / --vendor / --vram 手动指定")
    return MachineProfile(
        os=os_name,
        arch=arch,
        gpu_vendor=vendor,
        gpu_name=name,
        vram_gb=vram,
        sm=sm,
        detected=os_name != "unknown",
        detection_notes=notes,
        source="auto",
    )


def profile_from_flags(
    os_flag: Optional[str],
    arch_flag: Optional[str],
    gpu: Optional[str],
    vendor: Optional[str],
    vram: Optional[float],
    sm: Optional[str],
    auto: bool,
) -> MachineProfile:
    notes: list[str] = []
    source = "flags"
    base = MachineProfile(os="unknown", arch="unknown")
    need_auto = auto or not os_flag
    if need_auto:
        base = auto_detect()
        source = "auto" if not (os_flag or gpu or vendor or arch_flag or vram is not None) else "mixed"
        notes.extend(base.detection_notes)
    os_name = normalize_os(os_flag) if os_flag else base.os
    arch = normalize_arch(arch_flag) if arch_flag else base.arch
    gpu_name = gpu or base.gpu_name
    gpu_vendor = None
    if vendor:
        gpu_vendor = vendor.strip().lower()
        if gpu_vendor not in ("nvidia", "amd", "intel", "apple", "cpu"):
            notes.append(f"未知 --vendor={vendor!r}，已忽略")
            gpu_vendor = None
    if gpu_vendor is None and gpu_name:
        gpu_vendor = infer_vendor_from_name(gpu_name)
    if gpu_vendor is None:
        gpu_vendor = base.gpu_vendor
    vram_gb = vram if vram is not None else base.vram_gb
    sm_val = sm or (infer_sm_from_gpu_name(gpu_name) if gpu_name else None) or base.sm
    if os_flag is None and base.os == "unknown":
        notes.append("未能自动识别操作系统，请传 --os")
    if gpu_name is None and gpu_vendor is None:
        notes.append("未能识别 GPU；结果里部分引擎会标为 unknown")
    return MachineProfile(
        os=os_name,
        arch=arch,
        gpu_vendor=gpu_vendor,
        gpu_name=gpu_name,
        vram_gb=vram_gb,
        sm=sm_val,
        detected=os_name != "unknown",
        detection_notes=notes,
        source=source,
    )
