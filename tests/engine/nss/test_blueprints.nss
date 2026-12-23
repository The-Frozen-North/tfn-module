// Creates every creature, item and placeable in src/, and lets its spawn script run.
#include "inc_test"

void Clean(object o)
{
    AssignCommand(o, SetIsDestroyable(TRUE, FALSE, FALSE));
    SetPlotFlag(o, FALSE);
    SetImmortal(o, FALSE);
    DestroyObject(o);
}

void Batch(int n)
{
    int nEnd = n + 40;
    for (; n < nEnd; n++)
    {
        string sKind = Get2DAString("tfn_tests", "Kind", n);
        string sName = Get2DAString("tfn_tests", "Name", n);
        int nType = sKind == "utc" ? OBJECT_TYPE_CREATURE : sKind == "uti" ? OBJECT_TYPE_ITEM : sKind == "utp" ? OBJECT_TYPE_PLACEABLE : 0;
        if (sKind == "")
        {
            DelayCommand(3.0, EndSuite());
            return;
        }
        if (nType)
        {
            object o = CreateObject(nType, sName, TestLocation(IntToFloat(n % 8) + 2.0));
            Check(GetIsObjectValid(o), sKind + " " + sName);
            DelayCommand(1.0, Clean(o));
        }
    }
    DelayCommand(0.2, Batch(n));
}

void main() { Batch(0); }
