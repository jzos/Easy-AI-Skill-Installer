Set fso = CreateObject("Scripting.FileSystemObject")
Set shell = CreateObject("WScript.Shell")
dir = fso.GetParentFolderName(WScript.ScriptFullName)
desktop = shell.SpecialFolders("Desktop")
Set lnk = shell.CreateShortcut(desktop & "\AI Skill Installer.lnk")
lnk.TargetPath = "wscript.exe"
lnk.Arguments = """" & dir & "\AI Skill Installer.vbs"""
lnk.WorkingDirectory = dir
lnk.IconLocation = dir & "\AppIcon.ico,0"
lnk.Description = "Easy AI Skill Installer — Magic Unbox"
lnk.Save
MsgBox "Created Desktop shortcut with the Magic Unbox icon! You can also right-click it to Pin to Taskbar or Start.", vbInformation, "Easy AI Skill Installer"
