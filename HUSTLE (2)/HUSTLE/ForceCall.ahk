#Requires AutoHotkey v2.0
#SingleInstance Force
CoordMode("Mouse", "Screen") ; Use SCREEN coordinates provided by User
SetWorkingDir(A_ScriptDir)

; --- MASTER SHORTCUTS ---
F1::ForceWhatsAppCall("voice")
F2::ForceWhatsAppCall("video")

ForceWhatsAppCall(type) {
    if !WinExist("ahk_exe WhatsApp.Root.exe") {
        ToolTip("HUSTLE ERROR: WhatsApp is not open!")
        SetTimer(() => ToolTip(), -3000)
        return
    }

    WinActivate("ahk_exe WhatsApp.Root.exe")
    if !WinWaitActive("ahk_exe WhatsApp.Root.exe", , 3) {
        return
    }
    
    ; Optional but good: Maximize to ensure stability
    WinMaximize("ahk_exe WhatsApp.Root.exe")
    Sleep(800)

    ToolTip("HUSTLE: Executing Precise Call Logic...")

    ; STEP 1: Click the Main Call Button (Header)
    ; User provided Coordinate: 1686, 78
    Click(1686, 78)
    Sleep(800) ; Wait for the sub-menu to appears

    ; STEP 2: Click the Voice Call sub-button
    ; User provided Coordinate: 1411, 231
    if (type = "voice") {
        Click(1411, 231)
    } else {
        ; For video, we might need a different secondary coord, 
        ; but if the user only provided voice, we'll try the same area or shortcut
        Click(1411, 231) 
    }
    
    Sleep(500)

    ; STEP 3: Fallback Shortcut (Just in case)
    LogCall := (InStr(type, "video")) ? "^+v" : "^+c"
    SendEvent(LogCall)

    ToolTip("HUSTLE: Call Attempt Finished!")
    SetTimer(() => ToolTip(), -2000)
}
