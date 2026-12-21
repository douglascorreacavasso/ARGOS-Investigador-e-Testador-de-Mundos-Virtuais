Unicode True
Name "ARGOS 0.8.0-alpha.1"
OutFile "${OUT}"
Icon "${ICON}"
SetCompressor /SOLID lzma
SetCompressorDictSize 32
RequestExecutionLevel user
InstallDir "$LOCALAPPDATA\Programs\ARGOS"
Page directory
Page instfiles
UninstPage uninstConfirm
UninstPage instfiles
Section "ARGOS"
  SetShellVarContext current
  CreateDirectory "$INSTDIR\versions"
  GetTempFileName $R0 "$INSTDIR\versions"
  Delete "$R0"
  CreateDirectory "$R0"
  SetOutPath "$R0"
  File /r "${PAYLOAD}/*.*"
  ExecWait '"$R0\python\python.exe" -B -m argos.release_manager activate --root "$INSTDIR" --slot-path "$R0"' $R1
  StrCmp $R1 0 activated
  RMDir /r "$R0"
  MessageBox MB_ICONSTOP "Verificação de instalação falhou. Nenhuma versão anterior foi substituída."
  SetErrorLevel 1
  Abort
  activated:
  SetOutPath "$INSTDIR"
  File /oname=ARGOS.exe "${LAUNCHER}"
  File /oname=ARGOS-Rollback.exe "${ROLLBACK_LAUNCHER}"
  File /oname=argos.ico "${ICON}"
  WriteUninstaller "$INSTDIR\Desinstalar-ARGOS.exe"
  CreateDirectory "$SMPROGRAMS\ARGOS"
  CreateShortcut "$SMPROGRAMS\ARGOS\ARGOS.lnk" "$INSTDIR\ARGOS.exe" "" "$INSTDIR\argos.ico"
  CreateShortcut "$SMPROGRAMS\ARGOS\ARGOS Rollback.lnk" "$INSTDIR\ARGOS-Rollback.exe" "" "$INSTDIR\argos.ico"
  CreateShortcut "$SMPROGRAMS\ARGOS\Desinstalar.lnk" "$INSTDIR\Desinstalar-ARGOS.exe"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\ARGOS" "DisplayName" "ARGOS"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\ARGOS" "DisplayVersion" "0.8.0-alpha.1"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\ARGOS" "UninstallString" '"$INSTDIR\Desinstalar-ARGOS.exe"'
SectionEnd
Section "Uninstall"
  SetShellVarContext current
  Delete "$SMPROGRAMS\ARGOS\ARGOS.lnk"
  Delete "$SMPROGRAMS\ARGOS\ARGOS Rollback.lnk"
  Delete "$SMPROGRAMS\ARGOS\Desinstalar.lnk"
  RMDir "$SMPROGRAMS\ARGOS"
  RMDir /r "$INSTDIR\versions"
  Delete "$INSTDIR\current.ini"
  Delete "$INSTDIR\ARGOS.exe"
  Delete "$INSTDIR\ARGOS-Rollback.exe"
  Delete "$INSTDIR\argos.ico"
  Delete "$INSTDIR\Desinstalar-ARGOS.exe"
  RMDir "$INSTDIR"
  DeleteRegKey HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\ARGOS"
SectionEnd
