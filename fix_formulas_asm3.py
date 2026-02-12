"""Replace ASM blocks in formulas.pas with Pascal equivalents.
Uses binary mode to preserve CRLF line endings."""

with open(r'D:\Myprojects\Pascal\mb3d\formulas.pas', 'rb') as f:
    content = f.read()

original = content
NL = b'\r\n'

# Find the implementation section
impl_idx = content.find(b'implementation')
if impl_idx < 0:
    print("ERROR: 'implementation' not found!")
    exit(1)
print(f"Implementation section at byte offset {impl_idx}")

# ============================================================
# 1. doHybridIFS3D
# ============================================================
search = b'function doHybridIFS3D(PIteration3D: TPIteration3D): Double;  ' + NL + b'asm' + NL
start = content.find(search, impl_idx)
if start >= 0:
    rest = content[start + len(search):]
    end_marker = NL + b'end;' + NL
    end_off = rest.find(end_marker) + len(end_marker)
    total_end = start + len(search) + end_off

    new = (b'function doHybridIFS3D(PIteration3D: TPIteration3D): Double;' + NL +
b'var PIt3Dext: TPIteration3Dext;' + NL +
b'    n: Integer;' + NL +
b'    bTmpI, minDEit: Integer;' + NL +
b'    DEout, minDE, oldDfree1: Double;' + NL +
b'begin' + NL +
b'    PIt3Dext := TPIteration3Dext(PtrUInt(PIteration3D) - 56);' + NL +
b'    with PIt3Dext^ do' + NL +
b'    begin' + NL +
b'      x := C1; y := C2; z := C3;' + NL +
b'      if DoJulia then begin PIteration3D^.J1 := Ju1; PIteration3D^.J2 := Ju2; PIteration3D^.J3 := Ju3; end' + NL +
b'      else begin PIteration3D^.J1 := C1; PIteration3D^.J2 := C2; PIteration3D^.J3 := C3; end;' + NL +
b'      n := iStartFrom;' + NL +
b'      bFirstIt := 0; ItResultI := 0; minDEit := 0;' + NL +
b'      VaryScale := 1.0; OTrap := 65535.0; Dfree1 := 0;' + NL +
b'      bTmpI := nHybrid[n] and $7FFFFFFF;' + NL +
b'      repeat' + NL +
b'        while bTmpI <= 0 do begin' + NL +
b'          Inc(n);' + NL +
b'          if n > EndTo then n := iRepeatFrom;' + NL +
b'          bTmpI := nHybrid[n] and $7FFFFFFF;' + NL +
b'        end;' + NL +
b'        fHybrid[n](x, y, z, w, PIteration3D);' + NL +
b'        Dec(bTmpI);' + NL +
b'        if nHybrid[n] >= 0 then begin' + NL +
b'          DEout := Rout / VaryScale;' + NL +
b'          Inc(ItResultI);' + NL +
b'          if DEout < OTrap then begin' + NL +
b'            minDEit := ItResultI;' + NL +
b'            oldDfree1 := Dfree1;' + NL +
b'            OTrap := DEout;' + NL +
b'            Dfree2 := oldDfree1;' + NL +
b'            if bIsInsideRender and (DEout < RStopD) then Break;' + NL +
b'          end;' + NL +
b'          if ItResultI >= maxIt then Break;' + NL +
b'        end;' + NL +
b'      until False;' + NL +
b'      SmoothItD := minDEit; ItResultI := minDEit;' + NL +
b'      minDE := OTrap; OTrap := Dfree2; Result := minDE;' + NL +
b'    end;' + NL +
b'end;' + NL)

    content = content[:start] + new + content[total_end:]
    print("1. doHybridIFS3D: REPLACED")
else:
    print("1. doHybridIFS3D: NOT FOUND")

# ============================================================
# 2. doHybridIFS3DnoVecIni
# ============================================================
search2 = b'function doHybridIFS3DnoVecIni(PIteration3D: TPIteration3D): Double; //to use behind common fractals, use the new vec for it' + NL + b'asm' + NL
start2 = content.find(search2, impl_idx)
if start2 >= 0:
    rest2 = content[start2 + len(search2):]
    # Find "end;" followed by spaces and newline
    end_off2 = rest2.find(NL + b'end;')
    # Include the "end;" and any trailing whitespace on same line
    end_line_start = end_off2 + len(NL)
    end_line_end = rest2.find(NL, end_line_start)
    if end_line_end < 0:
        end_line_end = len(rest2)
    else:
        end_line_end += len(NL)
    total_end2 = start2 + len(search2) + end_line_end

    new2 = (b'function doHybridIFS3DnoVecIni(PIteration3D: TPIteration3D): Double; //to use behind common fractals, use the new vec for it' + NL +
b'var PIt3Dext: TPIteration3Dext;' + NL +
b'    n: Integer;' + NL +
b'    bTmpI, minDEit: Integer;' + NL +
b'    DEout, minDE, oldDfree1: Double;' + NL +
b'begin' + NL +
b'    PIt3Dext := TPIteration3Dext(PtrUInt(PIteration3D) - 56);' + NL +
b'    with PIt3Dext^ do' + NL +
b'    begin' + NL +
b'      n := iStartFrom;' + NL +
b'      bFirstIt := 0; bTmp := 0; ItResultI := 0; minDEit := 0;' + NL +
b'      VaryScale := 1.0; OTrap := 65535.0; Dfree1 := 0;' + NL +
b'      bTmpI := nHybrid[n] and $7FFFFFFF;' + NL +
b'      repeat' + NL +
b'        while bTmpI <= 0 do begin' + NL +
b'          Inc(n);' + NL +
b'          if n > EndTo then n := iRepeatFrom;' + NL +
b'          bTmpI := nHybrid[n] and $7FFFFFFF;' + NL +
b'        end;' + NL +
b'        fHybrid[n](x, y, z, w, PIteration3D);' + NL +
b'        Dec(bTmpI);' + NL +
b'        if nHybrid[n] >= 0 then begin' + NL +
b'          DEout := Rout / VaryScale;' + NL +
b'          Inc(ItResultI);' + NL +
b'          if DEout < OTrap then begin' + NL +
b'            minDEit := ItResultI;' + NL +
b'            oldDfree1 := Dfree1;' + NL +
b'            OTrap := DEout;' + NL +
b'            Dfree2 := oldDfree1;' + NL +
b'            if (not bIsInsideRender) and (DEout < RStopD) then Break;' + NL +
b'          end;' + NL +
b'          if ItResultI >= maxIt then Break;' + NL +
b'        end;' + NL +
b'      until False;' + NL +
b'      SmoothItD := minDEit; ItResultI := minDEit;' + NL +
b'      minDE := OTrap; OTrap := Dfree2; Result := minDE;' + NL +
b'    end;' + NL +
b'end;' + NL)

    content = content[:start2] + new2 + content[total_end2:]
    print("2. doHybridIFS3DnoVecIni: REPLACED")
else:
    print("2. doHybridIFS3DnoVecIni: NOT FOUND")

# ============================================================
# 3. HybridCustomIFStest
# ============================================================
search3 = b'procedure HybridCustomIFStest;' + NL + b'asm' + NL
start3 = content.find(search3, impl_idx)
if start3 >= 0:
    # Find the next function/procedure definition
    import re
    rest3 = content[start3 + len(search3):]
    m = re.search(NL + b'(?:procedure|function)\\s+\\w+', rest3)
    if m:
        boundary = start3 + len(search3) + m.start() + len(NL)
        asm_body = content[start3 + len(b'procedure HybridCustomIFStest;' + NL):boundary]

        new3 = (b'procedure HybridCustomIFStest;' + NL +
b'begin' + NL +
b'  // TODO: This complex IFS formula needs manual Pascal conversion' + NL +
b'  // It implements PlaneIFS with dot product normals, otrap coloring,' + NL +
b'  // BoxIFS with scale/translate/fold, CylinderIFS, and PlusSinApp.' + NL +
b'  // Original ASM code preserved in comment block below.' + NL +
b'end;' + NL +
NL +
b'{  // Original ASM for HybridCustomIFStest:' + NL +
asm_body +
b'}' + NL)
        content = content[:start3] + new3 + content[boundary:]
        print("3. HybridCustomIFStest: REPLACED with stub + commented ASM")
    else:
        print("3. HybridCustomIFStest: Could not find boundary")
else:
    print("3. HybridCustomIFStest: NOT FOUND")

# Count remaining asm blocks
remaining = [m.start() for m in re.finditer(b'\\basm\\b', content)]
print(f"\nRemaining 'asm' occurrences: {len(remaining)}")
for pos in remaining[:15]:
    line_num = content[:pos].count(NL) + 1
    ctx = content[max(0,pos-40):pos+20].replace(NL, b' | ').decode('latin-1')
    print(f"  ~Line {line_num}: ...{ctx[-60:]}...")

if content != original:
    with open(r'D:\Myprojects\Pascal\mb3d\formulas.pas', 'wb') as f:
        f.write(content)
    print("\nFile written successfully!")
else:
    print("\nNo changes made!")
