#!/usr/bin/env python3
"""Convert remaining active ASM blocks in Math3D.pas - final pass."""

with open(r'D:\MyProjects\Pascal\mb3d\Math3D.pas', 'r') as f:
    lines = f.readlines()

count = 0

def replace_lines(start, end, new_text_lines):
    global lines, count
    new = [l + '\n' for l in new_text_lines]
    lines = lines[:start-1] + new + lines[end:]
    count += 1

# Process from bottom to top!

# --- ScaleSVectorD (1435..1449) ---
replace_lines(1435, 1449, [
    'function ScaleSVectorD(V1: TPSVec; const d: Double): TSVec;',
    'begin',
    '    Result[0] := V1[0] * d;',
    '    Result[1] := V1[1] * d;',
    '    Result[2] := V1[2] * d;',
    '    Result[3] := 0;',
    'end;',
])

# --- ScaleSVector4 (1410..1433) --- SSE/FPU hybrid
replace_lines(1410, 1433, [
    'function ScaleSVector4(const V1: TSVec; const s: Single): TSVec;',
    'begin',
    '    Result[0] := V1[0] * s;',
    '    Result[1] := V1[1] * s;',
    '    Result[2] := V1[2] * s;',
    '    Result[3] := V1[3] * s;',
    'end;',
])

# --- ScaleSVector (1396..1408) ---
replace_lines(1396, 1408, [
    'function ScaleSVector(const V1: TSVec; const s: Single): TSVec;',
    'begin',
    '    Result[0] := V1[0] * s;',
    '    Result[1] := V1[1] * s;',
    '    Result[2] := V1[2] * s;',
    'end;',
])

# --- MultiplySVectorsV overload 2 (1383..1394) ---
replace_lines(1383, 1394, [
    'procedure MultiplySVectorsV(V1: TPSVec; const V2: TSVec);  overload;',
    'begin',
    '    V1[0] := V1[0] * V2[0];',
    '    V1[1] := V1[1] * V2[1];',
    '    V1[2] := V1[2] * V2[2];',
    'end;',
])

# --- MultiplySVectorsV overload 1 (1370..1381) ---
replace_lines(1370, 1381, [
    'procedure MultiplySVectorsV(V1, V2: TPSVec);  overload;',
    'begin',
    '    V1[0] := V1[0] * V2[0];',
    '    V1[1] := V1[1] * V2[1];',
    '    V1[2] := V1[2] * V2[2];',
    'end;',
])

# --- MultiplySVectors (1355..1368) ---
replace_lines(1355, 1368, [
    'function MultiplySVectors(const V1, V2: TSVec): TSVec;',
    'begin',
    '    Result[0] := V1[0] * V2[0];',
    '    Result[1] := V1[1] * V2[1];',
    '    Result[2] := V1[2] * V2[2];',
    '    Result[3] := 0;',
    'end;',
])

# --- ScaleSVectorV (1334..1346) ---
replace_lines(1334, 1346, [
    'procedure ScaleSVectorV(V1: TPSVec; const s: Single);',
    'begin',
    '    V1[0] := V1[0] * s;',
    '    V1[1] := V1[1] * s;',
    '    V1[2] := V1[2] * s;',
    'end;',
])

# --- AddSVecS (1311..1325) ---
replace_lines(1311, 1325, [
    'function AddSVecS(const V1: TSVec; const s: Single): TSVec;',
    'begin',
    '    Result[0] := V1[0] + s;',
    '    Result[1] := V1[1] + s;',
    '    Result[2] := V1[2] + s;',
    '    Result[3] := 0;',
    'end;',
])

# --- SubtractSVectors (1289..1302) ---
replace_lines(1289, 1302, [
    'function SubtractSVectors(V1: TPSVec; const V2: TSVec): TSVec;',
    'begin',
    '    Result[0] := V1[0] - V2[0];',
    '    Result[1] := V1[1] - V2[1];',
    '    Result[2] := V1[2] - V2[2];',
    '    Result[3] := 0;',
    'end;',
])

# --- SubtractVectors overload 3 (1276..1287) ---
replace_lines(1276, 1287, [
    'function SubtractVectors(const V1: TVec3D; V2: TPVec3D): TVec3D;  overload;',
    'begin',
    '    Result[0] := V1[0] - V2[0];',
    '    Result[1] := V1[1] - V2[1];',
    '    Result[2] := V1[2] - V2[2];',
    'end;',
])

# --- SubtractVectors overload 2 (1263..1274) ---
replace_lines(1263, 1274, [
    'function SubtractVectors(V1: TPVec3D; const V2: TVec3D): TVec3D;  overload;',
    'begin',
    '    Result[0] := V1[0] - V2[0];',
    '    Result[1] := V1[1] - V2[1];',
    '    Result[2] := V1[2] - V2[2];',
    'end;',
])

# --- SubtractVectors overload 1 (1250..1261) ---
replace_lines(1250, 1261, [
    'function SubtractVectors(const V1, V2: TVec3D): TVec3D;  overload;',
    'begin',
    '    Result[0] := V1[0] - V2[0];',
    '    Result[1] := V1[1] - V2[1];',
    '    Result[2] := V1[2] - V2[2];',
    'end;',
])

# --- SubtractVectors2s (1235..1248) ---
replace_lines(1235, 1248, [
    'function SubtractVectors2s(const V1, V2: TVec3D): TSVec;',
    'begin',
    '    Result[0] := V1[0] - V2[0];',
    '    Result[1] := V1[1] - V2[1];',
    '    Result[2] := V1[2] - V2[2];',
    '    Result[3] := 0;',
    'end;',
])

# --- DotOfSVectors (1221..1233) ---
replace_lines(1221, 1233, [
    'function DotOfSVectors(const V1, V2: TSVec): Single;',
    'begin',
    '    Result := V1[0] * V2[0] + V1[1] * V2[1] + V1[2] * V2[2];',
    'end;',
])

with open(r'D:\MyProjects\Pascal\mb3d\Math3D.pas', 'w') as f:
    f.writelines(lines)

# Count remaining
remaining = sum(1 for l in lines if l.strip().startswith('asm') and not l.strip().startswith('//'))
print(f"Applied {count} line-based replacements")
print(f"Remaining asm blocks: {remaining}")
for i, l in enumerate(lines, 1):
    if l.strip().startswith('asm') and not l.strip().startswith('//'):
        print(f"  Line {i}: {l.strip()[:60]}")
