@echo off
SET THEFILE=d:\Myprojects\Pascal\mb3d\Mandelbulb3D.exe
echo Linking %THEFILE%
d:\lazarus\fpc\3.2.2\bin\i386-win32\ld.exe -b pei-i386 -m i386pe  --gc-sections   --subsystem windows --entry=_WinMainCRTStartup    -o d:\Myprojects\Pascal\mb3d\Mandelbulb3D.exe d:\Myprojects\Pascal\mb3d\link11544.res
if errorlevel 1 goto linkend
d:\lazarus\fpc\3.2.2\bin\i386-win32\postw32.exe --subsystem gui --input d:\Myprojects\Pascal\mb3d\Mandelbulb3D.exe --stack 16777216
if errorlevel 1 goto linkend
goto end
:asmend
echo An error occurred while assembling %THEFILE%
goto end
:linkend
echo An error occurred while linking %THEFILE%
:end
