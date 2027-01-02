// Role Weaver's slot for a module's own quests (see story.py), filled in for this module.
// Runs on a player and leaves their unfinished quests in rw_story. It only reads: going
// through GetQuestEntry could add journal entries.
#include "nwnx_player"
#include "util_i_strings"

// The service drops the whole thing over 16000, so past this only the names go.
const int RW_JOURNAL_LENGTH = 9000;

void main()
{
    object m=GetModule();
    string tags=GetLocalString(m,"quests")+","+GetLocalString(m,"bounties");
    json quests=JsonArray();
    // Walks the list once. GetListItem starts from the front every time, and with every quest
    // and bounty that used a quarter of what one script may do.
    int start=0,used=0,length=GetStringLength(tags);
    while(start<length && used<14000)
    {
        int comma=FindSubString(tags,",",start);
        if(comma==-1)comma=length;
        string tag=TrimString(GetSubString(tags,start,comma-start));
        start=comma+1;
        if(tag=="")continue;
        struct NWNX_Player_JournalEntry entry=NWNX_Player_GetJournalEntry(OBJECT_SELF,tag);
        if(entry.nUpdated==-1 || entry.sText=="" || entry.nQuestCompleted)continue;
        json quest=JsonObjectSet(JsonObject(),"name",JsonString(entry.sName));
        if(used+GetStringLength(entry.sText)<=RW_JOURNAL_LENGTH)quest=JsonObjectSet(quest,"journal",JsonString(entry.sText));
        used+=GetStringLength(JsonDump(quest));
        quests=JsonArrayInsert(quests,quest);
    }
    json story=JsonObjectSet(JsonObject(),"protocol",JsonInt(1));
    story=JsonObjectSet(story,"token",JsonString(GetLocalString(m,"rw_session")));
    story=JsonObjectSet(story,"actions",JsonArray());
    story=JsonObjectSet(story,"read_only_quests",JsonInt(1));
    story=JsonObjectSet(story,"about",JsonString("Every unfinished quest in the speaker's own journal. 'You' in an entry means the speaker."));
    // Tomi says m'lord or m'lady, like in his own conversation.
    int gender=GetGender(OBJECT_SELF);
    if(gender==GENDER_MALE)story=JsonObjectSet(story,"speaker_is",JsonString("a man"));
    else if(gender==GENDER_FEMALE)story=JsonObjectSet(story,"speaker_is",JsonString("a woman"));
    SetLocalString(OBJECT_SELF,"rw_story",JsonDump(JsonObjectSet(story,"quests",quests)));
}
