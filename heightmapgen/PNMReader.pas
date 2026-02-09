(*
  HeightMapGenerator for MB3D
  Copyright (C) 2016-2019 Andreas Maschke

  This is free software; you can redistribute it and/or modify it under the terms of the GNU Lesser
  General Public License as published by the Free Software Foundation; either version 2.1 of the
  License, or (at your option) any later version.

  This software is distributed in the hope that it will be useful, but WITHOUT ANY WARRANTY; without
  even the implied warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the GNU
  Lesser General Public License for more details.
  You should have received a copy of the GNU Lesser General Public License along with this software;
  if not, write to the Free Software Foundation, Inc., 51 Franklin St, Fifth Floor, Boston, MA
  02110-1301 USA, or see the FSF site: http://www.fsf.org.
*)
unit PNMReader;
{$IFDEF FPC}{$MODE Delphi}{$H+}{$ENDIF}


interface

uses
  SysUtils, Classes;

type
  TPGM16Reader = class
  private
    FBuffer: PWord;
    FWidth, FHeight: Integer;
  public
    constructor Create;
    destructor Destroy; override;
    procedure LoadFromFile( const Filename: String);
    property Width: Integer read FWidth;
    property Height: Integer read FHeight;
    property Buffer: PWord read FBuffer;
  end;

implementation

constructor TPGM16Reader.Create;
begin
  inherited;
  FBuffer := nil;
end;

destructor TPGM16Reader.Destroy;
begin
  if FBuffer <> nil then
    FreeMem( FBuffer );
end;

procedure TPGM16Reader.LoadFromFile( const Filename: String);
var
  SL: TStringList;
  TextData: String;
  MaxValue: Integer;
  I: Integer;
  CurrPGMBuffer: PWord;
  Token: String;
  Idx, Len: Integer;

  function NextToken: String;
  var
    Start: Integer;
  begin
    Result := '';
    while Idx <= Len do
    begin
      if TextData[Idx] <= ' ' then
      begin
        Inc(Idx);
        Continue;
      end;
      if TextData[Idx] = '#' then
      begin
        while (Idx <= Len) and (TextData[Idx] <> #10) do Inc(Idx);
        Continue;
      end;
      Start := Idx;
      while (Idx <= Len) and (TextData[Idx] > ' ') and (TextData[Idx] <> '#') do
        Inc(Idx);
      Result := Copy(TextData, Start, Idx - Start);
      Exit;
    end;
  end;
begin
  SL := TStringList.Create;
  try
    SL.LoadFromFile(Filename);
    TextData := SL.Text;
  finally
    SL.Free;
  end;

  Len := Length(TextData);
  Idx := 1;

  Token := NextToken;
  if Token <> 'P2' then
    raise Exception.Create('Unexpected Header <' + Token + '>');

  Token := NextToken;
  if Token = '' then raise Exception.Create('Missing width');
  FWidth := StrToInt(Token);

  Token := NextToken;
  if Token = '' then raise Exception.Create('Missing height');
  FHeight := StrToInt(Token);

  if (FWidth < 1) or (FHeight < 1) then
    raise Exception.Create('Invalid Size');

  Token := NextToken;
  if Token = '' then raise Exception.Create('Missing depth');
  MaxValue := StrToInt(Token);
  if MaxValue < 1 then
    raise Exception.Create('Invalid Depth <' + IntToStr(MaxValue) + '>');

  if FBuffer <> nil then
    FreeMem(FBuffer);
  GetMem(FBuffer, FWidth * FHeight * SizeOf(Word));

  CurrPGMBuffer := FBuffer;
  for I := 0 to (FWidth * FHeight) - 1 do
  begin
    Token := NextToken;
    if Token = '' then
      raise Exception.Create('Unexpected end of data');
    CurrPGMBuffer^ := Word(StrToInt(Token));
    CurrPGMBuffer := PWord(PtrUInt(CurrPGMBuffer) + SizeOf(Word));
  end;
end;

end.
