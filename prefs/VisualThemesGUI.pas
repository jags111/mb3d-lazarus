unit VisualThemesGUI;
{$IFDEF FPC}{$MODE Delphi}{$H+}{$ENDIF}


interface

uses
  Windows, Messages, SysUtils, Classes, Graphics, Controls, Forms,
  Dialogs, StdCtrls;

type
  TVisualThemesFrm = class(TForm)
    SaveAndExitBtn: TButton;
    StylesCmb: TComboBox;
    Label1: TLabel;
    DefaultThemeBtn: TButton;
    ThemesOffBtn: TButton;
    procedure SaveAndExitBtnClick(Sender: TObject);
    procedure FormShow(Sender: TObject);
    procedure DefaultThemeBtnClick(Sender: TObject);
    procedure StylesCmbChange(Sender: TObject);
    procedure ThemesOffBtnClick(Sender: TObject);
  private
    { Private-Deklarationen }
  public
    { Public-Deklarationen }
  end;

var
  VisualThemesFrm: TVisualThemesFrm;

implementation

{$IFDEF FPC}{$R *.lfm}{$ELSE}{$R *.dfm}{$ENDIF}

uses
  FileHandling
  {$IFNDEF FPC}, Themes{$ENDIF};

procedure TVisualThemesFrm.SaveAndExitBtnClick(Sender: TObject);
begin
  SaveIni(True);
  LoadIni;
  Visible := False;
end;

procedure TVisualThemesFrm.StylesCmbChange(Sender: TObject);
begin
  {$IFNDEF FPC}
  try
    TStyleManager.TrySetStyle(StylesCmb.Items[StylesCmb.ItemIndex]);
  except
    on E: Exception do begin
      if Pos('Focus', E.Message) < 1 then
        raise;
    end;
  end;
  {$ENDIF}
end;

procedure TVisualThemesFrm.ThemesOffBtnClick(Sender: TObject);
begin
  {$IFNDEF FPC}
  StylesCmb.ItemIndex := StylesCmb.Items.IndexOf('Windows');
  StylesCmbChange(Sender);
  {$ENDIF}
end;

procedure TVisualThemesFrm.DefaultThemeBtnClick(Sender: TObject);
begin
  {$IFNDEF FPC}
  StylesCmb.ItemIndex := StylesCmb.Items.IndexOf('Glossy');
  StylesCmbChange(Sender);
  {$ENDIF}
end;

procedure TVisualThemesFrm.FormShow(Sender: TObject);
{$IFNDEF FPC}
var
  s: String;
{$ENDIF}
begin
  {$IFNDEF FPC}
  StylesCmb.Items.BeginUpdate;
  try
    StylesCmb.Items.Clear;
    for s in TStyleManager.StyleNames do
      StylesCmb.Items.Add(s);
    StylesCmb.Sorted := True;
    StylesCmb.ItemIndex := StylesCmb.Items.IndexOf(TStyleManager.ActiveStyle.Name);
  finally
    StylesCmb.Items.EndUpdate;
  end;
  {$ELSE}
  StylesCmb.Items.Clear;
  StylesCmb.ItemIndex := -1;
  {$ENDIF}
end;

end.
