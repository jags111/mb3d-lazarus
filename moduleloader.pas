unit moduleloader;
{$IFDEF FPC}{$MODE Delphi}{$H+}{$ENDIF}

interface

{$IFDEF MSWINDOWS}
uses Windows;
{$ENDIF}

type
{$IFDEF MSWINDOWS}
  TModuleHandle = HMODULE;
{$ELSE}
  TModuleHandle = Pointer;
{$ENDIF}

procedure LoadModule(var Handle: TModuleHandle; const Name: PChar);
procedure UnloadModule(var Handle: TModuleHandle);
function GetModuleSymbol(Handle: TModuleHandle; const ProcName: PChar): Pointer;

implementation

procedure LoadModule(var Handle: TModuleHandle; const Name: PChar);
begin
{$IFDEF MSWINDOWS}
  Handle := LoadLibrary(Name);
{$ELSE}
  Handle := nil;
{$ENDIF}
end;

procedure UnloadModule(var Handle: TModuleHandle);
begin
{$IFDEF MSWINDOWS}
  if Handle <> 0 then
    FreeLibrary(Handle);
  Handle := 0;
{$ELSE}
  Handle := nil;
{$ENDIF}
end;

function GetModuleSymbol(Handle: TModuleHandle; const ProcName: PChar): Pointer;
begin
{$IFDEF MSWINDOWS}
  if Handle <> 0 then
    Result := GetProcAddress(Handle, ProcName)
  else
    Result := nil;
{$ELSE}
  Result := nil;
{$ENDIF}
end;

end.
