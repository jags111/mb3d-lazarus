#!/usr/bin/env python3
"""
Convert remaining Math3D.pas ASM blocks to pure Pascal.
This script reads the actual file to handle whitespace correctly.
"""

with open(r'D:\MyProjects\Pascal\mb3d\Math3D.pas', 'r') as f:
    lines = f.readlines()

# Build line-indexed content for precise replacement
def get_line(n):
    """Get line content (1-indexed)"""
    return lines[n-1] if 0 < n <= len(lines) else ''

def replace_lines(start, end, new_lines):
    """Replace lines start..end (1-indexed, inclusive) with new_lines"""
    global lines
    lines = lines[:start-1] + [l + '\n' for l in new_lines] + lines[end:]

# Count asm blocks before
asm_count_before = sum(1 for l in lines if l.strip().startswith('asm'))
print(f"ASM blocks before: {asm_count_before}")

# Find each asm block and its function context
# We'll process from bottom to top to preserve line numbers
replacements = []

def find_asm_line(approx_line):
    """Find the exact line number near approx_line that starts with asm"""
    for offset in range(0, 10):
        for delta in [0, offset, -offset]:
            ln = approx_line + delta
            if 0 < ln <= len(lines) and lines[ln-1].strip().startswith('asm'):
                return ln
    return None

# Each replacement: (start_line_of_func, end_line, replacement_lines)
# Let's search for remaining asm blocks by scanning the file

asm_lines = []
for i, line in enumerate(lines, 1):
    if line.strip().startswith('asm') and not line.strip().startswith('//'):
        # Check if this line is inside a comment block
        # Simple heuristic: check if there's an unclosed { before this line
        asm_lines.append(i)

print(f"Found {len(asm_lines)} asm lines: {asm_lines}")

# Let's handle each remaining block. I'll find the function header and end; for each.
# Then replace with Pascal.

def find_end_of_asm(asm_line):
    """Find the 'end;' that closes this asm block"""
    for i in range(asm_line + 1, min(asm_line + 200, len(lines) + 1)):
        stripped = lines[i-1].strip()
        if stripped == 'end;' or stripped.startswith('end;'):
            return i
    return None

def find_func_header(asm_line):
    """Find the function/procedure header above this asm line"""
    for i in range(asm_line - 1, max(asm_line - 30, 0), -1):
        stripped = lines[i-1].strip()
        if stripped.startswith('function ') or stripped.startswith('procedure '):
            return i
    return None

# Let me handle each remaining block manually by checking what's at each asm line
remaining_replacements = {}

# Let me check each asm line to see what function it belongs to
for aline in asm_lines:
    func_line = find_func_header(aline)
    end_line = find_end_of_asm(aline)
    if func_line and end_line:
        func_header = lines[func_line-1].strip()
        # Get brief identifier
        name = func_header.split('(')[0].replace('function ', '').replace('procedure ', '').strip()
        print(f"  Line {aline}: {name} (func@{func_line}, end@{end_line})")

with open(r'D:\MyProjects\Pascal\mb3d\Math3D.pas', 'w') as f:
    f.writelines(lines)

print("Analysis complete.")
