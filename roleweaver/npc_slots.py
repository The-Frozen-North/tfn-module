"""World-wide NPC slot policy and acknowledged bridge capacity, independent of imports."""

import json
import secrets
import time

DEFAULTS = dict(
    reserved=4,
    background_per_area=4,
    idle_seconds=30,
    rotation_seconds=60,
    wait_seconds=20,
    background_enabled=True,
)
LIMIT = 32


def settings(value=None):
    if value is None:
        return dict(DEFAULTS)
    if not isinstance(value, dict) or set(value) != set(DEFAULTS):
        raise ValueError("Supply all NPC slot settings")
    for key, low, high in (
        ("reserved", 1, 16),
        ("background_per_area", 1, 16),
        ("idle_seconds", 10, 300),
        ("rotation_seconds", 30, 300),
        ("wait_seconds", 5, 60),
    ):
        if type(value[key]) is not int or not low <= value[key] <= high:
            raise ValueError(
                f"{key.replace('_', ' ')} must be a whole number from {low} to {high}"
            )
    if type(value["background_enabled"]) is not bool:
        raise ValueError("Background activity must be enabled or disabled")
    return dict(value)


class SlotService:
    def init_slots(self):
        self.slot_policy = settings(self.setting("npc_slots", None))
        self.slot_revision = self.setting("npc_slots_revision", secrets.token_hex(12))
        self.slot_hello = {}
        self.slot_report = {}
        self.slot_sent = 0

    def slot_status(self):
        with self.lock:
            hello = self.slot_hello
            online = time.monotonic() - hello.get("seen", -100) < 4
            supported = hello.get("slots_protocol") == 1
            applied = hello.get("slots_revision") == self.slot_revision
            report = self.slot_report
            fresh = (
                online
                and report.get("session") == hello.get("session")
                and time.monotonic() - report.get("seen", -100) < 12
            )
            return dict(
                limit=LIMIT,
                settings=dict(self.slot_policy),
                revision=self.slot_revision,
                status=(
                    "offline"
                    if not online
                    else (
                        "upgrade_required"
                        if not supported
                        else "applied" if applied else "pending"
                    )
                ),
                report=report.get("data") if fresh else None,
            )

    def protect_slot_work(self):
        """Publish a lease as soon as a background exchange is queued."""
        if self.slot_hello and time.monotonic() - self.slot_hello.get("seen", -100) < 4:
            self.slot_sent = 0
            self.slot_event(self.slot_hello)

    def save_slots(self, body):
        if not isinstance(body, dict):
            raise ValueError("Supply NPC slot settings")
        if not isinstance(body.get("settings"), dict):
            raise ValueError("Supply all NPC slot settings")
        policy = settings(body["settings"])
        with self.lock:
            if self.restoring:
                raise ValueError("Wait for restore to finish")
            if body.get("revision") != self.slot_revision:
                raise ValueError("NPC slot settings changed. Reload before saving.")
            revision = secrets.token_hex(12)
            with self.store.lock, self.store.db:
                self.store.db.executemany(
                    "INSERT OR REPLACE INTO backup_settings VALUES (?,?)",
                    [
                        ("npc_slots", json.dumps(policy)),
                        ("npc_slots_revision", json.dumps(revision)),
                    ],
                )
            self.slot_policy, self.slot_revision, self.slot_sent = policy, revision, 0
            return self.slot_status()

    def slot_event(self, event):
        if (
            event.get("world") != self.config.get("world_id", "roleweaver_development")
            or not isinstance(event.get("session"), str)
            or not event["session"]
            or type(event.get("tick")) is not int
        ):
            return
        with self.lock:
            if event.get("kind") == "slot_status":
                rows, waiting = event.get("rows"), event.get("waiting")
                if (
                    event["session"] != self.slot_hello.get("session")
                    or not isinstance(rows, list)
                    or len(rows) > LIMIT
                    or not isinstance(waiting, list)
                    or len(waiting) > LIMIT
                ):
                    return

                # Keep only small public status fields. Never expose player identifiers.
                def clean(row, fields):
                    if not isinstance(row, dict):
                        return {}
                    return {k: str(row[k])[:120] for k in fields if k in row}

                self.slot_report = dict(
                    session=event["session"],
                    seen=time.monotonic(),
                    data=dict(
                        rows=[
                            clean(r, ("npc", "name", "area", "reason", "kind", "idle"))
                            for r in rows
                        ],
                        waiting=[
                            clean(r, ("name", "area", "seconds")) for r in waiting
                        ],
                    ),
                )
                return
            previous = self.slot_hello.get("session")
            self.slot_hello = dict(event, seen=time.monotonic())
            if previous != event["session"]:
                self.slot_sent = 0
                self.slot_report = {}
            now = time.monotonic()
            if (
                self.restoring
                or event.get("slots_protocol") != 1
                or self.slot_sent
                and now - self.slot_sent < 2
            ):
                return
            # Short renewable leases protect workers and acknowledged NPC-to-NPC exchanges.
            held = set(self.busy) | set(self.waiting_replies)
            held.update(p["npc"] for p in self.pending.values() if p.get("npc"))
            if getattr(self, "checkin", None):
                held.update(self.checkin.get("pair", []))
            leases = [
                dict(npc=n, epoch=self.states[n]["epoch"])
                for n in sorted(held)
                if n in self.states
                and self.states[n].get("session") == event["session"]
            ][:LIMIT]
            command = dict(
                kind="slot_policy",
                world=event["world"],
                session=event["session"],
                expires=event["tick"] + 5,
                revision=self.slot_revision,
                settings={k: int(v) for k, v in self.slot_policy.items()},
                holds=leases,
            )
            self.redis.call("RPUSH", self.prefix + ":commands", json.dumps(command))
            self.slot_sent = now
