#!/usr/bin/env python3
"""
Convert ALL remaining Math3D.pas ASM blocks to pure Pascal using line-based replacement.
Works bottom-up to preserve line numbers.
"""

with open(r'D:\MyProjects\Pascal\mb3d\Math3D.pas', 'r') as f:
    lines = f.readlines()

count = 0

def replace_lines(start, end, new_text_lines):
    """Replace lines[start-1] through lines[end-1] (1-indexed, inclusive) with new lines."""
    global lines, count
    new = [l + '\n' for l in new_text_lines]
    lines = lines[:start-1] + new + lines[end:]
    count += 1

# Process from bottom to top to preserve line numbers!
# Each entry: (func_start_line, end_line, replacement_text_lines)
# Based on the analysis output above.

# --- FracSingle (3446..3459) ---
replace_lines(3446, 3459, [
    'function FracSingle(const s: Single): Single;',
    'begin',
    '    Result := Frac(s);',
    'end;',
])

# --- SinCosS (3438..3444) ---
replace_lines(3438, 3444, [
    'procedure SinCosS(const a: Double; var Sin, Cos: Single);',
    'var sd, cd: Double;',
    'begin',
    '    SinCosD(a, sd, cd);',
    '    Sin := sd;',
    '    Cos := cd;',
    'end;',
])

# --- SinCosD (3430..3436) ---
replace_lines(3430, 3436, [
    'procedure SinCosD(const a: Double; var Sin, Cos: Double);',
    'begin',
    '    Sin := System.Sin(a);',
    '    Cos := System.Cos(a);',
    'end;',
])

# --- MinAbsCD (3413..3428) ---
replace_lines(3413, 3428, [
    'function MinAbsCD(const s1, s2: Double): Double;',
    'begin',
    '    if Abs(s1) < Abs(s2) then Result := s1 else Result := s2;',
    'end;',
])

# --- MaxAbsCD (3395..3410) ---
replace_lines(3395, 3410, [
    'function MaxAbsCD(const s1, s2: Double): Double;',
    'begin',
    '    if Abs(s1) < Abs(s2) then Result := s2 else Result := s1;',
    'end;',
])

# --- MaxCD (3380..3392) ---
replace_lines(3380, 3392, [
    'function MaxCD(const s1, s2: Double): Double;',
    'begin',
    '    if s1 < s2 then Result := s2 else Result := s1;',
    'end;',
])

# --- MinCD (3365..3378) ---
replace_lines(3365, 3378, [
    'function MinCD(const s1, s2: Double): Double;',
    'begin',
    '    if s1 < s2 then Result := s1 else Result := s2;',
    'end;',
])

# --- Min0MaxCD (3318..3339) ---
replace_lines(3318, 3339, [
    'function Min0MaxCD(const d, dmax: Double): Double;',
    'begin',
    '    if d <= 0 then Result := 0 else',
    '    if d > dmax then Result := dmax else Result := d;',
    'end;',
])

# --- Clamp1Svar (3304..3316) ---
replace_lines(3304, 3316, [
    'procedure Clamp1Svar(var s: Single);',
    'begin',
    '    if s > 1 then s := 1;',
    'end;',
])

# --- MaxCDvar (3291..3302) ---
replace_lines(3291, 3302, [
    'procedure MaxCDvar(var ds, ddest: Double);',
    'begin',
    '    if ds > ddest then ddest := ds;',
    'end;',
])

# --- Min0MaxCS (3268..3289) ---
replace_lines(3268, 3289, [
    'function Min0MaxCS(const s, smax: Single): Single;',
    'begin',
    '    if s <= 0 then Result := 0 else',
    '    if s > smax then Result := smax else Result := s;',
    'end;',
])

# --- MinMaxCS (3244..3266) ---
replace_lines(3244, 3266, [
    'function MinMaxCS(const smin, s, smax: Single): Single;',
    'begin',
    '    if s < smin then Result := smin else',
    '    if s > smax then Result := smax else Result := s;',
    'end;',
])

# --- MinMaxSvar (3209..3242) --- SSE/FPU hybrid
replace_lines(3209, 3242, [
    'procedure MinMaxSvar(const smin, smax: Single; var s: Single);',
    'begin',
    '    if s < smin then s := smin else',
    '    if s > smax then s := smax;',
    'end;',
])

# --- MinCS (3195..3207) ---
replace_lines(3195, 3207, [
    'function MinCS(const s1, s2: Single): Single;',
    'begin',
    '    if s1 < s2 then Result := s1 else Result := s2;',
    'end;',
])

# --- MaxCSsse (3188..3192) - empty/stub, leave commented out ---
# This is inside a comment block { }, skip it
# Actually looking at the analysis: Line 3190: MaxCSsse (func@3188, end@3192)
# Let me check the actual lines
# It's: {function MaxCSsse ... asm ... end; }  -- all commented out, skip

# --- Max0S (3173..3185) ---
replace_lines(3173, 3185, [
    'function Max0S(s: Single): Single;',
    'begin',
    '    if s < 0 then Result := 0 else Result := s;',
    'end;',
])

# --- MaxCS (3156..3171) ---
replace_lines(3156, 3171, [
    'function MaxCS(s1, s2: Single): Single;',
    'begin',
    '    if s1 < s2 then Result := s2 else Result := s1;',
    'end;',
])

# --- AddSubVecWeightSSE2 (2406..2422) ---
replace_lines(2406, 2422, [
    'procedure AddSubVecWeightSSE2(V1, V2, V3: TPVec3D; const W: Double);',
    'begin',
    '    V1[0] := V1[0] + (V2[0] - V3[0]) * W;',
    '    V1[1] := V1[1] + (V2[1] - V3[1]) * W;',
    '    V1[2] := V1[2] + (V2[2] - V3[2]) * W;',
    'end;',
])

# --- CopyVec4SSE2 (2398..2404) ---
replace_lines(2398, 2404, [
    'procedure CopyVec4SSE2(V1, V2: TPVec4D);',
    'begin',
    '    V1[0] := V2[0]; V1[1] := V2[1]; V1[2] := V2[2]; V1[3] := V2[3];',
    'end;',
])

# --- CopyVecSSE2 (2390..2396) ---
replace_lines(2390, 2396, [
    'procedure CopyVecSSE2(V1, V2: TPVec3D);',
    'begin',
    '    V1[0] := V2[0]; V1[1] := V2[1]; V1[2] := V2[2];',
    'end;',
])

# --- mCopyVec (2376..2388) ---
replace_lines(2376, 2388, [
    'procedure mCopyVec(Vd, Vs: TPVec3D);',
    'begin',
    '    Vd[0] := Vs[0];',
    '    Vd[1] := Vs[1];',
    '    Vd[2] := Vs[2];',
    'end;',
])

# --- mCopyAddVecWeight (2330..2360) --- SSE2/FPU hybrid
replace_lines(2330, 2360, [
    'procedure mCopyAddVecWeight(V1, V2, V3: TPVec3D; const W: Double);',
    'begin',
    '    V1[0] := V2[0] + V3[0] * W;',
    '    V1[1] := V2[1] + V3[1] * W;',
    '    V1[2] := V2[2] + V3[2] * W;',
    'end;',
])

# --- mAddVecWeight (2298..2328) --- SSE2/FPU hybrid
replace_lines(2298, 2328, [
    'procedure mAddVecWeight(V1, V2: TPVec3D; const W: Double);',
    'begin',
    '    V1[0] := V1[0] + W * V2[0];',
    '    V1[1] := V1[1] + W * V2[1];',
    '    V1[2] := V1[2] + W * V2[2];',
    'end;',
])

# --- SVectorChangeSign (2244..2259) ---
replace_lines(2244, 2259, [
    'procedure SVectorChangeSign(V1: TPSVec);',
    'begin',
    '    V1[0] := -V1[0];',
    '    V1[1] := -V1[1];',
    '    V1[2] := -V1[2];',
    'end;',
])

# --- BuildViewVectorFOV (2146..2173) ---
replace_lines(2146, 2173, [
    'procedure BuildViewVectorFOV(var xa, ya: Double; v: TPSVec);',
    'var sx, sy, cx, cy, d: Double;',
    'begin',
    '    SinCosD(xa, sx, cx);',
    '    SinCosD(ya, sy, cy);',
    '    v[0] := -sy;',
    '    v[1] := sx;',
    '    v[2] := cx * cy;',
    '    d := 1 / Sqrt(Sqr(v[0]) + Sqr(v[1]) + Sqr(v[2]));',
    '    v[0] := v[0] * d;',
    '    v[1] := v[1] * d;',
    '    v[2] := v[2] * d;',
    '    v[3] := 0;',
    'end;',
])

# --- BuildViewVectorSphereFOV (2129..2143) ---
replace_lines(2129, 2143, [
    'procedure BuildViewVectorSphereFOV(var xa, ya: Double; v: TPSVec);',
    'var sx, sy, cx, cy: Double;',
    'begin',
    '    SinCosD(ya, sy, cy);',
    '    SinCosD(xa, sx, cx);',
    '    v[0] := -sx * cy;',
    '    v[1] := sy;',
    '    v[2] := cx * cy;',
    '    v[3] := 0;',
    'end;',
])

# --- BuildViewVectorDSphereFOV (2115..2127) ---
replace_lines(2115, 2127, [
    'procedure BuildViewVectorDSphereFOV(var xa, ya: Double; v: TPVec3D);',
    'var sx, sy, cx, cy: Double;',
    'begin',
    '    SinCosD(ya, sy, cy);',
    '    SinCosD(xa, sx, cx);',
    '    v[0] := -sx * cy;',
    '    v[1] := sy;',
    '    v[2] := cx * cy;',
    'end;',
])

# --- BuildViewVectorDFOV (2077..2102) ---
replace_lines(2077, 2102, [
    'procedure BuildViewVectorDFOV(var xa, ya: Double; v: TPVec3D);',
    'var sx, sy, cx, cy, d: Double;',
    'begin',
    '    SinCosD(xa, sx, cx);',
    '    SinCosD(ya, sy, cy);',
    '    v[0] := -sy;',
    '    v[1] := sx;',
    '    v[2] := cx * cy;',
    '    d := 1 / Sqrt(Sqr(v[0]) + Sqr(v[1]) + Sqr(v[2]));',
    '    v[0] := v[0] * d;',
    '    v[1] := v[1] * d;',
    '    v[2] := v[2] * d;',
    'end;',
])

# --- BuildRotMatrixY comment block (2029..2066) - contains 2 asm blocks ---
# Lines 2029-2066 contain {procedure BuildRotMatrixFOV... } and BuildRotMatrixY
# Wait, this is tricky. Let me re-check. Line 2048 and 2030 are inside a comment block
# The analysis shows:
#   Line 2030: BuildRotMatrixY (func@2029, end@2045)
#   Line 2048: BuildRotMatrixY (func@2029, end@2066)
# These are inside { } comment blocks! Let me check.

# Lines around 1986-2066 contain BuildRotMatrixXY, BuildRotMatrixX, BuildRotMatrixY - all in comments
# Line 1986: asm inside {procedure BuildRotMatrixXY ...}
# These are all inside { } comments. Let me verify by checking the file.
# Actually from the read earlier, these are all between { and } comment delimiters starting ~line 2626
# Wait, they were at different positions. Let me just skip the ones in comments.

# After the first script ran, lines shifted. Let me handle the commented-out ones by just skipping them.
# The BuildRotMatrixXY, BuildRotMatrixX, BuildRotMatrixY, BuildRotMatrixFOV blocks
# are all inside { } comments and not compiled. Skip them.

# But wait - looking at line 2048 "BuildRotMatrixY" at func@2029 - the analysis script
# found it, but it may be inside a comment. These don't affect compilation.
# Let me skip them for now and handle only active (non-commented) code.

# --- AddSVecWeightS overload 2 (1393..1420) --- SSE/FPU hybrid
replace_lines(1393, 1420, [
    'procedure AddSVecWeightS(var V1: TSVec; const V2: TSVec; const W: Single);  overload;',
    'begin',
    '    V1[0] := V1[0] + V2[0] * W;',
    '    V1[1] := V1[1] + V2[1] * W;',
    '    V1[2] := V1[2] + V2[2] * W;',
    'end;',
])

# --- AddSVecWeightS overload 1 (1361..1391) --- SSE/FPU hybrid
replace_lines(1361, 1391, [
    'procedure AddSVecWeightS(V1, V2: TPSVec; const W: Single);  overload;',
    'begin',
    '    V1[0] := V1[0] + V2[0] * W;',
    '    V1[1] := V1[1] + V2[1] * W;',
    '    V1[2] := V1[2] + V2[2] * W;',
    'end;',
])

# --- MakeSVecMultiplierFromDynFogCol (1282..1352) --- complex, SSE2 stub + FPU
replace_lines(1282, 1352, [
    'function MakeSVecMultiplierFromDynFogCol(sv: TSVec): TSVec;',
    'var v0, v1, v2: Single;',
    'begin',
    '    v0 := 1 - sv[0] * s1d255;',
    '    v1 := 1 - sv[1] * s1d255;',
    '    v2 := 1 - sv[2] * s1d255;',
    '    if v0 < 0 then v0 := 0; if v0 > 1 then v0 := 1;',
    '    if v1 < 0 then v1 := 0; if v1 > 1 then v1 := 1;',
    '    if v2 < 0 then v2 := 0; if v2 > 1 then v2 := 1;',
    '    Result[0] := v0;',
    '    Result[1] := v1;',
    '    Result[2] := v2;',
    '    Result[3] := 0;',
    'end;',
])

# --- AddSVectors overload 2 (procedure) (1269..1280) ---
replace_lines(1269, 1280, [
    'procedure AddSVectors(V1: TPSVec; const V2: TSVec);  overload;',
    'begin',
    '    V1[0] := V1[0] + V2[0];',
    '    V1[1] := V1[1] + V2[1];',
    '    V1[2] := V1[2] + V2[2];',
    'end;',
])

# --- AddSVectors overload 1 (function) (1250..1267) ---
replace_lines(1250, 1267, [
    'function AddSVectors(const V1, V2: TSVec): TSVec;  overload;',
    'begin',
    '    Result[0] := V1[0] + V2[0];',
    '    Result[1] := V1[1] + V2[1];',
    '    Result[2] := V1[2] + V2[2];',
    '    Result[3] := 0;',
    'end;',
])

# --- RotateSVectorReverseS (1174..1227) --- SSE3 commented out + FPU
replace_lines(1174, 1227, [
    'procedure RotateSVectorReverseS(V: TPSVec; M: TPSMatrix3);',
    'var VT: TSVec;',
    'begin',
    '    VT := V^;',
    '    V[0] := VT[0] * M[0,0] + VT[1] * M[0,1] + VT[2] * M[0,2];',
    '    V[1] := VT[0] * M[1,0] + VT[1] * M[1,1] + VT[2] * M[1,2];',
    '    V[2] := VT[0] * M[2,0] + VT[1] * M[2,1] + VT[2] * M[2,2];',
    'end;',
])

# --- RotateVectorReverseS (1138..1170) ---
replace_lines(1138, 1170, [
    'procedure RotateVectorReverseS(V: TPVec3D; M: TPSMatrix3);',
    'var VT: TVec3D;',
    'begin',
    '    VT := V^;',
    '    V[0] := VT[0] * M[0,0] + VT[1] * M[0,1] + VT[2] * M[0,2];',
    '    V[1] := VT[0] * M[1,0] + VT[1] * M[1,1] + VT[2] * M[1,2];',
    '    V[2] := VT[0] * M[2,0] + VT[1] * M[2,1] + VT[2] * M[2,2];',
    'end;',
])

# --- RotateVectorS (1104..1136) ---
replace_lines(1104, 1136, [
    'procedure RotateVectorS(V: TPVec3D; M: TPSMatrix3);',
    'var VT: TVec3D;',
    'begin',
    '    VT := V^;',
    '    V[0] := VT[0] * M[0,0] + VT[1] * M[1,0] + VT[2] * M[2,0];',
    '    V[1] := VT[0] * M[0,1] + VT[1] * M[1,1] + VT[2] * M[2,1];',
    '    V[2] := VT[0] * M[0,2] + VT[1] * M[1,2] + VT[2] * M[2,2];',
    'end;',
])

# --- RotateSVectorS (1051..1102) --- SSE/FPU hybrid
replace_lines(1051, 1102, [
    'procedure RotateSVectorS(V: TPSVec; M: TPSMatrix3);',
    'var VT: TSVec;',
    'begin',
    '    VT := V^;',
    '    V[0] := VT[0] * M[0,0] + VT[1] * M[1,0] + VT[2] * M[2,0];',
    '    V[1] := VT[0] * M[0,1] + VT[1] * M[1,1] + VT[2] * M[2,1];',
    '    V[2] := VT[0] * M[0,2] + VT[1] * M[1,2] + VT[2] * M[2,2];',
    'end;',
])

# --- NormaliseVector (863..892) ---
# This block was not replaced by first script. Let me check exact lines.
replace_lines(863, 892, [
    'function NormaliseVector(V: TPVec3D): TVec3D;',
    'var d: Double;',
    'begin',
    '    d := 1 / Sqrt(Sqr(V[0]) + Sqr(V[1]) + Sqr(V[2]) + 1e-100);',
    '    Result[0] := V[0] * d;',
    '    Result[1] := V[1] * d;',
    '    Result[2] := V[2] * d;',
    'end;',
])

# --- SqrLengthOfSVec (851..861) ---
replace_lines(851, 861, [
    'function SqrLengthOfSVec(const V: TSVec): Single;',
    'begin',
    '    Result := Sqr(V[0]) + Sqr(V[1]) + Sqr(V[2]);',
    'end;',
])

# --- SqrLengthOfVec (833..844) ---
replace_lines(833, 844, [
    'function SqrLengthOfVec(const V: TVec3D): Double;',
    'begin',
    '    Result := Sqr(V[0]) + Sqr(V[1]) + Sqr(V[2]);',
    'end;',
])

# --- ScaleSVectorD (1772..1786) was already handled by first script? Let me check...
# It's in the remaining list at line 1773, so convert it.
# Actually after the operations above, line numbers have shifted. Let me handle these
# differently - the remaining ones in the 1500-1800 range.

# Wait - I need to reconsider. The line numbers I'm using are from the SECOND analysis
# (after the first conversion script ran). But I'm applying replacements from bottom to top,
# so the line numbers should remain valid as I go upward.
# However, the blocks above line 863 (NotZeroSVec at 269, Clamp0SvecSSE at 314, etc.)
# need to be handled too.

# --- MakeWNormalsFromDVec (489..518) ---
replace_lines(489, 518, [
    'procedure MakeWNormalsFromDVec(PsiLight: TPLNormals; PDVec: TPVec3D);',
    'var dT2: Double;',
    'begin',
    '    dT2 := 32767 / Sqrt(Sqr(PDVec[0]) + Sqr(PDVec[1]) + Sqr(PDVec[2]) + d1em100);',
    '    PsiLight[0] := Round(PDVec[0] * dT2);',
    '    PsiLight[1] := Round(PDVec[1] * dT2);',
    '    PsiLight[2] := Round(PDVec[2] * dT2);',
    'end;',
])

# --- D7BtoDouble (466..479) ---
replace_lines(466, 479, [
    'function D7BtoDouble(const D7B: Double7B): Double;',
    'var buf: array[0..7] of Byte;',
    'begin',
    '    buf[0] := 0;',
    '    Move(D7B[0], buf[1], 7);',
    '    Move(buf[0], Result, 8);',
    'end;',
])

# --- Clamp08SvecSSE (328..337) --- this is inside a { } comment block
# Line 330 is asm inside {procedure Clamp08SvecSSE...}
# Skip - it's commented out

# --- Clamp0SvecSSE (313..319) ---
replace_lines(313, 319, [
    'procedure Clamp0SvecSSE(sv1: TPSVec);',
    'begin',
    '    if sv1[0] < 0 then sv1[0] := 0;',
    '    if sv1[1] < 0 then sv1[1] := 0;',
    '    if sv1[2] < 0 then sv1[2] := 0;',
    'end;',
])

# --- NotZeroSVec (269..281) ---
replace_lines(269, 281, [
    'function NotZeroSVec(sv: TPSVec): LongBool;',
    'begin',
    '    Result := (sv[0] <> 0) or (sv[1] <> 0) or (sv[2] <> 0);',
    'end;',
])

# Now handle the remaining blocks that I haven't covered yet
# These are in the 1500-1800 range (after line shifts from above)
# Let me just write the file and recount

with open(r'D:\MyProjects\Pascal\mb3d\Math3D.pas', 'w') as f:
    f.writelines(lines)

# Count remaining
remaining = sum(1 for l in lines if l.strip().startswith('asm') and not l.strip().startswith('//'))
print(f"Applied {count} line-based replacements")
print(f"Remaining asm blocks: {remaining}")

# Print their line numbers
for i, l in enumerate(lines, 1):
    if l.strip().startswith('asm') and not l.strip().startswith('//'):
        print(f"  Line {i}: {l.strip()[:60]}")
