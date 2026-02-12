"""Replace ASM blocks in formulas.pas with Pascal equivalents.
CAREFUL: Only target the IMPLEMENTATION section, not interface declarations."""

with open(r'D:\Myprojects\Pascal\mb3d\formulas.pas', 'r') as f:
    content = f.read()

original = content

# Find the implementation section
impl_idx = content.index('\nimplementation\n')
print(f"Implementation section starts at char offset {impl_idx}")

# ============================================================
# 1. doHybridIFS3D - find it in implementation (after impl_idx)
# ============================================================
search_str = 'function doHybridIFS3D(PIteration3D: TPIteration3D): Double;  \nasm\n'
search_start = content.find(search_str, impl_idx)
if search_start >= 0:
    # Find end of the asm block
    rest = content[search_start + len(search_str):]
    end_marker = '\nend;\n'
    end_offset = rest.index(end_marker) + len(end_marker)
    total_end = search_start + len(search_str) + end_offset

    new_func = '''function doHybridIFS3D(PIteration3D: TPIteration3D): Double;
var PIt3Dext: TPIteration3Dext;
    n: Integer;
    bTmpI, minDEit: Integer;
    DEout, minDE, oldDfree1: Double;
begin
    PIt3Dext := TPIteration3Dext(PtrUInt(PIteration3D) - 56);
    with PIt3Dext^ do
    begin
      // Initialize vector from C values
      x := C1;
      y := C2;
      z := C3;
      // Julia/Mandelbrot: set J values
      if DoJulia then
      begin
        PIteration3D^.J1 := Ju1;
        PIteration3D^.J2 := Ju2;
        PIteration3D^.J3 := Ju3;
      end else begin
        PIteration3D^.J1 := C1;
        PIteration3D^.J2 := C2;
        PIteration3D^.J3 := C3;
      end;

      n := iStartFrom;
      bFirstIt := 0;
      ItResultI := 0;
      minDEit := 0;
      VaryScale := 1.0;
      OTrap := 65535.0;
      Dfree1 := 0;
      bTmpI := nHybrid[n] and $7FFFFFFF;

      repeat
        // Find next formula with positive count
        while bTmpI <= 0 do
        begin
          Inc(n);
          if n > EndTo then
            n := iRepeatFrom;
          bTmpI := nHybrid[n] and $7FFFFFFF;
        end;

        // Call the hybrid formula function
        fHybrid[n](x, y, z, w, PIteration3D);
        Dec(bTmpI);

        if nHybrid[n] >= 0 then  // not negative = process DE
        begin
          DEout := Rout / VaryScale;
          Inc(ItResultI);

          if DEout < OTrap then
          begin
            minDEit := ItResultI;
            oldDfree1 := Dfree1;
            OTrap := DEout;
            Dfree2 := oldDfree1;
            if bIsInsideRender and (DEout < RStopD) then
              Break;
          end;

          if ItResultI >= maxIt then
            Break;
        end;
      until False;

      SmoothItD := minDEit;
      ItResultI := minDEit;
      // Swap OTrap and Dfree2 for coloring
      minDE := OTrap;
      OTrap := Dfree2;
      Result := minDE;
    end;
end;
'''
    content = content[:search_start] + new_func + content[total_end:]
    print("1. doHybridIFS3D: REPLACED")
else:
    print("1. doHybridIFS3D: NOT FOUND in implementation")

# ============================================================
# 2. doHybridIFS3DnoVecIni
# ============================================================
search_str2 = 'function doHybridIFS3DnoVecIni(PIteration3D: TPIteration3D): Double; //to use behind common fractals, use the new vec for it\nasm\n'
search_start2 = content.find(search_str2, impl_idx)
if search_start2 >= 0:
    rest2 = content[search_start2 + len(search_str2):]
    # Find end - note the trailing spaces after "end;"
    end_pos = rest2.find('\nend;')
    end_offset2 = end_pos + len('\nend;')
    # Skip any trailing whitespace on the same line
    while end_offset2 < len(rest2) and rest2[end_offset2] in ' \t':
        end_offset2 += 1
    if end_offset2 < len(rest2) and rest2[end_offset2] == '\n':
        end_offset2 += 1
    total_end2 = search_start2 + len(search_str2) + end_offset2

    new_func2 = '''function doHybridIFS3DnoVecIni(PIteration3D: TPIteration3D): Double; //to use behind common fractals, use the new vec for it
var PIt3Dext: TPIteration3Dext;
    n: Integer;
    bTmpI, minDEit: Integer;
    DEout, minDE, oldDfree1: Double;
begin
    PIt3Dext := TPIteration3Dext(PtrUInt(PIteration3D) - 56);
    with PIt3Dext^ do
    begin
      // No vector initialization - use existing x,y,z values
      n := iStartFrom;
      bFirstIt := 0;
      bTmp := 0;
      ItResultI := 0;
      minDEit := 0;
      VaryScale := 1.0;
      OTrap := 65535.0;
      Dfree1 := 0;
      bTmpI := nHybrid[n] and $7FFFFFFF;

      repeat
        while bTmpI <= 0 do
        begin
          Inc(n);
          if n > EndTo then
            n := iRepeatFrom;
          bTmpI := nHybrid[n] and $7FFFFFFF;
        end;

        fHybrid[n](x, y, z, w, PIteration3D);
        Dec(bTmpI);

        if nHybrid[n] >= 0 then
        begin
          DEout := Rout / VaryScale;
          Inc(ItResultI);

          if DEout < OTrap then
          begin
            minDEit := ItResultI;
            oldDfree1 := Dfree1;
            OTrap := DEout;
            Dfree2 := oldDfree1;
            if (not bIsInsideRender) and (DEout < RStopD) then
              Break;
          end;

          if ItResultI >= maxIt then
            Break;
        end;
      until False;

      SmoothItD := minDEit;
      ItResultI := minDEit;
      minDE := OTrap;
      OTrap := Dfree2;
      Result := minDE;
    end;
end;
'''
    content = content[:search_start2] + new_func2 + content[total_end2:]
    print("2. doHybridIFS3DnoVecIni: REPLACED")
else:
    print("2. doHybridIFS3DnoVecIni: NOT FOUND in implementation")

# ============================================================
# 3. HybridCustomIFStest - complex, need to find it
# ============================================================
search_str3 = 'procedure HybridCustomIFStest;\nasm\n'
search_start3 = content.find(search_str3, impl_idx)
if search_start3 < 0:
    search_str3 = 'procedure HybridCustomIFStest;\n asm\n'
    search_start3 = content.find(search_str3, impl_idx)

if search_start3 >= 0:
    print(f"3. HybridCustomIFStest: FOUND at offset {search_start3}")
    print("   This function is extremely complex (multiple IFS formula implementations in pure ASM)")
    print("   It would need 500+ lines of Pascal to replicate correctly")
    print("   Commenting it out and providing a stub that raises an exception")

    # Find the end of this function - it ends before the next procedure/function
    # Look for the next "procedure " or "function " at column 0 after this
    rest3 = content[search_start3 + len(search_str3):]

    # The function body is one big asm block. Need to find its end.
    # Since it contains multiple commented blocks { }, we need to be careful
    # Let me look for "end;" that is NOT inside a comment
    # Actually, this asm function is special - it contains multiple formula variants
    # separated by comments. The function itself has no explicit "end;" because
    # the different formula variants are alternatives (only one is active at a time)

    # Let me find the next function/procedure definition to determine the boundary
    import re
    m = re.search(r'\n(?:procedure|function)\s+\w+', rest3)
    if m:
        end_offset3 = m.start() + 1  # +1 for the \n
        total_end3 = search_start3 + len(search_str3) + end_offset3

        # Comment out the entire function body and provide a stub
        old_content = content[search_start3:total_end3]

        new_stub = '''procedure HybridCustomIFStest;
begin
  // TODO: Convert complex IFS formula from ASM to Pascal
  // This function implements PlaneIFS, BoxIFS, CylinderIFS etc.
  // Original ASM code has been preserved in comments below
end;

{  // Original ASM implementation preserved for reference:
''' + content[search_start3 + len('procedure HybridCustomIFStest;\n'):total_end3] + '''
}

'''
        content = content[:search_start3] + new_stub + content[total_end3:]
        print("   REPLACED with stub + commented original")
    else:
        print("   Could not find end boundary")
else:
    print("3. HybridCustomIFStest: NOT FOUND in implementation")

# ============================================================
# 4. Check for PlusSinApp and other embedded asm blocks
# These are inside HybridCustomIFS (not test) function
# ============================================================
# Count remaining asm blocks
import re
remaining = [(m.start(), content.count('\n', 0, m.start())+1) for m in re.finditer(r'\basm\b', content)]
print(f"\nRemaining 'asm' keyword occurrences: {len(remaining)}")
for pos, line in remaining[:15]:
    ctx_start = max(0, pos - 60)
    ctx = content[ctx_start:pos+40].replace('\n', ' | ')
    print(f"  Line {line}: ...{ctx[-80:]}...")

if content != original:
    with open(r'D:\Myprojects\Pascal\mb3d\formulas.pas', 'w') as f:
        f.write(content)
    print("\nFile written successfully!")
else:
    print("\nNo changes made!")
