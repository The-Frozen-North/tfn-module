// Did the module start up properly? Reads tfn_tests.2da, which run.py writes.
#include "inc_test"
#include "util_i_csvlists"

// Rows from i on, a batch per script call. All of them at once is right at the
// game's instruction limit, so it would only fail some of the time.
void Rows(int i)
{
    int nEnd = i + 100;
    object oModule = GetModule();
    string sQuests = GetLocalString(oModule, "quests"), sBounties = GetLocalString(oModule, "bounties");
    string sKind = Get2DAString("tfn_tests", "Kind", i);
    while (sKind != "" && i < nEnd)
    {
        string sName = Get2DAString("tfn_tests", "Name", i);
        if (sKind == "area")
            Check(GetObjectType(GetObjectByTag(sName)) == 0 && GetIsObjectValid(GetObjectByTag(sName)), "area " + sName + " loaded");
        else if (sKind == "quest")
            Check(FindListItem(GetStringLeft(sName, 2) == "b_" ? sBounties : sQuests, sName) > -1,
                "login restores the journal for " + sName, "nothing registers it, so the entry is gone after logging back in");
        else if (sKind == "store")
        {
            object oStore = GetObjectByTag(sName);
            Check(GetIsObjectValid(oStore) && GetIsObjectValid(GetFirstItemInInventory(oStore)), "store " + sName + " has stock");
        }
        else if (sKind == "emptystore")
            Check(GetIsObjectValid(GetObjectByTag(sName)), "store " + sName + " exists");
        sKind = Get2DAString("tfn_tests", "Kind", ++i);
    }
    if (sKind != "")
    {
        DelayCommand(0.1, Rows(i));
        return;
    }
    Check(i > 100, "the test list was read");
    EndSuite();
}

void main() { Rows(0); }
