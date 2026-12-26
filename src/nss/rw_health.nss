// From Role Weaver (MIT), cut down to what this module uses. See docs/vendored-code.md.
// Loaded-plugin evidence for the owner health panel. No player data is emitted.
// This helper has no dependency on Redis and can be tested in isolation.
#include "nwnx"
json RWHealthPlugin(json plugins, string name)
{
    return JsonObjectSet(plugins, name, JsonInt(NWNX_PluginExists("NWNX_" + name)));
}
json RWHealth(json hello)
{
    json plugins = JsonObject();
    plugins = RWHealthPlugin(plugins, "Core");
    plugins = RWHealthPlugin(plugins, "Chat");
    plugins = RWHealthPlugin(plugins, "Events");
    plugins = RWHealthPlugin(plugins, "Redis");
    plugins = RWHealthPlugin(plugins, "Creature");
    plugins = RWHealthPlugin(plugins, "Player");
    plugins = RWHealthPlugin(plugins, "Item");
    plugins = RWHealthPlugin(plugins, "Dialog");
    plugins = RWHealthPlugin(plugins, "Util");
    hello = JsonObjectSet(hello, "health_protocol", JsonInt(1));
    return JsonObjectSet(hello, "health_plugins", plugins);
}
