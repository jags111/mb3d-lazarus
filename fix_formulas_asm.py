"""Replace ASM blocks in formulas.pas with Pascal equivalents."""

with open(r'D:\Myprojects\Pascal\mb3d\formulas.pas', 'r') as f:
    content = f.read()

original = content

# ============================================================
# 1. doHybridIFS3D - Core hybrid IFS iteration engine
# ============================================================
old_dh = 'function doHybridIFS3D(PIteration3D: TPIteration3D): Double;  \n'
if old_dh in content:
    idx = content.index(old_dh)
    # Find end of function (the asm block ends with "end;\n")
    rest = content[idx:]
    end_marker = '\nend;\n'
    end_idx = rest.index(end_marker) + len(end_marker)

    new_dh = '''function doHybridIFS3D(PIteration3D: TPIteration3D): Double;
var PIt3Dext: TPIteration3Dext;
    n, i: Integer;
    DEout, minDE, oldDfree1: Double;
    minDEit: Integer;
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
        PIteration3D.J1 := Ju1;
        PIteration3D.J2 := Ju2;
        PIteration3D.J3 := Ju3;
      end else begin
        PIteration3D.J1 := C1;
        PIteration3D.J2 := C2;
        PIteration3D.J3 := C3;
      end;

      n := iStartFrom;
      bFirstIt := 0;
      ItResultI := 0;
      bTmp := 0;
      minDEit := 0;
      VaryScale := 1.0;
      OTrap := 65535.0;
      Dfree1 := 0;
      i := nHybrid[n] and $7FFFFFFF;

      repeat
        // Find next formula with positive count
        while i <= 0 do
        begin
          Inc(n);
          if n > EndTo then
            n := iRepeatFrom;
          i := nHybrid[n] and $7FFFFFFF;
        end;

        // Call the hybrid formula function
        ThybridIteration2(fHybrid[n])(x, y, z, w, PIteration3D);
        Dec(i);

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
            if (bIsInsideRender) and (DEout < RStopD) then
              Break;
          end;

          if ItResultI >= maxIt then
            Break;
        end;
      until False;

      SmoothItD := minDEit;
      ItResultI := minDEit;
      Result := OTrap;
      // Swap OTrap and Dfree2 for coloring
      minDE := OTrap;
      OTrap := Dfree2;
      // Result is in FPU st(0) - return minDE
      Result := minDE;
    end;
end;
'''
    content = content[:idx] + new_dh + content[idx + end_idx:]
    print("1. doHybridIFS3D: REPLACED")
else:
    print("1. doHybridIFS3D: NOT FOUND")

# ============================================================
# 2. doHybridIFS3DnoVecIni - Same but without vector init
# ============================================================
old_dhn = 'function doHybridIFS3DnoVecIni(PIteration3D: TPIteration3D): Double; //to use behind common fractals, use the new vec for it\n'
if old_dhn in content:
    idx = content.index(old_dhn)
    rest = content[idx:]
    end_marker = '\nend;     \n'  # note trailing spaces
    if end_marker not in rest:
        end_marker = '\nend;\n'
    end_idx = rest.index(end_marker) + len(end_marker)

    new_dhn = '''function doHybridIFS3DnoVecIni(PIteration3D: TPIteration3D): Double; //to use behind common fractals, use the new vec for it
var PIt3Dext: TPIteration3Dext;
    n, i: Integer;
    DEout, minDE, oldDfree1: Double;
    minDEit: Integer;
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
      i := nHybrid[n] and $7FFFFFFF;

      repeat
        // Find next formula with positive count
        while i <= 0 do
        begin
          Inc(n);
          if n > EndTo then
            n := iRepeatFrom;
          i := nHybrid[n] and $7FFFFFFF;
        end;

        // Call the hybrid formula function
        ThybridIteration2(fHybrid[n])(x, y, z, w, PIteration3D);
        Dec(i);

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
            if (not bIsInsideRender) and (DEout < RStopD) then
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
    content = content[:idx] + new_dhn + content[idx + end_idx:]
    print("2. doHybridIFS3DnoVecIni: REPLACED")
else:
    print("2. doHybridIFS3DnoVecIni: NOT FOUND")

# ============================================================
# 3. HybridCustomIFStest - This is extremely complex
# It contains multiple IFS formula implementations (PlaneIFS, BoxIFS, etc.)
# These are different formula bodies selected by code structure
# The safest approach is to comment out the entire asm block
# and add a placeholder that raises an exception
# ============================================================

# First, let's check the end of HybridCustomIFStest
old_hcifs = 'procedure HybridCustomIFStest;\nasm\n'
if old_hcifs not in content:
    old_hcifs = 'procedure HybridCustomIFStest;\n asm\n'

if old_hcifs in content:
    idx = content.index(old_hcifs)
    # The procedure doesn't have a standard "end;" - it flows into different code
    # Let me find where it ends - look for the next procedure/function after it
    # Find the end of the asm block
    rest = content[idx + len(old_hcifs):]

    # The asm block for HybridCustomIFStest is complex - it contains multiple
    # IFS formulas as different code sections, all within one big asm block
    # Let me find the actual end. After the last asm section, there should be
    # "end;" followed by normal pascal code

    # Actually, looking at the structure more carefully:
    # The function has no "end;" - it's an asm function that returns via ret
    # But in Delphi asm, the function still needs "end;"

    # The function contains commented blocks {..} and active code
    # It seems to go from line 169 to somewhere around line 400+
    # Let me just search for "end;" that's at the right indentation

    # Looking at the file structure, the PlusSinApp code is also part of this function
    # The actual end of the function is after all the asm blocks

    print("3. HybridCustomIFStest: FOUND but too complex for automated replacement")
    print("   This function needs manual review - it contains multiple IFS formula implementations")
else:
    print("3. HybridCustomIFStest: NOT FOUND")

# ============================================================
# 4. PlusSinApp asm block (within HybridCustomIFStest)
# This is embedded inside the HybridCustomIFStest asm function
# It will be handled together with HybridCustomIFStest
# ============================================================

if content != original:
    with open(r'D:\Myprojects\Pascal\mb3d\formulas.pas', 'w') as f:
        f.write(content)
    print("\nFile written successfully!")
else:
    print("\nNo changes made!")
