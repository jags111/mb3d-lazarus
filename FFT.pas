unit FFT;
{$IFDEF FPC}{$MODE Delphi}{$H+}{$ENDIF}


interface

uses TypeDefinitions;

var
  FFTlength: Integer = 0;
  pFFTcos, pFFTsin, pFFTreal, pFFTimag, pFFTresult: array of Double;
  pFFTbitrev: array of Cardinal;
  FFTMap: TLightMap;

implementation

uses MB3DMaps, DivUtils;

procedure fill0bytes(const p: Pointer; const anz: Integer; const useSSE: Boolean);
begin
    if (p = nil) or (anz <= 0) then Exit;
    FillChar(p^, anz, 0);
end;

function fftlaenge(const xx: Integer): Integer;
begin
  Result := 1;
  while Result < xx do Result := Result shl 1;
end;

function fftzlaenge(const anfang, ende: Integer): Integer;
var
  xx: Integer;
begin
  xx := ende - anfang + 1;
  if xx < 1 then xx := 1;
  Result := 1;
  while Result < xx do Result := Result shl 1;
end;

procedure FFTini(Bleng: Integer);
var
  x, fp1, adrbrev, adrnorm, l, Flength: Integer;
  wif: Double;
begin
    Flength := fftlaenge(Bleng);
    if Flength <> FFTlength then
    begin
      fp1 := Flength + 1;
      if Length(pFFTbitrev) < fp1 then
      begin
        SetLength(pFFTcos, fp1);
        SetLength(pFFTsin, fp1);
        SetLength(pFFTreal, fp1);
        SetLength(pFFTimag, fp1);
        SetLength(pFFTresult, fp1);
        SetLength(pFFTbitrev, fp1);
      end;
      FFTlength := Flength;
    end;
    wif := 2 * Pi / FFTlength;
    for x := 0 to FFTlength do
    begin
      pFFTsin[x] := -Sin(wif * x);
      pFFTcos[x] := Cos(wif * x);
    end;
    pFFTbitrev[0] := 0;
    adrbrev := 0;
    for adrnorm := 1 to FFTlength - 1 do
    begin
      l := FFTlength div 2;
      while adrbrev + l > FFTlength - 1 do
        l := l shr 1;
      adrbrev := adrbrev mod l + l;
      if adrbrev >= adrnorm then
      begin
        pFFTbitrev[adrnorm] := adrbrev;
        pFFTbitrev[adrbrev] := adrnorm;
      end;
    end;
end;

procedure loeschfftr;
begin
  Fill0Bytes(@pFFTreal[0], (FFTlength + 1) shl 3, SupportSSE);
end;

procedure loeschffti;
begin
  Fill0Bytes(@pFFTimag[0], (FFTlength + 1) shl 3, SupportSSE);
end;

procedure verdopplefftzeile;
var
  x: Integer;
  pdr1, pdr2, pdi1, pdi2: PDouble;
begin
  pdr1 := @pfftreal[1];
  pdr2 := pdouble(Cardinal(pdr1) + (FFTlength - 2) * 8);
  pdi1 := @pfftimag[1];
  pdi2 := pdouble(Cardinal(pdi1) + (FFTlength - 2) * 8);
  for x := 1 to FFTlength div 2 do
  begin
    pdr2^ := pdr1^;
    pdi2^ := -pdi1^;
    Inc(pdr1);
    Dec(pdr2);
    Inc(pdi1);
    Dec(pdi2);
  end;
end;

procedure doFFT(const d: Double);
var
  pe1, pe2, pe3, pe4: PDouble;
  tabnr, l, fl2, fl3, i, j, m, ischritt: Integer;
  tmpreal, tmpimag, wichreal, wichimag: Double;
begin
  fl2 := FFTlength shr 1;
  fl3 := fl2;
  l := 1; 
  while l <= fl2 do
  begin
      ischritt := l shl 1;
      tabnr := 0;
      for m := 0 to l - 1 do
      begin
        i := m;
        wichreal := pFFTcos[tabnr];
        wichimag := pFFTsin[tabnr] * d;
        repeat
          j := i + l;
          pe1 := @pFFTreal[j];
          pe2 := @pFFTimag[j];
          tmpreal := wichreal * pe1^ - wichimag * pe2^;
          tmpimag := wichreal * pe2^ + wichimag * pe1^;
          pe3 := @pFFTreal[i];
          pe4 := @pFFTimag[i];
          pe1^ := pe3^ - tmpreal;
          pe2^ := pe4^ - tmpimag;
          pe3^ := pe3^ + tmpreal;
          pe4^ := pe4^ + tmpimag;
          inc(i, ischritt);
        until i >= FFTlength;
        Inc(tabnr, fl3);
      end;
      l := ischritt;
      fl3 := fl3 shr 1;
    end;
end;

{procedure calccFFTrow_inv(row: Integer; vertical: Boolean);
var
  pd1, pd2: PDouble;
  x, c: Integer;
  fftl1d: Double;
  ps: PSingle;
  pcBitrev: PCardinal;
begin
  if fftlength > 0 then
  begin
    fftl1d := 1 / FFTlength;
    verdopplefftzeile;       // real gespiegelt nach oben, imag inv gespiegelt nach oben
    pd1 := @pFFTresult[0];
    pd2 := @pFFTreal[0];
    for x := 0 to FFTlength - 1 do
    begin
      pd1^ := pd2^ * fftl1d;
      Inc(pd1);
      Inc(pd2);
    end;
    pd2 := @pFFTreal[0];
    pcBitrev := @pFFTbitrev[0];
    for x := 0 to FFTlength - 1 do    // pfftreal:=bitrev[pfftergebnis]
    begin
      pd2^ := pFFTresult[pcBitrev^];
      inc(pd2);
      inc(pcBitrev);
    end;
    pd1 := @pFFTresult[0];
    pd2 := @pFFTimag[0];
    for x := 0 to FFTlength - 1 do
    begin
      pd1^ := pd2^ * FFTl1d;
      Inc(pd1);
      Inc(pd2);
    end;
    pd2 := @pFFTimag[0];
    pcBitrev := @pFFTbitrev[0];
    for x := 0 to FFTlength - 1 do
    begin
      pd2^ := pFFTresult[pcBitrev^];
      Inc(pd2);
      Inc(pcBitrev);
    end;
    doFFT(-1.0);
    with FFTMap do
    begin
      if (LMWidth <> FFTlength) or (LMHeight <> FFTlength) then
      begin //new Map
        LMWidth := FFTlength;
        LMHeight := FFTlength;
        SetLength(LMa, LMWidth * LMHeight);
      end;
      if not vertical then
      begin
        ps := @LMa[row * LMWidth];
        for x := 0 to FFTlength - 1 do
        begin
          ps^ := pFFTreal[x];
          Inc(ps);
        end;
      end
      else
      begin
        ps := @LMa[row];
        for x := 0 to FFTlength - 1 do
        begin
          ps^ := pFFTreal[x];
          Inc(ps, LMWidth);
        end;
      end;
    end;
  end;
end;   }

 //  MakeNoiseMap(var Map: TLightMap; size, seed: Integer; FalloffX, FalloffY: Single);

{procedure ddFFTtoMap(var Map: TLightMap);
var ps1, ps2: PSingle;
    x, y, z, xp, h1, wid, wid2: Integer;
    pcBitrev, pc: pcardinal;
begin
    if (Map.LMWidth <> FFTMap.LMWidth + 3) or (Map.LMHeight <> FFTMap.LMHeight + 3) then
    begin
      Map.LMWidth := FFTMap.LMWidth + 3;
      Map.LMHeight := FFTMap.LMHeight + 3;
      SetLength(Map.LMa, Map.LMWidth * Map.LMHeight);
    end;
    wid := FFTlength + 2;
    wid2 := wid div 2;
    for x := 0 to FFTMap.LMWidth - 1 do with FFTMap do
    begin
      ps1 := @LMa[x];
      ps2 := PSingle(Integer(ps1) + wid * 2);
      pcBitrev := @pFFTbitrev[0];
      for y := 1 to h1 do
      begin
        pFFTreal[pcBitrev^] := ps1^;
        pFFTimag[pcBitrev^] := ps2^;
        Inc(ps1, LMWidth);
        Inc(ps2, LMWidth);
        Inc(pcBitrev);
      end;
      doFFT(-1.0);
      ps1 := @Map.LMa[x];
      ps2 := PSingle(Cardinal(ps1) + wid * 2);
      for y := 0 to FFTMap.LMHeight - 1 do
      begin
        ps1^ := pFFTreal[xp];
        ps2^ := pFFTimag[xp];
        inc(ps1, Map.LMWidth);
        inc(ps2, Map.LMWidth);
        inc(xp);
      end;
    end;
    ps1 := @p[z][0];
    ps2 := psingle(Cardinal(ps1) + wid * 2);
    for y := 0 to pred(height) do
    begin
      loeschfftr;
      loeschffti;
      for x := 0 to breite2 - 1 do
      begin
        pFFTreal[x] := ps1^;
        pFFTimag[x] := ps2^;
        inc(ps1);
        inc(ps2);
      end;
      berechneFFTzeile_inv(result, z, horizontal, false, y, 0, pred(breite));
      inc(ps1, breite2);
      inc(ps2, breite2);
    end;
end;     }

Initialization

  FreeLightMap(@FFTMap);

end.
 
