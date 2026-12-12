"""Engine catalog for local-engine-picker.

Checked on 2026-12-12 (Asia/Shanghai) via authenticated GitHub API / npm / Docker Hub HTTP.
Companion repos under fisheeplife-beep may still document an older verified pin; this catalog
recommends the latest formal release seen on the check date and records both.
"""

from __future__ import annotations

from typing import Any

CHECK_DATE = "2026-12-12"
CHECK_TZ = "Asia/Shanghai"

# Author verification box (this project + companion write-ups): Linux x86_64, no Docker Engine, no NVIDIA GPU.
AUTHOR_BOX = {
    "os": "linux",
    "arch": "x86_64",
    "gpu": None,
    "docker": False,
    "note_zh": "作者验证机为 Linux x86_64，无 Docker Engine、无 NVIDIA GPU；未做 GPU 冒烟。",
    "note_en": "Author box is Linux x86_64 with no Docker Engine and no NVIDIA GPU; GPU smoke was not run.",
}

ENGINES: list[dict[str, Any]] = [
    {
        "id": "basalt",
        "name": "Basalt",
        "repo": "jesdga95/basalt",
        "url": "https://github.com/jesdga95/basalt",
        "license": "MIT",
        "license_note": "Copyright (c) 2026 Jesús Gulfo",
        "summary_zh": "面向 NVIDIA Blackwell 的本地推理引擎（OpenAI / Anthropic 兼容 API）。",
        "summary_en": "Local inference engine optimized for NVIDIA Blackwell.",
        "companion": "https://github.com/fisheeplife-beep/cn-deploy-basalt",
        "companion_pin": "v0.7.1",
        "companion_verified_on": "2026-12-07",
        "recommend_pin": "v0.7.3",
        "recommend_tag": "v0.7.3",
        "recommend_commit": "fc721dec25adfb0ea7fb1dcbc2bd05c6508599af",
        "recommend_published_utc": "2026-12-11T01:54:08Z",
        "recommend_published_shanghai": "2026-12-11 09:54:08 Asia/Shanghai",
        "assets_note_zh": "正式版资产含 linux-x64 / linux-arm64 / windows-x64 / windows-arm64；发行包不含 CUDA。",
        "official_zh_docs": False,
        "gpu_verified": False,
        "requires": {
            "vendors": ["nvidia"],
            "arch_families": ["blackwell"],  # sm_120 / sm_121
            "os": ["windows", "linux"],
            "driver": "R580+",
            "cuda_runtime": "13",
            "linux_glibc": "2.38+",
            "python": "3.12+",
        },
        "default_bind": "127.0.0.1:8080",
        "install_paths": {
            "windows-x64": {
                "zh": "下载 basalt-v0.7.3-windows-x64.zip，校验后解压；建 Python 3.12+ venv；装 CUDA 13 运行时到 PATH；写 basalt_config.json（单卡 gpu 用 \"0\"）；bin\\\\basalt.exe serve --config basalt_config.json。",
                "en": "Download basalt-v0.7.3-windows-x64.zip, verify, extract; Python 3.12+ venv; CUDA 13 runtime on PATH; basalt_config.json with gpu \"0\" for a single card; bin\\\\basalt.exe serve --config basalt_config.json.",
            },
            "linux-x64": {
                "zh": "下载 basalt-v0.7.3-linux-x64.tar.gz；需要 glibc 2.38+ 与 CUDA 13；venv + serve。Ubuntu 22.04 发行包起不来。",
                "en": "Download basalt-v0.7.3-linux-x64.tar.gz; needs glibc 2.38+ and CUDA 13. Ubuntu 22.04 archives will not start.",
            },
        },
        "stale_commands": [
            "npm / PyPI / crates 上的同名 basalt（无关项目）",
            "跟浮动 latest / 未校验第三方镜像（官方无已发布可钉容器 digest）",
            "把 DGX Spark ARM 教程直接套到 Windows x64 + 消费级卡",
            "多卡文档里的 \"gpu\":\"1\" 照抄到只有一张卡的机器（单卡用 \"0\"）",
        ],
        "notes_zh": [
            "配套仓 cn-deploy-basalt 深测钉的是 v0.7.1；本工具在 2026-12-12 复核到最新正式版 v0.7.3。",
            "作者机解压过 linux 包并跑过 basalt-probe --help；basalt --version / GPU 加载因缺 libcudart.so.13 失败。",
        ],
    },
    {
        "id": "magnitude",
        "name": "Magnitude",
        "repo": "magnitudedev/magnitude",
        "url": "https://github.com/magnitudedev/magnitude",
        "license": "Apache-2.0",
        "license_note": "Copyright 2026 Magnitude AI Inc.",
        "summary_zh": "把模型铺到 GPU / 内存 / SSD 上跑的开源推理引擎；支持 Apple Silicon、NVIDIA、AMD、Intel 或纯 CPU。",
        "summary_en": "Inference engine that spreads models across GPU, RAM, and SSD.",
        "companion": "https://github.com/fisheeplife-beep/cn-deploy-magnitude",
        "companion_pin": "0.3.20",
        "companion_verified_on": "2026-12-08",
        "recommend_pin": "0.3.28",
        "recommend_tag": "@magnitudedev/cli@0.3.28",
        "recommend_commit": "7b6ee6945995776aa16ea17b6eebad8363e3d0fc",
        "recommend_published_utc": "2026-12-11T23:56:50Z",
        "recommend_published_shanghai": "2026-12-12 07:56:50 Asia/Shanghai",
        "docker_tag": "0.3.28",
        "docker_index_digest": "sha256:89c251aa1289f0d12a1d2d27d349188e426dc0df1d6c5f1d53c7d113a52b7a2b",
        "docker_amd64_digest": "sha256:54891ae85eeb5ff7e19bc3536d6a3894a1ce0e32341882dd81b55a450db5c7a3",
        "official_zh_docs": False,
        "gpu_verified": False,
        "requires": {
            "vendors": ["nvidia", "amd", "intel", "apple", "cpu"],
            "os": ["windows", "linux", "macos"],
        },
        "default_bind": "127.0.0.1:10100",
        "install_paths": {
            "windows-x64": {
                "zh": "PowerShell：& ([scriptblock]::Create((irm https://magnitude.dev/install.ps1))) -Desktop -Version 0.3.28；然后 magnitude update pin。备选 CLI-only：同上但不带 -Desktop。",
                "en": "PowerShell: & ([scriptblock]::Create((irm https://magnitude.dev/install.ps1))) -Desktop -Version 0.3.28; then magnitude update pin.",
            },
            "linux": {
                "zh": "curl -fsSL https://magnitude.dev/install.sh | sh -s -- --version 0.3.28；然后 magnitude update pin。",
                "en": "curl -fsSL https://magnitude.dev/install.sh | sh -s -- --version 0.3.28; then magnitude update pin.",
            },
            "macos": {
                "zh": "curl -fsSL https://magnitude.dev/install.sh | sh -s -- --desktop --version 0.3.28；然后 magnitude update pin。",
                "en": "curl -fsSL https://magnitude.dev/install.sh | sh -s -- --desktop --version 0.3.28; then magnitude update pin.",
            },
            "docker": {
                "zh": "钉 digest，不要 latest：docker pull magnitudedev/magnitude@sha256:89c251aa1289f0d12a1d2d27d349188e426dc0df1d6c5f1d53c7d113a52b7a2b（tag 0.3.28；linux/amd64 层 sha256:54891ae85eeb5ff7e19bc3536d6a3894a1ce0e32341882dd81b55a450db5c7a3）。对外发布需 network key，勿提交进仓。",
                "en": "Pin digest, not latest: docker pull magnitudedev/magnitude@sha256:89c251aa1289f0d12a1d2d27d349188e426dc0df1d6c5f1d53c7d113a52b7a2b.",
            },
        },
        "stale_commands": [
            "npm i -g @magnitudedev/cli（npm latest 仍为 0.0.15，2026-12-12 复核）",
            "未带版本的 curl|sh / irm|iex（serve 会自更新；需 --version / -Version 后再 magnitude update pin）",
            "docker pull ...:latest 或未钉 digest",
            "第三方中文文称「Windows 只能 WSL」（官方已有原生 Windows 桌面安装包）",
        ],
        "notes_zh": [
            "配套仓 cn-deploy-magnitude 深测钉的是 0.3.20；本工具 2026-12-12 复核到 @magnitudedev/cli@0.3.28。",
            "作者机验证过旧 pin 的 Linux CLI-only --version 与回环 serve；Windows 安装包执行 / Docker pull / GPU 对话未验证。",
            "Desktop 0.3.21 / 0.3.22 应用内更新会失败，需重新跑安装包（官方 README 说明）。",
        ],
    },
    {
        "id": "tensorfold",
        "name": "TensorFold",
        "repo": "ashhart/TensorFold",
        "url": "https://github.com/ashhart/TensorFold",
        "license": "Apache-2.0",
        "license_note": None,
        "summary_zh": "Zig 写的本地推理引擎；Metal / CUDA / Vulkan（及 HIP）。",
        "summary_en": "Zig LLM inference engine for Metal, CUDA and Vulkan.",
        "companion": None,
        "companion_pin": None,
        "companion_verified_on": None,
        "recommend_pin": "v1.4.2",
        "recommend_tag": "v1.4.2",
        "recommend_commit": None,  # filled only when known; leave None rather than invent
        "recommend_published_utc": "2026-12-09T22:59:35Z",
        "recommend_published_shanghai": "2026-12-10 06:59:35 Asia/Shanghai",
        "official_zh_docs": False,
        "gpu_verified": False,
        "requires": {
            "vendors": ["nvidia", "amd", "apple"],
            "os": ["windows", "linux", "macos"],
            "windows_build": {
                "zig": "0.17.0",
                "cuda_toolkit": "13.x",
                "sm_rtx50": "120",
                "readme_example_sm": "89",
            },
            "linux_prebuilt": True,
            "macos_prebuilt": True,
            "windows_prebuilt": False,
        },
        "default_bind": "127.0.0.1:8080",
        "install_paths": {
            "windows-x64-nvidia": {
                "zh": "无 Windows 预编译包。在 x64 Native Tools 下用 Zig 0.17.0 + CUDA 13 源码编译：zig build native install -Dsm=120 -Dstrip=true -Dnvcc=\"%CUDA_PATH%\\\\bin\\\\nvcc.exe\"。RTX 50 系用 -Dsm=120；官方 README 示例是 -Dsm=89（RTX 40），照抄会错。",
                "en": "No Windows prebuilt. Build with Zig 0.17.0 + CUDA 13; RTX 50 needs -Dsm=120 (README example -Dsm=89 is Ada).",
            },
            "linux-nvidia": {
                "zh": "钉 v1.4.2 的 linux-x86_64 / linux-aarch64 归档并校验 sha256；需要 glibc 2.28+ 与驱动 R580+（CUDA 13.0）。",
                "en": "Use v1.4.2 linux archive with sha256; glibc 2.28+ and driver R580+.",
            },
            "macos-apple": {
                "zh": "brew install ashhart/tensorfold/tensorfold，或钉 v1.4.2 macos-arm64 归档。",
                "en": "brew install ashhart/tensorfold/tensorfold, or pin v1.4.2 macos-arm64 archive.",
            },
        },
        "stale_commands": [
            "Windows 上照抄 README 的 -Dsm=89 去编 RTX 50（应 -Dsm=120）",
            "以为有 Windows 预编译包（发行页 v1.4.2 无 Windows 资产）",
            "未校验的第三方中文介绍（有文自称未经实测）",
        ],
        "notes_zh": [
            "2026-12-12 复核：引擎最新正式版仍为 v1.4.2；另有 Mac 应用 app-v1.0.2，与引擎 pin 分开。",
            "本工具未在任何机器上编译或跑通 TensorFold GPU。",
        ],
    },
    {
        "id": "strata",
        "name": "Strata",
        "repo": "Niko1221/Strata",
        "url": "https://github.com/Niko1221/Strata",
        "license": "MIT",
        "license_note": None,
        "summary_zh": "消费级硬件一键安装的本地推理（Windows / Linux / Mac；Intel / AMD / NVIDIA / Apple）。",
        "summary_en": "One-click local inference for consumer hardware.",
        "companion": None,
        "companion_pin": None,
        "companion_verified_on": None,
        "recommend_pin": "v0.2.29",
        "recommend_tag": "v0.2.29",
        "recommend_commit": None,
        "recommend_published_utc": "2026-12-08T06:29:11Z",
        "recommend_published_shanghai": "2026-12-08 14:29:11 Asia/Shanghai",
        "official_zh_docs": True,
        "official_zh_docs_url": "https://github.com/Niko1221/Strata/blob/main/docs/lang/README.zh-CN.md",
        "gpu_verified": False,
        "requires": {
            "vendors": ["nvidia", "amd", "intel", "apple"],
            "os": ["windows", "linux", "macos"],
        },
        "default_bind": None,
        "install_paths": {
            "windows-x64": {
                "zh": "官方有 Strata-0.2.29-windows-x64-setup.exe 与 CUDA12/CUDA13 的 strata-q4-lite 包。优先跟官方简体中文 README，不要另找「缺中文」配套。",
                "en": "Use official Windows setup / CUDA packages; prefer official Chinese README.",
            },
            "any": {
                "zh": "见官方安装脚本与 Release 资产；本工具只做选型提示。",
                "en": "See official installers; this tool only advises fit.",
            },
        },
        "stale_commands": [
            "把它当成「没有中文文档」的缺口题（官方有 docs/lang/README.zh-CN.md）",
        ],
        "notes_zh": [
            "官方已有简体中文 README；本工具列入是为对比选型，不是再写一套部署教程。",
            "2026-12-12 复核最新正式版 v0.2.29；未做本机安装或 GPU 冒烟。",
        ],
    },
]
