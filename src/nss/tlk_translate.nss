// Runs on a player at login. See inc_tlk.
#include "inc_tlk"

void main()
{
    TranslateTlkOverrides(OBJECT_SELF, GetPlayerLanguage(OBJECT_SELF));
}
