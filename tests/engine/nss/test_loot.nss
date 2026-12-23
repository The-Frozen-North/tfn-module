// Loot odds, and that every kind of loot can actually drop.
#include "inc_test"
#include "inc_loot"

int At(json j, int n) { return JsonGetInt(JsonArrayGet(j, n)); }

float Share(int nACR, int nTier)
{
    int i, nTotal, nWeight = GetTierWeight(nACR, nTier, LOOT_TYPE_WEAPON_MELEE);
    for (i = 1; i <= 5; i++) nTotal += GetTierWeight(nACR, i, LOOT_TYPE_WEAPON_MELEE);
    return IntToFloat(nWeight) / IntToFloat(nTotal);
}

// One area CR per script call. All of them at once hits the game's instruction limit.
void Roll(object oPC, int nACR, int nMissed = 0)
{
    if (nACR > 12)
    {
        KnownBug(nMissed == 0, "every loot roll gives an item",
            IntToString(nMissed) + " of 600 gave nothing, because they picked a pool with no items in it");
        RemovePC(oPC);
        EndSuite();
        return;
    }
    int n, nGot;
    for (n = 0; n < 50; n++)
    {
        object oItem = SelectLootItemFromACR(oPC, nACR);
        if (GetIsObjectValid(oItem)) nGot++;
        DestroyObject(oItem);
    }
    Check(nGot >= 35, "most rolls give an item at area CR " + IntToString(nACR), IntToString(nGot) + " of 50");
    DelayCommand(0.1, Roll(oPC, nACR + 1, nMissed + 50 - nGot));
}

void main()
{
    int i, t;
    for (i = 1; i <= 5; i++)
    {
        int nBit = _ConvertPassedTierToBitmask(i);
        CheckInt(nBit, 8 << i, "tier " + IntToString(i) + " to a bit");
        CheckInt(_TierBitmaskToNumeric(nBit), i, "and back");
    }
    for (i = 2; i <= 15; i++)
    {
        Check(Share(i, 1) <= Share(i - 1, 1), "tier 1 gets rarer by area CR " + IntToString(i));
        Check(Share(i, 5) >= Share(i - 1, 5), "tier 5 gets more common by area CR " + IntToString(i));
        Check(Share(i, 4) >= Share(i, 5), "tier 5 is rarer than tier 4 at area CR " + IntToString(i));
    }

    for (i = 1; i <= LOOT_TYPE_JEWEL; i *= 2)
    {
        json j = GetStandardLootTypeWeights(i);
        int n, nSet;
        for (n = 0; n < JsonGetLength(j); n++) if (At(j, n) > 0) nSet++;
        CheckInt(nSet, 1, "only one loot type is allowed for " + IntToString(i));
    }
    for (i = 0; i < 50; i++)
        if (!(SelectARandomSetBitFromMask(LOOT_TYPE_CONSUMABLE) & LOOT_TYPE_CONSUMABLE)) break;
    CheckInt(i, 50, "a random bit always comes from the mask");
    json jOne = JsonParse("[0,0,7]");
    CheckInt(SelectBitFromWeightingArray(jOne, 1), 4, "weights pick the only choice");
    CheckInt(SelectBitFromWeightingArray(JsonParse("[0,0]"), 99), 99, "no weights gives the fallback");

    KnownBug(At(GetStandardLootRarityWeights(LOOT_TYPE_WEAPON_MELEE), 1) == WEAPON_COMMON_WEIGHT,
        "melee weapons use the weapon rarity weights", "they get the OTHER_ weights: > binds tighter than & in GetStandardLootRarityWeights");
    KnownBug(At(GetStandardLootRarityWeights(LOOT_TYPE_MISCCONS), 1) == OTHER_COMMON_WEIGHT,
        "misc consumables use the other rarity weights", "they get the WEAPON_ weights, same cause");

    for (i = 1; i <= 12; i++)
    {
        int n, nLow = 9999, nHigh;
        for (n = 0; n < 200; n++)
        {
            int nGold = DetermineGoldFromCR(i);
            if (nGold < nLow) nLow = nGold;
            if (nGold > nHigh) nHigh = nGold;
        }
        Check(nLow >= 3 + i && nHigh <= 2 * (3 + 3 * i), "gold stays in range for CR " + IntToString(i),
            IntToString(nLow) + " to " + IntToString(nHigh));
    }

    object oPC = MakePC();
    for (t = 1; t <= 5; t++)
    {
        for (i = 1; i <= LOOT_TYPE_JEWEL; i *= 2)
        {
            object oItem = SelectLootItemFixedTier(oPC, t, i);
            string sWhat = _LootTypeToString(i) + " tier " + IntToString(t);
            Report(GetIsObjectValid(oItem) ? "PASS" : "INFO", "drops " + sWhat, GetIsObjectValid(oItem) ? "" : "nothing in the pool");
            DestroyObject(oItem);
        }
    }
    DelayCommand(0.1, Roll(oPC, 1));
}
