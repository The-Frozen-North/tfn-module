// Fixed settings for Role Weaver in this module. The only choice is on or off, and
// that's TFN_ROLEWEAVER. See docs/systems/roleweaver.md.
const string RW_WORLD = "tfn";
const string RW_REDIS_PREFIX = "roleweaver:tfn";

// Every NPC who can talk. Only the henchmen for now. The tag and resref have to be the
// same, with one of them in the world. It's also the ID the service keeps profiles and
// memories under, so these are saved names.
const string RW_NPCS = "hen_daelan,hen_linu,hen_sharwyn,hen_tomi,hen_grimgnaw,hen_boddyknock,hen_valen,hen_nathyrra,hen_bim,hen_xanos,hen_dorna,hen_mischa,";

const float RW_ORDER_RANGE = 15.0;    // how far away something can be for a spoken order
const float RW_OTHERS_RANGE = 10.0;   // with another player this close you have to say the NPC's name
