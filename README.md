# local-engine-picker

**fisheeplife-beep 原创小工具**：根据操作系统和显卡，告诉你哪些本地推理引擎适合装、该钉哪一版、哪些安装命令已经过时。

> English summary: a tiny zero-dependency Python CLI that recommends local inference engines (Basalt, Magnitude, TensorFold, Strata) for a machine profile, with pinned formal releases and stale-command warnings. Not a deployment companion write-up.

系列索引：[cn-deploy](https://github.com/fisheeplife-beep/cn-deploy)（本仓列在「工具」，不是部署配套）。

## 它做什么

- 输入：`--os` / `--arch` / `--gpu` / `--vendor` / `--vram` / `--sm`
- 省略参数时尽量探测本机；探测失败会明说，不会瞎编
- 对每个引擎给出：**适合 / 不适合 / 未知**、推荐钉版、安装路径提示、过时命令、GPU 是否在本项目环境验证过
- 默认中文输出；`--lang en` 可切英文；`--json` 机器可读

## 快速开始

需要 **Python 3.10+**（只用标准库）。

```bash
git clone https://github.com/fisheeplife-beep/local-engine-picker.git
cd local-engine-picker
python3 -m local_engine_picker --os windows --gpu "RTX 5060 Ti" --vram 16 --arch x86_64 --no-auto
./local-engine-picker --os windows --gpu "RTX 5060 Ti" --vram 16 --arch x86_64 --no-auto
```

在本机自动探测（有 `nvidia-smi` 时）：

```bash
python3 -m local_engine_picker
```

## 覆盖的引擎（目录复核：2026-12-12 Asia/Shanghai）

| 引擎 | 推荐钉版（复核日最新正式版） | 配套深测仓 | 说明 |
|------|------------------------------|------------|------|
| [jesdga95/basalt](https://github.com/jesdga95/basalt)（MIT） | **v0.7.3** | [cn-deploy-basalt](https://github.com/fisheeplife-beep/cn-deploy-basalt)（深测过 v0.7.1） | NVIDIA Blackwell；Windows/Linux 预编译；包内无 CUDA |
| [magnitudedev/magnitude](https://github.com/magnitudedev/magnitude)（Apache-2.0） | **0.3.28** / `@magnitudedev/cli@0.3.28` | [cn-deploy-magnitude](https://github.com/fisheeplife-beep/cn-deploy-magnitude)（深测过 0.3.20） | 广硬件；勿用 npm；安装后 `magnitude update pin` |
| [ashhart/TensorFold](https://github.com/ashhart/TensorFold)（Apache-2.0） | **v1.4.2** | （无配套仓） | Windows 仅源码（Zig 0.17.0）；RTX 50 用 `-Dsm=120` |
| [Niko1221/Strata](https://github.com/Niko1221/Strata)（MIT） | **v0.2.29** | （无配套仓） | **已有官方简体中文**；此处只做对比 |

### 复核摘记（2026-12-12）

- Basalt latest formal：`v0.7.3`（published 2026-12-11 09:54:08 Asia/Shanghai，commit `fc721dec25ad…`）
- Magnitude latest formal：`@magnitudedev/cli@0.3.28`（published 2026-12-12 07:56:50 Asia/Shanghai，commit `7b6ee6945995…`）
- Magnitude Docker Hub tag `0.3.28` index digest：`sha256:89c251aa1289f0d12a1d2d27d349188e426dc0df1d6c5f1d53c7d113a52b7a2b`（HTTP 查询，未 docker pull）
- npm `@magnitudedev/cli` `latest` 仍为 **0.0.15**
- TensorFold 引擎 latest formal：`v1.4.2`（无 Windows 预编译资产）
- Strata latest formal：`v0.2.29`；官方中文在 `docs/lang/README.zh-CN.md`

## 诚实边界

作者验证机：**Linux x86_64，无 Docker Engine，无 NVIDIA GPU**。

- 不会声称 GPU 冒烟已通过
- Basalt / Magnitude 的 GPU 加载、Windows 安装包实机执行、Docker 起栈：未验证
- TensorFold / Strata：未在本机安装或跑通

配套仓深测钉版可能落后于本工具目录里的最新正式版；装之前请再对上游 Release。

## 测试

```bash
python3 -m unittest discover -s tests -v
```

## 许可证

本仓库：**MIT**（Copyright (c) 2026 fisheeplife-beep）。

上游各自许可证：Basalt MIT、Magnitude Apache-2.0、TensorFold Apache-2.0、Strata MIT。本工具不重新授权上游代码或发行包。
