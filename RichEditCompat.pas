unit RichEditCompat;
{$IFDEF FPC}{$MODE Delphi}{$H+}{$ENDIF}

interface

{$IFDEF FPC}
uses
  StdCtrls;

type
  TRichEdit = class(TMemo)
  end;
{$ELSE}
uses
  ComCtrls;

type
  TRichEdit = ComCtrls.TRichEdit;
{$ENDIF}

implementation

end.
