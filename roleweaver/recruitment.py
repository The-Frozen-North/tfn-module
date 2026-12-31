"""Opt-in party invitations. The game owns eligibility and the final henchman change."""

import time

SPAWNS = ("dm_temporary", "dm_persistent", "spawn")
CHOICES = {
    "join": "Accept the speaker's direct invitation to join their adventuring party. They must confirm.",
    "dismiss": "Agree to leave your current leader's party at their request. They must confirm.",
}


def option(app, npc, profile, state, turn):
    """Only the bridge can supply an option for this speaker and turn."""
    if (
        state.get("source") not in SPAWNS
        or state.get("import_profile")
        or state.get("live_owner")
        or state.get("mode") != "auto"
        or state.get("possessed")
        or state.get("combat")
        or state.get("dead")
        or not turn.get("event_id")
    ):
        return ""
    value = turn.get("party_option")
    # A leader can still release a recruit after new recruitment is turned off.
    if value == "dismiss" and state.get("player_companion"):
        return "dismiss"
    if profile.get("recruitable") is not True:
        return ""
    if not app.companions_enabled() or app.encounter_for(npc):
        return "unavailable"
    if state.get("player_companion") or value == "taken":
        return "taken"
    return value if value in ("join", "full") else "unavailable"


def choices(app, npc, profile, state, turn):
    status = option(app, npc, profile, state, turn)
    if status:
        profile["party_status"] = status
    if status in CHOICES:
        return [dict(id="party:" + status, description=CHOICES[status])]
    return []


def remember(app, npc, listener, request, action, turn, state):
    # One short-lived invitation per NPC. Never store offers in profiles or backups.
    app.party_offers[npc] = dict(
        request=request,
        listener=listener,
        action=action,
        turn=turn,
        generation=app.generations.get(npc, 0),
        revision=app.conversation_revision,
        session=state["session"],
        epoch=state["epoch"],
        actor=state.get("object"),
        expires=time.monotonic() + 35,
    )


def confirm(app, event):
    """Consume a matching NUI confirmation under the same lock as profile edits."""
    npc = event.get("npc")
    offer = app.party_offers.get(npc)
    if (
        not offer
        or not offer["listener"]
        or event.get("listener") != offer["listener"]
        or event.get("offer") != offer["request"]
        or event.get("session") != offer["session"]
        or event.get("epoch") != offer["epoch"]
        or event.get("world") != app.config.get("world_id", "")
    ):
        return
    del app.party_offers[npc]
    state = app.states.get(npc, {})
    now = time.monotonic()
    if (
        app.restoring
        or now >= offer["expires"]
        or now - state.get("seen", 0) > 3
        or state.get("session") != offer["session"]
        or state.get("epoch") != offer["epoch"]
        or state.get("object") != offer["actor"]
        or offer["revision"] != app.conversation_revision
        or offer["generation"] != app.generations.get(npc, 0)
        or not app.module_imports.allows(npc)
    ):
        return
    current = option(app, npc, app.store.get(npc), state, offer["turn"])
    if current in CHOICES and offer["action"] == "party:" + current:
        app.command(
            npc,
            "party_commit",
            listener=offer["listener"],
            offer=offer["request"],
            party_action=offer["action"],
            party_event=offer["turn"]["event_id"],
            conversation_revision=offer["revision"],
        )
