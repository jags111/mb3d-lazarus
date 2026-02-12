"""Replace ASM blocks in PaintThread.pas with Pascal equivalents."""
import re

with open(r'D:\Myprojects\Pascal\mb3d\PaintThread.pas', 'r') as f:
    content = f.read()

original = content

# 1. DotOf2VecNormalize - replace the whole function from signature to the end of commented asm block
# Find the function and replace it entirely
old = '''function DotOf2VecNormalize(norm, light, view: TPSVec): Single;
{var d0, d1, d2: Double;  // eax,  edx,  ecx,         st
begin
    d0 := V2[0] - V3[0];
    d1 := V2[1] - V3[1];
    d2 := V2[2] - V3[2];
    Result := (V1[0] * d0 + V1[1] * d1 + V1[2] * d2) / Sqrt(Sqr(d0) + Sqr(d1) + Sqr(d2) + 0.01); // }
 //  reflectedray := SubtractVectors(@ViewVec, ScaleVector(normals, 2 * DotOfVectors(@normals, @ViewVec)));
 //  DotOfVectors(reflectedray, LiVec)
{var d2: Single;
begin
//   Result := DotOfSVectors(V2^, SubtractSVectors(V3, ScaleSVector(V1^, 2 * DotOfSVectors(V1^, V3^))));
   d2 := 2 * (norm[0]* view[0] + norm[1]* view[1] + norm[2]* view[2]);
   Result := light[0] * (view[0] - norm[0] * d2) + light[1] * (view[1] - norm[1] * d2) + light[2] * (view[2] - norm[2] * d2);
end;  }'''

if old in content:
    # Find the asm block after this
    idx = content.index(old)
    # Find the end of the asm block(s) - look for the pattern "end;\n {" and then "end;   }"
    rest = content[idx + len(old):]
    # The active asm block ends with "end;\n {" then commented asm "end;   }"
    # Let's find "end;   }" which ends the second commented asm block
    end_marker = "end;   }"
    end_idx = rest.index(end_marker) + len(end_marker)

    new = '''function DotOf2VecNormalize(norm, light, view: TPSVec): Single;
var d2: Single;
begin
   // reflectedray = view - norm * 2*(norm.view), then dot with light
   d2 := 2 * (norm[0] * view[0] + norm[1] * view[1] + norm[2] * view[2]);
   Result := light[0] * (view[0] - norm[0] * d2) + light[1] * (view[1] - norm[1] * d2) + light[2] * (view[2] - norm[2] * d2);
end;'''
    content = content[:idx] + new + content[idx + len(old) + end_idx:]
    print("1. DotOf2VecNormalize: REPLACED")
else:
    print("1. DotOf2VecNormalize: NOT FOUND")

# 2. calcAmbshadow
old_calc = '''procedure calcAmbshadow(var dAmbS, sAmplitude: Single; PsiLight: TPsiLight5);
const s1d16383: Single = 1/16383;
{begin
    if sAmplitude > 1 then
    begin
      dAmbS := 1 - Integer(PsiLight.AmbShadow) * s1d16383;     // <0
      dAmbS := dAmbS + (sAmplitude - 1) * (Sqr(dAmbS) - dAmbS);    //lin ipol between dAmbS and Sqr(dAmbS)
    end
    else dAmbS := 1 - sAmplitude * Integer(PsiLight.AmbShadow) * s1d16383; //}'''
if old_calc in content:
    idx = content.index(old_calc)
    rest = content[idx + len(old_calc):]
    # find "end;" that closes the asm block
    # The asm block ends with "  fstp dword [edx]\nend;\n"
    asm_end = rest.index('\nend;\n') + len('\nend;\n')

    new_calc = '''procedure calcAmbshadow(var dAmbS, sAmplitude: Single; PsiLight: TPsiLight5);
const s1d16383: Single = 1/16383;
var shadow: Single;
begin
    if PsiLight.AmbShadow >= 16383 then
      shadow := 1
    else
      shadow := Integer(PsiLight.AmbShadow) * s1d16383;
    if sAmplitude > 1 then
    begin
      dAmbS := 1 - shadow;
      dAmbS := dAmbS + (sAmplitude - 1) * (Sqr(dAmbS) - dAmbS);
    end
    else dAmbS := 1 - sAmplitude * shadow;
end;
'''
    content = content[:idx] + new_calc + content[idx + len(old_calc) + asm_end:]
    print("2. calcAmbshadow: REPLACED")
else:
    print("2. calcAmbshadow: NOT FOUND")

# 3. SqrSV255
old_sqr = '''function SqrSV255(const sv: TSVec): TSVec;
{begin                 //eax          edx
    Result[0] := Sqr(sv[0]) * s1d255;
    Result[1] := Sqr(sv[1]) * s1d255;
    Result[2] := Sqr(sv[2]) * s1d255;  }'''
if old_sqr in content:
    idx = content.index(old_sqr)
    rest = content[idx + len(old_sqr):]
    asm_end = rest.index('\nend;\n') + len('\nend;\n')

    new_sqr = '''function SqrSV255(const sv: TSVec): TSVec;
begin
    Result[0] := Sqr(sv[0]) * s1d255;
    Result[1] := Sqr(sv[1]) * s1d255;
    Result[2] := Sqr(sv[2]) * s1d255;
end;
'''
    content = content[:idx] + new_sqr + content[idx + len(old_sqr) + asm_end:]
    print("3. SqrSV255: REPLACED")
else:
    print("3. SqrSV255: NOT FOUND")

# 4. ConvertVLight
old_cvl = '''function ConvertVLight(Win: Integer): Integer;
{begin
    Result := (Win and $7F) shl ((Win shr 7) and $7);
end;     }'''
if old_cvl in content:
    idx = content.index(old_cvl)
    rest = content[idx + len(old_cvl):]
    asm_end = rest.index('\nend;\n') + len('\nend;\n')

    new_cvl = '''function ConvertVLight(Win: Integer): Integer;
begin
    Win := Win and $3FF;
    Result := (Win and $7F) shl (Win shr 7);
end;
'''
    content = content[:idx] + new_cvl + content[idx + len(old_cvl) + asm_end:]
    print("4. ConvertVLight: REPLACED")
else:
    print("4. ConvertVLight: NOT FOUND")

# 5. AddSVecWeight
old_asv = '''function AddSVecWeight(const SPos, SPosPlus: TSVec; const Step: Integer): TSVec; //math3d:  procedure AddSVecWeight(V1, V2: TPSVec; W: Double);
{begin
    Result[0] := Spos[0] + SPosPlus[0] * Step;
    Result[1] := Spos[1] + SPosPlus[1] * Step;
    Result[2] := Spos[2] + SPosPlus[2] * Step;  }'''
if old_asv in content:
    idx = content.index(old_asv)
    rest = content[idx + len(old_asv):]
    asm_end = rest.index('\nend;\n') + len('\nend;\n')

    new_asv = '''function AddSVecWeight(const SPos, SPosPlus: TSVec; const Step: Integer): TSVec; //math3d:  procedure AddSVecWeight(V1, V2: TPSVec; W: Double);
begin
    Result[0] := Spos[0] + SPosPlus[0] * Step;
    Result[1] := Spos[1] + SPosPlus[1] * Step;
    Result[2] := Spos[2] + SPosPlus[2] * Step;
end;
'''
    content = content[:idx] + new_asv + content[idx + len(old_asv) + asm_end:]
    print("5. AddSVecWeight: REPLACED")
else:
    print("5. AddSVecWeight: NOT FOUND")

# 6. ScaleSVecHDR
old_hdr = '''procedure ScaleSVecHDR(sv1: TPSVec);
const s09: Single = 0.9;
{begin           //eax
    sv1[0] := sv1[0] / Sqrt(1 + Sqr(sv1[0] * s09));
    sv1[1] := sv1[1] / Sqrt(1 + Sqr(sv1[1] * s09));
    sv1[2] := sv1[2] / Sqrt(1 + Sqr(sv1[2] * s09));  //}'''
if old_hdr in content:
    idx = content.index(old_hdr)
    rest = content[idx + len(old_hdr):]
    asm_end = rest.index('\nend;\n') + len('\nend;\n')

    new_hdr = '''procedure ScaleSVecHDR(sv1: TPSVec);
const s09: Single = 0.9;
begin
    sv1[0] := sv1[0] / Sqrt(1 + Sqr(sv1[0] * s09));
    sv1[1] := sv1[1] / Sqrt(1 + Sqr(sv1[1] * s09));
    sv1[2] := sv1[2] / Sqrt(1 + Sqr(sv1[2] * s09));
end;
'''
    content = content[:idx] + new_hdr + content[idx + len(old_hdr) + asm_end:]
    print("6. ScaleSVecHDR: REPLACED")
else:
    print("6. ScaleSVecHDR: NOT FOUND")

# 7. ScaleSingleHDR
old_shdr = '''procedure ScaleSingleHDR(var s: Single);
const s09: Single = 0.9;
      s1: Single = 1;'''
if old_shdr in content:
    idx = content.index(old_shdr)
    rest = content[idx + len(old_shdr):]
    asm_end = rest.index('\nend;\n') + len('\nend;\n')

    new_shdr = '''procedure ScaleSingleHDR(var s: Single);
const s09: Single = 0.9;
begin
    s := s / Sqrt(Sqr(s * s09) + 1);
end;
'''
    content = content[:idx] + new_shdr + content[idx + len(old_shdr) + asm_end:]
    print("7. ScaleSingleHDR: REPLACED")
else:
    print("7. ScaleSingleHDR: NOT FOUND")

# 8. ScaleSingleHDRsqr
old_shdr2 = '''procedure ScaleSingleHDRsqr(var s: Single);
const s09: Single = 0.9;
      s1: Single = 1;'''
if old_shdr2 in content:
    idx = content.index(old_shdr2)
    rest = content[idx + len(old_shdr2):]
    asm_end = rest.index('\nend;\n') + len('\nend;\n')

    new_shdr2 = '''procedure ScaleSingleHDRsqr(var s: Single);
var xx: Single;
begin
    xx := s * s;
    s := Sqrt(xx / Sqrt(Sqr(xx * 0.9) + 1));
end;
'''
    content = content[:idx] + new_shdr2 + content[idx + len(old_shdr2) + asm_end:]
    print("8. ScaleSingleHDRsqr: REPLACED")
else:
    print("8. ScaleSingleHDRsqr: NOT FOUND")

# 9. SVec2ColSSE
old_sv2c = 'procedure SVec2ColSSE(sv1: TPSVec; pc: PCardinal);'
if old_sv2c in content:
    idx = content.index(old_sv2c)
    rest = content[idx:]
    asm_end = rest.index('\nend;\n') + len('\nend;\n')

    new_sv2c = '''procedure SVec2ColSSE(sv1: TPSVec; pc: PCardinal);
var r, g, b: Integer;
    v: Single;
begin
    v := sv1[0]; if v < 0 then v := 0 else if v > 1 then v := 1;
    r := Round(v * 255);
    v := sv1[1]; if v < 0 then v := 0 else if v > 1 then v := 1;
    g := Round(v * 255);
    v := sv1[2]; if v < 0 then v := 0 else if v > 1 then v := 1;
    b := Round(v * 255);
    PByte(pc)^ := b;
    PByte(PtrUInt(pc) + 1)^ := g;
    PByte(PtrUInt(pc) + 2)^ := r;
end;
'''
    content = content[:idx] + new_sv2c + content[idx + asm_end:]
    print("9. SVec2ColSSE: REPLACED")
else:
    print("9. SVec2ColSSE: NOT FOUND")

# 10. LabCubicRootSSE
old_lcr = 'procedure LabCubicRootSSE(sv: TPSVec);'
if old_lcr in content:
    idx = content.index(old_lcr)
    rest = content[idx:]
    asm_end = rest.index('\nend;\n') + len('\nend;\n')

    new_lcr = '''procedure LabCubicRootSSE(sv: TPSVec);
const csftc: Single = 216/24389;
    csmul: Single = 841/108;
var i: Integer;
    r, w, ww: Single;
begin
    for i := 0 to 2 do
    begin
      r := sv[i];
      if r < csftc then
        w := r
      else
        w := r;
      // Halley's method for cube root: 3 iterations, start w=0.4275
      if r > csftc then
      begin
        w := 0.4275;
        r := sv[i];
        for ww := 1 to 3 do  // dummy var usage, just 3 iterations
        begin
          ww := w * w * w;
          w := w * (ww + 2 * r) / (2 * ww + r);
        end;
        sv[i] := w + csmul * (Min(sv[i], csftc) - csftc);
      end
      else
        sv[i] := csmul * (sv[i] - csftc) + 0.4275;  // linear approx for small values
    end;
end;
'''
    # Actually this is wrong - let me use the correct algorithm from the comments and Pascal fallback in SVecRGB2Lab
    # The function does: x := Power(Max(x, sftc), s1d3) + smul * (Min(x, sftc) - sftc);
    # Which means for each component:
    #   clamped_high = max(x, sftc)   -> cube root via Halley iteration
    #   clamped_low  = min(x, sftc)   -> linear part
    #   result = cuberoot(clamped_high) + smul * (clamped_low - sftc)
    new_lcr = '''procedure LabCubicRootSSE(sv: TPSVec);
const csftc: Single = 216/24389;
    csmul: Single = 841/108;
var i, j: Integer;
    r, w, ww, twor: Single;
begin
    for i := 0 to 2 do
    begin
      r := sv[i];
      if r > csftc then
        w := r
      else
        w := csftc;
      // Halley's method for cube root: 3 iterations, start w=0.4275
      twor := 2 * w;
      w := 0.4275;
      for j := 1 to 3 do
      begin
        ww := w * w * w;
        w := w * (ww + twor) / (2 * ww + sv[i]);
      end;
      // Add linear part for values below threshold
      sv[i] := w + csmul * (Min(r, csftc) - csftc);
    end;
end;
'''
    content = content[:idx] + new_lcr + content[idx + asm_end:]
    print("10. LabCubicRootSSE: REPLACED")
else:
    print("10. LabCubicRootSSE: NOT FOUND")

# 11. LabCubicRoot2SSE
old_lcr2 = 'procedure LabCubicRoot2SSE(sv: TPSVec);'
if old_lcr2 in content:
    idx = content.index(old_lcr2)
    rest = content[idx:]
    asm_end = rest.index('\nend;\n') + len('\nend;\n')

    new_lcr2 = '''procedure LabCubicRoot2SSE(sv: TPSVec);
const csftc: Single = 216/24389;
    csmul: Single = 841/108;
    cs1d3: Single = 1/3;
    cs4d3: Single = 4/3;
var i, j: Integer;
    r, w: Single;
begin
    for i := 0 to 2 do
    begin
      r := sv[i];
      if r > csftc then
        r := r
      else
        r := csftc;
      // Cube root via rsqrt iteration: w = 4/3*sqrt(sqrt(w*r)) - 1/3*w
      w := 0.3661;
      for j := 1 to 3 do
        w := cs4d3 * Sqrt(Sqrt(w * r)) - cs1d3 * w;
      sv[i] := w + csmul * (Min(sv[i], csftc) - csftc);
    end;
end;
'''
    content = content[:idx] + new_lcr2 + content[idx + asm_end:]
    print("11. LabCubicRoot2SSE: REPLACED")
else:
    print("11. LabCubicRoot2SSE: NOT FOUND")

# 12. LabPow3SSE
old_lp3 = 'procedure LabPow3SSE(sv: TPSVec);'
if old_lp3 in content:
    idx = content.index(old_lp3)
    rest = content[idx:]
    asm_end = rest.index('\nend;\n') + len('\nend;\n')

    new_lp3 = '''procedure LabPow3SSE(sv: TPSVec);
const csftc: Single = 6/29;
    csmul: Single = 108/841;
var i: Integer;
    r, rh, rl: Single;
begin
    for i := 0 to 2 do
    begin
      r := sv[i];
      if r > csftc then rh := r else rh := csftc;
      if r < csftc then rl := r else rl := csftc;
      sv[i] := rh * rh * rh + csmul * (rl - csftc);
    end;
end;
'''
    content = content[:idx] + new_lp3 + content[idx + asm_end:]
    print("12. LabPow3SSE: REPLACED")
else:
    print("12. LabPow3SSE: NOT FOUND")

if content != original:
    with open(r'D:\Myprojects\Pascal\mb3d\PaintThread.pas', 'w') as f:
        f.write(content)
    print("\nFile written successfully!")
else:
    print("\nNo changes made!")
