#!/usr/bin/env python3
"""
Generate a code walkthrough document using Showboat.

This script automates common patterns for creating linear code walkthroughs.
"""

import argparse
import subprocess
import sys
import os
from pathlib import Path


def run_showboat_command(args):
    """Run a showboat command and return success status."""
    cmd = ["showboat"] + args
    try:
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            print(f"Error: {result.stderr}", file=sys.stderr)
            return False
        return True
    except FileNotFoundError:
        print("Error: 'showboat' not found. Install with: pip install showboat", file=sys.stderr)
        return False


def generate_project_overview(project_path, output_file, project_name):
    """Generate the initial project overview section."""
    
    # Initialize document
    run_showboat_command(["init", output_file, f"{project_name} - Code Walkthrough"])
    
    # Add project overview header
    overview = f"""## Project Overview

This walkthrough explains the structure and implementation of {project_name}.

### How to Read This Document

This is a **linear code walkthrough** — each code snippet is automatically extracted from the actual source code. You can verify any command by re-running it in the project directory.

### Document Structure

1. **Project Structure** — Directory layout and file organization
2. **Entry Points** — Where execution begins
3. **Core Modules** — Key components and their interactions
4. **Data Flow** — How data moves through the system
5. **Design Patterns** — Architectural decisions and patterns"""
    
    run_showboat_command(["note", output_file, overview])


def capture_directory_structure(project_path, output_file):
    """Capture the project directory structure."""
    
    run_showboat_command(["note", output_file, "\n\n## 1. Project Structure\n"])
    
    # List top-level files and directories
    run_showboat_command(["exec", output_file, "bash", "ls -la"])
    
    # Find main source files
    run_showboat_command(["note", output_file, "\n### Source Files\n"])
    
    # Detect language and find files
    extensions = {
        'go': '*.go',
        'python': '*.py',
        'javascript': '*.js',
        'typescript': '*.ts',
        'rust': '*.rs',
        'java': '*.java'
    }
    
    for lang, pattern in extensions.items():
        result = subprocess.run(
            ["find", ".", "-type", "f", "-name", pattern],
            capture_output=True, text=True, cwd=project_path
        )
        if result.stdout.strip():
            run_showboat_command(["note", output_file, f"\n**{lang.capitalize()} files:**"])
            run_showboat_command(["exec", output_file, "bash", f"find . -type f -name '{pattern}' | head -20"])
            break


def capture_code_statistics(project_path, output_file):
    """Capture code statistics using wc or cloc."""
    
    run_showboat_command(["note", output_file, "\n\n### Code Statistics\n"])
    
    # Try cloc first, fall back to wc
    cloc_result = subprocess.run(
        ["which", "cloc"],
        capture_output=True, text=True
    )
    
    if cloc_result.returncode == 0:
        run_showboat_command(["exec", output_file, "bash", "cloc . --quiet"])
    else:
        # Use wc to count lines
        run_showboat_command(["note", output_file, "Line counts (using wc):"])
        run_showboat_command(["exec", output_file, "bash", "find . -type f \( -name '*.go' -o -name '*.py' -o -name '*.js' -o -name '*.ts' -o -name '*.rs' \) -exec wc -l {} + 2>/dev/null | tail -20"])


def find_entry_points(project_path, output_file):
    """Find and document main entry points."""
    
    run_showboat_command(["note", output_file, "\n\n## 2. Entry Points\n"])
    
    # Common entry point patterns
    entry_patterns = [
        ("main.go", "Go main package"),
        ("cmd/*/main.go", "Go cmd structure"),
        ("__main__.py", "Python main module"),
        ("index.js", "Node.js entry"),
        ("src/main.rs", "Rust main"),
        ("Cargo.toml", "Rust project"),
        ("package.json", "Node.js project"),
        ("setup.py", "Python package"),
        ("pyproject.toml", "Modern Python project"),
    ]
    
    found_entries = []
    for pattern, description in entry_patterns:
        result = subprocess.run(
            ["find", ".", "-path", f"./{pattern}"],
            capture_output=True, text=True, cwd=project_path
        )
        if result.stdout.strip():
            found_entries.append((pattern, description, result.stdout.strip().split('\n')[0]))
    
    if found_entries:
        run_showboat_command(["note", output_file, "\n### Detected Entry Points\n"])
        for pattern, description, path in found_entries[:3]:  # Show top 3
            run_showboat_command(["note", output_file, f"\n**{description}**: `{path}`"])
            
            # Show first 50 lines of main entry
            full_path = os.path.join(project_path, path.lstrip('./'))
            if os.path.exists(full_path) and os.path.isfile(full_path):
                run_showboat_command(["exec", output_file, "bash", f"head -50 {path}"])


def find_key_modules(project_path, output_file):
    """Identify and document key modules/directories."""
    
    run_showboat_command(["note", output_file, "\n\n## 3. Core Modules\n"])
    
    # Common directory structures
    important_dirs = [
        "internal", "pkg", "src", "lib", "app", "core",
        "handlers", "controllers", "services", "models",
        "db", "database", "storage",
        "api", "routes", "endpoints",
        "utils", "helpers", "common"
    ]
    
    found_dirs = []
    for dir_name in important_dirs:
        dir_path = os.path.join(project_path, dir_name)
        if os.path.isdir(dir_path):
            found_dirs.append(dir_name)
    
    if found_dirs:
        run_showboat_command(["note", output_file, "\n### Key Directories\n"])
        
        for dir_name in found_dirs[:5]:  # Document top 5
            run_showboat_command(["note", output_file, f"\n#### {dir_name}/"])
            run_showboat_command(["exec", output_file, "bash", f"ls -la {dir_name}/ | head -15"])


def main():
    parser = argparse.ArgumentParser(
        description="Generate a code walkthrough document using Showboat"
    )
    parser.add_argument(
        "project_path",
        help="Path to the project directory"
    )
    parser.add_argument(
        "-o", "--output",
        default="walkthrough.md",
        help="Output file name (default: walkthrough.md)"
    )
    parser.add_argument(
        "-n", "--name",
        help="Project name (default: directory name)"
    )
    parser.add_argument(
        "--sections",
        choices=["minimal", "standard", "full"],
        default="standard",
        help="Amount of detail to include"
    )
    
    args = parser.parse_args()
    
    # Resolve paths
    project_path = Path(args.project_path).resolve()
    if not project_path.exists():
        print(f"Error: Project path '{project_path}' does not exist", file=sys.stderr)
        sys.exit(1)
    
    output_file = args.output
    project_name = args.name or project_path.name
    
    # Change to project directory
    original_dir = os.getcwd()
    os.chdir(project_path)
    
    try:
        print(f"Generating walkthrough for {project_name}...")
        print(f"Output: {output_file}")
        
        # Generate sections
        generate_project_overview(project_path, output_file, project_name)
        capture_directory_structure(project_path, output_file)
        
        if args.sections in ["standard", "full"]:
            capture_code_statistics(project_path, output_file)
            find_entry_points(project_path, output_file)
        
        if args.sections == "full":
            find_key_modules(project_path, output_file)
        
        # Add closing note
        run_showboat_command(["note", output_file, "\n\n## Summary\n\nThis walkthrough was generated automatically. Run `showboat verify walkthrough.md` to verify all commands still produce the same output."])
        
        print(f"\n✅ Walkthrough generated: {output_file}")
        print(f"\nNext steps:")
        print(f"  1. Review and edit {output_file}")
        print(f"  2. Add analysis and insights with: showboat note {output_file} 'Your analysis'")
        print(f"  3. Verify with: showboat verify {output_file}")
        
    finally:
        os.chdir(original_dir)


if __name__ == "__main__":
    main()
