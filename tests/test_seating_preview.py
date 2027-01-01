"""Synthetic deterministic seating tests, no student records or providers."""
import itertools
import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError
from backend.app.main import app
from backend.app.seating import SeatingRequest, allocate, validate_allocation

KEY="synthetic-seating-review-key-0123456789"
AUTH={"X-Seating-Review-Key":KEY}
PATH="/api/v1/seating/allocate"
PREVIEW="/api/v1/seating/preview"

def payload(groups,capacities,limit=None):
    return {"source":"synthetic_fixture",
            "participants":[{"participant_id":f"fixture-{i}","group":group} for i,group in enumerate(groups)],
            "rooms":[{"room_id":f"room-{i}","capacity":capacity} for i,capacity in enumerate(capacities)],
            "max_per_group_per_room":limit}

def run(groups,capacities,limit=None):
    return allocate(SeatingRequest.model_validate(payload(groups,capacities,limit)))

def test_private_reviewer_gate_and_accessible_form(monkeypatch):
    c=TestClient(app)
    monkeypatch.delenv("SEATING_REVIEW_KEY",raising=False)
    assert c.post(PATH,json=payload(["A"],[1])).status_code==503
    assert c.get(PREVIEW).status_code==503
    monkeypatch.setenv("SEATING_REVIEW_KEY",KEY)
    assert c.post(PATH,json=payload(["A"],[1])).status_code==401
    assert c.get(PREVIEW,headers={"X-Seating-Review-Key":"wrong"}).status_code==401
    assert c.get(PREVIEW,headers=[("X-Seating-Review-Key",KEY),("X-Seating-Review-Key",KEY)]).status_code==401
    preview=c.get(PREVIEW,headers=AUTH)
    assert preview.status_code==200
    assert "<label for=\"input\">" in preview.text
    assert "aria-live=\"polite\"" in preview.text
    assert KEY not in preview.text
    assert "nonce-" in preview.headers["Content-Security-Policy"]
    result=c.post(PATH,json=payload(["A","A"],[1,1],1),headers=AUTH)
    assert result.status_code==200 and result.json()["assigned"]==2
    assert result.json()["review_only"] is True


def test_capacity_and_group_conflicts_report_distinct_reasons():
    full=run([None,"A","B"],[2])
    assert full["assigned"]==2 and full["unassigned_count"]==1
    assert full["unassigned"][0]["reason"]=="capacity_exhausted"
    group=run(["A","a","A","B"],[2,2],1)
    assert group["assigned"]==3 and group["unassigned_count"]==1
    assert group["unassigned"][0]["reason"]=="group_limit_exhausted"
    assert sum(row["available"] for row in group["room_summary"])==1
    assert group["validation"]["group_limit_ok"]


def test_empty_and_ungrouped_inputs_have_clear_semantics():
    no_rooms=run(["A",None],[])
    assert no_rooms["assigned"]==0
    assert all(row["reason"]=="capacity_exhausted" for row in no_rooms["unassigned"])
    empty=run([], [2])
    assert empty["status"]=="complete" and empty["requested"]==0
    unrestricted=run([None,None,"A"],[3],1)
    assert unrestricted["assigned"]==3


def test_duplicate_malformed_or_private_data_rejected(monkeypatch):
    monkeypatch.setenv("SEATING_REVIEW_KEY",KEY)
    c=TestClient(app)
    good=payload(["A","B"],[2],1)
    bad_cases=[
        {**good,"source":"real_students"},
        {**good,"participants":[{"participant_id":"x"},{"participant_id":"X"}]},
        {**good,"rooms":[{"room_id":"z","capacity":1},{"room_id":"Z","capacity":1}]},
        {**good,"participants":[{"participant_id":"bad id"}]},
        {**good,"participants":[{"participant_id":"fixture","student_name":"synthetic-marker"}]},
        {**good,"rooms":[{"room_id":"x","capacity":0}]},
        {**good,"rooms":[{"room_id":"x","capacity":"2"}]},
        {**good,"max_per_group_per_room":0},
        {**good,"participants":[{"participant_id":f"fixture-{i}"} for i in range(201)]},
    ]
    for bad in bad_cases:
        response=c.post(PATH,json=bad,headers=AUTH)
        assert response.status_code==422
        assert "synthetic-marker" not in response.text


def test_sorted_input_order_does_not_change_allocation():
    original=payload(["B","A","A",None,"B"],[2,2,1],1)
    reversed_input={**original,"participants":list(reversed(original["participants"])),"rooms":list(reversed(original["rooms"]))}
    assert allocate(SeatingRequest.model_validate(original))==allocate(SeatingRequest.model_validate(reversed_input))


def brute_force_best(groups,capacities,limit):
    best=0
    # -1 means unassigned. Exhaust all small fixture possibilities.
    for choices in itertools.product(range(-1,len(capacities)),repeat=len(groups)):
        used=[0]*len(capacities)
        quotas={}
        valid=True
        for group,room in zip(groups,choices):
            if room<0:
                continue
            used[room]+=1
            if used[room]>capacities[room]:
                valid=False;break
            if group is not None and limit is not None:
                key=(room,group.casefold())
                quotas[key]=quotas.get(key,0)+1
                if quotas[key]>limit:
                    valid=False;break
        if valid:
            best=max(best,sum(used))
    return best


def test_bounded_exhaustive_small_optimality():
    for groups in itertools.product(["A","B",None],repeat=4):
        for capacities in ([1,2],[2,2],[1,1,2]):
            for limit in (None,1,2):
                out=run(groups,capacities,limit)
                assert out["assigned"]==brute_force_best(groups,capacities,limit)
                assert out["assigned"]+out["unassigned_count"]==len(groups)
                assert all(out["validation"].values())


def test_independent_validator_rejects_corrupt_assignment():
    request=SeatingRequest.model_validate(payload(["A","B"],[2]))
    result=allocate(request)
    result["assignments"][1]["seat_number"]=result["assignments"][0]["seat_number"]
    with pytest.raises(RuntimeError):
        validate_allocation(request,result,2)


def test_maximum_bounded_fixture_accounts_for_every_participant():
    result=run([f"G{i}" for i in range(200)],[5]*40,1)
    assert result["assigned"]==200 and result["unassigned_count"]==0
    assert len({(row["room_id"],row["seat_number"]) for row in result["assignments"]})==200
