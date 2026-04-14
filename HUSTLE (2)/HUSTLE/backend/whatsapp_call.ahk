#Requires AutoHotkey v2.0
SetWorkingDir(A_ScriptDir)
SetKeyDelay(100, 100)

; --- SHORTCUT SERVICE ---
; You can press F12 anytime WhatsApp is open to trigger a Voice Call
F12:: {
    if WinExist("WhatsApp") {
        WinActivate("WhatsApp")
        Sleep(500)
        Send("^+c")
    }
}

; --- AUTOMATED CALLING FROM HUSTLE ---
if (A_Args.Length < 1) {
    return ; Just keep the shortcut active
}

ContactName := A_Args[1]
CallType := (A_Args.Length >= 2) ? A_Args[2] : "voice"

if WinExist("WhatsApp") {
    WinActivate("WhatsApp")
} else {
    try {
        Run("whatsapp://")
        if WinWait("WhatsApp", , 10) {
            WinActivate("WhatsApp")
        }
    } catch {
        ExitApp()
    }
}

if !WinWaitActive("WhatsApp", , 5) {
    ExitApp()
}
Sleep(500)

; 1. Search
Send("^f")
Sleep(500)
Send(ContactName)
Sleep(1200)

; 2. Open Chat
Send("{Enter}")
Sleep(1500)

; 3. DEEP FOCUS & CLICK CALL BUTTON
WinGetPos(&X, &Y, &W, &H, "WhatsApp")

; Coordinates relative to the Top Right corner
; Typically Voice is 120 pixels from right, Video is 180
VoiceX := W - 120
VideoX := W - 180
CallY := 45

LogCall := "^+c" 
TargetX := VoiceX

if (InStr(CallType, "video")) {
    LogCall := "^+v"
    TargetX := VideoX
}

; Double-Click the icon area to be sure
Click(TargetX, CallY)
Sleep(200)
Click(TargetX, CallY)
Sleep(500)

; 4. Execute Shortcut Fallback
Loop 2 {
    Send(LogCall)
    Sleep(300)
}

ExitApp()
