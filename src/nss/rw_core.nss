// From Role Weaver (MIT), cut down to what this module uses. See docs/vendored-code.md.
#include "nwnx_chat"
#include "nwnx_redis"
#include "rw_settings"
#include "rw_talk_inc"

string RWKey(string suffix) { return RW_REDIS_PREFIX + ":" + suffix; }
string RWWorld() { return RW_WORLD; }
string RWS(json value, string key) { return JsonGetString(JsonObjectGet(value, key)); }
int RWI(json value, string key) { return JsonGetInt(JsonObjectGet(value, key)); }

// TRUE when the feature is switched on and running.
int RWOn() { return GetLocalInt(GetModule(), "rw_on"); }

// The player who hired this henchman. Nobody else can tell them what to do, the
// party leader included.
object RWLeader(object npc)
{
    object master=GetMaster(npc);
    return GetIsPC(master) ? master : OBJECT_INVALID;
}

string RWSpokenPunctuation(string text)
{
    string spoken="";int i;
    for(i=0;i<GetStringLength(text);i++)
    {
        string c=GetSubString(text,i,1);
        if(c==";")spoken+=". ";
        else if(GetSubString(text,i,2)=="--"){spoken+=", ";i++;}
        // The game would read these as colours.
        else if(c!="<" && c!=">")spoken+=c;
    }
    return spoken;
}

int RWPublicSpeak(string text, object speaker)
{
    return NWNX_Chat_SendMessage(NWNX_CHAT_CHANNEL_PLAYER_TALK,RWSpokenPunctuation(text),speaker);
}

// Talk only carries 20 metres, and NPCs hear further than that. Whoever they answer
// gets the line straight to them when they're out of earshot of the normal Talk.
int RWSpeakTo(string text, object speaker, object listener)
{
    if(!RWPublicSpeak(text,speaker))return FALSE;
    if(GetIsPC(listener) && GetDistanceBetween(speaker,listener)
        > NWNX_Chat_GetChatHearingDistance(listener,NWNX_CHAT_CHANNEL_PLAYER_TALK))
        NWNX_Chat_SendMessage(NWNX_CHAT_CHANNEL_PLAYER_TALK,RWSpokenPunctuation(text),speaker,listener);
    return TRUE;
}

// An answer to something said in party chat goes to everyone in that player's party,
// wherever they are.
int RWPartySpeak(string text, object speaker, object listener)
{
    int sent=FALSE;
    object pc=GetFirstPC();
    while(GetIsObjectValid(pc))
    {
        if(!GetIsDM(pc) && GetFactionEqual(pc,listener)
            && NWNX_Chat_SendMessage(NWNX_CHAT_CHANNEL_PLAYER_PARTY,RWSpokenPunctuation(text),speaker,pc))sent=TRUE;
        pc=GetNextPC();
    }
    return sent;
}

// Describe the displayed model, never underlying race/class or blueprint tags.
// Reading the world's own table also supports custom appearance rows.
string RWVisibleAppearance(object creature)
{
    string value=Get2DAString("appearance","LABEL",GetAppearanceType(creature));
    if(value=="****")return "";
    int i; string result="";value=GetStringLeft(value,80);
    for(i=0;i<GetStringLength(value);i++)
    {string c=GetSubString(value,i,1);result+=c=="_"?" ":c;}
    return result;
}

// This NWNX_Redis can't reconnect, so trying again after it drops would only fill the
// log. The AI stays off until the server restarts.
void RWLostRedis()
{
    if(!RWOn())return;
    DeleteLocalInt(GetModule(),"rw_on");
    WriteTimestampedLogEntry("Role Weaver lost its Redis connection. It's off until the server restarts.");
}

void RWEmit(json value)
{
    if(!RWOn())return;
    int result=NWNX_Redis_RPUSH(RWKey("events"), JsonDump(value));
    if(NWNX_Redis_GetResultType(result)!=NWNX_REDIS_RESULT_INTEGER){RWLostRedis();return;}
    NWNX_Redis_LTRIM(RWKey("events"), -256, -1);
    NWNX_Redis_EXPIRE(RWKey("events"), 15);
}

json RWBase(string kind, object npc)
{
    object m = GetModule();
    json v = JsonObject();
    v = JsonObjectSet(v, "kind", JsonString(kind));
    v = JsonObjectSet(v, "npc", JsonString(GetLocalString(npc, "rw_id")));
    v = JsonObjectSet(v, "session", JsonString(GetLocalString(m, "rw_session")));
    v = JsonObjectSet(v, "epoch", JsonInt(GetLocalInt(npc, "rw_epoch")));
    v = JsonObjectSet(v, "tick", JsonInt(GetLocalInt(m, "rw_tick")));
    v = JsonObjectSet(v, "world", JsonString(RWWorld()));
    return v;
}

int RWHasConversation(object npc)
{
    object pc=GetFirstPC();
    while(GetIsObjectValid(pc))
    {
        if(GetLocalObject(pc,"rw_talk_target")==npc && RWCurrentTalk(pc)==npc)return TRUE;
        pc=GetNextPC();
    }
    return FALSE;
}

// Publicly observable state only. Never enumerate inventories, locks, traps,
// hidden identities, resrefs or quest locals. Target metadata is separated by the companion.
string RWVisibleCondition(object o)
{
    if(GetIsDead(o))return "dead";
    int hp=GetCurrentHitPoints(o), maximum=GetMaxHitPoints(o);
    if(maximum>0 && hp*2<maximum)return "badly injured";
    if(hp<maximum)return "injured";
    return "uninjured";
}
string RWVisibleBearing(object npc,object o)
{
    float angle=VectorToAngle(GetPosition(o)-GetPosition(npc))-GetFacing(npc);
    while(angle<0.0)angle+=360.0;
    while(angle>=360.0)angle-=360.0;
    if(angle<22.5 || angle>=337.5)return "ahead";
    if(angle<67.5)return "ahead-left";
    if(angle<112.5)return "left";
    if(angle<157.5)return "behind-left";
    if(angle<202.5)return "behind";
    if(angle<247.5)return "behind-right";
    if(angle<292.5)return "right";
    return "ahead-right";
}
// Ordinary unobstructed creatures may be beyond the engine's local perception
// radius. Hidden/invisible creatures still require actual engine detection.
int RWAreaCreatureVisible(object npc,object target)
{
    if(GetObjectSeen(target,npc))return TRUE;
    if(GetStealthMode(target))return FALSE;
    effect e=GetFirstEffect(target);
    while(GetIsEffectValid(e))
    {
        int t=GetEffectType(e);
        if(t==EFFECT_TYPE_INVISIBILITY || t==EFFECT_TYPE_IMPROVEDINVISIBILITY)return FALSE;
        e=GetNextEffect(target);
    }
    return TRUE;
}
json RWSurroundings(object npc)
{
    int tick=GetLocalInt(GetModule(),"rw_tick");
    // Reuse for at most two bridge ticks; scan cost stays bounded per NPC.
    if(GetLocalInt(npc,"rw_perception_tick")>0 && tick-GetLocalInt(npc,"rw_perception_tick")<2)
        return JsonParse(GetLocalString(npc,"rw_perception_rows"));
    // Forget the previous bounded observer map; target references never grant access
    // to objects that have left this NPC's current visible set.
    json old=JsonParse(GetLocalString(npc,"rw_perception_rows")); int k;
    for(k=0;k<JsonGetLength(old);k++) DeleteLocalObject(npc,"rw_visible_"+RWS(JsonArrayGet(old,k),"ref"));
    json rows=JsonArray(); int scanned=0,descriptions=0;
    object o=GetFirstObjectInArea(GetArea(npc));
    // Area-wide sight, with explicit workload/output bounds for crowded worlds.
    while(GetIsObjectValid(o) && scanned<1024 && JsonGetLength(rows)<256)
    {
        scanned++;
        int type=GetObjectType(o);
        if((type==OBJECT_TYPE_CREATURE || type==OBJECT_TYPE_DOOR || type==OBJECT_TYPE_PLACEABLE)
            && o!=npc && GetArea(o)==GetArea(npc) && !GetIsDM(o) && !GetIsDMPossessed(o)
            && LineOfSightObject(npc,o) && (type!=OBJECT_TYPE_CREATURE
                || RWAreaCreatureVisible(npc,o)))
        {
            string kind="placeable";
            if(type==OBJECT_TYPE_CREATURE)kind="character";
            else if(type==OBJECT_TYPE_DOOR)kind="door";
            else if(GetHasInventory(o))kind="container";
            json row=JsonObject();
            if(!GetIsPC(o))
            {
                int serial=GetLocalInt(o,"rw_visible_serial");
                if(!serial) { serial=GetLocalInt(GetModule(),"rw_visible_serial")+1; SetLocalInt(GetModule(),"rw_visible_serial",serial); SetLocalInt(o,"rw_visible_serial",serial); }
                string ref="v"+IntToString(serial);
                SetLocalObject(npc,"rw_visible_"+ref,o);
                row=JsonObjectSet(row,"ref",JsonString(ref));
                if(type==OBJECT_TYPE_CREATURE)row=JsonObjectSet(row,"peer",JsonString(GetLocalString(o,"rw_id")));
            }
            row=JsonObjectSet(row,"kind",JsonString(kind));
            row=JsonObjectSet(row,"label",JsonString(GetIsPC(o) ? "Unidentified traveler" : GetStringLeft(GetName(o),80)));
            row=JsonObjectSet(row,"distance",JsonFloat(GetDistanceBetween(npc,o)));
            row=JsonObjectSet(row,"bearing",JsonString(RWVisibleBearing(npc,o)));
            if(type==OBJECT_TYPE_CREATURE)
            {
                row=JsonObjectSet(row,"player",JsonInt(GetIsPC(o)));
                row=JsonObjectSet(row,"appearance",JsonString(RWVisibleAppearance(o)));
                // Examine text is public, but omit player biographies so merely
                // seeing a player cannot introduce their name behind their back.
                if(!GetIsPC(o) && descriptions<12 && GetDistanceBetween(npc,o)<=20.0)
                {row=JsonObjectSet(row,"description",JsonString(GetStringLeft(GetDescription(o),240)));descriptions++;}
                row=JsonObjectSet(row,"condition",JsonString(RWVisibleCondition(o)));
                row=JsonObjectSet(row,"activity",JsonString(GetIsInCombat(o) ? "fighting" : "not fighting"));
                row=JsonObjectSet(row,"attitude",JsonString(GetIsEnemy(o,npc) ? "hostile" : (GetIsFriend(o,npc) ? "friendly" : "neutral")));
            }
            else
            {
                row=JsonObjectSet(row,"usable",JsonInt(GetUseableFlag(o)));
                if(kind=="door" || kind=="container")row=JsonObjectSet(row,"open",JsonString(GetIsOpen(o) ? "open" : "closed"));
            }
            rows=JsonArrayInsert(rows,row);
        }
        o=GetNextObjectInArea(GetArea(npc));
    }
    SetLocalInt(npc,"rw_perception_truncated",GetIsObjectValid(o));
    SetLocalInt(npc,"rw_perception_tick",tick);
    SetLocalString(npc,"rw_perception_rows",JsonDump(rows));
    return rows;
}
// The player's unfinished quests, as their journal has them now.
json RWStory(object pc)
{
    ExecuteScript("rw_story_ctx",pc);
    json story=JsonParse(GetLocalString(pc,"rw_story"));
    DeleteLocalString(pc,"rw_story");
    return story;
}

void RWState(object npc)
{
    json v = RWBase("state", npc);
    v=JsonObjectSet(v,"player_companion",JsonInt(GetIsPC(GetMaster(npc))));
    object owner=GetMaster(npc);
    v=JsonObjectSet(v,"party_context_protocol",JsonInt(1));
    v=JsonObjectSet(v,"party_owner",JsonString(GetIsPC(owner)?GetObjectUUID(owner):""));
    // The service hashes this identity before retaining it. It never enters an AI prompt.
    v=JsonObjectSet(v,"party_owner_key",JsonString(GetIsPC(owner)?GetPCPublicCDKey(owner)+":"+GetName(owner):""));
    // Looking around costs the most here, so only do it while somebody is talking to them.
    int talking=RWHasConversation(npc);
    v=JsonObjectSet(v,"conversation_active",JsonInt(talking));
    if(talking)v=JsonObjectSet(v,"surroundings",RWSurroundings(npc));
    v=JsonObjectSet(v,"perception_protocol",JsonInt(3));
    v=JsonObjectSet(v,"perception_truncated",JsonInt(GetLocalInt(npc,"rw_perception_truncated")));
    v=JsonObjectSet(v,"perception_tick",JsonInt(GetLocalInt(npc,"rw_perception_tick")));
    v=JsonObjectSet(v,"self_condition",JsonString(RWVisibleCondition(npc)));
    v = JsonObjectSet(v, "object", JsonString(ObjectToString(npc)));
    v = JsonObjectSet(v, "mode", JsonString(GetLocalString(npc, "rw_mode")));
    v = JsonObjectSet(v, "area", JsonString(GetName(GetArea(npc))));
    v = JsonObjectSet(v, "area_resref", JsonString(GetResRef(GetArea(npc))));
    v = JsonObjectSet(v, "area_tag", JsonString(GetTag(GetArea(npc))));
    v = JsonObjectSet(v, "dead", JsonInt(GetIsDead(npc)));
    v = JsonObjectSet(v, "possessed", JsonInt(GetIsDMPossessed(npc)));
    vector pos = GetPosition(npc);
    v = JsonObjectSet(v, "x", JsonFloat(pos.x));
    v = JsonObjectSet(v, "y", JsonFloat(pos.y));
    int nearby = 0;
    object pc = GetFirstPC();
    while (GetIsObjectValid(pc))
    {
        if (!GetIsDM(pc) && !GetIsDMPossessed(pc) && !RWPlayerAIOff(pc) && GetArea(pc) == GetArea(npc)
            && GetDistanceBetween(pc, npc) <= RWHearingRange() && (!RWRequireSight() || LineOfSightObject(pc, npc))) nearby++;
        pc = GetNextPC();
    }
    v = JsonObjectSet(v, "nearby_players", JsonInt(nearby));
    v = JsonObjectSet(v,"appearance",JsonInt(GetAppearanceType(npc)));
    v = JsonObjectSet(v,"level",JsonInt(GetHitDice(npc)));
    v = JsonObjectSet(v,"npc_class",JsonInt(GetClassByPosition(1,npc)));
    v = JsonObjectSet(v,"action_request",JsonString(GetLocalString(npc,"rw_action_request")));
    v = JsonObjectSet(v,"action_status",JsonString(GetLocalString(npc,"rw_action_status")));
    v=JsonObjectSet(v,"combat",JsonInt(!GetIsDead(npc) && GetIsInCombat(npc)));
    RWEmit(v);
}

// "auto" talks, "paused" doesn't. A new epoch drops anything still on its way.
void RWMode(object npc, string mode)
{
    SetLocalInt(npc, "rw_epoch", GetLocalInt(npc, "rw_epoch") + 1);
    SetLocalString(npc, "rw_mode", mode);
    RWState(npc);
}

object RWFind(string id)
{
    return GetLocalObject(GetModule(), "rw_npc_" + id);
}

// Hook up an NPC that just spawned or respawned. Someone paused from the
// dashboard stays paused.
void RWBind(object npc, string id)
{
    object m=GetModule();
    SetLocalString(npc,"rw_id",id);
    // Old answers were meant for the body that's gone.
    SetLocalInt(npc,"rw_epoch",GetLocalInt(m,"rw_binds"));
    SetLocalInt(m,"rw_binds",GetLocalInt(m,"rw_binds")+100);
    SetLocalObject(m,"rw_npc_"+id,npc);
    string mode=GetLocalString(m,"rw_mode_"+id);
    RWMode(npc,mode==""?"auto":mode);
}
