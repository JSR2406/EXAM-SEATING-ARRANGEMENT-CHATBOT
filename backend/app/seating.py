"""Provisional deterministic seating allocation: synthetic fixture inputs only.

Implements explicit room capacity and optional at-most-N same-group
participants per room. No adjacency, exam policy, accommodation, scheduling,
student identity, publication or persistence is implied.
"""
from collections import defaultdict, deque
from dataclasses import dataclass
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

MAX_PARTICIPANTS=200
MAX_ROOMS=40
IDENTIFIER=r"^[A-Za-z0-9][A-Za-z0-9_-]{0,31}$"

class Participant(BaseModel):
    model_config=ConfigDict(extra="forbid")
    participant_id: str=Field(pattern=IDENTIFIER,max_length=32,strict=True)
    group: str | None=Field(None,pattern=IDENTIFIER,max_length=32,strict=True)

class Room(BaseModel):
    model_config=ConfigDict(extra="forbid")
    room_id: str=Field(pattern=IDENTIFIER,max_length=32,strict=True)
    capacity: int=Field(ge=1,le=200,strict=True)

class SeatingRequest(BaseModel):
    model_config=ConfigDict(extra="forbid")
    source: Literal["synthetic_fixture"]
    participants: list[Participant]=Field(max_length=MAX_PARTICIPANTS)
    rooms: list[Room]=Field(max_length=MAX_ROOMS)
    max_per_group_per_room: int | None=Field(None,ge=1,le=200,strict=True)

    @model_validator(mode="after")
    def unique_ids(self):
        ids=[p.participant_id.casefold() for p in self.participants]
        rooms=[r.room_id.casefold() for r in self.rooms]
        if len(set(ids))!=len(ids) or len(set(rooms))!=len(rooms):
            raise ValueError("Duplicate participant or room identifier.")
        return self

@dataclass
class _Edge:
    to: int
    reverse: int
    remaining: int
    original: int

class _Flow:
    """Bounded deterministic max-flow; vertices/edges are inserted in sorted order."""
    def __init__(self, n):
        self.graph=[[] for _ in range(n)]

    def add(self, start,end,capacity):
        forward=_Edge(end,len(self.graph[end]),capacity,capacity)
        reverse=_Edge(start,len(self.graph[start]),0,0)
        self.graph[start].append(forward)
        self.graph[end].append(reverse)
        return forward

    def solve(self, source,sink):
        total=0
        while True:
            levels=[-1]*len(self.graph)
            levels[source]=0
            q=deque([source])
            while q:
                start=q.popleft()
                for edge in self.graph[start]:
                    if edge.remaining>0 and levels[edge.to]<0:
                        levels[edge.to]=levels[start]+1
                        q.append(edge.to)
            if levels[sink]<0:
                return total
            cursors=[0]*len(self.graph)
            def send(start, cap):
                if start==sink:
                    return cap
                while cursors[start]<len(self.graph[start]):
                    edge=self.graph[start][cursors[start]]
                    if edge.remaining>0 and levels[edge.to]==levels[start]+1:
                        pushed=send(edge.to,min(cap,edge.remaining))
                        if pushed:
                            edge.remaining-=pushed
                            self.graph[edge.to][edge.reverse].remaining += pushed
                            return pushed
                    cursors[start]+=1
                return 0
            while True:
                pushed=send(source,MAX_PARTICIPANTS)
                if not pushed:
                    break
                total+=pushed

def _group_key(group):
    # Names are compared case-insensitively; empty group is unrestricted.
    return group.casefold() if group is not None else ""

def allocate(request: SeatingRequest) -> dict:
    rooms=sorted(request.rooms,key=lambda r:r.room_id.casefold())
    participants=sorted(request.participants,key=lambda p:p.participant_id.casefold())
    grouped=defaultdict(list)
    for person in participants:
        grouped[_group_key(person.group)].append(person)
    groups=sorted(grouped)
    group_node={group:1+i for i,group in enumerate(groups)}
    room_node={room.room_id:1+len(groups)+i for i,room in enumerate(rooms)}
    sink=1+len(groups)+len(rooms)
    flow=_Flow(sink+1)
    links={}
    for group in groups:
        count=len(grouped[group])
        flow.add(0,group_node[group],count)
        max_group=request.max_per_group_per_room if group else None
        for room in rooms:
            links[(group,room.room_id)]=flow.add(group_node[group],room_node[room.room_id],
                                                min(count,room.capacity,max_group if max_group is not None else count))
    for room in rooms:
        flow.add(room_node[room.room_id],sink,room.capacity)
    optimal_count=flow.solve(0,sink)
    assignments=[]
    leftovers=[]
    used={room.room_id:0 for room in rooms}
    group_usage=defaultdict(int)
    for group in groups:
        cursor=0
        for room in rooms:
            edge=links[(group,room.room_id)]
            count=edge.original-edge.remaining
            for person in grouped[group][cursor:cursor+count]:
                used[room.room_id]+=1
                group_usage[(group,room.room_id)]+=1
                assignments.append({"participant_id":person.participant_id,"group":person.group,
                                    "room_id":room.room_id,"seat_number":used[room.room_id]})
            cursor+=count
        leftovers.extend(grouped[group][cursor:])
    assignments.sort(key=lambda row:(row["room_id"].casefold(),row["seat_number"]))
    unassigned=[]
    for person in sorted(leftovers,key=lambda p:p.participant_id.casefold()):
        if all(used[room.room_id]>=room.capacity for room in rooms):
            reason="capacity_exhausted"
        else:
            reason="group_limit_exhausted"
        unassigned.append({"participant_id":person.participant_id,"group":person.group,"reason":reason})
    output={
        "status":"complete" if not unassigned else "partial",
        "source":"caller_declared_synthetic_fixture",
        "review_only":True,
        "rule":{"max_per_group_per_room":request.max_per_group_per_room,
                "scope":"Non-empty group labels, compared case-insensitively, per room; ungrouped unrestricted."},
        "requested":len(participants),"assigned":len(assignments),"unassigned_count":len(unassigned),
        "total_capacity":sum(room.capacity for room in rooms),
        "room_summary":[{"room_id":room.room_id,"capacity":room.capacity,"assigned":used[room.room_id],
                         "available":room.capacity-used[room.room_id]} for room in rooms],
        "assignments":assignments,"unassigned":unassigned,
        "notice":"Synthetic reviewer preview; no official exam policy, publication or real student records.",
    }
    validate_allocation(request,output,optimal_count)
    output["validation"]={"capacity_ok":True,"participant_uniqueness_ok":True,
                          "seat_uniqueness_ok":True,"group_limit_ok":True,
                          "all_participants_accounted_for":True}
    return output

def validate_allocation(request: SeatingRequest, result: dict, optimal_count: int):
    """Check independent invariants before serving a draft."""
    participant_map={p.participant_id:p for p in request.participants}
    capacity={r.room_id:r.capacity for r in request.rooms}
    seen=set()
    occupied=set()
    counts=defaultdict(int)
    groups=defaultdict(int)
    for row in result["assignments"]:
        person=participant_map.get(row["participant_id"])
        room=row["room_id"]; seat=row["seat_number"]
        if person is None or row["participant_id"] in seen or row["group"] != person.group:
            raise RuntimeError("Allocation participant invariant failed")
        if room not in capacity or not isinstance(seat,int) or not 1<=seat<=capacity[room] or (room,seat) in occupied:
            raise RuntimeError("Allocation seat invariant failed")
        seen.add(person.participant_id); occupied.add((room,seat)); counts[room]+=1
        key=_group_key(person.group)
        if key:
            groups[(room,key)]+=1
    if any(counts[r]>cap for r,cap in capacity.items()):
        raise RuntimeError("Allocation capacity invariant failed")
    if request.max_per_group_per_room is not None and any(value>request.max_per_group_per_room for value in groups.values()):
        raise RuntimeError("Allocation group invariant failed")
    for row in result["unassigned"]:
        person=participant_map.get(row["participant_id"])
        if person is None or person.participant_id in seen or row["group"]!=person.group:
            raise RuntimeError("Allocation unassigned invariant failed")
        open_rooms=[room for room,cap in capacity.items() if counts[room]<cap]
        if row.get("reason")=="capacity_exhausted":
            if open_rooms:
                raise RuntimeError("Unassigned capacity reason invariant failed")
        elif row.get("reason")=="group_limit_exhausted":
            key=_group_key(person.group)
            limit=request.max_per_group_per_room
            if not open_rooms or not key or limit is None or any(groups[(room,key)]<limit for room in open_rooms):
                raise RuntimeError("Unassigned group reason invariant failed")
        else:
            raise RuntimeError("Unassigned reason invariant failed")
        seen.add(person.participant_id)
    if seen!=set(participant_map) or len(result["assignments"])!=optimal_count:
        raise RuntimeError("Allocation coverage invariant failed")
