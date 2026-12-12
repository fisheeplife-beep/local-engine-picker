# Recommendation logic over the engine catalog.
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Optional

from .catalog import AUTHOR_BOX, CHECK_DATE, CHECK_TZ, ENGINES
from .detect import MachineProfile

Fit = str


@dataclass
class EngineAdvice:
    engine_id: str
    name: str
    fit: Fit
    reasons: list[str]
    pin: str
    tag: str
    install: str
    stale: list[str]
    gpu_verified: bool
    companion: Optional[str]
    companion_pin: Optional[str]
    official_zh_docs: bool
    official_zh_docs_url: Optional[str]
    license: str
    url: str
    default_bind: Optional[str]
    notes: list[str]


def _is_blackwell(profile: MachineProfile) -> Optional[bool]:
    if profile.sm in ("120", "121"):
        return True
    if profile.gpu_name:
        n = profile.gpu_name.lower()
        if "blackwell" in n or "rtx 50" in n or "rtx50" in n:
            return True
        if any(x in n for x in ("5060", "5070", "5080", "5090")):
            return True
        if any(x in n for x in ("4060", "4070", "4080", "4090", "3060", "3070", "3080", "3090")):
            return False
    if profile.gpu_vendor == "nvidia":
        return None
    return False


def _pick_install(engine: dict[str, Any], profile: MachineProfile, lang: str) -> str:
    paths = engine.get("install_paths") or {}
    key = None
    eid = engine["id"]
    if eid == "basalt":
        if profile.os == "windows":
            key = "windows-x64"
        elif profile.os == "linux":
            key = "linux-x64"
    elif eid == "magnitude":
        if profile.os == "windows":
            key = "windows-x64"
        elif profile.os == "macos":
            key = "macos"
        elif profile.os == "linux":
            key = "linux"
    elif eid == "tensorfold":
        if profile.os == "windows" and (profile.gpu_vendor in (None, "nvidia")):
            key = "windows-x64-nvidia"
        elif profile.os == "linux":
            key = "linux-nvidia"
        elif profile.os == "macos" or profile.gpu_vendor == "apple":
            key = "macos-apple"
    elif eid == "strata":
        key = "windows-x64" if profile.os == "windows" else "any"
    block = paths.get(key) if key else None
    if not block and paths:
        block = next(iter(paths.values()))
    if not block:
        return "(no install path recorded)"
    return block.get(lang) or block.get("zh") or block.get("en") or str(block)


def evaluate_basalt(profile: MachineProfile) -> tuple[Fit, list[str]]:
    if profile.os == "macos":
        return "no_fit", ["Basalt 发行包面向 Windows / Linux + NVIDIA Blackwell，不含 macOS"]
    if profile.os not in ("windows", "linux"):
        return "unknown", ["操作系统未识别，无法判断 Basalt 是否可装"]
    if profile.gpu_vendor == "cpu":
        return "no_fit", ["Basalt 需要 NVIDIA Blackwell GPU，不能纯 CPU"]
    if profile.gpu_vendor and profile.gpu_vendor != "nvidia":
        return "no_fit", [f"Basalt 只要 NVIDIA Blackwell；当前厂商是 {profile.gpu_vendor}"]
    if profile.gpu_vendor is None:
        return "unknown", ["未提供 GPU；Basalt 需要 NVIDIA Blackwell（如 RTX 50）"]
    bw = _is_blackwell(profile)
    if bw is True:
        reasons = ["检测到 NVIDIA Blackwell 消费级卡（sm_120）路径，与官方 platforms 说明一致"]
        if profile.vram_gb is not None and profile.vram_gb < 8:
            reasons.append(f"显存约 {profile.vram_gb:g}GB，偏小；仍可能装引擎，但大模型会很吃紧")
        return "fit", reasons
    if bw is False:
        return "no_fit", ["Basalt 当前正式发行路径是 Blackwell-only；该卡名不像 RTX 50 / Blackwell"]
    return "unknown", ["有 NVIDIA，但无法从名称判断是否 Blackwell；请确认是 RTX 50 系或查 sm"]


def evaluate_magnitude(profile: MachineProfile) -> tuple[Fit, list[str]]:
    if profile.os not in ("windows", "linux", "macos"):
        return "unknown", ["操作系统未识别"]
    reasons = ["官方支持 Windows / Linux / macOS；NVIDIA、AMD、Intel、Apple 或纯 CPU"]
    if profile.gpu_vendor == "nvidia":
        reasons.append("NVIDIA 路径可用；Windows 优先原生安装包，不必只走 WSL")
    if profile.gpu_vendor is None:
        reasons.append("未指定 GPU 时仍可装（可走 CPU），但速度取决于硬件")
    return "fit", reasons


def evaluate_tensorfold(profile: MachineProfile) -> tuple[Fit, list[str]]:
    reasons: list[str] = []
    if profile.os == "windows":
        if profile.gpu_vendor in ("nvidia", None):
            reasons.append("Windows 无预编译包，需 Zig 0.17.0 + CUDA 源码编译")
            if profile.sm == "120" or (profile.gpu_name and "5060" in profile.gpu_name.lower()):
                reasons.append("RTX 50 请用 -Dsm=120；不要照抄 README 示例 -Dsm=89")
            if profile.gpu_vendor is None:
                return "unknown", reasons + ["未指定 GPU"]
            return "fit", reasons
        if profile.gpu_vendor == "amd":
            return "unknown", ["Windows 可尝试 HIP 源码编译（-Dhip=true）；本工具未验证"]
        return "no_fit", [f"Windows TensorFold 主路径是 NVIDIA CUDA；当前厂商 {profile.gpu_vendor}"]
    if profile.os == "linux":
        if profile.gpu_vendor == "nvidia":
            return "fit", ["Linux 有 v1.4.2 预编译归档（需驱动 R580+ / CUDA 13 运行时）"]
        if profile.gpu_vendor is None:
            return "unknown", ["Linux 预编译面向 NVIDIA；未指定 GPU"]
        if profile.gpu_vendor == "amd":
            return "unknown", ["Linux AMD 需 ROCm/HIP 源码编译；未在本工具验证"]
    if profile.os == "macos" or profile.gpu_vendor == "apple":
        return "fit", ["macOS Apple Silicon 有预编译 / brew 路径"]
    return "unknown", ["信息不足"]


def evaluate_strata(profile: MachineProfile) -> tuple[Fit, list[str]]:
    if profile.os not in ("windows", "linux", "macos"):
        return "unknown", ["操作系统未识别"]
    return "fit", [
        "官方宣称 Windows / Linux / Mac，覆盖 Intel / AMD / NVIDIA / Apple",
        "已有官方简体中文 README，优先看上游，不必另找「缺中文」教程",
    ]


_EVALUATORS = {
    "basalt": evaluate_basalt,
    "magnitude": evaluate_magnitude,
    "tensorfold": evaluate_tensorfold,
    "strata": evaluate_strata,
}


def recommend(profile: MachineProfile, lang: str = "zh") -> list[EngineAdvice]:
    out: list[EngineAdvice] = []
    for engine in ENGINES:
        fit, reasons = _EVALUATORS[engine["id"]](profile)
        out.append(
            EngineAdvice(
                engine_id=engine["id"],
                name=engine["name"],
                fit=fit,
                reasons=reasons,
                pin=engine["recommend_pin"],
                tag=engine["recommend_tag"],
                install=_pick_install(engine, profile, lang),
                stale=list(engine.get("stale_commands") or []),
                gpu_verified=bool(engine.get("gpu_verified")),
                companion=engine.get("companion"),
                companion_pin=engine.get("companion_pin"),
                official_zh_docs=bool(engine.get("official_zh_docs")),
                official_zh_docs_url=engine.get("official_zh_docs_url"),
                license=engine["license"],
                url=engine["url"],
                default_bind=engine.get("default_bind"),
                notes=list(engine.get("notes_zh") or []),
            )
        )
    order = {"fit": 0, "unknown": 1, "no_fit": 2}
    out.sort(key=lambda a: (order.get(a.fit, 9), a.name.lower()))
    return out


def meta_header(lang: str = "zh") -> list[str]:
    if lang == "en":
        return [
            f"Catalog check date: {CHECK_DATE} ({CHECK_TZ})",
            AUTHOR_BOX["note_en"],
            "Index: https://github.com/fisheeplife-beep/cn-deploy",
        ]
    return [
        f"目录复核日期：{CHECK_DATE}（{CHECK_TZ}）",
        AUTHOR_BOX["note_zh"],
        "系列索引：https://github.com/fisheeplife-beep/cn-deploy",
    ]
