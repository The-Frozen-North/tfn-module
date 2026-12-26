// Keep the normal end-of-round script. A sung line never replaces a combat action.
string Refrain(object bard, object leader, object foe)
{
    if (GetCurrentHitPoints(leader)*2 < GetMaxHitPoints(leader))
        return Random(2) ? "Lean on my shoulder, lean for a mile, I'll carry the tune if you carry the smile!"
                         : "A hand for the weary, a lamp for the lost, we'll bring you home whatever the cost!";
    if (GetRacialType(foe)==RACIAL_TYPE_UNDEAD)
        return Random(2) ? "You've danced all night on a borrowed bone, the fiddler's done and it's time for home!"
                         : "They rattle in time and they never draw breath, but I won't lose a singing match to death!";
    if (GetCurrentHitPoints(bard)*2 < GetMaxHitPoints(bard))
        return "My knees may knock and my voice may crack, but the ferry girl's still singing back!";
    if (!GetIsAreaInterior(GetArea(bard)) && GetIsNight())
        return Random(2) ? "Night on the river and mist on the quay, keep one little lantern burning for me!"
                         : "The moon's gone missing, the stars are few, I'll follow the spark I see in you!";
    if (GetIsAreaInterior(GetArea(bard)) && Random(2))
        return "Low hangs the ceiling, high rings the song, give us an echo and sing along!";
    int i=Random(4);
    if(i==0)return "One more mile, one more bend, nobody leaves without a friend!";
    if(i==1)return "Six little lights in a city of rain, keep them alight till we're home again!";
    if(i==2)return "Hold on, hold on, the tide will turn, there's bread in the oven and I won't let it burn!";
    return "A copper for luck and a boot full of rain, we'll see Neverwinter's bright bridges again!";
}
void main()
{
    object bard=OBJECT_SELF;
    string normal=GetLocalString(bard,"wl_normal_round");
    if(normal!="" && normal!="wl_verse")ExecuteScript(normal,bard);
    if(GetLocalString(bard,"rw_id")!="wl_nell" || GetLocalString(bard,"rw_mode")!="auto"
       || GetIsPC(bard) || GetIsDMPossessed(bard) || GetIsDead(bard) || !GetIsInCombat(bard)
       || IsInConversation(bard))return;
    effect fx=GetFirstEffect(bard);
    while(GetIsEffectValid(fx))
    {
        int kind=GetEffectType(fx);
        if(kind==EFFECT_TYPE_SILENCE || kind==EFFECT_TYPE_SLEEP || kind==EFFECT_TYPE_STUNNED ||
           kind==EFFECT_TYPE_DAZED || kind==EFFECT_TYPE_PARALYZE || kind==EFFECT_TYPE_PETRIFY)return;
        fx=GetNextEffect(bard);
    }
    object leader=GetMaster(bard);
    if(!GetIsPC(leader) || GetIsDM(leader) || GetIsDead(leader)
       || GetArea(leader)!=GetArea(bard) || GetDistanceBetween(leader,bard)>10.0)return;
    int now=GetLocalInt(GetModule(),"rw_tick");
    if(now<GetLocalInt(bard,"wl_next_song") || Random(100)>=18)return;
    object foe=GetAttackTarget(bard);
    if(!GetIsObjectValid(foe))foe=GetAttackTarget(leader);
    string verse=Refrain(bard,leader,foe);
    if(verse==GetLocalString(bard,"wl_last_song"))return;
    SetLocalInt(bard,"wl_next_song",now+180);
    SetLocalString(bard,"wl_last_song",verse);
    SpeakString("*sings* "+verse,TALKVOLUME_TALK);
}
