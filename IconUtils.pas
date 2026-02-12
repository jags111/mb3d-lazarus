unit IconUtils;
{$IFDEF FPC}{$MODE Delphi}{$H+}{$ENDIF}

interface

uses
  Classes, SysUtils, Graphics, ImgList, Controls;

procedure LoadIconsToImageList(const BasePath: string; ImageList: TImageList; const Names: array of string);

implementation

uses
  FPImage, FPReadPNG;

procedure LoadIconsToImageList(const BasePath: string; ImageList: TImageList; const Names: array of string);
var
  i: Integer;
  bmp: TBitmap;
  pathPng, pathBmp: string;
begin
  if ImageList = nil then Exit;
  ImageList.Clear;
  for i := 0 to High(Names) do
  begin
    pathPng := IncludeTrailingPathDelimiter(BasePath) + Names[i] + '.png';
    pathBmp := IncludeTrailingPathDelimiter(BasePath) + Names[i] + '.bmp';
    if FileExists(pathBmp) then
    begin
      bmp := TBitmap.Create;
      try
        bmp.LoadFromFile(pathBmp);
        ImageList.AddMasked(bmp, clFuchsia);
      finally
        bmp.Free;
      end;
    end
    else if FileExists(pathPng) then
    begin
      bmp := TBitmap.Create;
      try
        bmp.LoadFromFile(pathPng);
        ImageList.Add(bmp, nil);
      finally
        bmp.Free;
      end;
    end
    else
      ImageList.Add(nil, nil);
  end;
end;

end.
