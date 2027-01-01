// "/dev <command>" in chat. Everything else, and everyone else, goes on to the module's own chat script.
#include "devkit_inc"

void main()
{
    string sText = GetPCChatMessage();
    int bCommand = sText == "/dev" || GetStringLeft(sText, 5) == "/dev ";
    if (!bCommand || !DevkitAllowed(GetPCChatSpeaker()))
    {
        ExecuteScript(GetLocalString(GetModule(), "devkit_chat_old"), OBJECT_SELF);
        return;
    }
    SetPCChatMessage("");
    SendMessageToPC(GetPCChatSpeaker(), DevkitCommand(GetPCChatSpeaker(), GetSubString(sText, 5, 9999)));
}
