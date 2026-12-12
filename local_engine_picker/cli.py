# CLI entry for local-engine-picker.
from __future__ import annotations

import argparse
import json
import sys
from typing import Any

from . import __version__
from .detect import profile_from_flags
from .recommend import EngineAdvice, meta_header, recommend


FIT_LABEL = {
    "zh": {"fit": "适合", "no_fit": "不适合", "unknown": "未知"},
    "en": {"fit": "fit", "no_fit": "no_fit", "unknown": "unknown"},
}


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="local-engine-picker",
        description="根据系统 / 显卡推荐可装的本地推理引擎，并给出钉版与过时命令警告。",
    )
    p.add_argument("--os", dest="os_name", help="windows | linux | macos")
    p.add_argument("--arch", help="x86_64 | arm64")
    p.add_argument("--gpu", help='GPU 名称，例如 "RTX 5060 Ti"')
    p.add_argument("--vendor", help="nvidia | amd | intel | apple | cpu")
    p.add_argument("--vram", type=float, help="显存 GB，例如 16")
    p.add_argument("--sm", help="CUDA sm，例如 120（RTX 50）")
    p.add_argument("--no-auto", action="store_true", help="不要探测本机，只使用显式参数")
    p.add_argument("--lang", choices=("zh", "en"), default="zh")
    p.add_argument("--json", action="store_true", help="输出 JSON")
    p.add_argument("--version", action="version", version=f"local-engine-picker {__version__}")
    return p


def advice_to_dict(a: EngineAdvice) -> dict[str, Any]:
    return {
        "id": a.engine_id,
        "name": a.name,
        "fit": a.fit,
        "reasons": a.reasons,
        "pin": a.pin,
        "tag": a.tag,
        "install": a.install,
        "stale_commands": a.stale,
        "gpu_verified": a.gpu_verified,
        "companion": a.companion,
        "companion_pin": a.companion_pin,
        "official_zh_docs": a.official_zh_docs,
        "official_zh_docs_url": a.official_zh_docs_url,
        "license": a.license,
        "url": a.url,
        "default_bind": a.default_bind,
        "notes": a.notes,
    }


def render_text(profile, advices: list[EngineAdvice], lang: str) -> str:
    lines: list[str] = []
    labels = FIT_LABEL[lang]
    if lang == "zh":
        lines.append(f"local-engine-picker {__version__}")
        lines.append(f"机器画像：{profile.label()}  （来源：{profile.source}）")
        if profile.sm:
            lines.append(f"推断 sm：{profile.sm}")
        for n in profile.detection_notes:
            lines.append(f"探测说明：{n}")
        for h in meta_header(lang):
            lines.append(h)
        lines.append("")
        lines.append("推荐结果（适合 > 未知 > 不适合）：")
    else:
        lines.append(f"local-engine-picker {__version__}")
        lines.append(f"Profile: {profile.label()}  (source: {profile.source})")
        if profile.sm:
            lines.append(f"Inferred sm: {profile.sm}")
        for n in profile.detection_notes:
            lines.append(f"Detect: {n}")
        for h in meta_header(lang):
            lines.append(h)
        lines.append("")
        lines.append("Results (fit > unknown > no_fit):")

    for a in advices:
        lines.append("")
        lines.append(f"## {a.name}  [{labels[a.fit]}]")
        lines.append(f"- upstream: {a.url}  ({a.license})")
        lines.append(f"- pin: {a.pin}  (tag {a.tag})")
        if a.default_bind:
            lines.append(f"- default bind: {a.default_bind}")
        lines.append(f"- GPU verified here: {'yes' if a.gpu_verified else 'no'}")
        if a.companion:
            lines.append(f"- companion: {a.companion} (deep-dive pin {a.companion_pin})")
        if a.official_zh_docs:
            lines.append(f"- official ZH docs: {a.official_zh_docs_url or 'yes'}")
        for r in a.reasons:
            lines.append(f"- reason: {r}")
        lines.append(f"- install: {a.install}")
        if a.stale:
            lines.append("- avoid:")
            for s in a.stale:
                lines.append(f"  - {s}")
        for n in a.notes:
            lines.append(f"- note: {n}")
    lines.append("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    profile = profile_from_flags(
        os_flag=args.os_name,
        arch_flag=args.arch,
        gpu=args.gpu,
        vendor=args.vendor,
        vram=args.vram,
        sm=args.sm,
        auto=not args.no_auto,
    )
    advices = recommend(profile, lang=args.lang)
    if args.json:
        payload = {
            "version": __version__,
            "profile": {
                "os": profile.os,
                "arch": profile.arch,
                "gpu_vendor": profile.gpu_vendor,
                "gpu_name": profile.gpu_name,
                "vram_gb": profile.vram_gb,
                "sm": profile.sm,
                "source": profile.source,
                "detection_notes": profile.detection_notes,
            },
            "meta": meta_header(args.lang),
            "engines": [advice_to_dict(a) for a in advices],
        }
        sys.stdout.write(json.dumps(payload, ensure_ascii=False, indent=2) + "\n")
    else:
        sys.stdout.write(render_text(profile, advices, args.lang))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
