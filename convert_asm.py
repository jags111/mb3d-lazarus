#!/usr/bin/env python3
"""
Convert Math3D.pas ASM blocks to pure Pascal.
Each conversion is explicitly mapped to preserve exact semantics.
"""

import re

with open(r'D:\MyProjects\Pascal\mb3d\Math3D.pas', 'r') as f:
    content = f.read()

# Track number of replacements
count = 0

def replace_block(old, new):
    global content, count
    if old in content:
        content = content.replace(old, new, 1)
        count += 1
    else:
        print(f"WARNING: Block not found for replacement #{count+1}")
        # Print first 60 chars of old for debugging
        print(f"  Looking for: {old[:80]}...")

# ============================================================
# 1. NotZeroSVec (line ~269)
# ============================================================
replace_block(
"""function NotZeroSVec(sv: TPSVec): LongBool;  //eax  0, $FFFFFFFF
//begin               //eax
  //  Result := (sv[0] <> 0) or (sv[1] <> 0) or (sv[2] <> 0);
 asm
    mov edx, [eax]
    or  edx, [eax + 4]
    or  edx, [eax + 8]
    xor eax, eax
    test edx, edx
    jz  @@1
    mov eax, $FFFFFFFF
@@1:
end;""",
"""function NotZeroSVec(sv: TPSVec): LongBool;
begin
    Result := (sv[0] <> 0) or (sv[1] <> 0) or (sv[2] <> 0);
end;""")

# ============================================================
# 2. Clamp0SvecSSE (line ~313) - keep Pascal version, remove SSE
# ============================================================
replace_block(
"""procedure Clamp0SvecSSE(sv1: TPSVec);
 asm
    movups  xmm0, [eax]
    xorps   xmm1, xmm1
    maxps   xmm0, xmm1
    movups  [eax], xmm0
end;""",
"""procedure Clamp0SvecSSE(sv1: TPSVec);
begin
    if sv1[0] < 0 then sv1[0] := 0;
    if sv1[1] < 0 then sv1[1] := 0;
    if sv1[2] < 0 then sv1[2] := 0;
end;""")

# ============================================================
# 3. FlipVecs (line ~415)
# ============================================================
replace_block(
"""procedure FlipVecs(V1, V2: TPVec3D);
asm
    fld  qword [eax]
    fld  qword [eax + 8]
    fld  qword [eax + 16]
    fld  qword [edx]
    fld  qword [edx + 8]
    fld  qword [edx + 16]
    fstp qword [eax + 16]
    fstp qword [eax + 8]
    fstp qword [eax]
    fstp qword [edx + 16]
    fstp qword [edx + 8]
    fstp qword [edx]
end;""",
"""procedure FlipVecs(V1, V2: TPVec3D);
var t0, t1, t2: Double;
begin
    t0 := V1[0]; t1 := V1[1]; t2 := V1[2];
    V1[0] := V2[0]; V1[1] := V2[1]; V1[2] := V2[2];
    V2[0] := t0; V2[1] := t1; V2[2] := t2;
end;""")

# ============================================================
# 4. YofSVec (line ~439)
# ============================================================
replace_block(
"""function YofSVec(sv: TPSVec): Single;
asm   //  Result := sv[0] * s03 + sv[1] * s059 + sv[2] * s011;
    fld  dword [eax]
    fmul s03
    fld  dword [eax + 4]
    fmul s059
    faddp
    fld  dword [eax + 8]
    fmul s011
    faddp
    ftst
    fnstsw ax
    shr  ah, 1
    jnc  @@1
    fstp st
    fldz
@@1:
end;""",
"""function YofSVec(sv: TPSVec): Single;
begin
    Result := sv[0] * s03 + sv[1] * s059 + sv[2] * s011;
    if Result < 0 then Result := 0;
end;""")

# ============================================================
# 5. MaxOfSVec (line ~458) - SSE/FPU hybrid
# ============================================================
replace_block(
"""function MaxOfSVec(sv: TPSVec): Single;
{begin
    Result := sv[0];
    if sv[1] > Result then Result := sv[1];
    if sv[2] > Result then Result := sv[2];
end; }
asm
    cmp  SupportSSE, 0
    jz   @@1
    push edx
    movss  xmm0, [eax]
    maxss  xmm0, [eax + 4]
    maxss  xmm0, [eax + 8]
    movss  [esp], xmm0
    fld  dword [esp]
    pop  edx
    ret
@@1:
    mov  edx, eax
    fld  dword [eax]
    fcom dword [edx + 4]
    fnstsw ax
    and  ah, 41H
    jz   @@up1
    fstp st
    fld  dword [edx + 4]
@@up1:
    fcom dword [edx + 8]
    fnstsw ax
    and  ah, 41H
    jz   @@up2
    fstp st
    fld  dword [edx + 8]
@@up2:
end;""",
"""function MaxOfSVec(sv: TPSVec): Single;
begin
    Result := sv[0];
    if sv[1] > Result then Result := sv[1];
    if sv[2] > Result then Result := sv[2];
end;""")

# ============================================================
# 6. D7Bequal (line ~509)
# ============================================================
replace_block(
"""function D7Bequal(d1, d2: Double7B): LongBool;
{begin
    Result := (d1[0] = d2[0]) and (d1[1] = d2[1]) ...;  }
asm
  push ecx
  mov  ecx, [eax]
  cmp  ecx, [edx]
  jne  @@1
  mov  cx, [eax + 4]
  cmp  cx, word [edx + 4]
  jne  @@1
  mov  cl, [eax + 6]
  cmp  cl, byte [edx + 6]
  jne  @@1
  mov  eax, $FFFFFFFF
  jmp  @@2
@@1:
  xor  eax, eax
@@2:
  pop  ecx
end;""",
"""function D7Bequal(d1, d2: Double7B): LongBool;
begin
    Result := (d1[0] = d2[0]) and (d1[1] = d2[1]) and (d1[2] = d2[2]) and
              (d1[3] = d2[3]) and (d1[4] = d2[4]) and (d1[5] = d2[5]) and
              (d1[6] = d2[6]);
end;""")

# ============================================================
# 7. D7BtoDouble (line ~531)
# ============================================================
replace_block(
"""function D7BtoDouble(const D7B: Double7B): Double;
//begin
 //   Result := PDouble(Integer(@D7B) - 1)^;  //and $FFFFFFFFFFFFFF00;
 asm
    add  esp, -8
    xor  edx, edx
    mov  [esp], edx
    mov  edx, [eax]
    mov  [esp + 1], edx
    mov  edx, [eax + 3]
    mov  [esp + 4], edx
    fld  qword [esp]
    add  esp, 8
end;""",
"""function D7BtoDouble(const D7B: Double7B): Double;
var buf: array[0..7] of Byte;
begin
    buf[0] := 0;
    Move(D7B[0], buf[1], 7);
    Move(buf[0], Result, 8);
end;""")

# ============================================================
# 8. DoubleToD7B (line ~546)
# ============================================================
replace_block(
"""function DoubleToD7B(const D: Double): Double7B;
{begin
    PInteger(@Result)^ := PInteger(Integer(@D) + 1)^;
    PWord(Integer(@Result) + 4)^ := PWord(Integer(@D) + 5)^;
    PByte(Integer(@Result) + 6)^ := PByte(Integer(@D) + 7)^; }
asm
    mov  edx, [ebp + 9]
    mov  [eax], edx
    mov  edx, [ebp + 12]
    mov  [eax + 3], edx
end;""",
"""function DoubleToD7B(const D: Double): Double7B;
var buf: array[0..7] of Byte;
begin
    Move(D, buf[0], 8);
    Move(buf[1], Result[0], 7);
end;""")

# ============================================================
# 9. MakeWNormalsFromDVec (line ~559)
# ============================================================
replace_block(
"""procedure MakeWNormalsFromDVec(PsiLight: TPLNormals; PDVec: TPVec3D);
{var dt2: Double;
begin
    dT2 := 32767 / Sqrt(Sqr(PDVec[0]) + Sqr(PDVec[1]) + Sqr(PDVec[2]) + d1em100);
    PsiLight[0] := Round(PDVec[0] * dT2);   //3 normals a 16bit
    PsiLight[1] := Round(PDVec[1] * dT2);
    PsiLight[2] := Round(PDVec[2] * dT2);  }
asm
    fld  qword [edx]
    fld  st
    fmul st, st           //x,x
    fld  qword [edx + 8]
    fld  st
    fmul st, st           //y,y,x,x
    faddp st(2), st       //y,x+y,x
    fld  qword [edx + 16]
    fld  st
    fmul st, st           //z,z,y,x+y,x
    faddp st(3), st       //z,y,x+y+z,x
    fxch  st(2)           //x+y+z,y,z,x
    fadd  d1em100
    fsqrt
    fdivr d32767
    fmul  st(3), st
    fmul  st(2), st
    fmulp                 //y',z',x'
    fistp word [eax + 2]
    fistp word [eax + 4]
    fistp word [eax]
end;""",
"""procedure MakeWNormalsFromDVec(PsiLight: TPLNormals; PDVec: TPVec3D);
var dT2: Double;
begin
    dT2 := 32767 / Sqrt(Sqr(PDVec[0]) + Sqr(PDVec[1]) + Sqr(PDVec[2]) + d1em100);
    PsiLight[0] := Round(PDVec[0] * dT2);
    PsiLight[1] := Round(PDVec[1] * dT2);
    PsiLight[2] := Round(PDVec[2] * dT2);
end;""")

# ============================================================
# 10. FastIntPow (line ~591)
# ============================================================
replace_block(
"""function FastIntPow(const base: Single; const expo: Integer): Single;  //powers with expo in 2^x  x in[1..much] for spec painting, if ipol, expo could be float!
{var i: Integer;
begin
    if base < 0 then Result := 0 else
    begin
      Result := base;
      i := expo shr 1;
      while i > 0 do
      begin
        Result := Result * Result;
        i := i shr 1;
      end;
    end; }
asm
    fld  dword [ebp + 8]
    mov  edx, eax
    ftst
    fnstsw ax
    shr  ah, 1
    jnc  @@1
    fstp st
    fldz
    jmp  @@end
@@1:
    shr  edx, 1
@@2:
    fmul st, st
    shr  edx, 1
    jnz  @@2
@@end:
end;""",
"""function FastIntPow(const base: Single; const expo: Integer): Single;
var i: Integer;
begin
    if base < 0 then Result := 0 else
    begin
      Result := base;
      i := expo shr 1;
      while i > 0 do
      begin
        Result := Result * Result;
        i := i shr 1;
      end;
    end;
end;""")

# ============================================================
# 11. Clamp0D (line ~623)
# ============================================================
replace_block(
"""function Clamp0D(const d: Double): Double;
{begin
    if d <= 0 then Result := 0
              else Result := d;  }
asm
    fld  qword [ebp + 8]
    ftst
    fnstsw ax
    shr  ah, 1
    jnc  @@end
    fstp st
    fldz
@@end:
end;""",
"""function Clamp0D(const d: Double): Double;
begin
    if d <= 0 then Result := 0
              else Result := d;
end;""")

# ============================================================
# 12. Clamp01S (line ~638)
# ============================================================
replace_block(
"""function Clamp01S(const sv: Single): Single;
{begin
    if sv <= 0 then Result := 0 else
    if sv > 1 then Result := 1 else Result := sv; }
asm
    fld  dword [ebp + 8]
    ftst
    fnstsw ax
    shr  ah, 1
    jnc  @@1
    fstp st
    fldz
    jmp  @@end
@@1:
    fld1
    fcomp st(1)
    fnstsw ax
    shr  ah, 1
    jnc  @@end
    fstp st
    fld1
@@end:
end; //ret 4""",
"""function Clamp01S(const sv: Single): Single;
begin
    if sv <= 0 then Result := 0 else
    if sv > 1 then Result := 1 else Result := sv;
end;""")

# ============================================================
# 13. Clamp01D (line ~662)
# ============================================================
replace_block(
"""function Clamp01D(const dv: Double): Double;
asm
    fld  qword [ebp + 8]
    ftst
    fnstsw ax
    shr  ah, 1
    jnc  @@1
    fstp st
    fldz
    jmp  @@end
@@1:
    fld1
    fcomp st(1)
    fnstsw ax
    shr  ah, 1
    jnc  @@end
    fstp st
    fld1
@@end:
end;""",
"""function Clamp01D(const dv: Double): Double;
begin
    if dv <= 0 then Result := 0 else
    if dv > 1 then Result := 1 else Result := dv;
end;""")

# ============================================================
# 14. MakeSplineCoeff (line ~702)
# ============================================================
replace_block(
"""function MakeSplineCoeff(const xs: Double): TSVec;
{begin
    Result[3] := d1d6 * xs * xs * xs;
    Result[0] := d1d6 + 0.5 * xs * (xs - 1.0) - Result[3];
    Result[2] := xs + Result[0] - 2.0 * Result[3];
    Result[1] := 1.0 - Result[0] - Result[2] - Result[3];  }
asm
    fld  d1d6
    fld  qword [ebp + 8]
    fld  st
    fmul st, st
    fmul st, st(1)
    fmul st, st(2)
    fst  dword [eax + 12] //Result[3],xs,d1d6
    fld1
    fsub st, st(2)        //1-xs,Result[3],xs,d1d6
    fmul st, st(2)
    fmul s05
    fsubp st(3), st       //Result[3],xs,d1d6 + 0.5 * xs * (xs - 1.0)
    fsub st(2), st        //Result[3],xs,Result[0]
    fxch                  //xs,Result[3],Result[0]
    fadd st, st(2)
    fsub st, st(1)
    fsub st, st(1)        //Result[2],Result[3],Result[0]
    fst  dword [eax + 8]
    fld1
    fsubrp                //1-Result[2],Result[3],Result[0]
    fsubrp                //1-Result[2]-Result[3],Result[0]
    fsub st, st(1)        //1-Result[2]-Result[3]-Result[0],Result[0]
    fstp dword [eax + 4]
    fstp dword [eax]
end;""",
"""function MakeSplineCoeff(const xs: Double): TSVec;
begin
    Result[3] := d1d6 * xs * xs * xs;
    Result[0] := d1d6 + 0.5 * xs * (xs - 1.0) - Result[3];
    Result[2] := xs + Result[0] - 2.0 * Result[3];
    Result[1] := 1.0 - Result[0] - Result[2] - Result[3];
end;""")

# ============================================================
# 15. Add2SVecsWeight2 (line ~736) - FPU only (SSE commented out)
# ============================================================
replace_block(
"""function Add2SVecsWeight2(const sv1, sv2: TSVec; const w2: Single): TSVec;
asm
{    cmp  SupportSSE, 0
    jz  @@1
    movss  xmm2, [ebp + 8]
    movups xmm1, [edx]
    shufps xmm2, xmm2, $C0
    movups xmm0, [eax]
    mulps  xmm1, xmm2
    addps  xmm0, xmm1
    movups [ecx], xmm0
    pop ebp
    ret 4
@@1: }
    fld  dword [edx]
    fld  dword [edx + 4]
    fld  dword [edx + 8]
    fld  dword [ebp + 8]
    fmul st(3), st
    fmul st(2), st
    fmulp
    fadd dword [eax + 8]
    fstp dword [ecx + 8]
    fadd dword [eax + 4]
    fstp dword [ecx + 4]
    fadd dword [eax]
    fstp dword [ecx]
    xor  eax, eax
    mov  [ecx + 12], eax
end;""",
"""function Add2SVecsWeight2(const sv1, sv2: TSVec; const w2: Single): TSVec;
begin
    Result[0] := sv1[0] + sv2[0] * w2;
    Result[1] := sv1[1] + sv2[1] * w2;
    Result[2] := sv1[2] + sv2[2] * w2;
    Result[3] := 0;
end;""")

# ============================================================
# 16. LinInterpolate2SVecs (line ~767) - SSE/FPU hybrid
# ============================================================
replace_block(
"""function LinInterpolate2SVecs(const sv1, sv2: TSVec; const w1: Single): TSVec;
{begin
    Result[0] := sv1[0] * w1 + sv2[0] * (1 - w1);   = sv2[0] + w1 * (sv1[0] - sv2[0]);
    Result[1] := sv1[1] * w1 + sv2[1] * (1 - w1);
    Result[2] := sv1[2] * w1 + sv2[2] * (1 - w1);
    Result[3] := sv1[3] * w1 + sv2[3] * (1 - w1);  }
asm
    cmp  SupportSSE, 0
    jz  @@1
    movss  xmm2, [ebp + 8]
    movups xmm0, [eax]
    movups xmm1, [edx]
    shufps xmm2, xmm2, 0
    subps  xmm0, xmm1
    mulps  xmm0, xmm2
    addps  xmm0, xmm1
    movups [ecx], xmm0
    pop ebp
    ret 4
@@1:
    fld  dword [edx]
    fld  dword [edx + 4]
    fld  dword [edx + 8]
    fld  dword [edx + 12]
    fld  dword [ebp + 8]
    fld  dword [eax]
    fld  dword [eax + 4]
    fld  dword [eax + 8]  //s12,s11,s10,w1,s23,s22,s21,s20
    fsub st, st(5)
    fmul st, st(3)
    faddp st(5), st       //s11,s10,w1,s23,result2,s21,s20
    fsub st, st(5)
    fmul st, st(2)
    faddp st(5), st       //s10,w1,s23,result2,result1,s20
    fsub st, st(5)
    fmul st, st(1)
    faddp st(5), st       //w1,s23,result2,result1,result0
    fld  dword [eax + 12]
    fsub st, st(2)        //..,w1,s23,result2,result1,result0
    fmulp                 //..*w1,s23,result2,result1,result0
    faddp
    fstp dword [ecx + 12]
    fstp dword [ecx + 8]
    fstp dword [ecx + 4]
    fstp dword [ecx]
end;""",
"""function LinInterpolate2SVecs(const sv1, sv2: TSVec; const w1: Single): TSVec;
begin
    Result[0] := sv2[0] + w1 * (sv1[0] - sv2[0]);
    Result[1] := sv2[1] + w1 * (sv1[1] - sv2[1]);
    Result[2] := sv2[2] + w1 * (sv1[2] - sv2[2]);
    Result[3] := sv2[3] + w1 * (sv1[3] - sv2[3]);
end;""")

# ============================================================
# 17. Add2SVecsWeight (line ~815) - SSE/FPU hybrid
# ============================================================
replace_block(
"""function Add2SVecsWeight(const sv1, sv2: TSVec; const w1, w2: Single): TSVec;
{begin
    Result[0] := sv1[0] * w1 + sv2[0] * w2;
    Result[1] := sv1[1] * w1 + sv2[1] * w2;
    Result[2] := sv1[2] * w1 + sv2[2] * w2;
    Result[3] := 0; }
asm
    cmp  SupportSSE, 0
    jz  @@1
    movss  xmm2, [ebp + 12]
    movss  xmm3, [ebp + 8]
    movups xmm0, [eax]
    movups xmm1, [edx]
    shufps xmm2, xmm2, $C0
    shufps xmm3, xmm3, $C0
    mulps  xmm0, xmm2
    mulps  xmm1, xmm3
    addps  xmm0, xmm1
    movups [ecx], xmm0
    pop ebp
    ret 8
@@1:
    fld  dword [edx]
    fld  dword [edx + 4]
    fld  dword [edx + 8]
    fld  dword [ebp + 8]
    fmul st(3), st
    fmul st(2), st
    fmulp
    fld  dword [eax]
    fld  dword [eax + 4]
    fld  dword [eax + 8]
    fld  dword [ebp + 12]
    fmul st(3), st
    fmul st(2), st
    fmulp                 //s12,s11,s10,s22,s21,s20
    xor  eax, eax
    faddp st(3), st       //s11,s10,result2,s21,s20
    faddp st(3), st
    faddp st(3), st       //result2,result1,result0
    fstp dword [ecx + 8]
    fstp dword [ecx + 4]
    fstp dword [ecx]
    mov  [ecx + 12], eax
end;""",
"""function Add2SVecsWeight(const sv1, sv2: TSVec; const w1, w2: Single): TSVec;
begin
    Result[0] := sv1[0] * w1 + sv2[0] * w2;
    Result[1] := sv1[1] * w1 + sv2[1] * w2;
    Result[2] := sv1[2] * w1 + sv2[2] * w2;
    Result[3] := 0;
end;""")

# ============================================================
# 18. ClearSVec (line ~876)
# ============================================================
replace_block(
"""procedure ClearSVec(var sv: TSVec);
asm
    xor  edx, edx
    mov  [eax], edx
    mov  [eax + 4], edx
    mov  [eax + 8], edx
    mov  [eax + 12], edx
end;""",
"""procedure ClearSVec(var sv: TSVec);
begin
    sv[0] := 0; sv[1] := 0; sv[2] := 0; sv[3] := 0;
end;""")

# ============================================================
# 19. ClearDVec (line ~885)
# ============================================================
replace_block(
"""procedure ClearDVec(var dv: TVec3D);
asm
    fldz
    fst  qword [eax]
    fst  qword [eax + 8]
    fstp qword [eax + 16]
end;""",
"""procedure ClearDVec(var dv: TVec3D);
begin
    dv[0] := 0; dv[1] := 0; dv[2] := 0;
end;""")

# ============================================================
# 20. mClampSqrtSVecV (line ~909) - SSE/FPU hybrid
# ============================================================
replace_block(
"""procedure mClampSqrtSVecV(v: TPSVec);
asm
  xor  edx, edx
  mov  [eax + 12], edx
  cmp  SupportSSE, 0
  jz   @@1
  movups xmm0, [eax]
  xorps  xmm1, xmm1
  maxps  xmm0, xmm1
  sqrtps xmm0, xmm0
  movups [eax], xmm0
  ret
@@1:
  mov  edx, eax
  fld  dword [edx]
  ftst
  fnstsw ax
  shr  ah, 1
  jnc  @@2
  fstp st
  fldz
  jmp  @@21
@@2:
  fsqrt
@@21:
  fstp dword [edx]
  fld  dword [edx + 4]
  ftst
  fnstsw ax
  shr  ah, 1
  jnc  @@3
  fstp st
  fldz
  jmp  @@31
@@3:
  fsqrt
@@31:
  fstp dword [edx + 4]
  fld  dword [edx + 8]
  ftst
  fnstsw ax
  shr  ah, 1
  jnc  @@4
  fstp st
  fldz
  jmp  @@41
@@4:
  fsqrt
@@41:
  fstp dword [edx + 8]
end;""",
"""procedure mClampSqrtSVecV(v: TPSVec);
begin
    if v[0] > 0 then v[0] := Sqrt(v[0]) else v[0] := 0;
    if v[1] > 0 then v[1] := Sqrt(v[1]) else v[1] := 0;
    if v[2] > 0 then v[2] := Sqrt(v[2]) else v[2] := 0;
    v[3] := 0;
end;""")

# ============================================================
# 21. mClampSqrSVecV (line ~961) - SSE/FPU hybrid
# ============================================================
replace_block(
"""procedure mClampSqrSVecV(v: TPSVec);
asm
  xor  edx, edx
  mov  [eax + 12], edx
  cmp  SupportSSE, 0
  jz   @@1
  movups xmm0, [eax]
  xorps  xmm1, xmm1
  maxps  xmm0, xmm1
  mulps  xmm0, xmm0
  movups [eax], xmm0
  ret
@@1:
  mov  edx, eax
  fld  dword [edx]
  ftst
  fnstsw ax
  shr  ah, 1
  jnc  @@2
  fstp st
  fldz
@@2:
  fmul st, st
  fstp dword [edx]
  fld  dword [edx + 4]
  ftst
  fnstsw ax
  shr  ah, 1
  jnc  @@3
  fstp st
  fldz
@@3:
  fmul st, st
  fstp dword [edx + 4]
  fld  dword [edx + 8]
  ftst
  fnstsw ax
  shr  ah, 1
  jnc  @@4
  fstp st
  fldz
@@4:
  fmul st, st
  fstp dword [edx + 8]
end;""",
"""procedure mClampSqrSVecV(v: TPSVec);
begin
    if v[0] < 0 then v[0] := 0;
    if v[1] < 0 then v[1] := 0;
    if v[2] < 0 then v[2] := 0;
    v[0] := v[0] * v[0];
    v[1] := v[1] * v[1];
    v[2] := v[2] * v[2];
    v[3] := 0;
end;""")

# ============================================================
# 22. FastPow (line ~1007)
# ============================================================
replace_block(
"""function FastPow(const x, y: Single): Single;  //used by vis light 3
asm  // Result := x / (y - x * y + x);
  fld  dword [ebp+12]
  fld  st
  fmul dword [ebp+8]
  fsubr dword [ebp+8]
  fadd st, st(1)
  fdivp
end;""",
"""function FastPow(const x, y: Single): Single;
begin
    Result := x / (y - x * y + x);
end;""")

# ============================================================
# 23. MakeSVecFromNormalsD (line ~1026)
# ============================================================
replace_block(
"""function MakeSVecFromNormalsD(PsiLight: Pointer): TSVec;
const d3: Double = 3.0518509476e-5;
{begin
    Result[0] := TPsiLight5(PsiLight).NormalX * d3;
    Result[1] := TPsiLight5(PsiLight).NormalY * d3;
    Result[2] := TPsiLight5(PsiLight).NormalZ * d3;
    Result[3] := 0; // }
asm
    fild word [eax]
    fild word [eax + 2]
    fild word [eax + 4]
    fld  d3
    fmul st(3), st
    fmul st(2), st
    fmulp
    xor  eax, eax
    fstp dword [edx + 8]
    fstp dword [edx + 4]
    fstp dword [edx]
    mov  [edx + 12], eax
end;""",
"""function MakeSVecFromNormalsD(PsiLight: Pointer): TSVec;
const d3: Double = 3.0518509476e-5;
begin
    Result[0] := TPsiLight5(PsiLight).NormalX * d3;
    Result[1] := TPsiLight5(PsiLight).NormalY * d3;
    Result[2] := TPsiLight5(PsiLight).NormalZ * d3;
    Result[3] := 0;
end;""")

# ============================================================
# 24. MinMaxSVecSSE (line ~1079) - pure SSE, replace with Pascal
# ============================================================
replace_block(
"""function MinMaxSVecSSE(const smin, smax: Single; const V1: TSVec): TSVec;
asm
    movss   xmm1, [ebp + 12]
    movss   xmm2, [ebp + 8]
    movups  xmm0, [eax]
    shufps  xmm1, xmm1, 0
    shufps  xmm2, xmm2, 0
    maxps   xmm0, xmm1
    minps   xmm0, xmm2
    movups  [edx], xmm0
end;""",
"""function MinMaxSVecSSE(const smin, smax: Single; const V1: TSVec): TSVec;
begin
    Result[0] := MinMaxCS(smin, V1[0], smax);
    Result[1] := MinMaxCS(smin, V1[1], smax);
    Result[2] := MinMaxCS(smin, V1[2], smax);
    Result[3] := 0;
end;""")

# ============================================================
# 25. mSqrtSVec (line ~1091) - SSE/FPU hybrid
# ============================================================
replace_block(
"""function mSqrtSVec(const V1: TSVec): TSVec;
{begin
    Result[0] := Sqrt(V1[0]);
    Result[1] := Sqrt(V1[1]);
    Result[2] := Sqrt(V1[2]);
    Result[3] := 0;  }
asm
    cmp SupportSSE, 0
    jz @@1
    movups  xmm0, [eax];
    sqrtps  xmm0, xmm0;
    movups  [edx], xmm0;
    ret
@@1:
    fld  dword [eax]
    fld  dword [eax + 4]
    fld  dword [eax + 8]
    fsqrt
    xor  eax, eax
    fstp dword [edx + 8]
    fsqrt
    fstp dword [edx + 4]
    fsqrt
    fstp dword [edx]
    mov  [edx + 12], eax
end;""",
"""function mSqrtSVec(const V1: TSVec): TSVec;
begin
    Result[0] := Sqrt(V1[0]);
    Result[1] := Sqrt(V1[1]);
    Result[2] := Sqrt(V1[2]);
    Result[3] := 0;
end;""")

# ============================================================
# 26. LengthOfVec (line ~1209)
# ============================================================
replace_block(
"""function LengthOfVec(const V: TVec3D): Double;
asm   // Result := Sqrt(Sqr(V[0]) + Sqr(V[1]) + Sqr(V[2]));
   fld   qword [eax]
   fmul  st, st
   fld   qword [eax+8]
   fmul  st, st
   faddp
   fld   qword [eax+16]
   fmul  st, st
   faddp
   fsqrt
end;""",
"""function LengthOfVec(const V: TVec3D): Double;
begin
    Result := Sqrt(Sqr(V[0]) + Sqr(V[1]) + Sqr(V[2]));
end;""")

# ============================================================
# 27. SqrLengthOfVec (line ~1222)
# ============================================================
replace_block(
"""function SqrLengthOfVec(const V: TVec3D): Double;
//begin Result := Sqr(V[0]) + Sqr(V[1]) + Sqr(V[2]);
asm
   fld   qword [eax]
   fmul  st, st
   fld   qword [eax+8]
   fmul  st, st
   faddp
   fld   qword [eax+16]
   fmul  st, st
   faddp
end;""",
"""function SqrLengthOfVec(const V: TVec3D): Double;
begin
    Result := Sqr(V[0]) + Sqr(V[1]) + Sqr(V[2]);
end;""")

# ============================================================
# 28. SqrLengthOfSVec (line ~1240)
# ============================================================
replace_block(
"""function SqrLengthOfSVec(const V: TSVec): Single;
asm             //eax     st       Result := Sqr(V[0]) + Sqr(V[1]) + Sqr(V[2]);
  fld   dword [eax]
  fmul  st, st
  fld   dword [eax + 4]
  fmul  st, st
  faddp
  fld   dword [eax + 8]
  fmul  st, st
  faddp
end;""",
"""function SqrLengthOfSVec(const V: TSVec): Single;
begin
    Result := Sqr(V[0]) + Sqr(V[1]) + Sqr(V[2]);
end;""")

# ============================================================
# 29. NormaliseVector (line ~1252)
# ============================================================
replace_block(
"""function NormaliseVector(V: TPVec3D): TVec3D;
{var d: Double;            //eax       edx
begin
    d := 1 / Sqrt(Sqr(V[0]) + Sqr(V[1]) + Sqr(V[2]) + 1e-100);
    Result[0] := V[0] * d;
    Result[1] := V[1] * d;
    Result[2] := V[2] * d; // }
asm                          //max 4 st slots useable because of calling formula
  fld   qword [eax]
  fld   st           //v0,v0
  fmul  st, st       //v0,v0
  fld   qword [eax + 8]
  fld   st           //v1,v1,vo,vo
  fmul  st, st       //v1,v1,v0,v0
  faddp st(2), st    //v1,v0+v1,v0
  fld   qword [eax + 16]
  fmul  st, st       //v2,v1,v0+v1,v0
  fadd  d1em100
  faddp st(2), st    //v1,v0+v1+v2,v0
  fxch               //v0+v1+v2,v1,v0
  fsqrt              //r,v1,v0
  fld1               //1,r,v1,v0
  fdivrp             //1/r,v1,v0
  fmul  st(2), st
  fmul  st(1), st
  fmul  qword [eax + 16]  //v2',v1',v0'
  fstp  qword [edx + 16]
  fstp  qword [edx + 8]
  fstp  qword [edx]   //
end;""",
"""function NormaliseVector(V: TPVec3D): TVec3D;
var d: Double;
begin
    d := 1 / Sqrt(Sqr(V[0]) + Sqr(V[1]) + Sqr(V[2]) + 1e-100);
    Result[0] := V[0] * d;
    Result[1] := V[1] * d;
    Result[2] := V[2] * d;
end;""")

# ============================================================
# 30. NormaliseVectorVar (line ~1292)
# ============================================================
replace_block(
"""procedure NormaliseVectorVar(var V: TVec3D);
{var d: Double;
begin
    d := 1 / Sqrt(Sqr(V[0]) + Sqr(V[1]) + Sqr(V[2]) + 1e-100);
    V[0] := V[0] * d;
    V[1] := V[1] * d;
    V[2] := V[2] * d;  //}
asm
  fld   qword [eax]
  fld   st           //v0,v0
  fmul  st, st       //v0,v0
  fld   qword [eax + 8]
  fld   st
  fmul  st, st       //v1,v1,v0,v0
  faddp st(2), st    //v1,v0+v1,v0
  fld   qword [eax + 16]
  fld   st           //v2,v2,v1,v0+v1,v0
  fmul  st, st       //v2,v2,v1,v0+v1,v0
  fadd  d1em100
  faddp st(3), st    //v2,v1,v0+v1+v2,v0
  fxch  st(2)        //v0+v1+v2,v1,v2,v0
  fsqrt
  fld1
  fdivrp
  fmul  st(3), st
  fmul  st(2), st
  fmulp              //v1',v2',v0'
  fstp  qword [eax + 8]
  fstp  qword [eax + 16]
  fstp  qword [eax]      //}
end;""",
"""procedure NormaliseVectorVar(var V: TVec3D);
var d: Double;
begin
    d := 1 / Sqrt(Sqr(V[0]) + Sqr(V[1]) + Sqr(V[2]) + 1e-100);
    V[0] := V[0] * d;
    V[1] := V[1] * d;
    V[2] := V[2] * d;
end;""")

# ============================================================
# 31. NormaliseSVectorVar (line ~1324)
# ============================================================
replace_block(
"""procedure NormaliseSVectorVar(var V: TSVec);
{var d: Double;                  //eax
begin
    d := 1 / Sqrt(Sqr(V[0]) + Sqr(V[1]) + Sqr(V[2]) + 1e-30); //  s1em30
    V[0] := V[0] * d;
    V[1] := V[1] * d;
    V[2] := V[2] * d; }
asm
  fld   dword [eax]
  fld   st           //v0,v0
  fmul  st, st       //v0,v0
  fld   dword [eax + 4]
  fld   st
  fmul  st, st       //v1,v1,v0,v0
  faddp st(2), st    //v1,v0+v1,v0
  fld   dword [eax + 8]
  fld   st           //v2,v2,v1,v0+v1,v0
  fmul  st, st       //v2,v2,v1,v0+v1,v0
  fadd  s1em30
  faddp st(3), st    //v2,v1,v0+v1+v2,v0
  fxch  st(2)        //v0+v1+v2,v1,v2,v0
  fsqrt
  fld1
  fdivrp
  fmul  st(3), st
  fmul  st(2), st
  fmulp              //v1',v2',v0'
  fstp  dword [eax + 4]
  fstp  dword [eax + 8]
  fstp  dword [eax]
end;""",
"""procedure NormaliseSVectorVar(var V: TSVec);
var d: Double;
begin
    d := 1 / Sqrt(Sqr(V[0]) + Sqr(V[1]) + Sqr(V[2]) + 1e-30);
    V[0] := V[0] * d;
    V[1] := V[1] * d;
    V[2] := V[2] * d;
end;""")

# ============================================================
# 32. NormaliseVectorTo overload 1 (line ~1365)
# ============================================================
replace_block(
"""function NormaliseVectorTo(const n: Double; const V: TVec3D): TVec3D;  overload;
{var d: Double;         //   ebp+8           eax          edx
begin
    d := n / Sqrt(Sqr(V[0]) + Sqr(V[1]) + Sqr(V[2]) + 1e-100);
    Result[0] := V[0] * d;
    Result[1] := V[1] * d;
    Result[2] := V[2] * d;  }
asm
  fld   qword [eax]
  fld   st           //v0,v0
  fmul  st, st       //v0,v0
  fld   qword [eax + 8]
  fld   st
  fmul  st, st       //v1,v1,v0,v0
  faddp st(2), st    //v1,v0+v1,v0
  fld   qword [eax + 16]
  fld   st           //v2,v2,v1,v0+v1,v0
  fmul  st, st       //v2,v2,v1,v0+v1,v0
  fadd  d1em100
  faddp st(3), st    //v2,v1,v0+v1+v2,v0
  fxch  st(2)        //v0+v1+v2,v1,v2,v0
  fsqrt
  fld   qword [ebp + 8]
  fdivrp
  fmul  st(3), st
  fmul  st(2), st
  fmulp              //v1',v2',v0'
  fstp  qword [edx + 8]
  fstp  qword [edx + 16]
  fstp  qword [edx]
end;""",
"""function NormaliseVectorTo(const n: Double; const V: TVec3D): TVec3D;  overload;
var d: Double;
begin
    d := n / Sqrt(Sqr(V[0]) + Sqr(V[1]) + Sqr(V[2]) + 1e-100);
    Result[0] := V[0] * d;
    Result[1] := V[1] * d;
    Result[2] := V[2] * d;
end;""")

# ============================================================
# 33. NormaliseVectorTo overload 2 (procedure, line ~1397)
# ============================================================
replace_block(
"""procedure NormaliseVectorTo(const n: Double; V: TPVec3D);  overload;
{var d: Double;         //   ebp+8           eax
begin
    d := n / Sqrt(Sqr(V[0]) + Sqr(V[1]) + Sqr(V[2]) + 1e-100);
    V[0] := V[0] * d;
    V[1] := V[1] * d;
    V[2] := V[2] * d;
end;                    }
asm
  fld   qword [eax]
  fld   st           //v0,v0
  fmul  st, st       //v0,v0
  fld   qword [eax + 8]
  fld   st
  fmul  st, st       //v1,v1,v0,v0
  faddp st(2), st    //v1,v0+v1,v0
  fld   qword [eax + 16]
  fld   st           //v2,v2,v1,v0+v1,v0
  fmul  st, st       //v2,v2,v1,v0+v1,v0
  fadd  d1em100
  faddp st(3), st    //v2,v1,v0+v1+v2,v0
  fxch  st(2)        //v0+v1+v2,v1,v2,v0
  fsqrt
  fld   qword [ebp + 8]
  fdivrp
  fmul  st(3), st
  fmul  st(2), st
  fmulp              //v1',v2',v0'
  fstp  qword [eax + 8]
  fstp  qword [eax + 16]
  fstp  qword [eax]
end;""",
"""procedure NormaliseVectorTo(const n: Double; V: TPVec3D);  overload;
var d: Double;
begin
    d := n / Sqrt(Sqr(V[0]) + Sqr(V[1]) + Sqr(V[2]) + 1e-100);
    V[0] := V[0] * d;
    V[1] := V[1] * d;
    V[2] := V[2] * d;
end;""")

# ============================================================
# 34. NormaliseSVector (line ~1430)
# ============================================================
replace_block(
"""function NormaliseSVector(const V: TSVec): TSVec;  //..in SSE
{var d: Double;                  //eax      edx
begin
    d := 1 / Sqrt(Sqr(V[0]) + Sqr(V[1]) + Sqr(V[2]) + 1e-100);
    Result[0] := V[0] * d;
    Result[1] := V[1] * d;
    Result[2] := V[2] * d;
    Result[3] := 0;     }
asm
  fld   dword [eax]
  fld   st           //v0,v0
  fmul  st, st       //v0,v0
  fld   dword [eax + 4]
  fld   st
  fmul  st, st       //v1,v1,v0,v0
  faddp st(2), st    //v1,v0+v1,v0
  fld   dword [eax + 8]
  fld   st           //v2,v2,v1,v0+v1,v0
  fmul  st, st       //v2,v2,v1,v0+v1,v0
  fadd  d1em100
  faddp st(3), st    //v2,v1,v0+v1+v2,v0
  fxch  st(2)        //v0+v1+v2,v1,v2,v0
  fsqrt
  fld1
  fdivrp
  fmul  st(3), st
  fmul  st(2), st
  fmulp              //v1',v2',v0'
  fstp  dword [edx + 4]
  fstp  dword [edx + 8]
  fstp  dword [edx]
end;""",
"""function NormaliseSVector(const V: TSVec): TSVec;
var d: Double;
begin
    d := 1 / Sqrt(Sqr(V[0]) + Sqr(V[1]) + Sqr(V[2]) + 1e-100);
    Result[0] := V[0] * d;
    Result[1] := V[1] * d;
    Result[2] := V[2] * d;
    Result[3] := 0;
end;""")

# ============================================================
# 35. SVecToNormals (line ~1463)
# ============================================================
replace_block(
"""procedure SVecToNormals(const sv: TSVec; pn: Pointer);
{var svt: TSVec;       //        eax         edx
begin
    svt := NormaliseSVectorToS2(32767, sv);
    PSmallInt(Integer(pn))^ := Round(svt[0]);  //NormalX
    PSmallInt(Integer(Pn) + 2)^ := Round(svt[1]);  //NormalY
    PSmallInt(Integer(Pn) + 4)^ := Round(svt[2]);  //NormalZ   }
const d32767: Double = 32767;
asm
  fld   dword [eax]
  fld   st           //v0,v0
  fmul  st, st       //v0,v0
  fld   dword [eax + 4]
  fld   st
  fmul  st, st       //v1,v1,v0,v0
  faddp st(2), st    //v1,v0+v1,v0
  fld   dword [eax + 8]
  fld   st           //v2,v2,v1,v0+v1,v0
  fmul  st, st       //v2,v2,v1,v0+v1,v0
  fadd  d1em100
  faddp st(3), st    //v2,v1,v0+v1+v2,v0
  fxch  st(2)        //v0+v1+v2,v1,v2,v0
  fsqrt
  fld   d32767
  fdivrp
  fmul  st(3), st
  fmul  st(2), st
  fmulp              //v1',v2',v0'
  fistp word [edx + 2]
  fistp word [edx + 4]
  fistp word [edx + 0]
end;""",
"""procedure SVecToNormals(const sv: TSVec; pn: Pointer);
var svt: TSVec;
begin
    svt := NormaliseSVectorToS2(32767, sv);
    PSmallInt(pn)^ := Round(svt[0]);
    PSmallInt(Pointer(PtrUInt(pn) + 2))^ := Round(svt[1]);
    PSmallInt(Pointer(PtrUInt(pn) + 4))^ := Round(svt[2]);
end;""")

print(f"Completed {count} replacements so far. Continuing with remaining blocks...")

# ============================================================
# 36. RotateVector (line ~1535)
# ============================================================
replace_block(
"""procedure RotateVector(V: TPVec3D; M: TPMatrix3);  //is like reversed S version
{var VT: TVec3D;         //eax       edx
begin
    VT := V^;
    V[0] := VT[0] * M[0,0] + VT[1] * M[0,1] + VT[2] * M[0,2];
    V[1] := VT[0] * M[1,0] + VT[1] * M[1,1] + VT[2] * M[1,2];
    V[2] := VT[0] * M[2,0] + VT[1] * M[2,1] + VT[2] * M[2,2]; }
asm
    fld   qword [edx]
    fld   qword [edx + 24]
    fld   qword [edx + 48]
    fld   qword [eax]
    fmul  st(1), st(0)
    fmul  st(2), st(0)
    fmulp st(3), st(0)
    fld   qword [edx + 8]
    fld   qword [edx + 32]
    fld   qword [edx + 56]
    fld   qword [eax + 8]
    fmul  st(1), st(0)
    fmul  st(2), st(0)
    fmulp st(3), st(0)
    faddp st(3), st(0)
    faddp st(3), st(0)
    faddp st(3), st(0)
    fld   qword [edx + 16]
    fld   qword [edx + 40]
    fld   qword [edx + 64]
    fld   qword [eax + 16]
    fmul  st(1), st(0)
    fmul  st(2), st(0)
    fmulp st(3), st(0)
    faddp st(3), st(0)
    faddp st(3), st(0)
    faddp st(3), st(0)
    fstp  qword [eax + 16]
    fstp  qword [eax + 8]
    fstp  qword [eax]
end;""",
"""procedure RotateVector(V: TPVec3D; M: TPMatrix3);
var VT: TVec3D;
begin
    VT := V^;
    V[0] := VT[0] * M[0,0] + VT[1] * M[0,1] + VT[2] * M[0,2];
    V[1] := VT[0] * M[1,0] + VT[1] * M[1,1] + VT[2] * M[1,2];
    V[2] := VT[0] * M[2,0] + VT[1] * M[2,1] + VT[2] * M[2,2];
end;""")

# ============================================================
# 37. RotateVectorReverse (line ~1575)
# ============================================================
replace_block(
"""procedure RotateVectorReverse(V: TPVec3D; M: TPMatrix3);
{var VT: TVec3D;                  //eax       edx
begin
    VT := V^;
    V[0] := VT[0] * M[0,0] + VT[1] * M[1,0] + VT[2] * M[2,0];
    V[1] := VT[0] * M[0,1] + VT[1] * M[1,1] + VT[2] * M[2,1];
    V[2] := VT[0] * M[0,2] + VT[1] * M[1,2] + VT[2] * M[2,2]; }
asm
    fld   qword [edx]
    fld   qword [edx + 8]
    fld   qword [edx + 16]
    fld   qword [eax]
    fmul  st(1), st(0)
    fmul  st(2), st(0)
    fmulp st(3), st(0)
    fld   qword [edx + 24]
    fld   qword [edx + 32]
    fld   qword [edx + 40]
    fld   qword [eax + 8]
    fmul  st(1), st(0)
    fmul  st(2), st(0)
    fmulp st(3), st(0)
    faddp st(3), st(0)
    faddp st(3), st(0)
    faddp st(3), st(0)
    fld   qword [edx + 48]
    fld   qword [edx + 56]
    fld   qword [edx + 64]
    fld   qword [eax + 16]
    fmul  st(1), st(0)
    fmul  st(2), st(0)
    fmulp st(3), st(0)
    faddp st(3), st(0)
    faddp st(3), st(0)
    faddp st(3), st(0)
    fstp  qword [eax + 16]
    fstp  qword [eax + 8]
    fstp  qword [eax]
end;""",
"""procedure RotateVectorReverse(V: TPVec3D; M: TPMatrix3);
var VT: TVec3D;
begin
    VT := V^;
    V[0] := VT[0] * M[0,0] + VT[1] * M[1,0] + VT[2] * M[2,0];
    V[1] := VT[0] * M[0,1] + VT[1] * M[1,1] + VT[2] * M[2,1];
    V[2] := VT[0] * M[0,2] + VT[1] * M[1,2] + VT[2] * M[2,2];
end;""")

# ============================================================
# 38. RotateSVector (line ~1624)
# ============================================================
replace_block(
"""procedure RotateSVector(V: TPSVec; M: TPMatrix3);
asm
    fld   qword [edx]
    fld   qword [edx + 8]
    fld   qword [edx + 16]
    fld   dword [eax]
    fmul  st(1), st(0)
    fmul  st(2), st(0)
    fmulp st(3), st(0)
    fld   qword [edx + 24]
    fld   qword [edx + 32]
    fld   qword [edx + 40]
    fld   dword [eax + 4]
    fmul  st(1), st(0)
    fmul  st(2), st(0)
    fmulp st(3), st(0)
    faddp st(3), st(0)
    faddp st(3), st(0)
    faddp st(3), st(0)
    fld   qword [edx + 48]
    fld   qword [edx + 56]
    fld   qword [edx + 64]
    fld   dword [eax + 8]
    fmul  st(1), st(0)
    fmul  st(2), st(0)
    fmulp st(3), st(0)
    faddp st(3), st(0)
    faddp st(3), st(0)
    faddp st(3), st(0)
    fstp  dword [eax + 8]
    fstp  dword [eax + 4]
    fstp  dword [eax]
end;""",
"""procedure RotateSVector(V: TPSVec; M: TPMatrix3);
var VT: TSVec;
begin
    VT := V^;
    V[0] := VT[0] * M[0,0] + VT[1] * M[1,0] + VT[2] * M[2,0];
    V[1] := VT[0] * M[0,1] + VT[1] * M[1,1] + VT[2] * M[2,1];
    V[2] := VT[0] * M[0,2] + VT[1] * M[1,2] + VT[2] * M[2,2];
end;""")

# ============================================================
# 39. RotateSVectorReverse (line ~1658)
# ============================================================
replace_block(
"""procedure RotateSVectorReverse(V: TPSVec; M: TPMatrix3);
asm
    fld   qword [edx]
    fld   qword [edx + 24]
    fld   qword [edx + 48]
    fld   dword [eax]
    fmul  st(1), st(0)
    fmul  st(2), st(0)
    fmulp st(3), st(0)
    fld   qword [edx + 8]
    fld   qword [edx + 32]
    fld   qword [edx + 56]
    fld   dword [eax + 4]
    fmul  st(1), st(0)
    fmul  st(2), st(0)
    fmulp st(3), st(0)
    faddp st(3), st(0)
    faddp st(3), st(0)
    faddp st(3), st(0)
    fld   qword [edx + 16]
    fld   qword [edx + 40]
    fld   qword [edx + 64]
    fld   dword [eax + 8]
    fmul  st(1), st(0)
    fmul  st(2), st(0)
    fmulp st(3), st(0)
    faddp st(3), st(0)
    faddp st(3), st(0)
    faddp st(3), st(0)
    fstp  dword [eax + 8]
    fstp  dword [eax + 4]
    fstp  dword [eax]
end;""",
"""procedure RotateSVectorReverse(V: TPSVec; M: TPMatrix3);
var VT: TSVec;
begin
    VT := V^;
    V[0] := VT[0] * M[0,0] + VT[1] * M[0,1] + VT[2] * M[0,2];
    V[1] := VT[0] * M[1,0] + VT[1] * M[1,1] + VT[2] * M[1,2];
    V[2] := VT[0] * M[2,0] + VT[1] * M[2,1] + VT[2] * M[2,2];
end;""")

# We need to continue with the remaining blocks. Due to script size, let me handle
# all remaining ones in this same script.

# Save progress to the file now - we'll continue in the same script
print(f"Total replacements so far: {count}")

# Write interim file
with open(r'D:\MyProjects\Pascal\mb3d\Math3D.pas', 'w') as f:
    f.write(content)

print(f"File written with {count} replacements applied.")
