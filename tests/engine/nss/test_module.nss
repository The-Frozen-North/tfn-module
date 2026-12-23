// Did the module start up properly? Reads tfn_tests.2da, which run.py writes.
#include "inc_test"
#include "util_i_csvlists"

void main()
{
    object oModule = GetModule();
    string sQuests = GetLocalString(oModule, "quests"), sBounties = GetLocalString(oModule, "bounties");
    int i;
    string sKind = Get2DAString("tfn_tests", "Kind", 0);
    while (sKind != "")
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
    Check(i > 100, "the test list was read");
    EndSuite();
}
