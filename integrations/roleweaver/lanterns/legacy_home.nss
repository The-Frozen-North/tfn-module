// One-time repair for the six pre-home records in this world only.
json WLRestoreHome(json cmd)
{
    string id=RWS(cmd,"npc");
    if(GetStringLeft(id,3)!="wl_" || RWS(cmd,"source")!="dm_persistent"
        || RWS(cmd,"tag")!="rw_temp_"+id || JsonGetType(JsonObjectGet(cmd,"home"))==JSON_TYPE_OBJECT)return cmd;
    json home=JsonObject();
    if(id=="wl_dorrin")home=JsonParse("{\"area\":\"acad_lobby\",\"area_tag\":\"acad_lobby\",\"x\":27.97631072998047,\"y\":19.134931564331055,\"z\":0.0,\"facing\":229.0}");
    if(id=="wl_ilyra")home=JsonParse("{\"area\":\"acad_lobby\",\"area_tag\":\"acad_lobby\",\"x\":27.36461639404297,\"y\":10.816665649414062,\"z\":0.0,\"facing\":2.0}");
    if(id=="wl_korr")home=JsonParse("{\"area\":\"acad_lobby\",\"area_tag\":\"acad_lobby\",\"x\":23.588138580322266,\"y\":19.342641830444336,\"z\":0.0,\"facing\":43.0}");
    if(id=="wl_mara")home=JsonParse("{\"area\":\"acad_lobby\",\"area_tag\":\"acad_lobby\",\"x\":20.81879997253418,\"y\":19.030052185058594,\"z\":0.0,\"facing\":167.0}");
    if(id=="wl_nell")home=JsonParse("{\"area\":\"acad_lobby\",\"area_tag\":\"acad_lobby\",\"x\":22.59490394592285,\"y\":11.073179244995117,\"z\":0.0,\"facing\":184.0}");
    if(id=="wl_tavian")home=JsonParse("{\"area\":\"acad_lobby\",\"area_tag\":\"acad_lobby\",\"x\":24.758264541625977,\"y\":11.206937789916992,\"z\":0.0,\"facing\":243.0}");
    if(RWS(home,"area")=="")return cmd;
    cmd=JsonObjectSet(cmd,"home",home);
    if(RWS(cmd,"area")!="sewers_south")return cmd;
    cmd=JsonObjectSet(cmd,"area",JsonObjectGet(home,"area"));
    cmd=JsonObjectSet(cmd,"area_tag",JsonObjectGet(home,"area_tag"));
    cmd=JsonObjectSet(cmd,"x",JsonObjectGet(home,"x"));
    cmd=JsonObjectSet(cmd,"y",JsonObjectGet(home,"y"));
    cmd=JsonObjectSet(cmd,"z",JsonObjectGet(home,"z"));
    cmd=JsonObjectSet(cmd,"facing",JsonObjectGet(home,"facing"));
    return cmd;
}
