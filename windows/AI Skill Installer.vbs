Set fso = CreateObject("Scripting.FileSystemObject")
Set shell = CreateObject("WScript.Shell")
dir = fso.GetParentFolderName(WScript.ScriptFullName)

' Locate installer_server.py (works both in standalone release ZIP AND inside cloned repo)
serverPy = ""
If fso.FileExists(dir & "\app\installer_server.py") Then
  serverPy = dir & "\app\installer_server.py"
ElseIf fso.FileExists(dir & "\..\app\installer_server.py") Then
  serverPy = fso.GetAbsolutePathName(dir & "\..\app\installer_server.py")
End If

fallbackPs = dir & "\install_fallback.ps1"
If Not fso.FileExists(fallbackPs) Then
  fallbackPs = dir & "\windows\install_fallback.ps1"
End If

argZip = ""
If WScript.Arguments.Count > 0 Then
  argZip = WScript.Arguments(0)
End If

Function HasCmd(cmd)
  On Error Resume Next
  rc = shell.Run("cmd /c where " & cmd & " >nul 2>&1", 0, True)
  HasCmd = (rc = 0)
End Function

If serverPy <> "" And HasCmd("py") Then
  If argZip <> "" Then
    shell.Run "py -3 """ & serverPy & """ """ & argZip & """", 0, False
  Else
    shell.Run "py -3 """ & serverPy & """", 0, False
  End If
ElseIf serverPy <> "" And HasCmd("python") Then
  If argZip <> "" Then
    shell.Run "python """ & serverPy & """ """ & argZip & """", 0, False
  Else
    shell.Run "python """ & serverPy & """", 0, False
  End If
Else
  If argZip <> "" Then
    shell.Run "powershell -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File """ & fallbackPs & """ """ & argZip & """", 0, False
  Else
    shell.Run "powershell -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File """ & fallbackPs & """", 0, False
  End If
End If
