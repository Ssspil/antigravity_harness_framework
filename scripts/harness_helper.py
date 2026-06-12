#!/usr/bin/env python3
"""
Antigravity Harness Helper Utility.
Provides safe state updates for steps, environment pre-flight validation, and status reporting.
"""

import argparse
import json
import os
import sys
import subprocess
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TZ = timezone(timedelta(hours=9))  # KST

def get_timestamp() -> str:
    return datetime.now(TZ).strftime("%Y-%m-%dT%H:%M:%S%z")

def read_json(p: Path) -> dict:
    if not p.exists():
        raise FileNotFoundError(f"File not found: {p}")
    return json.loads(p.read_text(encoding="utf-8"))

def write_json_atomic(p: Path, data: dict):
    # Atomic write using a temp file in the same directory
    temp_path = p.with_suffix(".tmp")
    try:
        temp_path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
        temp_path.replace(p)
    except Exception as e:
        if temp_path.exists():
            temp_path.unlink()
        raise e

def cmd_validate(args):
    """실행 환경 사전 무결성 진단 (Pre-flight Validation)"""
    print("=" * 60)
    print("  Antigravity Harness Environment Validation")
    print("=" * 60)
    
    passed = True
    
    # 1. agy 바이너리 체크
    try:
        r = subprocess.run(["which", "agy"], capture_output=True, text=True, check=True)
        agy_path = r.stdout.strip()
        print(f"  [✓] Antigravity CLI (agy) found at: {agy_path}")
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("  [✗] Antigravity CLI (agy) not found in PATH.")
        passed = False

    # 2. git 체크
    if (ROOT / ".git").is_dir():
        print("  [✓] Git repository is initialized.")
    else:
        print("  [✗] Git repository not found. Please initialize git.")
        passed = False

    # 3. .agents 디렉토리 및 필수 설정 체크
    agents_dir = ROOT / ".agents"
    if agents_dir.is_dir():
        print("  [✓] .agents directory exists.")
        
        hooks_json = agents_dir / "plugins" / "harness-guard" / "hooks.json"
        if hooks_json.exists():
            try:
                hooks_data = read_json(hooks_json)
                print("  [✓] harness-guard hooks.json exists and is valid JSON.")
                # hooks 구조 검증
                if "safety-guardrails" in hooks_data:
                    print("      - safety-guardrails: configured")
                else:
                    print("      - safety-guardrails: not configured (warning)")
            except json.JSONDecodeError as e:
                print(f"  [✗] harness-guard hooks.json is invalid JSON: {e}")
                passed = False
        else:
            print("  [WARN] harness-guard hooks.json not found.")

        mcp_json = agents_dir / "mcp_config.json"
        if mcp_json.exists():
            try:
                read_json(mcp_json)
                print("  [✓] mcp_config.json exists and is valid JSON.")
            except json.JSONDecodeError as e:
                print(f"  [✗] mcp_config.json is invalid JSON: {e}")
                passed = False
    else:
        print("  [✗] .agents directory is missing.")
        passed = False

    # 4. AGENTS.md 체크
    agents_md = ROOT / "AGENTS.md"
    if agents_md.exists():
        print("  [✓] AGENTS.md rulebook exists.")
    else:
        print("  [✗] AGENTS.md is missing. It is the primary guide for agy.")
        passed = False

    # 5. agy 플러그인 리스트 확인
    try:
        r = subprocess.run(["agy", "plugin", "list"], capture_output=True, text=True, check=True)
        plugins = r.stdout.strip()
        print("  [✓] Antigravity Plugins configuration read successfully.")
        if "No imported plugins" in plugins or not plugins:
            print("      - No external plugins active (Workspace using default settings)")
        else:
            print(f"      - Active Plugins:\n{plugins}")
    except Exception as e:
        print(f"  [WARN] Could not retrieve agy plugin list: {e}")

    print("=" * 60)
    if passed:
        print("  ✓ Environment Validation PASSED!")
        sys.exit(0)
    else:
        print("  ✗ Environment Validation FAILED!")
        sys.exit(1)

def cmd_update_step(args):
    """안전하고 구조화된 Step 상태 업데이트 API"""
    phase_dir = ROOT / "phases" / args.phase
    if not phase_dir.is_dir():
        print(f"ERROR: Phase directory {phase_dir} does not exist.")
        sys.exit(1)
        
    index_file = phase_dir / "index.json"
    if not index_file.exists():
        print(f"ERROR: index.json not found in {phase_dir}.")
        sys.exit(1)

    try:
        index = read_json(index_file)
    except json.JSONDecodeError as e:
        print(f"ERROR: index.json parsing failed: {e}")
        sys.exit(1)

    steps = index.get("steps", [])
    step_item = None
    for s in steps:
        if s.get("step") == args.step:
            step_item = s
            break

    if not step_item:
        print(f"ERROR: Step {args.step} not found in index.json.")
        sys.exit(1)

    # 이전 상태
    old_status = step_item.get("status", "pending")
    
    # 필드 설정
    step_item["status"] = args.status
    ts = get_timestamp()

    if args.status == "completed":
        if not args.summary:
            print("ERROR: --summary is required when status is 'completed'.")
            sys.exit(1)
        step_item["summary"] = args.summary
        step_item["completed_at"] = ts
        step_item.pop("error_message", None)
        step_item.pop("blocked_reason", None)
    elif args.status == "error":
        if not args.error_message:
            print("ERROR: --error-message is required when status is 'error'.")
            sys.exit(1)
        step_item["error_message"] = args.error_message
        step_item["failed_at"] = ts
        step_item.pop("summary", None)
        step_item.pop("blocked_reason", None)
    elif args.status == "blocked":
        if not args.blocked_reason:
            print("ERROR: --blocked-reason is required when status is 'blocked'.")
            sys.exit(1)
        step_item["blocked_reason"] = args.blocked_reason
        step_item["blocked_at"] = ts
        step_item.pop("summary", None)
        step_item.pop("error_message", None)
    elif args.status == "pending":
        step_item.pop("summary", None)
        step_item.pop("error_message", None)
        step_item.pop("blocked_reason", None)
        step_item.pop("completed_at", None)
        step_item.pop("failed_at", None)
        step_item.pop("blocked_at", None)

    # 파일 안전 쓰기
    try:
        write_json_atomic(index_file, index)
        print(f"✓ Step {args.step} status updated: {old_status} -> {args.status}")
        if args.summary:
            print(f"  Summary: {args.summary}")
    except Exception as e:
        print(f"ERROR: Failed to save index.json: {e}")
        sys.exit(1)

def cmd_status(args):
    """현재 Phase 진척도 및 스텝 요약 출력"""
    phase_dir = ROOT / "phases" / args.phase
    if not phase_dir.is_dir():
        print(f"ERROR: Phase directory {phase_dir} does not exist.")
        sys.exit(1)
        
    index_file = phase_dir / "index.json"
    if not index_file.exists():
        print(f"ERROR: index.json not found in {phase_dir}.")
        sys.exit(1)

    try:
        index = read_json(index_file)
    except Exception as e:
        print(f"ERROR: Failed to read index.json: {e}")
        sys.exit(1)

    print(f"\nPhase Status: {index.get('phase', args.phase)} (Project: {index.get('project', 'unknown')})")
    print("=" * 70)
    print(f"{'Step':<5} | {'Step Name':<20} | {'Status':<10} | {'Details / Summary'}")
    print("-" * 70)

    for s in index.get("steps", []):
        num = s.get("step")
        name = s.get("name", "")
        status = s.get("status", "pending")
        
        # 상태별 추가 세부 정보
        details = ""
        if status == "completed":
            details = s.get("summary", "")
        elif status == "error":
            details = f"ERROR: {s.get('error_message', '')}"
        elif status == "blocked":
            details = f"BLOCKED: {s.get('blocked_reason', '')}"

        # 컬라링 및 심볼
        status_str = status.upper()
        if status == "completed":
            status_str = "✓ COMPLETED"
        elif status == "error":
            status_str = "✗ ERROR"
        elif status == "blocked":
            status_str = "⏸ BLOCKED"
            
        print(f"{num:<5} | {name:<20} | {status_str:<10} | {details}")
    print("=" * 70)

def main():
    parser = argparse.ArgumentParser(description="Antigravity Harness Helper Script")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # validate
    subparsers.add_parser("validate", help="Pre-flight system environment checks")

    # update-step
    parser_update = subparsers.add_parser("update-step", help="Safely update step status in JSON")
    parser_update.add_argument("--phase", required=True, help="Phase directory name")
    parser_update.add_argument("--step", type=int, required=True, help="Step index (integer)")
    parser_update.add_argument("--status", choices=["pending", "completed", "error", "blocked"], required=True)
    parser_update.add_argument("--summary", help="Summary of work done (required for 'completed')")
    parser_update.add_argument("--error-message", help="Error log snippet (required for 'error')")
    parser_update.add_argument("--blocked-reason", help="Detailed reason why progress is blocked (required for 'blocked')")

    # status
    parser_status = subparsers.add_parser("status", help="Print phase timeline status")
    parser_status.add_argument("--phase", required=True, help="Phase directory name")

    args = parser.parse_args()

    if args.command == "validate":
        cmd_validate(args)
    elif args.command == "update-step":
        cmd_update_step(args)
    elif args.command == "status":
        cmd_status(args)

if __name__ == "__main__":
    main()
