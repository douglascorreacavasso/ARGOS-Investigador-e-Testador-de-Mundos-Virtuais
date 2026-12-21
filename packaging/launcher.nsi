Unicode True
Name "ARGOS"
OutFile "${OUT}"
Icon "${ICON}"
SilentInstall silent
RequestExecutionLevel user
Section
  ReadINIStr $0 "$EXEDIR\current.ini" "release" "current"
  StrCmp $0 "" missing
  IfFileExists "$EXEDIR\versions\$0\python\python.exe" 0 missing
  !ifdef ROLLBACK
    ExecWait '"$EXEDIR\versions\$0\python\python.exe" -B -m argos.release_manager rollback --root "$EXEDIR"' $1
    StrCmp $1 0 ok
    MessageBox MB_ICONSTOP "Rollback não executado. Versão atual preservada."
    Quit
    ok:
    MessageBox MB_ICONINFORMATION "Versão anterior restaurada. Abra ARGOS."
  !else
    SetOutPath "$EXEDIR\versions\$0\app"
    Exec '"$EXEDIR\versions\$0\python\pythonw.exe" -B -m argos.workbench'
  !endif
  Quit
  missing:
  MessageBox MB_ICONSTOP "Instalação ARGOS não encontrada."
SectionEnd
