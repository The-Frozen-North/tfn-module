"""Low-frequency village routines. No background LLM planning or durable jobs.

Saved home anchors the leash across restarts; player/DM activity wins. Social
visits reuse the guarded check-in system and its request limits.
"""

import random
import time
import re
import hashlib
import copy

DEFAULT = dict(enabled=False, radius=8, activity="normal", greetings=True, visits=True)
ACTIVE = ("pending", "running", "waiting for player")
INTERVALS = {
    "quiet": (120, 240),
    "normal": (60, 120),
    "lively": (30, 60),
    "testing": (5, 5),
}

AREA_DEFAULT = dict(activity="inherit", max_conversations=6, enable_imported=False)
AMBIENT_HOURLY_LIMIT = 300
AREA_HOURLY_LIMIT = 150
LIVELY_GAP = 18
LIVELY_PAIR_COOLDOWN = 60
AMBIENT_START_GAP = 4
AMBIENT_SPEAKER_GAP = 60
AMBIENT_PARTICIPANT_GAP = 30


def area_controls(value):
    if not isinstance(value, dict) or len(value) > 256:
        raise ValueError("Invalid Village Life areas")
    clean = {}
    for area, p in value.items():
        if (
            not isinstance(area, str)
            or not re.fullmatch(r"[a-z0-9_]{1,16}", area)
            or not isinstance(p, dict)
            or set(p) != set(AREA_DEFAULT)
            or p["activity"] not in ("inherit", "off", "quiet", "normal", "lively")
            or type(p["max_conversations"]) is not int
            or not 0 <= p["max_conversations"] <= AREA_HOURLY_LIMIT
            or type(p["enable_imported"]) is not bool
        ):
            raise ValueError(
                "Choose an area, activity and hourly conversation cap (0–150)"
            )
        clean[area] = dict(p)
    return clean


def policy(value=None):
    if value is None:
        return dict(DEFAULT)
    if not isinstance(value, dict) or set(value) != set(DEFAULT):
        raise ValueError("Invalid Village Life settings")
    if any(type(value[k]) is not bool for k in ("enabled", "greetings", "visits")):
        raise ValueError("Village Life switches must be enabled or disabled")
    if type(value["radius"]) is not int or not 2 <= value["radius"] <= 12:
        raise ValueError("Village wandering radius must be 2–12 metres")
    if not isinstance(value["activity"], str) or value["activity"] not in INTERVALS:
        raise ValueError("Choose Quiet, Normal, Lively or Testing")
    return dict(value)


class VillageService:
    def village_hello(self, event):
        if (
            event.get("world") != self.config.get("world_id")
            or event.get("import_activity_protocol") != 1
        ):
            return
        areas = sorted(
            a
            for a, p in self.action_config.get("village_areas", {}).items()
            if p["enable_imported"] and p["activity"] in INTERVALS
        )
        now = time.monotonic()
        mark = (event["session"], tuple(areas))
        if (
            mark == getattr(self, "village_import_mark", None)
            and now - getattr(self, "village_import_sent", 0) < 10
        ):
            return
        self.companion_send(
            dict(
                kind="import_activity",
                world=self.config["world_id"],
                session=event["session"],
                expires=event["tick"] + 4,
                areas=areas,
            )
        )
        self.village_import_mark, self.village_import_sent = mark, now

    def party_social_prepare(self, npc, event):
        # Recruitment must not prevent the default social permissions. Never
        # replace an administrator's saved policy or enable automatic wandering.
        if (
            not event.get("player_companion")
            or not event.get("import_profile")
            or npc in self.action_config["npcs"]
            or not self.module_imports.allows(npc)
        ):
            return
        from . import actions, nearby

        p = dict(
            actions.DEFAULT_POLICY,
            enabled=True,
            nearby=dict(nearby.DEFAULT, talk=True, receive=True, seat_tags=[]),
        )
        self.action_config["npcs"][npc] = actions.policy(
            p, self.action_config["destinations"]
        )
        self.persist_actions()

    def ambient_audience(self, pair):
        """Fresh engine counts cover actual hearing range, not area occupancy."""
        now = time.monotonic()
        return bool(pair) and all(
            self.states.get(n, {}).get("nearby_players", 0) > 0
            and now - self.states.get(n, {}).get("seen", 0) < 3
            for n in pair
        )

    def ambient_initiator_available(self, npc, event, control):
        """Shared eligibility for both the current heartbeat and speaker election."""
        p = self.action_config["npcs"].get(npc, {})
        party = bool(event.get("player_companion"))
        lively = control["activity"] == "lively"
        return not (
            not control["enable_imported"]
            or control["activity"] not in INTERVALS
            or (
                not party
                and (
                    not p.get("village", {}).get("enabled")
                    or (not lively and p.get("home"))
                )
            )
            or not p.get("enabled")
            or not p.get("nearby", {}).get("talk")
            or not p.get("village", DEFAULT).get("visits")
            or not self.ambient_audience([npc])
            or event.get("mode") != "auto"
            or event.get("checkins_protocol") != 1
            or (event.get("import_profile") and not self.module_imports.allows(npc))
            or any(
                event.get(k)
                for k in ("dead", "combat", "possessed", "conversation_active")
            )
            or npc in self.busy
            or self.village_runtime.get(npc, {}).get("halted")
            or self.encounter_for(npc)
            or p.get("patrol", {}).get("enabled")
            or self.action_jobs.get(npc, {}).get("status") in ACTIVE
        )

    def record_ambient_exchange(self, npc, peer):
        now = time.monotonic()
        # Keep history separate from bindings/area timers so travelling and slot
        # rotation cannot immediately give the same companion another turn.
        self.ambient_history = [
            row for row in self.ambient_history if now - row[0] < 3600
        ][-(AMBIENT_HOURLY_LIMIT - 1) :]
        self.ambient_history.append((now, npc, peer))

    def ambient_turns(self, now):
        starts, participation, pairs = {}, {}, {}
        for when, speaker, listener in self.ambient_history:
            if now - when >= 3600:
                continue
            starts[speaker] = when
            participation[speaker] = participation[listener] = when
            pairs[frozenset((speaker, listener))] = when
        return starts, participation, pairs

    def ambient_partners(self, npc, event, control, now, turns):
        from . import party_banter

        starts, participation, pairs = turns
        lively = control["activity"] == "lively"
        gap = AMBIENT_SPEAKER_GAP if lively else 300
        if (
            now - starts.get(npc, float("-inf")) < gap
            or now - participation.get(npc, float("-inf")) < AMBIENT_PARTICIPANT_GAP
        ):
            return []
        cooldown = LIVELY_PAIR_COOLDOWN if lively else self.visit_cooldown(npc)
        peers = []
        for peer in event.get("nearby_npcs", [])[:24]:
            state = self.states.get(peer, {})
            if (
                npc not in state.get("nearby_npcs", [])
                or state.get("checkins_protocol") != 1
                or not self.can_visit(npc, peer, cooldown=cooldown)
                or not self.ambient_audience([peer])
                or now - participation.get(peer, float("-inf"))
                < AMBIENT_PARTICIPANT_GAP
                or now - pairs.get(frozenset((npc, peer)), float("-inf")) < cooldown
                or (
                    event.get("player_companion")
                    and state.get("player_companion")
                    and not party_banter.shared_owner(self.states.get(npc, {}), state)
                )
            ):
                continue
            peers.append(peer)
        # Random ties avoid fixed native slot/list order. Quiet partners win.
        random.shuffle(peers)
        peers.sort(key=lambda peer: participation.get(peer, float("-inf")))
        return peers

    def party_social_tick(self, npc, event, area, control):
        """Stationary ambience with fair turns across eligible local speakers."""
        party = bool(event.get("player_companion"))
        lively = control["activity"] == "lively"
        if not self.ambient_initiator_available(npc, event, control):
            self.ambient_runtime.pop(npc, None)
            return False
        now = time.monotonic()
        r = self.ambient_runtime.setdefault(npc, {})
        stamp = (event.get("session"), area, event.get("area_tag"))
        if r.get("stamp") != stamp:
            r.clear()
            first = now + random.uniform(*(2, 3) if lively else (20, 40))
            r.update(stamp=stamp, next=first, ready=first, priority=random.random())
        r["status"] = "Listening for a brief nearby conversation"
        if now < r["next"]:
            return True
        r["next"] = now + (1 if lively else 30)
        if not self.village_visit_available(area, control, now):
            r["status"] = "Waiting for the shared conversation cooldown or budget"
            return True
        cooldown = LIVELY_PAIR_COOLDOWN if lively else self.visit_cooldown(npc)
        turns = self.ambient_turns(now)
        peers = self.ambient_partners(npc, event, control, now, turns)
        if not peers:
            r["status"] = "Waiting for a rested speaker and an available nearby partner"
            return True
        starts, participation, _ = turns

        def rank(candidate):
            return (
                starts.get(candidate, float("-inf")),
                participation.get(candidate, float("-inf")),
                self.ambient_runtime.get(candidate, {}).get("priority", 0),
            )

        # Compare only fresh connected NPCs in this area/session (at most the
        # world's 32 slots), never the saved profile catalogue. Retry timers must
        # not exclude quiet candidates just because their heartbeat arrived first.
        for other, state in self.states.items():
            runtime = self.ambient_runtime.get(other, {})
            if (
                other == npc
                or not runtime
                or runtime.get("ready", float("inf")) > now
                or runtime.get("stamp") != stamp
                or (
                    state.get("session"),
                    state.get("area_resref"),
                    state.get("area_tag"),
                )
                != stamp
                or not self.ambient_initiator_available(other, state, control)
                or rank(other) >= rank(npc)
            ):
                continue
            if self.ambient_partners(other, state, control, now, turns):
                r["status"] = "Giving another nearby NPC a turn to start a conversation"
                return True
        for peer in peers:
            self.start_checkin(
                npc,
                "party",
                dict(
                    checkins={"party": peer},
                    social=True,
                    ambient=True,
                    checkin_cooldown=cooldown,
                    party=party
                    and bool(self.states.get(peer, {}).get("player_companion")),
                ),
            )
            if self.checkin:
                self.village_visit_times.append((now, area))
                r.update(
                    next=now + (LIVELY_GAP if lively else 300),
                    status="Brief conversation with a nearby companion or resident",
                )
                return True
        r["status"] = "Waiting for an idle partner close enough for players to hear"
        return True

    def save_village_area(self, area, value):
        if not isinstance(area, str):
            raise ValueError("Select an area")
        with self.lock:
            controls = area_controls(
                dict(self.action_config.get("village_areas", {}), **{area: value})
            )
            self.action_config["village_areas"] = controls
            self.persist_actions()
            for npc, state in self.states.items():
                if state.get("area_resref") == area:
                    self.village_runtime.pop(npc, None)
                    self.ambient_runtime.pop(npc, None)
                    if value["activity"] == "off" and self.action_jobs.get(npc, {}).get(
                        "village"
                    ):
                        self.stop_action(npc)
            return self.action_status()

    def village_prepare_imported(self, npc, event, area):
        # Explicit area opt-in. Keep every existing per-NPC permission unchanged.
        if (
            not area.get("enable_imported")
            or area["activity"] in ("off", "inherit")
            or npc in self.action_config["npcs"]
            or not event.get("import_profile")
            or event.get("player_companion")
            or not self.module_imports.allows(npc)
        ):
            return
        from . import actions

        home = ""
        # Stationary chatter does not need a navigation destination. Keep saved
        # home limits for movement, without excluding residents once it is full.
        if (
            area["activity"] != "lively"
            and len(self.action_config["destinations"]) < 100
        ):
            home = "vh_" + hashlib.sha256(npc.encode()).hexdigest()[:16]
            point = actions.destination(
                dict(
                    id=home,
                    name="Village home: " + self.store.get(npc)["name"][:60],
                    world=self.config["world_id"],
                    area=event.get("area_resref"),
                    area_tag=event.get("area_tag"),
                    x=event.get("x"),
                    y=event.get("y"),
                    z=event.get("z", 0.0),
                    facing=0.0,
                )
            )
            self.action_config["destinations"][home] = point
        p = copy.deepcopy(actions.DEFAULT_POLICY)
        p.update(
            enabled=True,
            home=home,
            village=dict(DEFAULT, enabled=True, activity=area["activity"], radius=4),
            nearby=dict(
                approach=False,
                doors=False,
                talk=True,
                receive=True,
                radius=8,
                seat_tags=[],
            ),
        )
        self.action_config["npcs"][npc] = actions.policy(
            p, self.action_config["destinations"]
        )
        self.persist_actions()

    def village_visit_available(self, area, control, now):
        self.village_visit_times = [
            (t, a)
            for t, a in getattr(self, "village_visit_times", [])
            if now - t < 3600
        ]
        rows = [t for t, a in self.village_visit_times if a == area]
        gap = {"quiet": 300, "normal": 180, "lively": LIVELY_GAP}.get(
            control["activity"], 300
        )
        return (
            not self.checkin
            and not self.checkin_working
            and len(self.village_visit_times) < AMBIENT_HOURLY_LIMIT
            and (
                not self.village_visit_times
                or now - max(t for t, _ in self.village_visit_times)
                >= AMBIENT_START_GAP
            )
            and len(rows) < control["max_conversations"]
            and (not rows or now - max(rows) >= gap)
            and not any(
                j.get("village") and j.get("visit_peer") and j.get("status") in ACTIVE
                for j in self.action_jobs.values()
            )
        )

    def village_tick(self, npc, event):
        self.party_social_prepare(npc, event)
        area = event.get("area_resref", "")
        control = self.action_config.get("village_areas", {}).get(area, AREA_DEFAULT)
        if control["activity"] == "off":
            return
        if event.get("player_companion"):
            self.party_social_tick(npc, event, area, control)
            return
        self.village_prepare_imported(npc, event, control)
        if self.party_social_tick(npc, event, area, control):
            return
        p = self.action_config["npcs"].get(npc, {})
        v = p.get("village", DEFAULT)
        if control["activity"] in INTERVALS:
            v = dict(v, activity=control["activity"])
        if not v["enabled"]:
            return
        if not p.get("home"):
            # Social-only imports never enter the movement routine.
            return
        now = time.monotonic()
        r = self.village_runtime.setdefault(npc, {})
        if r.get("session") != event.get("session"):
            r.clear()
            r.update(
                session=event.get("session"),
                next=now
                + (5 if v["activity"] == "testing" else random.uniform(15, 45)),
                steps=0,
            )
        home = self.action_config["destinations"].get(p.get("home"))
        reason = ""
        if r.get("halted"):
            reason = "Stopped; save permissions to resume Village Life"
        elif not p.get("enabled") or not home:
            reason = "Enable controlled actions and choose a saved home"
        elif self.restoring or event.get("village_protocol") != 1:
            reason = "Waiting for updated game bridge"
        elif self.encounter_for(npc) or p.get("patrol", {}).get("enabled"):
            reason = "Encounter or patrol duties take priority"
        elif (
            event.get("player_companion")
            or event.get("mode") != "auto"
            or any(event.get(k) for k in ("dead", "combat", "possessed"))
        ):
            reason = "Paused for DM control, combat or death"
        elif (
            event.get("conversation_active")
            or npc in self.busy
            or (self.checkin and npc in self.checkin["pair"])
        ):
            reason = "Conversation takes priority"
        elif (event.get("area_resref"), event.get("area_tag")) != (
            home["area"],
            home["area_tag"],
        ):
            reason = "Outside home area; no automatic area transitions"
        if reason:
            r.update(
                status=reason, next=now + (5 if v["activity"] == "testing" else 30)
            )
            return
        if any(
            j.get("visit_peer") == npc
            and j.get("status") in ACTIVE
            and now - j.get("started", now) < 40
            for j in self.action_jobs.values()
        ):
            r.update(
                status="Waiting for an approaching NPC visitor",
                next=now + (5 if v["activity"] == "testing" else 20),
            )
            return
        job = self.action_jobs.get(npc, {})
        if job.get("status") in ACTIVE:
            if job.get("village") and now - job.get("started", now) > 45:
                self.stop_action(npc)
                r.update(halted=True, status="Action confirmation timed out; stopped")
            else:
                r["status"] = "Finishing current action"
            return
        if r.get("request"):
            if job.get("request") == r.pop("request"):
                if job.get("status") == "completed":
                    r["need_walk"] = job.get("choice") not in (
                        "village:wander",
                        "village:home",
                    )
                    r["next"] = now + random.uniform(*INTERVALS[v["activity"]])
                    r["status"] = "Activity completed; taking a short break"
                else:
                    r["next"] = max(r["next"], now + 90)
                    r["status"] = (
                        "Taking a break after an interrupted or unavailable action"
                    )
        if now < r["next"] or now - self.action_last.get(npc, 0) < self.action_cooldown(
            npc
        ):
            return
        r["next"] = now + random.uniform(*INTERVALS[v["activity"]])
        distance = (
            (event.get("x", home["x"]) - home["x"]) ** 2
            + (event.get("y", home["y"]) - home["y"]) ** 2
        ) ** 0.5
        if distance > v["radius"] + 1:
            r["status"] = (
                f"{distance:.1f} m from home ({v['radius']} m radius). Use Return Home or choose a closer Home location."
            )
            return
        options = ["wander", "rest"]
        if r["steps"] >= 3 and distance > 1.5:
            options = ["home"]
        elif r.get("need_walk", True):
            options = ["wander"]
        else:
            options = ["rest"]
            if v["greetings"] and now - r.get("greeted", -1000) >= 300:
                options.append("greet")
            available = self.action_choices(npc)
            options += [a["id"] for a in available if a["id"].startswith("sit:")]
            if (
                v["visits"]
                and event.get("nearby_players", 1) > 0
                and self.village_visit_available(area, control, now)
                and now - r.get("visited", -1000) >= self.visit_cooldown(npc)
            ):
                options += [a["id"] for a in available if a["id"].startswith("visit:")]
        if v["activity"] == "testing":
            visits = [o for o in options if o.startswith("visit:")]
            if visits:
                options = visits
        choice = random.choice(options)
        if choice == "rest":
            r["need_walk"] = True
            r["status"] = "Resting quietly; a walk is next"
            return
        try:
            if choice.startswith("visit:"):
                if not self.village_visit_available(area, control, now):
                    return
                self.village_visit_times.append((now, area))
            if ":" in choice:
                self.run_action(npc, choice, village=True)
            else:
                request = self.command(
                    npc,
                    "controlled_action",
                    world=self.config["world_id"],
                    action="village",
                    target=choice,
                    village=1,
                    village_delay=5 if v["activity"] == "testing" else 20,
                    village_home=home,
                    village_radius=v["radius"],
                )
                self.action_jobs[npc] = dict(
                    request=request,
                    choice="village:" + choice,
                    status="pending",
                    session=event["session"],
                    started=now,
                    village=True,
                )
                self.action_last[npc] = now
            if choice == "greet":
                r["greeted"] = now
            if choice.startswith("visit:"):
                r["visited"] = now
            r["steps"] = 0 if choice == "home" else r["steps"] + 1
            r.update(
                request=self.action_jobs[npc]["request"],
                status="Village activity: " + choice,
            )
        except (ValueError, OSError):
            r.update(
                next=now + 90, status="Activity unavailable; waiting before retrying"
            )
