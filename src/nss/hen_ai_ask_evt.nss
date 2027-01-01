#include "inc_hench_ai"

void main()
{
    object oPC = NuiGetEventPlayer();
    int nToken = NuiGetEventWindow();
    if (NuiGetWindowId(oPC, nToken) != "hen_ai_ask") return;
    if (NuiGetEventType() != "click") return;

    AnswerHenchmanAIOffer(oPC, nToken, NuiGetEventElement());
}
