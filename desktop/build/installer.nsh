; task PF P7 (H37, lane O): registers the Explorer thumbnail of .421 songs for this user (no admin) when the build carries resources\pf-thumb-${VERSION}.dll.
; (named per version: Explorer may still hold an older one while an update installs). Explorer then shows the picture the app stores in each song at Save (title, BPM, key, length, tracks). Removed again on uninstall.
!define PF_CLSID "{6F3A2C11-4D2B-4E5A-9C21-421F0A7D4211}"
!define PF_THUMB "{E357FCCD-A995-4576-B01F-234630154E96}"
!macro customInstall
  IfFileExists "$INSTDIR\resources\pf-thumb-${VERSION}.dll" 0 pfThumbSkip
    WriteRegStr HKCU "Software\Classes\CLSID\${PF_CLSID}" "" "Fortuan 4:2:1 song thumbnail"
    WriteRegStr HKCU "Software\Classes\CLSID\${PF_CLSID}\InprocServer32" "" "$INSTDIR\resources\pf-thumb-${VERSION}.dll"
    WriteRegStr HKCU "Software\Classes\CLSID\${PF_CLSID}\InprocServer32" "ThreadingModel" "Apartment"
    WriteRegStr HKCU "Software\Classes\.421\ShellEx\${PF_THUMB}" "" "${PF_CLSID}"
    System::Call 'shell32::SHChangeNotify(i 0x08000000, i 0, p 0, p 0)'
  pfThumbSkip:
!macroend
!macro customUnInstall
  DeleteRegKey HKCU "Software\Classes\.421\ShellEx\${PF_THUMB}"
  DeleteRegKey HKCU "Software\Classes\CLSID\${PF_CLSID}"
  System::Call 'shell32::SHChangeNotify(i 0x08000000, i 0, p 0, p 0)'
!macroend
