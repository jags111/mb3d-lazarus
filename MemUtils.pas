///////////////////////////////////////////////////////////////////////////////////////////////
//
// MemUtils.pas
// --------------------------
// Changed:   2005-01-27
// Maintain:  Michael Vinther    |    mv@logicnetdk
//
// Assembler optimized routines requires minimum 486 processor
//
// Last change: ReplaceChar moved to StringUtils
//
unit MemUtils;
{$IFDEF FPC}{$MODE Delphi}{$H+}{$ENDIF}


interface

uses Monitor, SysUtils;

type
  TIntegerArray = array[0..32767] of Integer;
  PIntegerArray = ^TIntegerArray;
  TCardinalArray = array[0..32767] of Cardinal;
  PCardinalArray = ^TCardinalArray;

  Int64Split = packed record
                 Lo : Cardinal;
                 Hi : Integer;
               end;

  TAssignObject = class(TMonitorObject)
    public
      // All descendants of Assign and AssignTo should call inherited if
      // supplied with an unsupported object type
      procedure Assign(Other: TObject); virtual;
      procedure AssignTo(Other: TObject); virtual;
    end;

// Find byte in buffer, return position or -1 if not found
function FastLocateByte(const Where; Start, BSize: Integer; What: Word): Integer; pascal;
// Find 2 bytes in buffer, return position or -1 if not found
function FastLocate2Bytes(const Where; Start, BSize: Integer; What: Word): Integer; pascal;
// Find 4 bytes in buffer at DWord boundaries. Return position or -1 if not found  >>>> UNTESTED <<<<
function FastLocateDWord(var Where; BSize: Integer; What: LongInt): Integer; register;

// Fill dest with sizeof zeros
procedure ZeroMem(var Dest; SizeOf: integer ); register;
procedure FillDWord(var Dest; Count: Integer; Value: Cardinal); register;

// Reverse byte order
function GetSwap2(A: Word): Word; register;
function GetSwap4(A: Cardinal): Cardinal; register;
procedure Swap4(var A: Cardinal); register;

procedure SwapDWords(var A,B); register;

function AllocMem(Size: Cardinal): Pointer;
// Like FreeMem, but checks for nil and set to nil after freeing
procedure FreeAndNilData(var P);

implementation

procedure FreeAndNilData(var P);
var
  Ptr : Pointer;
begin
  if Assigned(Pointer(P)) then
  begin
    Ptr:=Pointer(P);
    Pointer(P):=nil;
    FreeMem(Ptr);
  end;
end;

function AllocMem(Size: Cardinal): Pointer;
begin
  GetMem(Result,Size);
  ZeroMem(Result^,Size);
end;

// Find byte in buffer, return position or -1 if not found
function FastLocateByte(const Where; Start, BSize: Integer; What: Word): Integer; pascal;
var
  P: PByte;
  I, Len: Integer;
  B: Byte;
begin
  Len := BSize - Start;
  if Len <= 0 then
    Exit(-1);
  P := PByte(@Where);
  Inc(P, Start);
  B := Byte(What);
  for I := 0 to Len - 1 do
  begin
    if P^ = B then
      Exit(Start + I);
    Inc(P);
  end;
  Result := -1;
end;

function FastLocate2Bytes(const where; start, bsize: integer; what: word):integer; pascal; far;
var
  P: PByte;
  I, MaxPos: Integer;
  B0, B1: Byte;
begin
  MaxPos := BSize - 2;
  if Start > MaxPos then
    Exit(-1);
  P := PByte(@Where);
  Inc(P, Start);
  B0 := Byte(What);
  B1 := Byte(What shr 8);
  for I := Start to MaxPos do
  begin
    if (P^ = B0) and ((P + 1)^ = B1) then
      Exit(I);
    Inc(P);
  end;
  Result := -1;
end;

function FastLocateDWord(var Where; BSize: Integer; What: LongInt): Integer; register;
var
  P: PLongInt;
  I: Integer;
begin
  if BSize <= 0 then
    Exit(-1);
  P := PLongInt(@Where);
  for I := 0 to BSize - 1 do
  begin
    if P^ = What then
      Exit(I);
    Inc(P);
  end;
  Result := -1;
end;

procedure ZeroMem(var dest; sizeof: integer); register;
begin
  if SizeOf <= 0 then
    Exit;
  FillChar(Dest, SizeOf, 0);
end;

// Like FillChar, just with DWords
procedure FillDWord(var Dest; Count: Integer; Value: Cardinal); register;
var
  P: PCardinal;
  I: Integer;
begin
  if Count <= 0 then
    Exit;
  P := PCardinal(@Dest);
  for I := 0 to Count - 1 do
  begin
    P^ := Value;
    Inc(P);
  end;
end;

// Like standard fillchar
procedure FastFillChar(var dest; sizeof: integer; fill: byte); register;
begin
  if SizeOf <= 0 then
    Exit;
  FillChar(Dest, SizeOf, Fill);
end;

function GetSwap2(A: Word): Word; register;
begin
  Result := (A shr 8) or (A shl 8);
end;

// Reverse byte order
procedure Swap4(var A: Cardinal); register;
begin
  A := ((A and $000000FF) shl 24) or
       ((A and $0000FF00) shl 8)  or
       ((A and $00FF0000) shr 8)  or
       ((A and $FF000000) shr 24);
end;

function GetSwap4(A: Cardinal): Cardinal; register;
begin
  Result := ((A and $000000FF) shl 24) or
            ((A and $0000FF00) shl 8)  or
            ((A and $00FF0000) shr 8)  or
            ((A and $FF000000) shr 24);
end;

procedure SwapDWords(var A, B); register;
var
  T: Cardinal;
begin
  T := PCardinal(@A)^;
  PCardinal(@A)^ := PCardinal(@B)^;
  PCardinal(@B)^ := T;
end;

//==============================================================================================================================
// TAssignObject
//==============================================================================================================================
procedure TAssignObject.Assign(Other: TObject);
begin
  if Other is TAssignObject then TAssignObject(Other).AssignTo(Self)
  else raise Exception.Create('Cannot assign '+Other.ClassName+' to '+ClassName);
end;

procedure TAssignObject.AssignTo(Other: TObject);
begin
  if Other is TAssignObject then TAssignObject(Other).Assign(Self)
  else raise Exception.Create('Cannot assign '+ClassName+' to '+Other.ClassName);
end;

end.

